"""python3 scarica.py <slug> <foglio> i1 i2 ...  -> media/santuari/<slug>-N.webp (240x180) e -N-g.webp (960),
aggiunge le voci a scelte.json (didascalia da completare)."""
import io, json, sys, time, pathlib, urllib.request
from PIL import Image

UA = {'User-Agent': 'ShintoInItaliaGallery/1.0 (https://shintoinitalia.it)'}
SITO = pathlib.Path('/home/claude/shinto-italia')
slug, foglio, idx = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
voci = json.load(open(f'/home/claude/tools-gal/fogli/{foglio}.json'))
dest = SITO / 'media' / 'santuari'; dest.mkdir(parents=True, exist_ok=True)
sc = pathlib.Path('/home/claude/shinto-italia/redazione/grafica/galleria/scelte.json')
scelte = json.load(open(sc)) if sc.exists() else {}
scelte[slug] = []

def get(u):
    for t in range(12):
        try:
            time.sleep(0.5)
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(int(e.headers.get('Retry-After') or 40) + 5)

for n, i in enumerate(idx, 1):
    v = voci[i]
    base = v['thumb'].split('?')[0]
    big = base.replace('/330px-', '/960px-' if v['w'] > 960 else '/500px-')
    for t in range(5):
        try:
            im = Image.open(io.BytesIO(get(big))).convert('RGB'); break
        except Exception:
            time.sleep(45)
    im.thumbnail((960, 960))
    im.save(dest / f'{slug}-{n}-g.webp', 'WEBP', quality=78, method=6)
    w, h = im.size  # miniatura 4:3 ritagliata al centro
    if w / h > 4 / 3:
        nw = int(h * 4 / 3); c = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w * 3 / 4); c = im.crop((0, (h - nh) // 5, w, (h - nh) // 5 + nh))
    c.resize((240, 180), Image.LANCZOS).save(dest / f'{slug}-{n}.webp', 'WEBP', quality=74, method=6)
    scelte[slug].append(dict(file=f'media/santuari/{slug}-{n}.webp', grande=f'media/santuari/{slug}-{n}-g.webp',
                             larghezza=im.size[0], altezza=im.size[1], titolo=v['titolo'], pagina=v['pagina'],
                             autore=v['autore'], licenza=v['licenza'], licenza_url=v['licenza_url'], didascalia=''))
    print(slug, n, v['titolo'][5:], im.size, v['licenza'], v['autore'])
json.dump(scelte, open(sc, 'w'), ensure_ascii=False, indent=1)
