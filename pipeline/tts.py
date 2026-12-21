"""Narration: Kokoro (open source, runs locally on CPU, free). Chatterbox on DeepInfra only with TTS_ENGINE=chatterbox.

Writes out/<id>/narration.wav, out/<id>/timeline.json and out/<id>/<id>.srt.
Every sentence is synthesized separately so subtitle timings are exact.
"""
from __future__ import annotations

import argparse
import base64
import io
import os
import subprocess
import time

import numpy as np
import requests
import soundfile as sf

from common import MODELS, OUT, find_script, log, parse_script, save_json, speakable, split_sentences, fail

SR = 24000
# Narrator picked by ear by Murat, 2026-12-21 ("4-amerikan-michael"): a Kokoro blend, sentence-aware tempo
# and pauses, light mastering. The script's "voice:" key is ignored; "speed:" still scales the tempo.
NARRATOR = (("am_michael", 0.6), ("am_fenrir", 0.4))
LANG = "en-us"
BASE_SPEED = 0.95
PAUSE_SENT = 0.25           # normal sentence break
PAUSE_BEFORE_PUNCH = 0.55   # before a short line (8 words or fewer), so it lands
PAUSE_QUESTION = 0.7
PAUSE_PAR = 0.55
MASTER = ("highpass=f=70,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,"
          "deesser=i=0.3,acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=2")
PAUSE_SECTION = 1.6
LEAD_IN = 1.0


DI_VOICE_ID = os.environ.get("DI_VOICE_ID", "ajzg7ev6da8zgmz2ckd8")   # "lta-engineer": our own synthetic male reference (Chatterbox)
DI_EXAGGERATION = float(os.environ.get("DI_EXAGGERATION", "0.3"))


class DeepInfraDown(Exception):
    pass


def di_sentence(text: str) -> np.ndarray:
    """One sentence with Chatterbox on DeepInfra. Re-rolls implausible reads (silence, babble); raises DeepInfraDown on failure."""
    key = os.environ.get("DEEPINFRA_API_KEY")
    if not key:
        raise DeepInfraDown("no DEEPINFRA_API_KEY")
    words = max(1, len(text.split()))
    last = ""
    for attempt in range(4):
        try:
            r = requests.post("https://api.deepinfra.com/v1/inference/ResembleAI/chatterbox",
                              headers={"Authorization": f"bearer {key}"}, timeout=180,
                              json={"text": text, "voice_id": DI_VOICE_ID, "response_format": "wav",
                                    "exaggeration": DI_EXAGGERATION, "cfg": 0.4, "seed": 1000 + attempt})
            if not r.ok:
                last = f"{r.status_code} {r.text[:150]}"
                time.sleep(3 * (attempt + 1))
                continue
            a = r.json().get("audio", "")
            a = a.split(",", 1)[1] if a.startswith("data:") else a
            audio, sr = sf.read(io.BytesIO(base64.b64decode(a)), dtype="float32")
            if audio.ndim > 1:
                audio = audio.mean(axis=1)
            if sr != SR:
                audio = np.interp(np.linspace(0, len(audio), int(len(audio) * SR / sr), endpoint=False),
                                  np.arange(len(audio)), audio).astype(np.float32)
            loud = np.where(np.abs(audio) > 0.01)[0]       # trim the model's own leading/trailing silence
            if len(loud):
                audio = audio[max(0, loud[0] - int(0.05 * SR)):loud[-1] + int(0.15 * SR)]
            wps = words / (len(audio) / SR)
            lo = 1.1 if words >= 6 else 0.5            # short sentences read slower per word; below this it is a dropped or babbled read
            if lo <= wps <= 4.5:
                return audio.astype(np.float32)
            last = f"implausible pace {wps * 60:.0f} wpm for {words} words"
        except (requests.RequestException, ValueError, RuntimeError) as e:
            last = str(e)[:150]
            time.sleep(3)
    raise DeepInfraDown(last)


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def wrap_caption(text: str, width: int = 42) -> list[str]:
    """Split a sentence into caption chunks of at most two lines."""
    words, lines, line = text.split(), [], ""
    for w in words:
        if len(line) + len(w) + 1 > width and line:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        lines.append(line)
    return ["\n".join(lines[i:i + 2]) for i in range(0, len(lines), 2)]


