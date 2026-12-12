"""Genera il nuovo SVG della mappa dei dodici santuari da Natural Earth 1:10m (world-atlas, pubblico dominio).
Uscita: mappa.svg (solo il contenuto <svg>...</svg>)."""
import json, math

TOPO = json.load(open('/tmp/wa/package/countries-10m.json'))
tr = TOPO['transform']; sc, tl = tr['scale'], tr['translate']

def arco(i):
    a = TOPO['arcs'][i if i >= 0 else ~i]
    pts, x, y = [], 0, 0
    for dx, dy in a:
        x += dx; y += dy
        pts.append((x * sc[0] + tl[0], y * sc[1] + tl[1]))
    return pts if i >= 0 else pts[::-1]

def anelli(geom):
    polys = geom['arcs'] if geom['type'] == 'MultiPolygon' else [geom['arcs']]
    for poly in polys:
        for ring in poly:
            pts = []
            for i in ring:
                p = arco(i); pts.extend(p[1:] if pts else p)
            yield pts

# ---------- proiezione ----------
LAT0 = 36.0; C = math.cos(math.radians(LAT0))
class Vista:
    def __init__(s, lon0, lon1, lat0, lat1, x, y, k):
        s.lon0, s.lon1, s.lat0, s.lat1, s.x, s.y, s.k = lon0, lon1, lat0, lat1, x, y, k
        s.w = (lon1 - lon0) * C * k; s.h = (lat1 - lat0) * k
    def p(s, lon, lat):
        return (s.x + (lon - s.lon0) * C * s.k, s.y + (s.lat1 - lat) * s.k)

def clip(poly, x0, y0, x1, y1):
    def taglia(pts, dentro, inter):
        out = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            if dentro(b):
                if not dentro(a): out.append(inter(a, b))
                out.append(b)
            elif dentro(a): out.append(inter(a, b))
        return out
    def ix(a, b, X): t = (X - a[0]) / (b[0] - a[0]); return (X, a[1] + t * (b[1] - a[1]))
    def iy(a, b, Y): t = (Y - a[1]) / (b[1] - a[1]); return (a[0] + t * (b[0] - a[0]), Y)
    for d, f in ((lambda p: p[0] >= x0, lambda a, b: ix(a, b, x0)), (lambda p: p[0] <= x1, lambda a, b: ix(a, b, x1)),
                 (lambda p: p[1] >= y0, lambda a, b: iy(a, b, y0)), (lambda p: p[1] <= y1, lambda a, b: iy(a, b, y1))):
        poly = taglia(poly, d, f)
        if not poly: return []
    return poly

def path(v, ring, toll=0.45, margine=2):
    pts = [v.p(lon, lat) for lon, lat in ring]
    pts = clip(pts, v.x - margine, v.y - margine, v.x + v.w + margine, v.y + v.h + margine)
    if len(pts) < 3: return ''
    out = [pts[0]]
    for q in pts[1:]:
        if abs(q[0] - out[-1][0]) + abs(q[1] - out[-1][1]) >= toll: out.append(q)
    if len(out) < 3: return ''
    xs = [q[0] for q in out]; ys = [q[1] for q in out]
    if max(xs) - min(xs) < 1.2 and max(ys) - min(ys) < 1.2: return ''
    return 'M' + 'L'.join(f'{q[0]:.1f} {q[1]:.1f}' for q in out) + 'Z'

geoms = TOPO['objects']['countries']['geometries']
JP = [g for g in geoms if g.get('id') == '392'][0]
ALTRI = [g for g in geoms if g.get('id') in ('410', '408', '156', '643')]  # Corea S/N, Cina, Russia

def terre(v, toll):
    jp = ''.join(path(v, r, toll) for r in anelli(JP))
    al = ''.join(path(v, r, toll * 3) for g in ALTRI for r in anelli(g))
    return jp, al

