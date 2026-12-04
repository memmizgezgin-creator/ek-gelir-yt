import os, requests, json
for m in ["ResembleAI/chatterbox", "ResembleAI/chatterbox-turbo"]:
    r = requests.get(f"https://api.deepinfra.com/models/{m}", headers={"Authorization": f"bearer {os.environ['DEEPINFRA_API_KEY']}"})
    j = r.json() if r.ok else {}
    print(m, r.status_code, json.dumps(j.get("schema", j) if isinstance(j, dict) else j)[:6000])
    print(json.dumps(j.get("openapi_schema", {}).get("components", {}).get("schemas", {}))[:2500] if isinstance(j, dict) else "")