def sentence_speed(sent: str, speed: float) -> float:
    """Short punch lines a bit slower, long ones a bit quicker."""
    n = len(sent.split())
    return BASE_SPEED * speed * (0.94 if n <= 8 else 1.02 if n >= 18 else 1.0)


def pause_after(sent: str, nxt: str) -> float:
    if sent.endswith("?"):
        return PAUSE_QUESTION
    return PAUSE_BEFORE_PUNCH if nxt and len(nxt.split()) <= 8 else PAUSE_SENT


def master(audio: np.ndarray) -> np.ndarray:
    """EQ, de-ess and gentle compression. Keeps the length, so the sentence timings stay exact."""
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", MASTER, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=audio.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.float32)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("vid")
    args = ap.parse_args()
    if os.environ.get("TTS_ENGINE", "kokoro") == "chatterbox":
        try:
            return build(args.vid, True)
        except DeepInfraDown as e:
            log(f"DeepInfra Chatterbox failed ({e}); whole episode falls back to Kokoro so the voice stays consistent")
    build(args.vid, False)


def build(vid: str, use_di: bool) -> None:
    from kokoro_onnx import Kokoro

    script = parse_script(find_script(vid))
    speed = float(script.meta.get("speed", 1.0))
    model = MODELS / "kokoro-v1.0.onnx"
    voices = MODELS / "voices-v1.0.bin"
    if not use_di and (not model.exists() or not voices.exists()):
        fail("Kokoro model files missing in models/ (run pipeline/get_models.sh)")
    kokoro = Kokoro(str(model), str(voices)) if not use_di else None
    voice = None if use_di else sum(kokoro.get_voice_style(name) * w for name, w in NARRATOR)

    out_dir = OUT / script.vid
    out_dir.mkdir(parents=True, exist_ok=True)
    chunks: list[np.ndarray] = [np.zeros(int(LEAD_IN * SR), dtype=np.float32)]
    t = LEAD_IN
    timeline = {"sections": [], "sentences": [], "sample_rate": SR}
    cues: list[tuple[float, float, str]] = []

    for sec in script.sections:
        sec_start = t
        for pi, par in enumerate(sec.paragraphs):
            sents = split_sentences(par)
            for si, sent in enumerate(sents):
                if use_di:
                    audio, sr = di_sentence(speakable(sent)), SR
                else:
                    audio, sr = kokoro.create(speakable(sent), voice=voice, speed=sentence_speed(sent, speed), lang=LANG)
                if sr != SR:
                    fail(f"unexpected sample rate {sr}")
                audio = audio.astype(np.float32)
                dur = len(audio) / SR
                parts = wrap_caption(sent)
                total_chars = sum(len(p) for p in parts)
                ct = t
                for p in parts:
                    pd = dur * len(p) / total_chars
                    cues.append((ct, ct + pd, p))
                    ct += pd
                timeline["sentences"].append({"section": sec.index, "start": round(t, 3),
                                              "end": round(t + dur, 3), "text": sent})
                chunks.append(audio)
                t += dur
                gap = np.zeros(int(pause_after(sent, sents[si + 1] if si + 1 < len(sents) else "") * SR), dtype=np.float32)
                chunks.append(gap)
                t += len(gap) / SR
            if pi < len(sec.paragraphs) - 1:
                chunks.append(np.zeros(int(PAUSE_PAR * SR), dtype=np.float32))
                t += PAUSE_PAR
        chunks.append(np.zeros(int(PAUSE_SECTION * SR), dtype=np.float32))
        t += PAUSE_SECTION
        timeline["sections"].append(
            {"index": sec.index, "title": sec.title, "images": sec.image_keys,
             "start": round(sec_start, 3), "end": round(t, 3)}
        )
        log(f"tts section {sec.index} '{sec.title}' {t - sec_start:.1f}s")

    audio = master(np.concatenate(chunks))
    peak = float(np.max(np.abs(audio))) or 1.0
    audio = (audio / peak * 0.89).astype(np.float32)
    sf.write(out_dir / "narration.wav", audio, SR)
    timeline["duration"] = round(len(audio) / SR, 3)
    save_json(out_dir / "timeline.json", timeline)

    with open(out_dir / f"{script.vid}.srt", "w", encoding="utf-8") as f:
        for i, (a, b, txt) in enumerate(cues, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n")
    log(f"narration {timeline['duration'] / 60:.1f} min, {len(cues)} captions, {script.word_count} words")


if __name__ == "__main__":
    main()
