# Downloads openly licensed Wikimedia Commons candidates for the two pilots. Runs on GitHub Actions only.
import io, json, re, sys, time
from pathlib import Path
import requests
from PIL import Image

API = 'https://commons.wikimedia.org/w/api.php'
HDR = {'User-Agent': 'ek-gelir-yt (github.com/memmizgezgin-creator/ek-gelir-yt)'}
QUERIES = {
    '071': ['incategory:"Atmospheric railways"', 'deepcat:"Atmospheric railways"', 'atmospheric railway', 'atmospheric railway Devon',
            'Atmospheric Railway Dawlish', 'Starcross pumping house', 'atmosphärische Eisenbahn', 'chemin de fer atmosphérique', 'Samuda atmospheric'],
    '114': ['lathe 1942', 'lathe operator', 'turning lathe engraving', 'machine shop lathe 1917', 'lathe Palmer', 'incategory:"Historic lathes"',
            'deepcat:"Lathes in the United States"', 'metal shavings lathe', 'Drehbank historisch'],
}
OK = re.compile(r'CC|public domain|\bPD\b|No restrictions', re.I)


def get(url, **kw):
    for attempt in range(3):
        r = requests.get(url, headers=HDR, timeout=90, **kw)
        if r.status_code != 429:
            r.raise_for_status()
            return r
        wait = min(int(r.headers.get('retry-after') or 0) or 10 * (attempt + 1), 30)
        print('429, waiting', wait, flush=True)
        time.sleep(wait)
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
        r = get(API, params={'action': 'query', 'generator': 'search', 'gsrsearch': q, 'gsrnamespace': 6, 'gsrlimit': 30,
                             'prop': 'imageinfo', 'iiprop': 'url|extmetadata|mime|size', 'iiurlwidth': 1280, 'format': 'json'})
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
                time.sleep(3)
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
            (d / 'meta.json').write_text(json.dumps(meta, indent=1, ensure_ascii=False))
            taken += 1
            if taken == (8 if video == '071' else 4):
                break
