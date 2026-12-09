import json, os, sys, time, asyncio, urllib.request, urllib.parse
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
res = {}
def rec(k, v): res[k] = v; print(k, v, flush=True)
def get(url, headers=None, data=None, timeout=120):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "Mozilla/5.0"}, data=data)
    return urllib.request.urlopen(req, timeout=timeout)
# 1 Pollinations anonymous
try:
    t = time.time()
    p = urllib.parse.quote("old photograph of a steel lathe cutting tool in a workshop, sepia, 1900s")
    r = get(f"https://image.pollinations.ai/prompt/{p}?width=1024&height=576&model=flux&nologo=true")
    b = r.read(); open(f"{out}/pollinations.jpg", "wb").write(b)
    rec("pollinations", f"ok {len(b)}B {time.time()-t:.0f}s {r.headers.get('content-type')}")
except Exception as e: rec("pollinations", f"FAIL {e}")
# 2 AI Horde anonymous
try:
    t = time.time()
    body = json.dumps({"prompt": "old sepia photograph of a steel lathe cutting tool in a workshop, 1900s", "params": {"width": 1024, "height": 576, "steps": 25, "n": 1}, "models": ["Flux.1-Schnell fp8 (Compact)"], "nsfw": False, "r2": True}).encode()
    h = {"apikey": "0000000000", "Content-Type": "application/json", "Client-Agent": "ek-gelir-yt:1:probe"}
    j = json.load(get("https://aihorde.net/api/v2/generate/async", h, body))
    rid = j["id"]; rec("horde_submit", j)
    for i in range(60):
        time.sleep(10)
        s = json.load(get(f"https://aihorde.net/api/v2/generate/check/{rid}", h))
        if s.get("done"): break
    st = json.load(get(f"https://aihorde.net/api/v2/generate/status/{rid}", h))
    g = st["generations"][0]; img = get(g["img"]).read(); open(f"{out}/horde.webp", "wb").write(img)
    rec("horde", f"ok {len(img)}B {time.time()-t:.0f}s model={g.get('model')}")
except Exception as e: rec("horde", f"FAIL {e}")
# 3 edge-tts
try:
    import edge_tts
    async def go():
        c = edge_tts.Communicate("In eighteen eighteen, a quiet inventor changed how steel was cut.", "en-GB-RyanNeural", rate="-5%")
        await c.save(f"{out}/edge-ryan.mp3")
    asyncio.run(go()); rec("edge_tts", f"ok {os.path.getsize(out+'/edge-ryan.mp3')}B")
except Exception as e: rec("edge_tts", f"FAIL {e}")
# 4 reachability
for k, u in {"wikimedia": "https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch=lathe&format=json",
             "archive": "https://archive.org/advancedsearch.php?q=lathe+machining&fl%5B%5D=identifier&rows=2&output=json",
             "hf": "https://huggingface.co/api/models/black-forest-labs/FLUX.1-schnell",
             "cf": "https://api.cloudflare.com/client/v4/ips"}.items():
    try: r = get(u, timeout=30); rec(k, f"ok {r.status}")
    except Exception as e: rec(k, f"FAIL {e}")
json.dump(res, open(f"{out}/result.json", "w"), indent=1)
