# Archive material for the full-length 071. Runs on GitHub Actions only (Commons, archive.org and Gutenberg are closed elsewhere).
#   python3 fetch071.py find    -> c071/meta.json, small candidates, contact sheets, film list, Brunel chapter VI
#   python3 fetch071.py get     -> full size files named in want071.json, film sheets and clips named there
import io, json, re, subprocess, sys, time
from pathlib import Path
import requests
from PIL import Image, ImageDraw
sys.argv, mode = sys.argv[:1], sys.argv[1]
sys.path.insert(0, str(Path(__file__).parent))
import films

HERE = Path(__file__).parent
OUT = HERE / 'c071'
OUT.mkdir(exist_ok=True)
API = 'https://commons.wikimedia.org/w/api.php'
HDR = {'User-Agent': 'ek-gelir-yt (github.com/memmizgezgin-creator/ek-gelir-yt)'}
OK = re.compile(r'CC|public domain|\bPD\b|No restrictions', re.I)
Q = ['incategory:"Atmospheric railways"', 'incategory:"Dalkey Atmospheric Railway"', 'incategory:"Chemin de fer atmosphérique de Saint-Germain"',
     'incategory:"South Devon Railway"', 'chemin de fer atmosphérique Saint-Germain', 'chemin de fer atmosphérique tube piston', 'Figuier chemin de fer atmosphérique',
     'atmospheric railway 1845 engraving', 'atmospheric railway Illustrated London News', 'Kingstown Dalkey atmospheric railway', 'London Croydon atmospheric railway',
     'Dublin Kingstown Railway 1834', 'atmospheric railway Dawlish painting', 'Dawlish railway 1840s', 'Teignmouth railway engraving', 'Starcross atmospheric engine house',
     'Totnes atmospheric engine house', 'Torquay atmospheric engine house', 'Clegg Samuda patent', 'Samuel Clegg engineer portrait', 'Jacob Samuda', 'George Medhurst',
     'Robert Stephenson portrait engraving', 'Isambard Kingdom Brunel 1857 Howlett', 'Isambard Kingdom Brunel portrait 1843', 'Robert Mallet engineer', 'Eugène Flachat',
     'atmosphärische Eisenbahn', 'ferrocarril atmosférico', 'atmospheric railway cartoon Punch', 'atmospheric railway Pim', 'Magdeburg hemispheres engraving',
     'Great Western Railway broad gauge locomotive 1840s', 'Firefly class locomotive', 'Dainton bank railway', 'Boulton Watt engine engraving 1840s',
     'Aeromovel Porto Alegre', 'Aeromovel', 'C-13 steam catapult', 'steam catapult trough flight deck maintenance', 'catapult piston aircraft carrier', 'HMS Perseus catapult',
     'viaduc du Pecq Saint-Germain chemin de fer', 'rampe Saint-Germain chemin de fer gravure 1847', 'tannery engraving 19th century', 'currier leather engraving']


def get(url, **kw):
    for a in range(4):
        r = requests.get(url, headers=HDR, timeout=90, **kw)
        if r.status_code != 429:
            r.raise_for_status()
            return r
        time.sleep(min(int(r.headers.get('retry-after') or 0) or 12 * (a + 1), 40))
    r.raise_for_status()


plain = lambda s, n: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s or '')).strip()[:n]


def info(p):
    ii = (p.get('imageinfo') or [{}])[0]
    em = ii.get('extmetadata', {})
    v = lambda k, n: plain(em.get(k, {}).get('value'), n)
    return {'title': p['title'], 'license': v('LicenseShortName', 60), 'artist': v('Artist', 120), 'date': v('DateTimeOriginal', 60),
            'description': v('ImageDescription', 400), 'source': ii.get('descriptionurl'), 'w': ii.get('width', 0), 'h': ii.get('height', 0),
            'thumb': ii.get('thumburl'), 'url': ii.get('url'), 'mime': ii.get('mime')}


def query(**kw):
    for a in range(5):
        j = get(API, params={'action': 'query', 'format': 'json', 'formatversion': 2, 'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata', **kw}).json()
        if 'error' not in j:
            return j.get('query', {}).get('pages', [])
        print('api', j['error'].get('code'), str(j['error'].get('info'))[:120], flush=True)
        time.sleep(20)
    return []