# ---------- dati ----------
S = [  # (n, slug, nome, luogo, lon, lat, lato etichetta)
 (1, 'ise-jingu', 'Ise Jingū', 'Mie', 136.725, 34.455, 'd'),
 (2, 'izumo-taisha', 'Izumo Taisha', 'Shimane', 132.685, 35.402, 'a'),
 (3, 'fushimi-inari-taisha', 'Fushimi Inari Taisha', 'Kyoto', 135.773, 34.967, 's'),
 (4, 'itsukushima-jinja', 'Itsukushima Jinja', 'Hiroshima', 132.320, 34.296, 'a'),
 (5, 'meiji-jingu', 'Meiji Jingū', 'Tokyo', 139.699, 35.676, 'd'),
 (6, 'kasuga-taisha', 'Kasuga Taisha', 'Nara', 135.848, 34.681, 'd'),
 (7, 'atsuta-jingu', 'Atsuta Jingū', 'Aichi', 136.908, 35.128, 'd'),
 (8, 'usa-jingu', 'Usa Jingū', 'Ōita', 131.374, 33.526, 'd'),
 (9, 'kumano-hongu-taisha', 'Kumano Hongū Taisha', 'Wakayama', 135.773, 33.840, 's'),
 (10, 'nikko-toshogu', 'Nikkō Tōshōgū', 'Tochigi', 139.599, 36.758, 'd'),
 (11, 'dazaifu-tenmangu', 'Dazaifu Tenmangū', 'Fukuoka', 130.535, 33.521, 'b'),
 (12, 'suwa-taisha', 'Suwa Taisha', 'Nagano', 138.119, 35.998, 'a'),
]
RIQ = {'ise-jingu', 'fushimi-inari-taisha', 'kasuga-taisha', 'atsuta-jingu', 'kumano-hongu-taisha'}

W, H = 640, 668
M = Vista(128.3, 146.3, 30.6, 45.8, 0, 0, 640 / ((146.3 - 128.3) * C))
R = Vista(135.35, 137.25, 33.66, 35.30, 0, 0, 1)
R.k = 250 / ((R.lon1 - R.lon0) * C); R.w = (R.lon1 - R.lon0) * C * R.k; R.h = (R.lat1 - R.lat0) * R.k
R.x, R.y = 12, 78

o = []
o.append(f'<svg id="mappa" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="group" aria-labelledby="mappa-t mappa-d">')
o.append('  <title id="mappa-t">Mappa del Giappone con i dodici santuari principali</title>')
o.append('  <desc id="mappa-d">Coste da Natural Earth, in scala. I numeri corrispondono all\'elenco accanto alla mappa; cinque santuari vicini sono nel riquadro ingrandito in basso a destra. Ogni punto porta alla scheda del santuario.</desc>')
o.append('  <defs><clipPath id="clip-riq"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="6"/></clipPath></defs>' % (R.x, R.y, R.w, R.h))
o.append(f'  <rect class="mare" width="{W}" height="{H}"/>')
# reticolo
g = []
for lon in range(130, 147, 5):
    x0, y0 = M.p(lon, M.lat0); x1, y1 = M.p(lon, M.lat1); g.append(f'M{x0:.0f} {y0:.0f}V{y1:.0f}')
for lat in range(35, 46, 5):
    x0, y0 = M.p(M.lon0, lat); x1, _ = M.p(M.lon1, lat); g.append(f'M{x0:.0f} {y0:.0f}H{x1:.0f}')
o.append(f'  <path class="reticolo" aria-hidden="true" d="{"".join(g)}"/>')
for lat in (35, 40, 45):
    x, y = M.p(M.lon0, lat); o.append(f'  <text class="coord" x="{x + 4:.0f}" y="{y - 3:.0f}" aria-hidden="true">{lat}°N</text>')
for lon in (130, 135, 140, 145):
    x, y = M.p(lon, M.lat0); o.append(f'  <text class="coord" x="{x + 3:.0f}" y="{y - 4:.0f}" aria-hidden="true">{lon}°E</text>')
jp, al = terre(M, 0.7)
o.append(f'  <path class="vicini" aria-hidden="true" d="{al}"/>')
o.append(f'  <path class="isola" aria-hidden="true" d="{jp}"/>')

def testo(cls, lon, lat, t, v=M, dx=0, dy=0, anchor='middle'):
    x, y = v.p(lon, lat); return f'  <text class="{cls}" x="{x + dx:.0f}" y="{y + dy:.0f}" text-anchor="{anchor}" aria-hidden="true">{t}</text>'
