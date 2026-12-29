"""Read-only: what YouTube itself says about privacy and publish time. python yt_dates.py <id> ..."""
import json, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline'))
import requests
from upload import access_token
h = {'Authorization': f'Bearer {access_token()}'}
for vid in sys.argv[1:]:
    f = ROOT / 'out' / vid / 'upload.json'
    if not f.exists():
        print(vid, 'no upload.json'); continue
    up = json.loads(f.read_text())
    r = requests.get('https://www.googleapis.com/youtube/v3/videos', headers=h, timeout=30,
                     params={'part': 'snippet,status,contentDetails,processingDetails,localizations', 'id': up['video_id']}).json()
    for v in r.get('items', []) or [None]:
        if not v:
            print(vid, up['video_id'], 'NOT FOUND', str(r)[:300]); continue
        s, n = v['status'], v['snippet']; p = s.get('publishAt')
        local = datetime.fromisoformat(p.replace('Z', '+00:00')).astimezone(ZoneInfo('Europe/Amsterdam')) if p else None
        print(f"YT {vid} {up['video_id']} | {n['title']} | {s['privacyStatus']} | upload {s['uploadStatus']} | publishAt {p} = {local}"
              f" | publishedAt {n['publishedAt']} | repo {up.get('publish_at')} | {v['contentDetails']['duration']}"
              f" | processing {v.get('processingDetails', {}).get('processingStatus')} | captions {v['contentDetails'].get('caption')}"
              f" | thumbs {sorted(n.get('thumbnails', {}))} | languages {len(v.get('localizations', {}))}")
