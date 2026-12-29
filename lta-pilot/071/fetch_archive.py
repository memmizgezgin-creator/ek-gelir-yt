# Fetches a few openly licensed Wikimedia Commons images for the 071 pilot. Runs on GitHub Actions only.
import io, json, re
from pathlib import Path
import requests
from PIL import Image
API = 'https://commons.wikimedia.org/w/api.php'
HDR = {'User-Agent': 'lta-pilot/0.1 (GitHub Actions research pilot)'}
QUERIES = ['atmospheric railway', 'Dalkey atmospheric railway', 'Crystal Palace atmospheric railway',
           'pneumatic railway piston', 'atmospheric railway pipe slot', 'Beach pneumatic transit']
OK = re.compile(r'CC|public domain|\bPD\b', re.I)
Path('assets').mkdir(exist_ok=True)
seen, found = set(), []
for q in QUERIES:
    r = requests.get(API, params={'action': 'query', 'generator': 'search', 'gsrsearch': q, 'gsrnamespace': 6,
                                  'gsrlimit': 12, 'prop': 'imageinfo',
                                  'iiprop': 'url|extmetadata|mime|size', 'iiurlwidth': 1600, 'format': 'json'},
                     headers=HDR, timeout=60)
    pages = (r.json().get('query') or {}).get('pages', {}).values()
    for p in sorted(pages, key=lambda p: p.get('index', 999)):
        ii = (p.get('imageinfo') or [{}])[0]
        if ii.get('mime') not in ('image/jpeg', 'image/png') or p['title'] in seen:
            continue
        em = ii.get('extmetadata', {})
        lic = em.get('LicenseShortName', {}).get('value', '')
        if not OK.search(lic) or ii.get('width', 0) < 900 or not ii.get('thumburl') or 'geograph' in p['title'].lower() or not re.search(r'pipe|valve|piston|railway', p['title'], re.I):
            continue
        artist = re.sub(r'<[^>]+>', '', em.get('Artist', {}).get('value', '')).strip()[:80]
        seen.add(p['title'])
        found.append((p['title'], ii['thumburl'], ii['descriptionurl'], lic, artist))
        print(q, '|', p['title'], '|', lic, flush=True)
    if len(found) >= 4:
        break
credits = []
for k, (title, thumb, desc, lic, artist) in enumerate(found[:4], 1):
    im = Image.open(io.BytesIO(requests.get(thumb, headers=HDR, timeout=120).content)).convert('RGB')
    im.save(f'assets/archive-{k}.jpg', quality=92)
    credits.append({'file': f'archive-{k}.jpg', 'title': title, 'artist': artist, 'license': lic, 'source': desc})
json.dump(credits, open('assets/credits.json', 'w'), indent=1, ensure_ascii=False)
print('archive images', len(credits))