CATS = ['Atmospheric railways', 'Atmospheric railway', 'Dalkey Atmospheric Railway', 'South Devon Railway Company', 'South Devon Railway engine houses', 'Starcross pumping engine house',
        'Starcross railway station', 'Dublin and Kingstown Railway', 'London and Croydon Railway', 'Isambard Kingdom Brunel', 'Portraits of Isambard Kingdom Brunel',
        'Photographs of Isambard Kingdom Brunel', 'Robert Stephenson', 'Portraits of Robert Stephenson', 'Samuel Clegg', 'Joseph d\'Aguilar Samuda', 'George Medhurst',
        'Aeromovel', 'Aeromóvel', 'Aeromovel Porto Alegre', 'Steam catapults', 'Aircraft catapults', 'Aircraft catapults on ships', 'Catapults of the United States Navy',
        'HMS Perseus (R51)', 'William Dawson (surveyor)', 'Dawlish sea wall', 'Railway accidents in Devon', 'History of rail transport in Devon', 'GWR Firefly Class',
        'Ligne de Paris-Saint-Lazare à Saint-Germain-en-Laye', 'Chemin de fer de Paris à Saint-Germain', 'Tanneries in art', 'Leather tanning', 'Tanning in art', 'Iron gall ink',
        'Paddington Station in art', 'Magdeburg hemispheres', 'Pneumatic railways', 'Totnes railway station', 'Torre railway station', 'Torquay railway station', 'Dainton Tunnel']
OPEN = ['atmospheric railway', 'atmospheric railway Brunel', 'Dalkey atmospheric railway', 'Brunel chains Great Eastern Howlett', 'Robert Stephenson engineer', 'steam catapult',
        'catapult flight deck aircraft carrier launch', 'catapult shuttle maintenance aircraft carrier', 'Dawlish railway sea wall', 'steam locomotive 1840s engraving', 'broad gauge locomotive',
        'tannery engraving', 'tan yard leather engraving', 'aeromovel', 'chemin de fer atmosphérique', 'South Devon Railway', 'Teignmouth railway']


