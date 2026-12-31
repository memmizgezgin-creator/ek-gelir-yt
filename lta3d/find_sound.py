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
for q in ('sewing machine filetype:audio', 'Naehmaschine filetype:audio', 'machine a coudre filetype:audio'):
    d = get(API, params=dict(action='query', format='json', generator='search', gsrsearch=q, gsrnamespace=6, gsrlimit=20,
                             prop='imageinfo', iiprop='url|extmetadata|size')).json()
    for p in d.get('query', {}).get('pages', {}).values():
        ii = p['imageinfo'][0]; m = ii.get('extmetadata', {})
        lic = m.get('LicenseShortName', {}).get('value', '')
        if not re.match(r'(Public domain|CC0|CC BY \d)', lic) or any(f['title'] == p['title'] for f in found): continue
        name = 'sounds/%02d%s' % (len(found), os.path.splitext(ii['url'])[1])
        open(name, 'wb').write(get(ii['url']).content); time.sleep(3)
        found.append(dict(file=name, title=p['title'], license=lic, artist=re.sub('<[^>]+>', '', m.get('Artist', {}).get('value', '')), source=ii.get('descriptionurl')))
json.dump(found, open('sounds/credits.json', 'w'), indent=1)
print(json.dumps(found, indent=1))
