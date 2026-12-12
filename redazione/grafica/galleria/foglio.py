"""Foglio provini: python3 foglio.py <nome> "<ricerca1>" "<ricerca2>" ... [-n 8]
Scarica miniature 320px dei risultati, le numera, salva fogli/<nome>.jpg e fogli/<nome>.json."""
import io, json, re, sys, urllib.parse, urllib.request, pathlib
from PIL import Image, ImageDraw, ImageFont

UA = {'User-Agent': 'ShintoInItaliaGallery/1.0 (https://shintoinitalia.it)'}
args = sys.argv[1:]
n = '8'
if '-n' in args:
    i = args.index('-n'); n = args[i + 1]; del args[i:i + 2]
nome, ricerche = args[0], args[1:]
out = pathlib.Path('/home/claude/tools-gal/fogli'); out.mkdir(exist_ok=True)

import time
def get(u):
    for t in range(12):
        try:
            time.sleep(1.5)
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(int(e.headers.get('Retry-After') or 40) + 5)
    raise RuntimeError('429 persistente')

voci, visti = [], set()
for q in ricerche:
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(
        action='query', format='json', generator='search', gsrsearch=q, gsrnamespace=6, gsrlimit=n,
        prop='imageinfo', iiprop='url|size|extmetadata|mime', iiurlwidth=320,
        iiextmetadatafilter='Artist|LicenseShortName|LicenseUrl|Credit'))
    r = json.loads(get(u))
    for p in sorted(r.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 0)):
        ii = p['imageinfo'][0]
        if p['title'] in visti or ii.get('mime') not in ('image/jpeg', 'image/png'):
            continue
        visti.add(p['title'])
        m = ii.get('extmetadata', {})
        voci.append(dict(titolo=p['title'], w=ii['width'], h=ii['height'], thumb=ii['thumburl'],
                         pagina=ii['descriptionurl'], url=ii['url'],
                         autore=re.sub(r'<[^>]+>', '', m.get('Artist', {}).get('value', '')).strip(),
                         licenza=m.get('LicenseShortName', {}).get('value', ''),
                         licenza_url=m.get('LicenseUrl', {}).get('value', '')))

W, H, cols = 320, 214, 4
rows = (len(voci) + cols - 1) // cols
sheet = Image.new('RGB', (cols * W, rows * (H + 18)), 'white')
d = ImageDraw.Draw(sheet)
for k, v in enumerate(voci):
    try:
        cache = pathlib.Path('/home/claude/tools-gal/mini') / re.sub(r'[^\w.-]', '_', v['titolo'][5:])
        cache.parent.mkdir(exist_ok=True)
        if not cache.exists():
            cache.write_bytes(get(v['thumb'].split('?')[0]))
        Image.MAX_IMAGE_PIXELS = None
        im = Image.open(cache); im.draft('RGB', (W * 2, H * 2)); im = im.convert('RGB')
        im.thumbnail((W - 4, H - 4))
    except Exception as e:
        print('ERR', k, e)
        im = Image.new('RGB', (W - 4, H - 4), 'grey')
    x, y = (k % cols) * W, (k // cols) * (H + 18)
    sheet.paste(im, (x + 2, y + 2))
    d.rectangle([x + 2, y + 2, x + 34, y + 26], fill='black')
    d.text((x + 6, y + 6), str(k), fill='yellow')
    d.text((x + 4, y + H + 2), (v['titolo'][5:])[:50], fill='black')
sheet.save(out / f'{nome}.jpg', quality=80)
json.dump(voci, open(out / f'{nome}.json', 'w'), ensure_ascii=False, indent=1)
for k, v in enumerate(voci):
    print(k, v['titolo'][5:][:60], f"{v['w']}x{v['h']}", v['licenza'], '|', v['autore'][:25])