def titles():
    """Category listings and Openverse only: Commons' own search is often too busy. Written after every step."""
    rows, seen, t0 = [], set(), time.time()

    def add(m, q):
        if m['title'] in seen or m['w'] < 600 or not OK.search(m['license'] or ''):
            return 0
        seen.add(m['title'])
        m.pop('thumb', None)
        rows.append({**m, 'q': q})
        return 1
    for c in CATS:
        if time.time() - t0 > 700:
            break
        time.sleep(1.5)
        try:
            n = sum(add(info(p), c) for p in query(generator='categorymembers', gcmtitle='Category:' + c, gcmtype='file', gcmlimit=60))
            print(c, n, flush=True)
        except Exception as e:
            print(c, e, flush=True)
        (OUT / 'titles.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    for q in OPEN:
        time.sleep(4)
        try:
            r = requests.get('https://api.openverse.org/v1/images/', headers=HDR, timeout=60, params={'q': q, 'page_size': 20, 'license_type': 'commercial,modification'})
            n = 0
            for d in r.json().get('results', []):
                n += add({'title': d.get('title') or '', 'license': 'CC ' + d['license'] + ' ' + str(d.get('license_version')), 'artist': d.get('creator') or '', 'date': '',
                          'description': d.get('source'), 'source': d.get('foreign_landing_url'), 'w': d.get('width') or 0, 'h': d.get('height') or 0, 'url': d['url'], 'mime': ''}, 'ov ' + q)
            print('openverse', q, r.status_code, n, flush=True)
        except Exception as e:
            print('openverse', q, e, flush=True)
        (OUT / 'titles.json').write_text(json.dumps(rows, indent=1, ensure_ascii=False))


def find():
    t0, meta, seen = time.time(), [], set()
    try:
        t = get('https://www.gutenberg.org/cache/epub/41210/pg41210.txt').text
        hits = [m.start() for m in re.finditer(r'CHAPTER VI\.', t)]
        (OUT / 'brunel-ch6.txt').write_text(t[hits[-1]:hits[-1] + 110000] if hits else t[:2000])
    except Exception as e:
        print('gutenberg', e)
    rows = []
    for q in ['title:("steam catapult")', 'title:(catapult) AND subject:(navy)', '"steam catapult" aircraft carrier', 'title:(tannery OR tanning OR leather) AND collection:prelinger',
              '"making leather" film', 'title:("steam locomotive") AND collection:prelinger', '"steam pumping engine"', 'title:("empire state express")',
              'collection:prelinger AND subject:(railroads)', 'title:("black diamond express")', '"atmospheric pressure" film', 'title:(vacuum) AND collection:prelinger', '"beam engine" film']:
        try:
            r = requests.get('https://archive.org/advancedsearch.php', headers=HDR, timeout=60, params={'q': f'({q}) AND mediatype:movies', 'rows': 15, 'output': 'json',
                             'fl[]': ['identifier', 'title', 'year', 'licenseurl', 'creator', 'sponsor', 'publisher', 'collection', 'description'], 'sort[]': 'downloads desc'})
            for d in r.json()['response']['docs']:
                rows.append({'q': q, 'id': d['identifier'], 'title': d.get('title'), 'year': d.get('year'), 'pd': films.pd_ok(d), 'desc': str(d.get('description', ''))[:200]})
        except Exception as e:
            print('ia', q, e)
    (OUT / 'films.json').write_text(json.dumps(rows, indent=1))
    for q in Q:
        if time.time() - t0 > 1500:
            break
        try:
            pages = query(generator='search', gsrsearch=q, gsrnamespace=6, gsrlimit=20, iiurlwidth=500)
        except Exception as e:
            print('query', q, e)
            continue
        n = 0
        for p in sorted(pages, key=lambda p: p.get('index', 99)):
            m = info(p)
            if m['title'] in seen or m['mime'] not in ('image/jpeg', 'image/png', 'image/tiff') or not OK.search(m['license']) or m['w'] < 700 or not m['thumb'] or 'geograph' in m['title'].lower():
                continue
            seen.add(m['title'])
            try:
                time.sleep(1.2)
                im = Image.open(io.BytesIO(get(m['thumb']).content)).convert('RGB')
            except Exception as e:
                print('skip', m['title'], e)
                continue
            im.thumbnail((380, 300))
            m.update(q=q, n=len(meta))
            meta.append((m, im))
            n += 1
            if n == (12 if 'incategory' in q else 5):
                break
        print(q, n, flush=True)
    for k in range(0, len(meta), 25):
        s = Image.new('RGB', (1950, 1650), (30, 30, 30))
        for j, (m, im) in enumerate(meta[k:k + 25]):
            x, y = (j % 5) * 390, (j // 5) * 330
            s.paste(im, (x, y + 22))
            ImageDraw.Draw(s).text((x + 4, y + 4), f"{m['n']} {m['title'][5:60]}", fill=(255, 230, 120))
        s.save(OUT / f'sheet{k // 25}.jpg', quality=80)
    (OUT / 'meta.json').write_text(json.dumps([m for m, _ in meta], indent=1, ensure_ascii=False))


def grab():
    want = json.loads((HERE / 'want071.json').read_text())
    got = json.loads((OUT / 'got.json').read_text()) if (OUT / 'got.json').exists() else {}
    for key, title in want['images'].items():
        name = title if isinstance(title, str) else title['title']
        if key in got and got[key]['title'] == name:
            continue
        time.sleep(2)
        try:
            m = {'date': '', **title} if isinstance(title, dict) else info(query(titles=title, iiurlwidth=1920)[0])
            im = Image.open(io.BytesIO(get(m.get('thumb') or m['url']).content)).convert('RGB')
        except Exception as e:
            print('skip', key, name, e, flush=True)
            continue
        im.thumbnail((2400, 2000))
        im.save(OUT / f'{key}.jpg', quality=88)
        got[key] = {k: m[k] for k in ('title', 'license', 'artist', 'date', 'description', 'source')}
        print(key, name, im.size, flush=True)
        (OUT / 'got.json').write_text(json.dumps(got, indent=1, ensure_ascii=False))
    if want.get('film_ids'):
        films.fetch(want['film_ids'])
        for f in Path('out/films').glob('*-sheet-*.jpg'):
            (OUT / f.name).write_bytes(f.read_bytes())
        (OUT / 'film-credits.json').write_bytes(Path('out/films/credits.json').read_bytes())
        for c in want.get('clips', []):
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(c['start']), '-t', str(c['dur']), '-i', f"out/films/{c['id']}.mp4", '-an',
                            '-vf', 'fps=24,scale=960:-2', '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', str(OUT / f"{c['name']}.mp4")], check=False)


{'find': find, 'titles': titles, 'get': grab}[mode]()
