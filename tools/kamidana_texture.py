#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Texture PBR ripetibili per «Costruisci il tuo kamidana».
Tutto procedurale (numpy + OpenCV + cairo), nessuna immagine esterna.
Uso:  python3 tex.py            -> tutti i materiali
      python3 tex.py kaya sugi  -> solo quelli indicati (manifest e tavole aggiornati)
Uscita: tex_out/<id>_{c,n,r}.webp (1024) e _512, manifest.json, anteprime _*.jpg
"""
import os, sys, json, math, time
import numpy as np
import cv2
import cairocffi as cairo

S = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex_out')
os.makedirs(OUT, exist_ok=True)
Q = 82

_f = np.fft.fftfreq(S) * S
FX, FY = np.meshgrid(_f, _f)
X, Y = np.meshgrid((np.arange(S) + 0.5) / S, (np.arange(S) + 0.5) / S)
XI = np.broadcast_to(np.arange(S)[None, :], (S, S))
PI = math.pi


# ---------------------------------------------------------------- utilità
def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def norm(a):
    a = a - a.mean()
    return a / (a.std() + 1e-9)


def fnoise(seed, fx, fy, hp=0.0):
    """Rumore periodico: bianco filtrato in frequenza (gaussiana anisotropa, tagli in cicli/ripetizione)."""
    w = np.random.default_rng(seed).standard_normal((S, S))
    env = np.exp(-(FX / fx) ** 2 - (FY / fy) ** 2)
    if hp > 0:
        env *= 1 - np.exp(-(FX ** 2 + FY ** 2) / hp ** 2)
    env[0, 0] = 0
    return norm(np.real(np.fft.ifft2(np.fft.fft2(w) * env)))


def pnoise(seed, beta=1.6, fmin=1.0, fmax=512.0, ax=1.0, ay=1.0):
    """Rumore frattale periodico 1/f^beta, anisotropo (ax, ay scalano le frequenze)."""
    w = np.random.default_rng(seed).standard_normal((S, S))
    k = np.sqrt((FX * ax) ** 2 + (FY * ay) ** 2)
    env = np.where(k > 0, 1.0 / np.maximum(k, fmin) ** beta, 0) * np.exp(-(k / fmax) ** 2)
    env[0, 0] = 0
    return norm(np.real(np.fft.ifft2(np.fft.fft2(w) * env)))


def blur(a, sx, sy=None):
    """Sfocatura gaussiana periodica (FFT), sigma in pixel."""
    sy = sx if sy is None else sy
    env = np.exp(-2 * PI ** 2 * ((FX / S * sx) ** 2 + (FY / S * sy) ** 2))
    if a.ndim == 3:
        return np.stack([blur(a[..., i], sx, sy) for i in range(a.shape[2])], -1)
    return np.real(np.fft.ifft2(np.fft.fft2(a) * env))


def n1d(seed, fc, n=S):
    w = np.random.default_rng(seed).standard_normal(n)
    f = np.fft.fftfreq(n) * n
    env = np.exp(-(f / fc) ** 2)
    env[0] = 0
    return norm(np.real(np.fft.ifft(np.fft.fft(w) * env)))


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def grad(stops, t):
    st = np.array([hexc(s) if isinstance(s, str) else s for s in stops])
    t = np.clip(t, 0, 1) * (len(st) - 1)
    i = np.minimum(t.astype(int), len(st) - 2)
    f = (t - i)[..., None]
    return st[i] * (1 - f) + st[i + 1] * f


def mix(a, b, m):
    return a * (1 - m[..., None]) + b * m[..., None]


def nmap(h, k=1.0, gmax=None):
    """Normal map OpenGL (+Y = alto immagine) da altezza h (k = scala pendenza)."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * k
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * k  # d/driga (verso il basso)
    if gmax:
        g = np.sqrt(dx * dx + dy * dy)
        s = 1.0 / np.sqrt(1 + (g / gmax) ** 2)
        dx, dy = dx * s, dy * s
    n = np.stack([-dx, dy, np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def ao_from_h(h, sig, k):
    return np.clip(1 - k * np.maximum(blur(h, sig) - h, 0), 0, 1)


def srgb2lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin2srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


MANIFEST = {}


def save(mid, col, n, rough, metal=None, normalScale=1.0, roughMul=1.0):
    col = np.clip(col, 0, 1)
    rough = np.clip(rough, 0.04, 1)
    if os.environ.get('TEX_SEAM'):   # controllo giunte sui dati non compressi
        for nm, a in (('c', col), ('n', n)):
            sv = np.abs(a[0] - a[-1]).mean() / (np.abs(a[1:] - a[:-1]).mean() + 1e-9)
            sh = np.abs(a[:, 0] - a[:, -1]).mean() / (np.abs(a[:, 1:] - a[:, :-1]).mean() + 1e-9)
            print(f'   giunta {mid}_{nm}: verticale {sv:.2f} orizzontale {sh:.2f}')
    c8 = (col[..., ::-1] * 255 + 0.5).astype(np.uint8)
    n8 = ((n[..., ::-1] * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)
    m = np.zeros((S, S)) if metal is None else np.clip(np.broadcast_to(metal, (S, S)), 0, 1)
    r8 = np.stack([m * 255, rough * 255, np.full((S, S), 255.0)], -1).astype(np.uint8)
    wp = [cv2.IMWRITE_WEBP_QUALITY, Q]
    for suf, img in (('c', c8), ('n', n8), ('r', r8)):
        cv2.imwrite(f'{OUT}/{mid}_{suf}.webp', img, wp)
        small = cv2.resize(img, (512, 512), interpolation=cv2.INTER_AREA)
        if suf == 'n':
            v = small.astype(np.float32) / 127.5 - 1
            v /= np.linalg.norm(v, axis=-1, keepdims=True) + 1e-6
            small = ((v * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)
        cv2.imwrite(f'{OUT}/{mid}_{suf}_512.webp', small, wp)
    avg = lin2srgb(srgb2lin(col).reshape(-1, 3).mean(0))
    MANIFEST[mid] = {'normalScale': normalScale, 'rough': roughMul,
                     'metal': 0 if metal is None else 1,
                     'avg': '#%02x%02x%02x' % tuple(int(round(v * 255)) for v in avg)}
    # anteprima 2x2 per controllare le giunte
    sm = cv2.resize(c8, (512, 512), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{OUT}/_prev_{mid}.jpg', np.tile(sm, (2, 2, 1)), [cv2.IMWRITE_JPEG_QUALITY, 88])


# ---------------------------------------------------------------- LEGNO
def ringfield(seed, N, space=0.35, warps=(), cat=None, knots=()):
    """Campo degli anelli t(x,y); t(x+1)=t(x)+N, periodico in y. Spaziatura variabile ma monotona."""
    w = np.exp(space * n1d(seed + 1, 6.0) + 0.5 * space * n1d(seed + 2, 16.0))
    cs = np.cumsum(w)
    xm = (cs - 0.5 * w) / cs[-1]
    t = np.broadcast_to(N * xm[None, :], (S, S)).copy()
    for i, (a, fx, fy) in enumerate(warps):
        t = t + a * fnoise(seed + 10 + i, fx, fy)
    if cat:   # fiamma / cattedrale: una fascia dove gli anelli invertono, archi impilati lungo y
        a0, a1, x0 = cat
        g = n1d(seed + 30, 1.6)[:, None]
        g2 = n1d(seed + 33, 3.5)[:, None]
        wob = 0.045 * n1d(seed + 31, 1.3)[:, None] + 0.012 * n1d(seed + 32, 4.0)[:, None]
        t = t + (a0 + a1 * g + 0.35 * a1 * g2) * (-np.cos(2 * PI * (X - x0 - wob)))
    kd = np.zeros((S, S))
    for (kx, ky, r, a) in knots:
        dx = (X - kx + 0.5) % 1 - 0.5
        dy = (Y - ky + 0.5) % 1 - 0.5
        d2 = (dx / r) ** 2 + (dy / (2.4 * r)) ** 2
        t = t + a * np.exp(-d2)
        kd = np.maximum(kd, np.exp(-((dx / (0.36 * r)) ** 2 + (dy / (0.42 * r)) ** 2)))
    return t, kd


def ringprofile(t, N, seed, p=2.5, ampvar=0.45, pvar=0.35):
    rng = np.random.default_rng(seed + 77)
    k = np.floor(t).astype(int)
    f = t - k
    k = k % N
    dxt = np.roll(t, -1, 1) - t
    dxt[:, -1] += N
    dyt = np.roll(t, -1, 0) - t
    fw = np.clip(np.hypot(dxt, dyt), 1e-4, 0.45)
    amp = (1 + ampvar * rng.uniform(-1, 1, N))[k]
    pp = (p * (1 + pvar * rng.uniform(-1, 1, N)))[k]
    # legno tardivo: banda localizzata, salita morbida (larga wl) e caduta netta (antialias)
    wl = 0.52 / pp
    wf = np.maximum(0.03, 1.4 * fw)
    pk = 1 - 2.2 * wf
    late = np.where(f < pk, np.exp(-((pk - f) / wl) ** 2), np.exp(-((f - pk) / wf) ** 2)) + 0.10 * f * (f < pk)
    # dopo la linea netta, un filo di ombra residua antialias
    return f, late * amp, k, fw


def ringband(t, N, seed, fc=3.0):
    """Bande che seguono gli anelli (periodi di crescita): rumore 1D periodico campionato su t."""
    tab = n1d(seed + 5, fc, 2048)
    idx = (t % N) / N * 2048
    i0 = np.floor(idx).astype(int) % 2048
    fr = idx - np.floor(idx)
    return tab[i0] * (1 - fr) + tab[(i0 + 1) % 2048] * fr


def wood(mid, seed, stops, N, p=2.5, base=0.16, ringc=0.6, space=0.35, warps=((0.9, 1.0, 0.6),), cat=None,
         knots=(), pores=0.0, pore_ring=True, fiber=0.07, drift=0.12, band=0.10, hue=0.02, figure=0.0,
         relief=1.0, rough0=0.62, nk=2.2, streak=0.0, grime=0.0):
    t, kd = ringfield(seed, N, space, warps, cat, knots)
    f, late, k, fw = ringprofile(t, N, seed, p)
    # variazione a bassa frequenza: bande verticali larghe + macchie + bande lungo gli anelli
    D = 0.6 * fnoise(seed + 40, 2.2, 0.6) + 0.5 * fnoise(seed + 41, 5.0, 1.3) + 0.35 * pnoise(seed + 42, 1.8, 1.0, 12)
    RB = ringband(t, N, seed)
    fib1 = fnoise(seed + 50, 420, 9)        # fibre finissime
    fib2 = fnoise(seed + 51, 130, 3.5)      # fasci di fibre
    fib3 = fnoise(seed + 52, 45, 1.6)       # striature larghe
    tone = base + ringc * late * (1 + 0.35 * np.clip(RB, -1.5, 1.5) * 0.5) + drift * D + band * RB
    dash = sstep(1.0, 2.2, fnoise(seed + 53, 380, 30))          # trattini scuri delle fibre/raggi
    tone += fiber * (0.85 * fib1 + 0.60 * fib2 + 0.25 * fib3 + 1.1 * dash)
    if streak:   # striature scure minerali (noce)
        st = sstep(0.9, 2.0, fnoise(seed + 60, 7, 0.9) + 0.5 * fib3)
        tone += streak * st
    if figure:   # marezzatura trasversale (chatoyance)
        tone += figure * fnoise(seed + 61, 3.0, 14) * (0.6 + 0.4 * fnoise(seed + 62, 2, 2))
    pm = np.zeros((S, S))
    if pores:
        pn = fnoise(seed + 70, 330, 48)
        pm = sstep(1.15, 1.9, pn)
        if pore_ring:   # legno a porosità anulare: pori grandi all'inizio dell'anello
            w = np.exp(-(f / 0.22) ** 2) + 0.12
            pm = np.clip(sstep(0.5, 1.5, pn) * np.exp(-(f / 0.16) ** 2) * 1.2 + pm * w * 0.6, 0, 1)
        tone += pores * pm * 0.55
    tone += 0.62 * kd + 0.25 * sstep(0.2, 0.6, kd) * late
    col = grad(stops, tone)
    # deriva di tinta caldo/freddo
    H = fnoise(seed + 80, 2.5, 1.2)
    col = col * (1 + hue * np.stack([H, 0.2 * H, -1.6 * H], -1))
    if grime:
        g = sstep(0.2, 1.8, pnoise(seed + 81, 1.7, 1, 40, 1.0, 3.0)) * grime
        col = col * (1 - g[..., None] * np.array([0.55, 0.6, 0.7]))
    col = col * (1 + 0.012 * fnoise(seed + 82, 500, 500, 60))[..., None]
    # rilievo: legno tardivo in leggero rilievo + fibre, pori incavati
    ridge = np.clip(late, 0, 1.3)
    h = relief * (0.75 * blur(ridge, 0.8) + 0.20 * fib1 + 0.20 * fib2 + 0.08 * fib3) - 1.5 * pm * pores - 0.8 * kd
    n = nmap(blur(h, 0.6), nk, gmax=1.6)
    rough = rough0 - 0.13 * np.clip(late, 0, 1.2) + 0.03 * fib2 + 0.12 * pm + 0.04 * D
    save(mid, col, n, rough)


def yakisugi():
    seed, N = 700, 15
    t, kd = ringfield(seed, N, 0.4, ((0.20, 0.4, 0.8), (0.10, 1.0, 0.7), (0.04, 5, 1.5)), None,
                      ((0.3, 0.35, 0.022, 3.0), (0.74, 0.8, 0.018, 2.6)))
    f, late, k, fw = ringprofile(t, N, seed, 2.2, 0.25, 0.3)
    ridge = sstep(0.15, 0.85, late)                         # creste del legno tardivo
    fib = fnoise(seed + 3, 380, 8)
    fib2 = fnoise(seed + 4, 120, 3)
    # screpolature: trasversali (a «pelle di coccodrillo») e lungo la fibra
    a = fnoise(seed + 5, 9, 55) + 0.35 * fnoise(seed + 6, 40, 120)
    gate = sstep(-0.2, 0.5, fnoise(seed + 7, 14, 10))
    cr1 = (1 - sstep(0.0, 0.085, np.abs(a))) * gate
    b = fnoise(seed + 8, 34, 2.2)
    cr2 = (1 - sstep(0.0, 0.06, np.abs(b))) * sstep(-0.3, 0.6, fnoise(seed + 9, 6, 6))
    valley = np.exp(-(f / 0.12) ** 2)                        # solco subito dopo la cresta
    crack = np.clip(cr1 * (0.45 + 0.75 * ridge) + cr2 * 0.8 + 0.5 * valley * sstep(0.3, 1.2, fib2), 0, 1)
    h = 1.0 * ridge + 0.10 * fib + 0.12 * fib2 - 0.9 * crack - 0.5 * kd + 0.25 * pnoise(seed + 10, 1.6, 2, 60)
    h = blur(h, 0.7)
    hl = sstep(0.55, 1.0, ridge) * (1 - crack)
    D = fnoise(seed + 11, 2.5, 1.0)
    base = grad(['#0b0a0b', '#161517', '#222125', '#35353b', '#55565e'],
                0.22 + 0.16 * ridge + 0.50 * hl * (0.6 + 0.4 * sstep(-1, 1, fib2)) + 0.05 * D + 0.04 * fib - 0.3 * crack)
    brown = sstep(0.6, 2.0, pnoise(seed + 12, 1.8, 1, 30)) * 0.12   # qualche zona bruno-carbone
    base = base * (1 + brown[..., None] * np.array([1.2, 0.3, -0.6]))
    ao = ao_from_h(h, 5, 0.9)
    col = base * (0.55 + 0.45 * ao)[..., None]
    n = nmap(h, 5.0, gmax=2.2)
    rough = 0.9 - 0.52 * hl + 0.05 * fib
    save('yakisugi', col, n, rough, normalScale=1.4)


def all_woods(which):
    W = {}
    W['hinoki'] = lambda: wood('hinoki', 101, ['#f3e2c0', '#ecd3a4', '#dfbe86', '#c99f62'], 26, p=6.5, base=0.14,
                               ringc=0.66, space=0.38, warps=((0.20, 0.4, 0.8), (0.09, 1.0, 0.7), (0.035, 5, 1.5)), fiber=0.13,
                               drift=0.15, band=0.12, hue=0.022, rough0=0.6, nk=1.5)
    W['hinokiAntico'] = lambda: wood('hinokiAntico', 101, ['#e2b876', '#d3a35f', '#bd8847', '#a47338', '#8f5f2c'], 26,
                                     p=6.0, base=0.14, ringc=0.70, space=0.38, warps=((0.20, 0.4, 0.8), (0.09, 1.0, 0.7), (0.035, 5, 1.5)),
                                     fiber=0.12, drift=0.17, band=0.13, hue=0.03, rough0=0.56, nk=1.6, grime=0.14)
    W['sugi'] = lambda: wood('sugi', 202, ['#e0b184', '#d39a6a', '#b97a4c', '#9a5b34', '#7c4526'], 20, p=3.4, base=0.10,
                             ringc=0.86, space=0.42, warps=((0.20, 0.4, 0.8), (0.10, 1.0, 0.7), (0.04, 5, 1.5)),
                             knots=((0.27, 0.22, 0.020, 3.0), (0.71, 0.63, 0.025, 3.4), (0.46, 0.88, 0.014, 2.4)),
                             fiber=0.10, drift=0.13, band=0.14, hue=0.035, rough0=0.66, nk=2.0, relief=1.2)
    W['keyaki'] = lambda: wood('keyaki', 303, ['#d9a45c', '#c58a45', '#a86c2f', '#85501c', '#63380f'], 16, p=4.6,
                               base=0.08, ringc=0.70, space=0.34, warps=((0.25, 0.4, 0.8), (0.10, 2, 0.8), (0.06, 6, 2.2)),
                               cat=(4.3, 1.7, 0.42), pores=1.0, fiber=0.10, drift=0.12, band=0.10, hue=0.03,
                               figure=0.05, rough0=0.58, nk=1.8)
    W['kiri'] = lambda: wood('kiri', 404, ['#efe8d8', '#e6dcc6', '#d8cbb0', '#c6b697', '#b3a07c'], 13, p=3.2, base=0.12,
                             ringc=0.46, space=0.35, warps=((0.15, 0.4, 0.8), (0.08, 1.0, 0.7), (0.03, 5, 1.5)), pores=0.5, fiber=0.11,
                             drift=0.12, band=0.10, hue=0.012, figure=0.03, rough0=0.7, nk=1.3)
    W['noce'] = lambda: wood('noce', 505, ['#8a6244', '#75503a', '#5e3d2b', '#47291b', '#2f1c10'], 14, p=3.6, base=0.12,
                             ringc=0.42, space=0.32, warps=((0.25, 0.4, 0.8), (0.10, 2, 0.8), (0.06, 6, 2)), cat=(3.4, 1.3, 0.6),
                             pores=0.55, pore_ring=False, fiber=0.09, drift=0.15, band=0.12, hue=0.03, figure=0.05,
                             streak=0.28, rough0=0.55, nk=1.6)
    W['yakisugi'] = yakisugi
    for k, fn in W.items():
        if k in which:
            run(k, fn)


# ---------------------------------------------------------------- PAGLIA (kaya)
def _surf():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, S, S)
    c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_BUTT)
    return s, c


def _arr(s):
    return np.frombuffer(s.get_data(), np.uint8).reshape(S, S, 4)[..., :3][..., ::-1].astype(np.float64) / 255.0


def kaya():
    rng = np.random.default_rng(4242)
    sc, cc = _surf(); sz, cz = _surf(); sp, cp = _surf()
    cc.set_source_rgb(*hexc('#2a1e10')); cc.paint()
    pal = [hexc(h) for h in ('#e3d096', '#d9c07a', '#c9ab62', '#b8974f', '#a8874a')]
    pw = np.array([0.20, 0.26, 0.25, 0.17, 0.12])
    nst = 3400
    levels = (0.30, 0.50, 0.68, 0.82, 0.92, 0.98)
    for i in range(nst):
        z = (i + 1) / nst
        kind = rng.random()
        L = rng.uniform(250, 700)
        w = rng.uniform(5, 10)
        if kind < 0.16:               # steli sottili / foglie secche
            w = rng.uniform(2.2, 4.2); L = rng.uniform(160, 480)
        ang = rng.normal(0, 0.035)
        if rng.random() < 0.07:       # qualche stelo storto
            ang = rng.normal(0, 0.16)
        cx, cy = rng.uniform(0, S, 2)
        dx, dy = math.sin(ang), -math.cos(ang)
        px, py = -dy, dx
        sag = rng.normal(0, 0.006) * L
        p0 = (cx - dx * L / 2, cy - dy * L / 2)
        p1 = (cx + dx * L / 2, cy + dy * L / 2)
        pc = (cx + px * 2 * sag, cy + py * 2 * sag)
        base = pal[rng.choice(5, p=pw)] * rng.uniform(0.86, 1.08) * (1 + rng.normal(0, 0.012, 3))
        r = rng.random()
        if r < 0.09:                  # steli grigiastri, invecchiati
            g = base.mean()
            base = base * 0.35 + np.array([g, g * 0.99, g * 0.90]) * 0.65 * rng.uniform(0.72, 0.95)
        elif r < 0.15:                # steli più bruni
            base = base * np.array([0.80, 0.70, 0.56])
        elif r < 0.20:                # steli chiari, scoloriti dal sole
            base = base * 0.5 + np.array([0.93, 0.88, 0.70]) * 0.5
        side = rng.uniform(-0.10, 0.10) * w
        nodes = []
        s = rng.uniform(20, 200)
        while s < L - 10:
            nodes.append(s / L); s += rng.uniform(150, 300)
        xs = (p0[0], p1[0], pc[0]); ys = (p0[1], p1[1], pc[1])
        bb = (min(xs) - w, min(ys) - w, max(xs) + w, max(ys) + w)

        def path(c, ox=0.0, oy=0.0):
            c.move_to(p0[0] + ox, p0[1] + oy)
            c.curve_to(p0[0] + (pc[0] - p0[0]) * 2 / 3 + ox, p0[1] + (pc[1] - p0[1]) * 2 / 3 + oy,
                       p1[0] + (pc[0] - p1[0]) * 2 / 3 + ox, p1[1] + (pc[1] - p1[1]) * 2 / 3 + oy,
                       p1[0] + ox, p1[1] + oy)

        for OX in (-S, 0, S):
            for OY in (-S, 0, S):
                if bb[2] + OX < 0 or bb[0] + OX > S or bb[3] + OY < 0 or bb[1] + OY > S:
                    continue
                for c in (cc, cz, cp):
                    c.save(); c.translate(OX, OY)
                # colore: bordo scuro -> centro chiaro (volume cilindrico)
                for wf, kf, off in ((1.0, 0.50, 0), (0.80, 0.74, 0), (0.58, 0.92, 0.3), (0.34, 1.03, 0.7), (0.12, 1.12, 1.0)):
                    cc.set_source_rgb(*np.clip(base * kf, 0, 1)); cc.set_line_width(w * wf)
                    path(cc, px * side * off, py * side * off); cc.stroke()
                # nodi dello stelo
                for u in nodes:
                    q = 1 - u
                    bx = q * q * p0[0] + 2 * q * u * pc[0] + u * u * p1[0]
                    by = q * q * p0[1] + 2 * q * u * pc[1] + u * u * p1[1]
                    for o, kf, lw in ((0.0, 0.72, 1.3), (1.8, 1.07, 1.6)):
                        cc.set_source_rgba(*np.clip(base * kf, 0, 1), 0.6); cc.set_line_width(lw)
                        cc.move_to(bx + dx * o - px * w * 0.46, by + dy * o - py * w * 0.46)
                        cc.line_to(bx + dx * o + px * w * 0.46, by + dy * o + py * w * 0.46); cc.stroke()
                # quota (ordine di sovrapposizione) e profilo cilindrico
                cz.set_source_rgb(z, z, z); cz.set_line_width(w); path(cz); cz.stroke()
                cp.set_source_rgb(0, 0, 0); cp.set_line_width(w); path(cp); cp.stroke()
                wk = min(w, 8.0) / 8.0
                for lv in levels:
                    v = lv * wk
                    cp.set_source_rgb(v, v, v); cp.set_line_width(w * math.sqrt(1 - lv * lv)); path(cp); cp.stroke()
                for c in (cc, cz, cp):
                    c.restore()
    col = _arr(sc); Z = _arr(sz)[..., 0]; P = _arr(sp)[..., 0]
    # altezza in pixel: quota dello strato + raggio dello stelo
    Hpx = Z * 30.0 + blur(P, 0.7) * 4.0
    Hs = blur(Hpx, 0.8)
    rel = Hs - blur(Hs, 16)
    ao = np.clip(1 + 0.055 * np.minimum(rel, 0), 0.30, 1) * ao_from_h(Hs, 3.0, 0.10) * ao_from_h(Hs, 7.0, 0.05)
    ao = np.clip(ao, 0.22, 1)
    # striature longitudinali, macchie di invecchiamento, deriva di tono
    fib = fnoise(11, 420, 7); fib2 = fnoise(12, 160, 3)
    D = 0.6 * pnoise(13, 1.7, 1, 16) + 0.5 * fnoise(14, 3, 2)
    spk = sstep(1.5, 2.6, fnoise(15, 200, 40))           # puntini scuri (muffe, macchie)
    col = col * (1 + 0.08 * fib + 0.06 * fib2 + 0.06 * D)[..., None]
    G = sstep(0.3, 1.8, pnoise(16, 1.6, 1, 10))           # zone ingrigite dal tempo
    grey = col.mean(-1, keepdims=True) * np.array([0.97, 0.96, 0.90])
    col = col * (1 - 0.30 * G[..., None]) + grey * 0.30 * G[..., None]
    col = col * (1 - 0.35 * spk)[..., None]
    shade = np.stack([ao ** 0.85, ao ** 0.95, ao ** 1.15], -1)   # ombre calde e sature
    col = col * shade
    n = nmap(Hs + 0.10 * fib + 0.08 * fib2, 0.85, gmax=1.5)
    rough = 0.86 - 0.20 * blur(P, 1.0) + 0.08 * (1 - ao) + 0.03 * fib
    save('kaya', col, n, rough)


# ---------------------------------------------------------------- MANTI A CORSI
def cuts(rng, NC, wmin, wmax):
    """Per ogni corso: tagli verticali periodici. Ritorna id globale, u locale 0..1, larghezza px."""
    ids = np.zeros((NC, S), int); uu = np.zeros((NC, S)); wd = np.zeros((NC, S))
    xs = np.arange(S) + 0.5
    nid = 0
    for c in range(NC):
        while True:
            ws = []
            while sum(ws) < S:
                ws.append(rng.uniform(wmin, wmax))
            ws = np.array(ws[:-1]); rest = S - ws.sum()
            if rest >= wmin * 0.8 or len(ws) == 0:
                ws = np.append(ws, rest) if rest >= wmin * 0.8 else ws * S / ws.sum()
                break
            ws = ws * S / ws.sum(); break
        start = rng.uniform(0, S)
        edges = (start + np.concatenate([[0], np.cumsum(ws)[:-1]]))
        rel = (xs[None, :] - edges[:, None]) % S          # distanza dal bordo sinistro di ogni scandola
        inside = rel < ws[:, None]
        j = np.argmax(inside, 0)
        ids[c] = nid + j
        uu[c] = rel[j, np.arange(S)] / ws[j]
        wd[c] = ws[j]
        nid += len(ws)
    return ids, uu, wd, nid


def course_layout(rng, NC, wmin, wmax, emax, rag=None):
    ids, uu, wd, nid = cuts(rng, NC, wmin, wmax)
    ext = rng.uniform(0, emax, nid)
    yy = Y * NC
    c0 = np.floor(yy).astype(int) % NC
    f0 = yy - np.floor(yy)
    cu = (c0 - 1) % NC
    e = ext[ids[cu, XI]]
    if rag is not None:
        e = np.clip(e + rag, 0, 0.6)
    up = f0 < e
    c = np.where(up, cu, c0)
    f = np.where(up, f0 + 1, f0)
    ds = np.where(up, 1.0, f0 - e)          # distanza (in corsi) sotto il bordo del corso che copre
    idm = ids[c, XI]
    return dict(c=c, f=f, ds=ds, id=idm, u=uu[c, XI], w=wd[c, XI], nid=nid, ext=ext[idm], up=up)


def kokera():
    rng = np.random.default_rng(909)
    NC = 7
    Lr = course_layout(rng, NC, 58, 175, 0.07)
    f, ds, idm, u, w, nid = Lr['f'], Lr['ds'], Lr['id'], Lr['u'], Lr['w'], Lr['nid']
    chp = S / NC
    xl = u * w
    # venatura propria di ogni scandola
    sp = rng.uniform(7, 19, nid)[idm]
    t = xl / sp + rng.uniform(0, 1, nid)[idm] * 9 + 1.3 * fnoise(1, 3, 1.2) + rng.normal(0, 0.0025, nid)[idm] * (f * chp)
    fr = t - np.floor(t)
    fw = np.clip(1 / sp, 0.02, 0.4)
    late = fr ** 2.2 * (1 - sstep(1 - 1.6 * fw, 1, fr))
    fib = fnoise(2, 400, 8); fib2 = fnoise(3, 130, 3)
    tid = rng.uniform(0, 1, nid)[idm]
    gid = np.clip(rng.normal(0.30, 0.13, nid), 0.05, 0.65)[idm]
    D = pnoise(4, 1.7, 1, 14)
    tone = 0.20 + 0.34 * tid + 0.28 * late + 0.06 * fib + 0.07 * fib2 + 0.06 * D
    col = grad(['#cfa273', '#b98a5c', '#a07048', '#845737', '#64402a', '#4a2f20'], tone)
    # ingrigimento: più forte verso il bordo esposto in basso e su alcune scandole
    wea = np.clip(gid + 0.25 * sstep(0.35, 1.0, f) + 0.12 * D, 0, 0.85)
    grey = (col.mean(-1, keepdims=True) * 0.92 + 0.04) * np.array([1.0, 0.985, 0.95])
    col = mix(col, grey, wea)
    # colature scure verticali dal bordo del corso superiore
    drip = sstep(0.6, 1.8, fnoise(5, 60, 2.5)) * np.exp(-np.clip(ds, 0, 2) / 0.35)
    col = col * (1 - 0.22 * drip)[..., None]
    dpx = np.minimum(u, 1 - u) * w
    gap = 1 - sstep(0.6, 2.2, dpx)
    split = (1 - sstep(0.0, 0.05, np.abs(fnoise(6, 70, 1.4)))) * sstep(0.8, 1.8, fnoise(7, 10, 5)) * 0.8  # crepe
    shadow = np.exp(-np.clip(ds, 0, 2) / 0.055)
    endd = sstep(0.93, 1.0, f / (1 + Lr['ext']))            # testa della scandola, leggermente più scura
    col = col * ((1 - 0.62 * shadow) * (1 - 0.85 * gap) * (1 - 0.5 * split) * (1 - 0.18 * endd))[..., None]
    tilt = rng.normal(0, 0.9, nid)[idm] * (u - 0.5) + rng.uniform(0, 2.0, nid)[idm]
    h = f * 9.0 + tilt + 0.9 * late + 0.25 * fib + 0.3 * fib2 - 7 * gap - 2.5 * split
    n = nmap(blur(h, 0.8), 0.9, gmax=1.8)
    rough = 0.80 - 0.08 * late + 0.08 * wea + 0.03 * fib
    save('kokera', col, n, rough)


def hiwada():
    rng = np.random.default_rng(1414)
    NC = 14
    rag = 0.10 * (0.5 + 0.5 * fnoise(1, 260, 9)) + 0.05 * fnoise(2, 30, 9)
    Lr = course_layout(rng, NC, 22, 95, 0.10, np.clip(rag, -0.05, 0.4))
    f, ds, idm, u, w, nid = Lr['f'], Lr['ds'], Lr['id'], Lr['u'], Lr['w'], Lr['nid']
    fib = fnoise(3, 420, 7); fib2 = fnoise(4, 140, 3); fib3 = fnoise(5, 50, 2)
    tid = rng.uniform(0, 1, nid)[idm]
    D = pnoise(6, 1.7, 1, 12)
    tone = 0.30 + 0.16 * tid + 0.13 * fib + 0.13 * fib2 + 0.10 * fib3 + 0.09 * D + 0.10 * sstep(0.5, 1.0, f)
    col = grad(['#7a5440', '#684433', '#563628', '#44291e', '#331e16', '#241510'], tone)
    gid = np.clip(rng.normal(0.15, 0.15, nid), 0, 0.5)[idm]
    grey = col.mean(-1, keepdims=True) * np.array([1.02, 1.0, 0.97]) + 0.03
    col = mix(col, grey, np.clip(gid + 0.10 * D, 0, 0.6))
    dpx = np.minimum(u, 1 - u) * w
    gap = 1 - sstep(0.4, 1.8, dpx)
    shadow = np.exp(-np.clip(ds, 0, 2) / 0.10)
    lip = sstep(0.85, 1.0, f / (1 + Lr['ext'] + np.clip(rag, 0, 1)))     # bordo sfibrato, più chiaro
    col = col * ((1 - 0.55 * shadow) * (1 - 0.13 * gap))[..., None] * (1 + 0.16 * lip * (0.5 + 0.5 * fib))[..., None]
    h = f * 5.0 + rng.uniform(0, 1.2, nid)[idm] + 0.45 * fib + 0.5 * fib2 + 0.4 * fib3 - 1.2 * gap
    n = nmap(blur(h, 0.7), 1.0, gmax=1.6)
    rough = 0.88 - 0.05 * fib2 + 0.04 * D
    save('hiwada', col, n, rough)


def kawara():
    rng = np.random.default_rng(606)
    NX, NC = 6, 5
    xx = X * NX; ci = np.floor(xx).astype(int); u = xx - ci
    yy = Y * NC; ri = np.floor(yy).astype(int); f = yy - ri
    tw = S / NX
    # profilo a onda del sangawara: conca larga + rotolo convesso a destra
    a = 0.70
    trough = 0.34 * (1 - np.sin(PI * np.clip(u / a, 0, 1))) ** 1.15
    roll = 0.34 + 0.66 * np.sin(PI * np.clip((u - a) / (1 - a), 0, 1)) ** 0.85
    prof = np.where(u < a, trough, roll)
    amp = tw * 0.20
    tid = rng.uniform(0, 1, (NC, NX))[ri, ci]
    # bordo inferiore leggermente arcuato nella conca
    h = prof * amp + f * 9.0 + (tid - 0.5) * 1.5
    seam = 1 - sstep(0.0, 0.018, np.abs(u - a + 0.012))      # giunto dove il rotolo copre la tegola accanto
    h -= 3.0 * seam * (u < a)
    lipb = sstep(0.90, 0.985, f)                               # labbro arrotondato del bordo
    h += 1.6 * lipb
    D = pnoise(1, 1.7, 1, 30); gr = fnoise(2, 300, 300, 40); st = fnoise(3, 90, 2.5)
    tone = 0.52 + 0.13 * (tid - 0.5) + 0.05 * D + 0.03 * gr + 0.015 * st
    tone += 0.15 * sstep(0.5, 1.0, prof) - 0.14 * (1 - sstep(0.0, 0.25, prof))    # creste lucidate, conche sporche
    col = grad(['#3f4347', '#5d6266', '#7d8388', '#9aa0a5', '#b9bec2', '#d2d6d8'], tone)
    blue = fnoise(4, 4, 4) * 0.02
    col = col * (1 + np.stack([-blue, 0 * blue, blue * 1.3], -1))
    moss = sstep(1.2, 2.4, pnoise(5, 1.5, 2, 40) + 1.2 * (1 - sstep(0, 0.3, prof)) * sstep(0.0, 0.3, f)) * 0.0
    shadow = np.exp(-f / (0.05 + 0.05 * (1 - prof)))
    col = col * ((1 - 0.60 * shadow) * (1 - 0.5 * seam * (u < a)))[..., None]
    n = nmap(blur(h + 0.25 * gr + 0.3 * D, 0.9), 1.0, gmax=2.0)
    rough = 0.44 + 0.10 * (1 - sstep(0, 0.3, prof)) - 0.06 * sstep(0.6, 1.0, prof) + 0.04 * gr + 0.05 * D
    save('kawara', col, n, rough)


def rame():
    br = fnoise(1, 600, 3) * 0.6 + fnoise(2, 200, 1.5) * 0.5 + fnoise(3, 60, 0.9) * 0.3
    D = pnoise(4, 1.8, 1, 10)
    sc = (1 - sstep(0, 0.03, np.abs(fnoise(5, 25, 3)))) * sstep(1.0, 2.0, fnoise(6, 8, 8))   # rari graffi
    tone = 0.5 + 0.13 * br + 0.045 * D
    col = grad(['#a8654a', '#c47f60', '#d99878', '#e8b294'], tone)
    warm = fnoise(7, 3, 3) * 0.03
    col = col * (1 + np.stack([warm, 0 * warm, -2 * warm], -1)) * (1 - 0.15 * sc)[..., None]
    n = nmap(br * 0.5 - sc * 1.2 + 0.3 * D, 1.1, gmax=1.0)
    rough = 0.34 + 0.06 * br + 0.03 * D + 0.1 * sc
    save('rame', col, n, rough, metal=1.0)


def verderame():
    P1 = pnoise(1, 1.7, 1.5, 200)
    drip = fnoise(2, 55, 1.6) * 0.75 + fnoise(3, 16, 0.8) * 0.55
    crust = fnoise(4, 180, 180, 30)
    v = -0.25 + 0.75 * P1 + 0.50 * drip + 0.30 * crust
    m = sstep(-0.6, 0.9, v)                                # copertura di patina
    br = fnoise(5, 500, 4)
    brown = grad(['#2e1e15', '#4a3122', '#684530', '#86583a'], 0.45 + 0.16 * pnoise(6, 1.6, 1, 60) + 0.07 * br)
    green = grad(['#356f62', '#4d9080', '#6fae98', '#93c4b0', '#b7d8c8'],
                 0.38 + 0.20 * pnoise(7, 1.6, 2, 80) + 0.17 * drip + 0.10 * crust + 0.16 * sstep(0.6, 1.0, m))
    edge = np.exp(-((m - 0.35) / 0.16) ** 2)                  # alone scuro al margine della patina
    col = mix(brown, green, m) * (1 - 0.25 * edge)[..., None]
    h = 1.4 * m + 0.5 * crust * m + 0.25 * br * (1 - m) + 0.5 * drip * m
    n = nmap(blur(h, 0.8), 2.2, gmax=1.3)
    rough = 0.42 + 0.48 * m + 0.05 * crust
    metal = np.clip(0.92 * (1 - sstep(0.15, 0.7, m)), 0, 1)
    save('verderame', col, n, rough, metal=metal)


# ---------------------------------------------------------------- ALTRI
def washi():
    rng = np.random.default_rng(31)
    sc, cc = _surf(); sh, ch = _surf()
    cc.set_source_rgb(0.5, 0.5, 0.5); cc.paint()
    ch.set_source_rgb(0.3, 0.3, 0.3); ch.paint()
    for c in (cc, ch):
        c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(1500):
        L = rng.uniform(60, 520) if rng.random() < 0.8 else rng.uniform(20, 80)
        w = rng.uniform(0.7, 2.3) if rng.random() < 0.9 else rng.uniform(2.3, 4.0)
        a = rng.uniform(0, 2 * PI)
        if rng.random() < 0.55:
            a = rng.normal(PI / 2, 0.5)                       # orientamento prevalente (verso di colata)
        cx, cy = rng.uniform(0, S, 2)
        d = np.array([math.cos(a), math.sin(a)]); pp = np.array([-d[1], d[0]])
        p0 = np.array([cx, cy]) - d * L / 2
        p3 = np.array([cx, cy]) + d * L / 2
        p1 = p0 + d * L / 3 + pp * rng.normal(0, 0.14) * L
        p2 = p0 + d * 2 * L / 3 + pp * rng.normal(0, 0.14) * L
        light = rng.random() < 0.68
        v = rng.uniform(0.74, 1.0) if light else rng.uniform(0.12, 0.36)
        al = rng.uniform(0.25, 0.75)
        pts = np.array([p0, p1, p2, p3])
        bb = (pts[:, 0].min() - 5, pts[:, 1].min() - 5, pts[:, 0].max() + 5, pts[:, 1].max() + 5)
        for OX in (-S, 0, S):
            for OY in (-S, 0, S):
                if bb[2] + OX < 0 or bb[0] + OX > S or bb[3] + OY < 0 or bb[1] + OY > S:
                    continue
                for c, vv, aa in ((cc, v, al), (ch, 1.0, 0.55)):
                    c.set_source_rgba(vv, vv, vv, aa); c.set_line_width(w)
                    c.move_to(p0[0] + OX, p0[1] + OY)
                    c.curve_to(p1[0] + OX, p1[1] + OY, p2[0] + OX, p2[1] + OY, p3[0] + OX, p3[1] + OY)
                    c.stroke()
    F = _arr(sc)[..., 0] - 0.5
    Hf = _arr(sh)[..., 0]
    cloud = 0.6 * pnoise(1, 1.9, 1, 40) + 0.4 * fnoise(2, 5, 5)
    pulp = fnoise(3, 150, 150, 30)
    tone = 0.5 + 0.55 * F + 0.11 * cloud + 0.045 * pulp
    col = grad(['#cfc4a6', '#e0d7bd', '#ece5d0', '#f5f0e1', '#fcf9ef'], tone)
    col = col * (1 + 0.012 * fnoise(4, 3, 3))[..., None] * np.array([1, 1, 1 - 0.012])
    h = 2.2 * blur(Hf, 0.8) + 0.35 * pulp + 0.5 * cloud
    n = nmap(h, 1.3, gmax=1.0)
    rough = 0.90 - 0.06 * blur(Hf, 1.0) + 0.02 * pulp
    save('washi', col, n, rough)


def bianco():
    g = fnoise(1, 170, 170, 40); c = pnoise(2, 1.8, 1, 60); br = fnoise(3, 300, 12) * 0.5 + fnoise(4, 14, 200) * 0.3
    tone = 0.62 + 0.05 * c + 0.018 * g + 0.018 * br
    col = grad(['#e4dfd3', '#eeeae0', '#f6f3ec', '#fbfaf5'], tone)
    pits = sstep(2.0, 2.8, fnoise(5, 240, 240))
    col = col * (1 - 0.06 * pits)[..., None]
    n = nmap(0.5 * g + 0.5 * br + 0.8 * c - 1.2 * pits, 0.7, gmax=0.8)
    rough = 0.93 + 0.03 * g - 0.03 * c
    save('bianco', col, n, rough)


def oro():
    rng = np.random.default_rng(88)
    NQ = 4
    # giunte leggermente irregolari
    jx = X * NQ + 0.020 * fnoise(1, 2, 6) + 0.006 * fnoise(2, 5, 40)
    jy = Y * NQ + 0.020 * fnoise(3, 6, 2) + 0.006 * fnoise(4, 40, 5)
    ix = np.floor(jx).astype(int) % NQ; iy = np.floor(jy).astype(int) % NQ
    fx = jx - np.floor(jx); fy = jy - np.floor(jy)
    tid = rng.uniform(-1, 1, (NQ, NQ))[iy, ix]
    px = S / NQ
    dxp = fx * px; dyp = fy * px
    # sormonto: striscia doppia (più piena) accanto alla giunta
    ovx = (1 - sstep(5, 9, dxp)); ovy = (1 - sstep(5, 9, dyp))
    lx = 1 - sstep(0.0, 1.6, np.minimum(dxp, px - dxp)); ly = 1 - sstep(0.0, 1.6, np.minimum(dyp, px - dyp))
    line = np.maximum(lx, ly); ov = np.maximum(ovx, ovy)
    wr = pnoise(5, 1.5, 3, 90)
    ridg = 1 - np.abs(fnoise(6, 26, 26))                       # grinze
    ridg = sstep(0.82, 1.0, ridg) * sstep(-0.3, 0.8, fnoise(7, 5, 5))
    micro = fnoise(8, 350, 350, 50)
    hole = sstep(2.75, 3.3, fnoise(9, 70, 70) + 0.4 * line)    # rare lacune: si vede il bolo rosso
    tone = 0.52 + 0.13 * tid + 0.05 * wr + 0.10 * ov - 0.30 * line + 0.05 * ridg + 0.02 * micro
    col = grad(['#9c6f1e', '#c2952f', '#dcb246', '#eecb62', '#f8e08a'], tone)
    col = mix(col, np.broadcast_to(hexc('#7a2c1c'), col.shape), hole * 0.85)
    h = 0.5 * wr + 1.4 * ridg + 0.9 * ov - 1.2 * line + 0.15 * micro + 0.4 * tid - 0.8 * hole
    n = nmap(blur(h, 0.9), 1.3, gmax=1.0)
    rough = 0.30 + 0.05 * wr + 0.08 * ridg + 0.06 * tid + 0.35 * hole + 0.10 * line
    save('oro', col, n, rough, metal=np.clip(1 - hole, 0, 1))


def weave(nx, ny, seed, twill=0, irr=0.12):
    rng = np.random.default_rng(seed)
    u = X * nx + irr * fnoise(seed + 1, 6, 40)
    v = Y * ny + irr * fnoise(seed + 2, 40, 6)
    iu = np.floor(u).astype(int); iv = np.floor(v).astype(int)
    fu = u - iu; fv = v - iv
    iu %= nx; iv %= ny
    over = ((iu + iv) % twill != 0) if twill else ((iu + iv) % 2 == 0)     # ordito sopra
    cu = np.sin(PI * fu); cv = np.sin(PI * fv)
    hw = cu ** 0.6 * (0.62 + 0.38 * cv)
    hf = cv ** 0.6 * (0.62 + 0.38 * cu)
    h = np.where(over, hw, hf)
    tw = rng.normal(0, 1, nx)[iu]; tf = rng.normal(0, 1, ny)[iv]
    thr = np.where(over, tw, tf)
    return h, over, thr, tw, tf


def murasaki():
    h, over, thr, tw, tf = weave(150, 150, 5, twill=3, irr=0.10)
    D = pnoise(1, 1.8, 1, 20); sl = fnoise(2, 3, 220) * 0.5 + fnoise(3, 220, 3) * 0.5
    tone = 0.46 + 0.13 * (h - 0.6) + 0.045 * thr + 0.035 * D + 0.05 * sl + 0.06 * over
    col = grad(['#2c1238', '#45205a', '#5a2d6e', '#723f88', '#8c57a2'], tone)
    hu = fnoise(4, 3, 3) * 0.03
    col = col * (1 + np.stack([hu, 0 * hu, -hu], -1))
    n = nmap(blur(h * 2.0 + 0.4 * D, 0.5), 1.0, gmax=1.0)
    rough = 0.52 - 0.12 * h * over + 0.04 * D
    save('murasaki', col, n, rough)


def indaco():
    h, over, thr, tw, tf = weave(104, 104, 6, irr=0.16)
    D = 0.6 * pnoise(1, 1.8, 1, 14) + 0.5 * fnoise(8, 2.5, 2.5)
    slubw = sstep(1.3, 2.4, fnoise(2, 3, 110)) * over          # fili ingrossati (slub)
    slubf = sstep(1.3, 2.4, fnoise(3, 110, 3)) * (~over)
    fuzz = fnoise(4, 400, 400, 60)
    tone = 0.44 + 0.20 * (h - 0.6) + 0.075 * thr + 0.055 * D + 0.20 * (slubw + slubf) + 0.03 * fuzz
    col = grad(['#101f38', '#1b3355', '#27466f', '#365a88', '#5377a2', '#7c9bbd'], tone)
    n = nmap(blur(h * 2.6 + 0.8 * (slubw + slubf) + 0.2 * fuzz, 0.5), 1.0, gmax=1.2)
    rough = 0.86 - 0.05 * h + 0.03 * fuzz
    save('indaco', col, n, rough)


def kinran():
    # fondo: seta rossa a saia; motivo shippō (cerchi intrecciati) in filo d'oro
    h, over, thr, tw, tf = weave(150, 150, 9, twill=3, irr=0.08)
    NP = 4
    d = S / NP; r = d / 2

    def ring_dist(ox, oy):
        dx = (X * S - ox + d / 2) % d - d / 2
        dy = (Y * S - oy + d / 2) % d - d / 2
        return np.hypot(dx, dy), dx, dy
    rA, ax_, ay_ = ring_dist(0, 0)
    rB, bx_, by_ = ring_dist(d / 2, d / 2)
    lw = 4.6
    dl = np.minimum(np.abs(rA - r), np.abs(rB - r))
    line = 1 - sstep(lw - 1.0, lw + 0.6, dl)
    # fiore a quattro petali al centro di ogni cerchio + punto
    def flower(dx, dy, rr):
        ang = np.arctan2(dy, dx)
        pet = rr < d * 0.105 * (0.45 + 0.55 * np.abs(np.cos(2 * ang)) ** 0.7)
        return pet.astype(float)
    fl = np.maximum(flower(ax_, ay_, rA), flower(bx_, by_, rB))
    fl = np.clip(blur(fl, 0.8), 0, 1)
    gold = np.clip(np.maximum(line, fl), 0, 1)
    # filo d'oro: lamelle orizzontali legate in diagonale
    gy = Y * 256
    lam = np.sin(PI * (gy - np.floor(gy))) ** 0.5
    bind = ((np.floor(gy).astype(int) * 3 + np.floor(X * 256).astype(int)) % 8 == 0).astype(float)
    bind = blur(bind, 0.7)
    D = pnoise(1, 1.8, 1, 20)
    tone_r = 0.46 + 0.14 * (h - 0.6) + 0.04 * thr + 0.07 * D + 0.06 * over
    red = grad(['#4a0c0e', '#701416', '#8f1d1d', '#a92a26', '#c0423a'], tone_r)
    tone_g = 0.50 + 0.22 * (lam - 0.7) + 0.08 * D + 0.06 * fnoise(2, 200, 200, 40) - 0.35 * bind
    gcol = grad(['#7a5a18', '#a8842c', '#c9a544', '#e2c465', '#f3dd8e'], tone_g)
    col = mix(red, gcol, gold)
    edge = np.clip(blur(gold, 2.2) - gold, 0, 1)               # ombra del filo sul fondo
    col = col * (1 - 0.9 * edge)[..., None]
    hh = (h * 1.8) * (1 - gold) + gold * (3.4 + 1.0 * lam - 1.6 * bind)
    n = nmap(blur(hh, 0.6), 1.0, gmax=1.3)
    rough = (0.50 - 0.1 * h * over) * (1 - gold) + gold * (0.36 + 0.10 * (1 - lam) + 0.2 * bind)
    save('kinran', col, n, rough, metal=gold * (1 - 0.8 * np.clip(bind, 0, 1)))


def ottone():
    # segni di tornitura: righe orizzontali (lungo u), finissime + bande larghe
    br = fnoise(1, 3, 600) * 0.6 + fnoise(2, 1.5, 200) * 0.5 + fnoise(3, 0.9, 50) * 0.35
    D = pnoise(4, 1.8, 1, 10)
    spots = sstep(1.9, 2.8, fnoise(5, 60, 60) + 0.3 * D)        # lievi ossidazioni
    tone = 0.52 + 0.09 * br + 0.09 * D
    col = grad(['#a8842f', '#c4a046', '#dcbb62', '#eed488'], tone)
    col = col * (1 - 0.22 * spots[..., None] * np.array([0.6, 0.8, 1.2]))
    n = nmap(br * 0.5 + 0.3 * D, 1.0, gmax=1.0)
    rough = 0.30 + 0.05 * br + 0.06 * D + 0.25 * spots
    save('ottone', col, n, rough, metal=1.0)


def voronoi(rng, n, pad=48):
    """Celle di Voronoi periodiche: ritorna indice del punto per pixel e distanza dal punto."""
    P = S + 2 * pad
    px = rng.integers(0, S, n); py = rng.integers(0, S, n)
    img = np.ones((P, P), np.uint8); own = np.full((P, P), -1, int)
    for ox in (-S, 0, S):
        for oy in (-S, 0, S):
            x = px + ox + pad; y = py + oy + pad
            ok = (x >= 0) & (x < P) & (y >= 0) & (y < P)
            img[y[ok], x[ok]] = 0; own[y[ok], x[ok]] = np.arange(n)[ok]
    dist, lab = cv2.distanceTransformWithLabels(img, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    lut = np.zeros(lab.max() + 1, int)
    z = img == 0
    lut[lab[z]] = own[z]
    return lut[lab][pad:pad + S, pad:pad + S], dist[pad:pad + S, pad:pad + S]


def pietra():
    rng = np.random.default_rng(321)
    n = 30000
    idx, dist = voronoi(rng, n)
    typ = rng.choice(3, n, p=[0.40, 0.48, 0.12])              # quarzo grigio, feldspato chiaro, biotite
    tn = rng.uniform(0, 1, n)
    b = fnoise(2, 190, 190, 40); D = pnoise(4, 1.9, 1, 12)
    T = typ[idx]; tt = tn[idx] + 0.12 * b
    cq = grad(['#6e7174', '#7f8386', '#909395', '#9fa1a2'], tt)
    cf = grad(['#b3b2ad', '#c4c3bd', '#d3d1ca', '#e2e0da'], tt)
    cm = grad(['#1f2023', '#2b2c2f', '#3a3b3d'], tt)
    col = np.where((T == 0)[..., None], cq, np.where((T == 1)[..., None], cf, cm))
    col = blur(col, 0.75)
    col = col * (1 + 0.045 * D + 0.02 * b)[..., None]
    warm = fnoise(7, 3, 3) * 0.012
    col = col * (1 + np.stack([warm, 0 * warm, -warm], -1))
    mica = blur((T == 2).astype(float), 0.7)
    h = blur(tn[idx] * 0.6 - 0.5 * (T == 2), 0.8) + 0.25 * b
    n_ = nmap(h, 1.2, gmax=1.0)
    rough = 0.72 - 0.22 * mica + 0.04 * b
    save('pietra', col, n_, rough)


def parete():
    cloud = 0.6 * pnoise(1, 2.0, 1, 30) + 0.4 * fnoise(2, 4, 4)
    sand = fnoise(3, 170, 170, 40); tro = fnoise(4, 9, 40) * 0.6 + fnoise(5, 60, 16) * 0.4   # passate di frattazzo
    fib = sstep(2.1, 2.8, fnoise(6, 300, 22)) + sstep(2.1, 2.8, fnoise(7, 22, 300))            # rare fibre di paglia (susa)
    tone = 0.55 + 0.085 * cloud + 0.022 * sand + 0.03 * tro
    col = grad(['#ded6c2', '#e8e1cf', '#efe9da', '#f5f0e4', '#faf7ee'], tone)
    col = col * (1 - 0.10 * fib[..., None] * np.array([0.6, 0.8, 1.3]))
    n = nmap(blur(0.5 * sand + 0.9 * tro + 1.0 * cloud + 0.8 * fib, 0.6), 0.8, gmax=0.8)
    rough = 0.92 + 0.03 * sand - 0.03 * cloud
    save('parete', col, n, rough)


# ---------------------------------------------------------------- anteprime
ORDER = ['hinoki', 'hinokiAntico', 'sugi', 'keyaki', 'kiri', 'noce', 'yakisugi', 'kaya', 'hiwada', 'kokera', 'kawara',
         'rame', 'verderame', 'washi', 'bianco', 'oro', 'murasaki', 'indaco', 'kinran', 'ottone', 'pietra', 'parete']


def contact():
    cell, cols = 384, 6
    rows = math.ceil(len(ORDER) / cols)
    sheet = np.full((rows * (cell + 26), cols * cell, 3), 30, np.uint8)
    for i, mid in enumerate(ORDER):
        p = f'{OUT}/{mid}_c_512.webp'
        if not os.path.exists(p):
            continue
        im = cv2.resize(cv2.imread(p), (cell // 2, cell // 2), interpolation=cv2.INTER_AREA)
        im = np.tile(im, (2, 2, 1))
        r, c = divmod(i, cols)
        y0 = r * (cell + 26)
        sheet[y0 + 26:y0 + 26 + cell, c * cell:(c + 1) * cell] = im
        cv2.putText(sheet, mid, (c * cell + 6, y0 + 19), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (235, 235, 235), 1, cv2.LINE_AA)
        cv2.rectangle(sheet, (c * cell, y0 + 26), ((c + 1) * cell - 1, y0 + 26 + cell - 1), (30, 30, 30), 1)
    cv2.imwrite(f'{OUT}/_contatti.jpg', sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])


def lit(mid, size=None, light=(-0.55, 0.60, 0.42)):
    c = cv2.imread(f'{OUT}/{mid}_c.webp')[..., ::-1].astype(np.float64) / 255
    nn = cv2.imread(f'{OUT}/{mid}_n.webp')[..., ::-1].astype(np.float64) / 127.5 - 1
    orm = cv2.imread(f'{OUT}/{mid}_r.webp')[..., ::-1].astype(np.float64) / 255
    ns = MANIFEST.get(mid, {}).get('normalScale', 1.0)
    nn[..., :2] *= ns
    nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    r = np.clip(orm[..., 1], 0.08, 1); met = orm[..., 2] * MANIFEST.get(mid, {}).get('metal', 0)
    L = np.array(light); L = L / np.linalg.norm(L)
    Hv = L + np.array([0, 0, 1.0]); Hv /= np.linalg.norm(Hv)
    ndl = np.clip(nn @ L, 0, 1); ndh = np.clip(nn @ Hv, 0, 1)
    a2 = r ** 4
    spec = a2 / (PI * (ndh ** 2 * (a2 - 1) + 1) ** 2 + 1e-6)
    alb = srgb2lin(c)
    f0 = 0.04 * (1 - met[..., None]) + alb * met[..., None]
    out = alb * (1 - met[..., None]) * (0.18 + 1.9 * ndl[..., None]) + f0 * np.minimum(spec, 30)[..., None] * ndl[..., None] * 1.2 \
        + alb * met[..., None] * 0.25
    out = (lin2srgb(out)[..., ::-1] * 255).astype(np.uint8)
    if size:
        out = cv2.resize(out, (size, size), interpolation=cv2.INTER_AREA)
    return out


def luce(ids=('kaya', 'hinoki', 'sugi', 'keyaki', 'kokera', 'kawara'), name='_luce.jpg', size=640):
    cells = []
    for mid in ids:
        if not os.path.exists(f'{OUT}/{mid}_n.webp'):
            continue
        im = lit(mid, size)
        cv2.rectangle(im, (0, 0), (330, 30), (0, 0, 0), -1)
        cv2.putText(im, mid + ' - luce da alto-sinistra', (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        cells.append(im)
    if not cells:
        return
    while len(cells) % 3:
        cells.append(np.zeros_like(cells[0]))
    rows = [np.hstack(cells[i:i + 3]) for i in range(0, len(cells), 3)]
    cv2.imwrite(f'{OUT}/{name}', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])


def run(name, fn):
    t0 = time.time()
    fn()
    print(f'{name:14s} {time.time() - t0:5.1f}s', flush=True)


OTHERS = dict(kaya=kaya, hiwada=hiwada, kokera=kokera, kawara=kawara, rame=rame, verderame=verderame, washi=washi,
              bianco=bianco, oro=oro, murasaki=murasaki, indaco=indaco, kinran=kinran, ottone=ottone, pietra=pietra,
              parete=parete)

if __name__ == '__main__':
    which = [a for a in sys.argv[1:] if not a.startswith('-')] or ORDER
    mp = f'{OUT}/manifest.json'
    if os.path.exists(mp) and which != ORDER:
        MANIFEST.update(json.load(open(mp)))
    T0 = time.time()
    all_woods(which)
    for k, fn in OTHERS.items():
        if k in which:
            run(k, fn)
    json.dump({k: MANIFEST[k] for k in ORDER if k in MANIFEST}, open(mp, 'w'), indent=1)
    contact()
    luce()
    luce(('yakisugi', 'hiwada', 'verderame', 'oro', 'kinran', 'indaco'), '_luce2.jpg')
    print('totale %.1fs' % (time.time() - T0))
