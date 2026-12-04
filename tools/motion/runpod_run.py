"""Run an image-to-video job on a RunPod GPU pod from GitHub Actions, then always delete the pod.

    RUNPOD_API_KEY=... python tools/motion/runpod_run.py JOB_DIR

JOB_DIR holds job.json ({"items": [{"name", "image", "prompt"}], "frames": 97}) and the images.
Results land in JOB_DIR/out/. Spend guard: docs/runpod-spend.json keeps a ledger; a run is refused
when this month's total plus the worst-case cost of this run would pass MONTHLY_CAP_USD.
The pod also deletes itself (dead-man switch) after POD_MAX_MINUTES, and the account holds
prepaid credit only (auto-reload off), which is the final hard cap.
"""
import base64
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

MONTHLY_CAP_USD = 20.0
POD_MAX_MINUTES = 60          # default; main() sizes it from the job: 12 min load + 0.35 min per clip, max 150
GPUS = ["NVIDIA A40", "NVIDIA RTX A6000", "NVIDIA L40", "NVIDIA L40S", "NVIDIA RTX 6000 Ada Generation",
        "NVIDIA A100 80GB PCIe"]                                    # 48 GB+: room for the 13B model in bf16
IMAGE = "runpod/pytorch:2.8.0-py3.11-cuda12.8.1-cudnn-devel-ubuntu22.04"
REPO_RAW = "https://raw.githubusercontent.com/memmizgezgin-creator/ek-gelir-yt/{ref}/tools/motion/pod_server.py"
LEDGER = Path("docs/runpod-spend.json")
KEY = os.environ.get("RUNPOD_API_KEY") or sys.exit("RUNPOD_API_KEY missing")


def ledger():
    return json.loads(LEDGER.read_text()) if LEDGER.exists() else {"cap_usd": MONTHLY_CAP_USD, "runs": []}


def month_total(led):
    m = datetime.now(timezone.utc).strftime("%Y-%m")
    return sum(r["usd"] for r in led["runs"] if r["date"].startswith(m))


V2 = "https://api.runpod.io/v2"
HB = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}


def create(ref, max_min):
    script = REPO_RAW.format(ref=ref)
    start = ("set -e; pip install -q -U 'diffusers>=0.34' 'transformers>=4.51' accelerate sentencepiece imageio imageio-ffmpeg protobuf; "
             f"curl -fsSL {script} -o /pod_server.py; "
             f"(sleep {max_min * 60}; runpodctl remove pod $RUNPOD_POD_ID || runpodctl pod delete $RUNPOD_POD_ID; kill 1) & "
             "python /pod_server.py\n")
    b64 = base64.b64encode(start.encode()).decode()
    last = None
    for cloud in ("COMMUNITY", "SECURE"):
        for gpu in GPUS:
            body = {"name": "ek-gelir-yt-i2v", "image": IMAGE, "gpu": {"id": gpu, "count": 1}, "cloud": cloud,
                    "disk": 120, "ports": ["8000/http"], "env": {"PYTHONUNBUFFERED": "1"},
                    "entrypoint": ["bash", "-c"], "cmd": [f"echo {b64} | base64 -d | bash"]}
            r = requests.post(f"{V2}/pods", headers=HB, json=body, timeout=90)
            if r.status_code in (200, 201):
                pod = r.json()
                pod["costPerHr"] = pod.get("cost") or pod.get("costPerHr")
                print(f"pod {pod['id']} on {gpu} ({cloud}), {pod['costPerHr']} USD/h", flush=True)
                return pod
            last = f"{gpu} {cloud}: HTTP {r.status_code} {r.text[:300]}"
            print("refused:", last, flush=True)
            if r.status_code in (401, 403):
                sys.exit("RunPod key rejected (needs Pods read/write): " + last)
    sys.exit(f"could not create a pod: {last}")


def delete(pid):
    for _ in range(5):
        try:
            r = requests.delete(f"{V2}/pods/{pid}", headers=HB, timeout=60)
            if r.status_code in (200, 202, 204, 404):
                print(f"pod {pid} terminated ({r.status_code})", flush=True)
                return True
            print(f"terminate: HTTP {r.status_code} {r.text[:200]}", flush=True)
        except requests.RequestException as e:
            print(f"terminate failed: {e!r}", flush=True)
        time.sleep(10)
    print(f"::error::pod {pid} could NOT be terminated, check the RunPod console", flush=True)
    return False


def main(job_dir: str, ref: str) -> None:
    jd = Path(job_dir)
    job = json.loads((jd / "job.json").read_text())
    led = ledger()
    max_min = min(150, max(POD_MAX_MINUTES, round(12 + 0.35 * len(job["items"]))))
    worst = max_min / 60 * 2.20                      # worst case: the pricier fallback GPU, full time
    spent = month_total(led)
    if spent + worst > MONTHLY_CAP_USD:
        sys.exit(f"spend guard: {spent:.2f} USD used this month, this run could add {worst:.2f}, cap {MONTHLY_CAP_USD}")
    pod = create(ref, max_min)
    pid, rate = pod["id"], float(pod.get("costPerHr") or pod.get("adjustedCostPerHr") or 0.9)
    t0 = time.time()
    base = f"https://{pid}-8000.proxy.runpod.net"
    ok = False
    try:
        deadline = t0 + (max_min - 5) * 60
        while time.time() < deadline:                        # wait for the model to load
            try:
                s = requests.get(f"{base}/health", timeout=20).json()
                if s.get("error"):
                    sys.exit("pod error: " + s["error"])
                if s.get("ready"):
                    print(f"model {s['model']} ready after {time.time() - t0:.0f}s", flush=True)
                    break
            except (requests.RequestException, ValueError):
                pass
            time.sleep(20)
        else:
            sys.exit("model did not load in time")
        items = [{"name": it["name"], "prompt": it["prompt"], "seed": it.get("seed", 7),
                  "image_b64": base64.b64encode((jd / it["image"]).read_bytes()).decode()} for it in job["items"]]
        r = requests.post(f"{base}/job", json={"items": items, "frames": job.get("frames", 97)}, timeout=120)
        r.raise_for_status()
        last = -1
        while time.time() < deadline:
            s = requests.get(f"{base}/status", timeout=20).json()
            if s["done"] != last:
                print(f"{s['done']}/{s['total']}  {s['log'][-1] if s['log'] else ''}", flush=True)
                last = s["done"]
            if s.get("error"):
                print("job error:", s["error"], flush=True)
            if not s["running"]:
                break
            time.sleep(15)
        out = jd / "out"
        out.mkdir(exist_ok=True)
        for it in job["items"]:
            r = requests.get(f"{base}/out/{it['name']}.mp4", timeout=300)
            if r.status_code == 200:
                (out / f"{it['name']}.mp4").write_bytes(r.content)
        (out / "pod-log.txt").write_text("\n".join(s.get("log", [])) + "\n" + (s.get("error") or ""))
        ok = any(out.glob("*.mp4"))
    finally:
        delete(pid)
        mins = (time.time() - t0) / 60
        usd = round(mins / 60 * rate, 3)
        led["runs"].append({"date": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), "pod": pid,
                            "minutes": round(mins, 1), "usd_per_h": rate, "usd": usd,
                            "clips": len(job["items"]), "ok": ok})
        LEDGER.write_text(json.dumps(led, indent=2) + "\n")
        print(f"pod time {mins:.1f} min, about {usd} USD; month total {month_total(led):.2f} / {MONTHLY_CAP_USD}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "motion/lab")
