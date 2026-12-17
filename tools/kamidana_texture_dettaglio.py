# Texture di dettaglio del kamidana, versione 4 (procedurali, nessuna fonte esterna; script scritto con un'AI).
# Uso: python3 -I tools/kamidana_texture_dettaglio.py <cartella di uscita>   (servono numpy e Pillow)
# Le due «testa» si salvano a qualita' 70 e 62 (normali) per stare intorno ai 210 e 260 KB.
#  testa_c / testa_n      venatura DI TESTA (anelli) per lo slot ENDGRAIN; grigio da moltiplicare per la tinta media del legno
#  punzone_n / punzone_r  punzonatura fine a fondo opaco (puntini a quinconce) per lo slot BRASSP, ripetibile
#  paglia_a               carte con alfa per i ciuffi della paglia (4 varianti affiancate), RGBA
#  canne_c / canne_n      canne viste di testa (taglio della gronda kayabuki), ripetibile
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(85)
def save(a, name, q=88, lossless=False):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im.save(os.path.join(OUT, name + '.webp'), quality=q, lossless=lossless, method=6)
    sm = im.resize((im.width // 2, im.height // 2), Image.LANCZOS); sm.save(os.path.join(OUT, name + '_512.webp'), quality=q, lossless=lossless, method=6)
def noise2(n, scale, seed, tile=True):
    # rumore liscio ripetibile (somma di sinusoidi a frequenze intere)
    r = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n] / n; a = np.zeros((n, n))
    for k in range(24):
        fx, fy = r.integers(-scale, scale + 1, 2); ph = r.random() * 6.283; w = 1 / (1 + math.hypot(fx, fy))
        a += w * np.sin(2 * math.pi * (fx * x + fy * y) + ph)
    return (a - a.min()) / (a.max() - a.min())
def normal_from(h, k):
    gy, gx = np.gradient(h); nx, ny = -gx * k, gy * k; nz = np.ones_like(h); l = np.sqrt(nx * nx + ny * ny + 1)
    return np.dstack([(nx / l * .5 + .5) * 255, (ny / l * .5 + .5) * 255, (nz / l * .5 + .5) * 255])

# ---------- venatura di testa: 1024 px = 0,16 unita' di gioco; centro (midollo) al centro dell'immagine ----------
N = 1024; TILE = .16; SP = .0013   # passo degli anelli in unita' di gioco
y, x = (np.mgrid[0:N, 0:N] + .5) / N - .5; x *= TILE; y *= TILE
r = np.hypot(x, y); th = np.arctan2(y, x)
warp = .0011 * (noise2(N, 4, 1) - .5) + .0006 * np.sin(th * 3 + 1.3) + .0004 * np.sin(th * 7 + r * 300)
rr = r + warp * np.clip(r / .01, 0, 1)
# anelli di larghezza variabile: la fase cresce in modo non uniforme
w = 1 + .35 * np.sin(rr * 260) + .2 * np.sin(rr * 905 + 2)
ph = np.cumsum(np.ones(1)) if False else None
f = (rr / SP) + .6 * np.sin(rr * 410); f = f - np.floor(f)
late = np.clip((f - .62) / .16, 0, 1) * np.clip((1. - f) / .1, 0, 1); late = late ** .8
pores = rng.random((N, N)) ** 14 * (1 - late)
rays = np.clip(np.sin(th * 180 + 3 * noise2(N, 6, 2)) * 8 - 7.2, 0, 1) * .5
chk = np.zeros((N, N))
for a0 in (0.7, 2.9):   # due fessure radiali (cretti da ritiro) sottili
    d = np.abs(np.sin(th - a0)) * r; chk += np.clip(1 - d / .00028, 0, 1) * np.clip((r - .003) / .01, 0, 1) * (np.cos(th - a0) > 0) * np.clip(1 - r / .05, 0, 1)
pith = np.clip(1 - r / .0016, 0, 1)
v = 1 - .42 * late - .10 * pores - .06 * rays - .45 * np.clip(chk, 0, 1) - .25 * pith + .04 * (noise2(N, 9, 3) - .5)
save(np.dstack([v * 255 * 1.0, v * 252, v * 246]), 'testa_c', q=70)
h = .6 * late - .5 * np.clip(chk, 0, 1) - .3 * pores + .25 * noise2(N, 20, 4)
save(normal_from(h, 3.0), 'testa_n', q=62)

# ---------- punzonatura: 256 px, 16 x 16 punti a quinconce (incavi a calotta con orlo appena rilevato) ----------
N = 256; n = 16; y, x = (np.mgrid[0:N, 0:N] + .5) / N * n; h = np.zeros((N, N))
for sh in (0, .5):
    xx = (x + (sh if True else 0)) % 1 - .5; yy = ((y + sh * 2) % 2) / 2
    yy = (y * 1 + sh) % 1 - .5; xx = (x + sh) % 1 - .5
    d = np.hypot(xx, yy) / .36; h += np.where(d < 1, -(1 - d * d), 0) + np.where((d >= 1) & (d < 1.25), .25 * np.sin((d - 1) / .25 * math.pi), 0)
h += .15 * (rng.random((N, N)) - .5); h = np.asarray(Image.fromarray(((h - h.min()) / (h.max() - h.min()) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)), float) / 255
save(normal_from(h, 9.0), 'punzone_n', lossless=True)
rough = .38 + .4 * (1 - h)   # fondo degli incavi piu' opaco, creste dei punti piu' lucide
# colore del fondo punzonato: ottone con il fondo dei punti piu' scuro (sporco e ossido negli incavi)
base = np.array([226, 190, 110.]); cav = np.clip(1 - h, 0, 1) ** 1.5
save(np.dstack([base[0] * (1 - .32 * cav), base[1] * (1 - .36 * cav), base[2] * (1 - .42 * cav)]), 'punzone_c', q=90)
save(np.dstack([np.full((N, N), 255.), rough * 255, np.full((N, N), 255.)]), 'punzone_r', lossless=True)

# ---------- carte della paglia: 1024 x 256, 4 varianti 256 x 256; steli dal basso (v=0, radice) verso l'alto ----------
W, Hc = 1024, 256; im = Image.new('RGBA', (W * 2, Hc * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for k in range(4):
    for i in range(95):
        x0 = (k * 256 + 18 + rng.random() * 220) * 2; ln = (.45 + .55 * rng.random()) * Hc * 2 * .96; ang = (rng.random() - .5) * .5; bend = (rng.random() - .5) * .35
        g = 150 + rng.random() * 105; c = (int(g), int(g * (.96 + .04 * rng.random())), int(g * (.9 + .06 * rng.random())), 255)   # quasi grigio: tinta dal gioco
        wd = 2 + rng.random() * 3.2; pts = []
        for t in np.linspace(0, 1, 9):
            pts.append((x0 + math.sin(ang + bend * t) * ln * t, Hc * 2 - 2 - math.cos(ang + bend * t) * ln * t))
        for j in range(8):
            ww = max(1, wd * (1 - .75 * j / 8)); d.line([pts[j], pts[j + 1]], fill=c, width=int(round(ww)))
im = im.resize((W, Hc), Image.LANCZOS); a = np.asarray(im).astype(float)
# lo stelo ha un lato in luce e uno in ombra: leggero gradiente orizzontale per non sembrare piatto
a[..., :3] = a[..., :3] * (0.9 + .1 * np.sin(np.arange(W) * 1.7))[None, :, None]
a[..., 3] = np.where(a[..., 3] > 100, 255, 0)
# niente nero sotto l'alfa: i pixel trasparenti prendono il colore medio degli steli (evita il bordo scuro con i mipmap)
m = a[..., 3] > 0; a[~m, :3] = a[m, :3].mean(0)
Image.fromarray(a.astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'paglia_a.webp'), lossless=True, method=6)
Image.fromarray(a.astype(np.uint8), 'RGBA').resize((512, 128), Image.LANCZOS).save(os.path.join(OUT, 'paglia_a_512.webp'), lossless=True, method=6)

# ---------- canne viste di testa: 512 px ripetibile, circa 32 canne per lato ----------
N = 512; v = np.full((N, N), .8); h = np.zeros((N, N)); pts = []
nc = 30; cw = N / nc; ch = cw * math.sqrt(3) / 2; nr = int(round(N / ch)); ch = N / nr
for j in range(nr):   # griglia esagonale ripetibile con scarto casuale: canne fitte come in un fascio
    for i in range(nc):
        px = (i + .5 * (j % 2) + (rng.random() - .5) * .35) * cw; py = (j + (rng.random() - .5) * .35) * ch
        pts.append((np.array([px, py]), cw * (.42 + .1 * rng.random())))
yy, xx = np.mgrid[0:N, 0:N] + .5
for (p, rad) in pts:
    x0, y0 = int(p[0] - rad - 2), int(p[1] - rad - 2); s = int(2 * rad + 5)
    for oy in (0, -N, N):
        for ox in (0, -N, N):
            X0, Y0 = x0 + ox, y0 + oy
            if X0 + s < 0 or Y0 + s < 0 or X0 >= N or Y0 >= N: continue
            a0, a1 = max(0, X0), min(N, X0 + s); b0, b1 = max(0, Y0), min(N, Y0 + s)
            dd = np.hypot(xx[b0:b1, a0:a1] - (p[0] + ox), yy[b0:b1, a0:a1] - (p[1] + oy)) / rad
            wall = np.clip(1 - np.abs(dd - .72) / .3, 0, 1); hole = dd < .36; tone = .8 + .2 * rng.random()
            vv = v[b0:b1, a0:a1]; hh = h[b0:b1, a0:a1]
            vv[:] = np.where(dd < 1, np.where(hole, .64, (.86 + .14 * wall) * tone), vv); hh[:] = np.where(dd < 1, np.where(hole, -.6, .5 * wall), hh)
v += .06 * (noise2(N, 5, 7) - .5)
save(np.dstack([v * 240, v * 236, v * 228]), 'canne_c')   # grigio: il gioco lo tinge con la tinta media della copertura
save(normal_from(np.asarray(Image.fromarray(((h + .6) * 200).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)), float) / 200, 4.0), 'canne_n')
print('canne', len(pts))
for f in sorted(os.listdir(OUT)): print('%-22s %6.1f KB' % (f, os.path.getsize(os.path.join(OUT, f)) / 1024))
