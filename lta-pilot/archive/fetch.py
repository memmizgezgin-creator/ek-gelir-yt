# Downloads openly licensed Wikimedia Commons candidates for the two pilots. Runs on GitHub Actions only.
import io, json, re, sys, time
from pathlib import Path
import requests
from PIL import Image

API = 'https://commons.wikimedia.org/w/api.php'
HDR = {'User-Agent': 'lta-pilot/0.2 (GitHub Actions research pilot)'}
QUERIES = {
    '071': ['South Devon atmospheric railway', 'atmospheric railway Illustrated London News', 'Clegg Samuda atmospheric',
            'atmospheric railway engraving', 'Dalkey atmospheric railway', 'Starcross engine house',
            'atmospheric railway engine house Devon', 'atmospheric railway piston', 'atmospheric railway section drawing',
            'Saint-Germain chemin de fer atmosphérique', 'Brunel atmospheric'],
    '114': ['machinist lathe 1942 Library of Congress', 'lathe operator 1940s', 'machine shop 1900 lathes',
            'turning lathe engraving 19th century', 'Maudslay lathe', 'engine lathe shavings', 'lathe chips machinist 1941',
            'workshop lathe photograph 1910'],
}
OK = re.compile(r'CC|public domain|\bPD\b|No restrictions', re.I)


def get(url, **kw):
    for attempt in range(6):
        r = requests.get(url, headers=HDR, timeout=90, **kw)
        if r.status_code != 429:
            r.raise_for_status()
            return r
        time.sleep(15 * (attempt + 1))
    r.raise_for_status()


def plain(s, n):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s or '')).strip()[:n]


out = Path(__file__).parent / 'candidates'
for video, queries in QUERIES.items():
    d = out / video
    d.mkdir(parents=True, exist_ok=True)
    seen, meta = set(), []
    for q in queries:
        time.sleep(2)
        r = get(API, params={'action': 'query', 'generator': 'search', 'gsrsearch': q, 'gsrnamespace': 6, 'gsrlimit': 10,
                             'prop': 'imageinfo', 'iiprop': 'url|extmetadata|mime|size', 'iiurlwidth': 1920, 'format': 'json'})
        pages = (r.json().get('query') or {}).get('pages', {}).values()
        taken = 0
        for p in sorted(pages, key=lambda p: p.get('index', 999)):
            ii = (p.get('imageinfo') or [{}])[0]
            em = ii.get('extmetadata', {})
            lic = em.get('LicenseShortName', {}).get('value', '')
            if (p['title'] in seen or ii.get('mime') not in ('image/jpeg', 'image/png', 'image/tiff') or not OK.search(lic)
                    or ii.get('width', 0) < 800 or not ii.get('thumburl') or 'geograph' in p['title'].lower()
                    or 'Broadway' in p['title']):
                continue
            seen.add(p['title'])
            name = f'{len(meta) + 1:02d}.jpg'
            try:
                time.sleep(1.5)
                im = Image.open(io.BytesIO(get(ii['thumburl']).content)).convert('RGB')
            except Exception as e:
                print('skip', p['title'], e, flush=True)
                continue
            im.thumbnail((1920, 1600))
            im.save(d / name, quality=86)
            meta.append({'file': name, 'query': q, 'title': p['title'], 'license': lic,
                         'artist': plain(em.get('Artist', {}).get('value'), 80),
                         'date': plain(em.get('DateTimeOriginal', {}).get('value'), 60),
                         'description': plain(em.get('ImageDescription', {}).get('value'), 500),
                         'source': ii['descriptionurl']})
            print(video, name, p['title'], '|', lic, flush=True)
            taken += 1
            if taken == 4:
                break
    (d / 'meta.json').write_text(json.dumps(meta, indent=1, ensure_ascii=False))