o.append(testo('nome-mare', 134.6, 37.75, 'Mar del Giappone'))
o.append(testo('nome-mare', 142.6, 33.6, 'Oceano Pacifico'))
for nome, lon, lat in (('Hokkaidō', 142.9, 43.55), ('Honshū', 140.45, 39.3), ('Shikoku', 133.45, 33.05), ('Kyūshū', 130.75, 31.95)):
    o.append(testo('nome-isola', lon, lat, nome))
o.append(testo('nome-vicino', 128.9, 37.2, 'Corea', anchor='start'))
o.append(testo('nome-vicino', 131.6, 44.9, 'Russia'))

# riquadro sulla mappa grande + linea verso l'ingrandimento
a = M.p(R.lon0, R.lat1); b = M.p(R.lon1, R.lat0)
o.append(f'  <rect class="zona" x="{a[0]:.1f}" y="{a[1]:.1f}" width="{b[0] - a[0]:.1f}" height="{b[1] - a[1]:.1f}" aria-hidden="true"/>')
o.append(f'  <path class="filo" d="M{a[0]:.1f} {a[1]:.1f}L{R.x + R.w:.1f} {R.y + R.h:.1f}" aria-hidden="true"/>')

# scala 200 km e nord
x0, y0 = 500, H - 40; L = 200 / 111.32 * M.k
o.append(f'  <g class="scala" aria-hidden="true"><path d="M{x0} {y0}h{L:.1f}M{x0} {y0 - 4}v8M{x0 + L:.1f} {y0 - 4}v8M{x0 + L / 2:.1f} {y0 - 3}v6"/><text x="{x0}" y="{y0 - 8}">0</text><text x="{x0 + L:.1f}" y="{y0 - 8}" text-anchor="middle">200 km</text></g>')
o.append(f'  <g class="nord" aria-hidden="true" transform="translate(612 28)"><path d="M0 -15L6 6L0 2L-6 6Z"/><text y="20" text-anchor="middle">N</text></g>')

# ingrandimento
o.append(f'  <g class="riq" aria-hidden="true"><rect class="riq-fondo" x="{R.x:.1f}" y="{R.y:.1f}" width="{R.w:.1f}" height="{R.h:.1f}" rx="6"/>')
jp2, _ = terre(R, 0.35)
o.append(f'    <path class="isola" clip-path="url(#clip-riq)" d="{jp2}"/>')
o.append(f'    <text class="riq-t" x="{R.x + 8:.1f}" y="{R.y + 15:.1f}">Kansai e Tōkai</text></g>')

def pin(n, slug, nome, luogo, lon, lat, lato, v, et=True):
    x, y = v.p(lon, lat)
    off = {'d': (14, 4, 'start'), 's': (-14, 4, 'end'), 'a': (0, -15, 'middle'), 'b': (0, 22, 'middle')}[lato]
    lab = f'<text class="et" x="{x + off[0]:.1f}" y="{y + off[1]:.1f}" text-anchor="{off[2]}" aria-hidden="true">{nome}</text>' if et else ''
    return (f'    <a class="pin" href="#santuario-{slug}" aria-label="{n}. {nome}, {luogo}: vai alla scheda">'
            f'<circle class="tocco" cx="{x:.1f}" cy="{y:.1f}" r="18"/>'
            f'<g class="m"><circle class="alone" cx="{x:.1f}" cy="{y:.1f}" r="15"/><circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="10"/>'
            f'<text class="num" x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" aria-hidden="true">{n}</text></g>{lab}</a>')

o.append('  <g class="pins">')
for s in S:
    if s[1] in RIQ:
        x, y = M.p(s[4], s[5]); o.append(f'    <circle class="punto-piccolo" cx="{x:.1f}" cy="{y:.1f}" r="2.2" aria-hidden="true"/>')
lati_riq = {'ise-jingu': 's', 'fushimi-inari-taisha': 'd', 'kasuga-taisha': 'd', 'atsuta-jingu': 's', 'kumano-hongu-taisha': 'd'}
for s in S:
    if s[1] in RIQ:
        o.append(pin(*s[:6], lati_riq[s[1]], R))
    else:
        o.append(pin(*s, M))
o.append('  </g>')
o.append('</svg>')
svg = '\n'.join(o)
open('/home/claude/tools-gal/mappa/mappa.svg', 'w').write(svg)
print(len(svg) // 1024, 'KB', 'riquadro', round(R.x), round(R.y), round(R.w), round(R.h), 'k', round(M.k, 1), round(R.k, 1))
