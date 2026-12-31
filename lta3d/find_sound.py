"""List public-domain / CC0 / CC BY sewing machine recordings on Commons and download them to sounds/."""
import json, os, re, time, requests
S = requests.Session(); S.headers['User-Agent'] = 'ek-gelir-yt/1.0 (archive fetch)'
API = 'https://commons.wikimedia.org/w/api.php'
def get(url, **kw):
    for i in range(5):
        r = S.get(url, timeout=60, **kw)
        if r.status_code == 200: return r
        time.sleep(10 * (i + 1))
    r.raise_for_status()
os.makedirs('sounds', exist_ok=True); found = []
for q in ('sewing machine filetype:audio', 'Naehmaschine filetype:audio', 'machine a coudre filetype:audio', 'sewing filetype:audio'):
    d = get(API, params=dict(action='query', format='json', generator='search', gsrsearch=q, gsrnamespace=6, gsrlimit=20,
                             prop='imageinfo', iiprop='url|extmetadata|size')).json()
    for p in d.get('query', {}).get('pages', {}).values():
        ii = p['imageinfo'][0]; m = ii.get('extmetadata', {})
        lic = m.get('LicenseShortName', {}).get('value', '')
        if not re.match(r'(Public domain|CC0|CC BY \d)', lic) or any(f['title'] == p['title'] for f in found): continue
        name = 'sounds/%02d%s' % (len(found), os.path.splitext(ii['url'])[1])
        open(name, 'wb').write(get(ii['url']).content); time.sleep(3)
        found.append(dict(file=name, title=p['title'], license=lic, artist=re.sub('<[^>]+>', '', m.get('Artist', {}).get('value', '')), source=ii.get('descriptionurl')))
# Internet Archive: recordings whose uploader marked them public domain / CC0
d = get('https://archive.org/advancedsearch.php', params={'q': '(title:("sewing machine") OR subject:("sewing machine")) AND mediatype:(audio OR movies) AND licenseurl:*publicdomain*', 'fl[]': ['identifier', 'title', 'licenseurl', 'creator', 'mediatype'], 'rows': 30, 'output': 'json'}).json()
for doc in d['response']['docs']:
    meta = get('https://archive.org/metadata/' + doc['identifier']).json()
    files = [f for f in meta.get('files', []) if f['name'].lower().endswith(('.mp3', '.ogg', '.wav', '.flac', '.mp4')) and int(f.get('size', 0)) < 80e6]
    print(doc['mediatype'], doc['identifier'], '|', doc.get('title'), '|', doc['licenseurl'], '|', [f['name'] for f in files][:3])
    if not files or len(found) >= 8: continue
    f = min(files, key=lambda f: int(f.get('size', 0)))
    raw = get('https://archive.org/download/%s/%s' % (doc['identifier'], requests.utils.quote(f['name']))).content
    name = 'sounds/%02d.mp3' % len(found); open('/tmp/in', 'wb').write(raw)
    if os.system(f'ffmpeg -v error -y -t 40 -i /tmp/in -vn -ac 1 -b:a 96k {name}'): continue
    found.append(dict(file=name, title=doc.get('title'), license=doc['licenseurl'], artist=str(doc.get('creator', '')), source='https://archive.org/details/' + doc['identifier']))
json.dump(found, open('sounds/credits.json', 'w'), indent=1)
print(json.dumps(found, indent=1))
