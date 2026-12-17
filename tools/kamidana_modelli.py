# Genera i modelli .glb del gioco "Costruisci il tuo kamidana" (Shinto in Italia).
# Uso: python3 gen.py <cartella_uscita> [filtro_nome]
# Coordinate di lavoro: x a destra, y in alto, z verso chi guarda (come nella pagina). 1 unita' = larghezza della mensola / 1.9.
# UV in scala reale: 2.0 per unita' (ROOF 1.6). V segue la fibra (lunghezza del pezzo); sul tetto V = falda, U = colmo.
# Ogni mesh ha l'attributo colore 'Col' (COLOR_0): bianco, con una tinta leggera per ogni tavola degli slot MAIN e SHELF.
import bpy, bmesh, math, os, sys, random
from mathutils import Matrix, Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
ONLY = sys.argv[2] if len(sys.argv) > 2 else ''
os.makedirs(OUT, exist_ok=True)
PI = math.pi
D = .36; ZF = -.03; ZC = ZF - D / 2
random.seed(85)
rnd = random.random

def T(x, y, z): return Matrix.Translation((x, y, z))
def R(a, ax): return Matrix.Rotation(a, 4, ax)
I4 = Matrix()
def uvs(slot): return 1.6 if slot == 'ROOF' else 2.0
WOOD = ('MAIN', 'SHELF', 'ROOMWOOD'); WHITE = (1.0, 1.0, 1.0, 1.0)
def tint():
    l = .86 + .14 * rnd(); d = (rnd() - .5) * .06
    return (min(1, l * (1 + d)), l, min(1, l * (1 - d)), 1.0)
def newbm():
    tb = bmesh.new(); tb.loops.layers.uv.new('UVMap'); return tb
def want(name): return (not ONLY) or any(k in name for k in ONLY.split(','))

# ---- v3: usura geometrica e maschera di esposizione all'usura (COLOR_0.a) ----
# Rumore deterministico (nessun uso di random: la sequenza delle tinte per tavola resta quella di prima).
def _hh(i, j, k, sd):
    n = math.sin(i * 127.1 + j * 311.7 + k * 74.7 + sd * 19.19) * 43758.5453
    return n - math.floor(n)
def vnoise(x, y=0., z=0., sd=0.):
    # rumore a valori 0..1, liscio, periodo ~1
    i, j, k = math.floor(x), math.floor(y), math.floor(z); fx, fy, fz = x - i, y - j, z - k
    ux, uy, uz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    def L(a, b, t): return a + (b - a) * t
    c = [[[_hh(i + a, j + b, k + c, sd) for c in (0, 1)] for b in (0, 1)] for a in (0, 1)]
    return L(L(L(c[0][0][0], c[0][0][1], uz), L(c[0][1][0], c[0][1][1], uz), uy), L(L(c[1][0][0], c[1][0][1], uz), L(c[1][1][0], c[1][1][1], uz), uy), ux)

def chip_box(tb, dims, bev, g, sd, amp=None):
    # spigoli non vivi: i vertici vicini ad almeno due facce della scatola rientrano di poco (sempre verso l'interno,
    # quindi l'ingombro non cresce); in qualche tratto la rientranza e' piu' forte = piccole sbrecciature.
    amp = min(.0015, bev * .5) if amp is None else amp
    if amp < 1.2e-4: return
    tol = [dims[a] / 2 - bev * 1.08 for a in range(3)]
    for v in tb.verts:
        near = [a for a in range(3) if abs(v.co[a]) > tol[a]]
        if len(near) < 2: continue
        key = sum((1 + (v.co[a] > 0)) * (3 ** a) for a in near)
        t = v.co[g]; n = vnoise(t * 21 + key * 3.1, key * .37, 0, sd); m = max(0., (n - .52) / .48)
        k = amp * (.22 + .78 * m * m * (3 - 2 * m)) * (1.35 if len(near) == 3 else 1.)
        for a in near:
            f = min(1., (abs(v.co[a]) - tol[a]) / max(bev * 1.08, 1e-6))
            v.co[a] -= math.copysign(k * (.45 + .55 * f), v.co[a])

_DIRS = []
def _dirs(n=14):
    if not _DIRS:
        for i in range(n):
            y = 1 - (i + .5) / n; r = math.sqrt(max(0., 1 - y * y)); a = i * 2.39996
            _DIRS.append(Vector((r * math.cos(a), r * math.sin(a), y)))   # emisfero attorno a +z
    return _DIRS

MASK_SLOTS = {'MAIN', 'SHELF', 'ROOMWOOD', 'ROOF', 'BRASS', 'BAMBOO', 'BARK', 'STONE', 'VESSEL', 'RED', 'BLACK', 'MIRROR'}   # legno, metallo, pietra, ceramica, lacca
def wear_mask(bm, col_layer, dist=.06, K0=320., organic=False, slots=None, K1=90.):
    """Scrive in COLOR_0.a (0..1) l'esposizione all'usura: alta su spigoli convessi e bordi, media sulle facce in alto
    (appoggio, mani, polvere che si toglie), bassa nelle cavita' e nelle parti riparate (poco cielo visibile)."""
    from mathutils.bvhtree import BVHTree
    bm.normal_update(); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); nv = len(bm.verts)
    if not nv: return
    # curvatura media per faccia: somma degli angoli diedri (con segno: + convesso, - concavo) per lunghezza dello spigolo, / area
    fc = [f.calc_center_median() for f in bm.faces]; kf = [0.] * len(bm.faces)
    for e in bm.edges:
        if len(e.link_faces) != 2: continue
        f1, f2 = e.link_faces; an = f1.normal.angle(f2.normal, 0.)
        if an < 1e-4: continue
        sg = -1. if (fc[f2.index] - fc[f1.index]).dot(f1.normal) > 0 else 1.
        q = .5 * sg * an * e.calc_length(); kf[f1.index] += q; kf[f2.index] += q
    for f in bm.faces: kf[f.index] /= max(f.calc_area(), 1e-9)
    bvh = BVHTree.FromBMesh(bm); D = _dirs(); kv = None
    if organic:
        # sculture (volpi, komainu): media pesata sulle facce e qualche passata di levigatura, per non avere macchie
        # dovute ai triangoli irregolari della decimazione
        kv = [0.] * nv
        for v in bm.verts:
            ar = [f.calc_area() for f in v.link_faces]; kv[v.index] = sum(kf[f.index] * a for f, a in zip(v.link_faces, ar)) / max(sum(ar), 1e-12)
        for it in range(5):
            k2 = kv[:]
            for v in bm.verts:
                nb = [e.other_vert(v).index for e in v.link_edges]
                if nb: kv[v.index] = .5 * k2[v.index] + .5 * sum(k2[i] for i in nb) / len(nb)
    for v in bm.verts:
        ks = [kf[f.index] for f in v.link_faces]
        if not ks: continue
        if kv is not None: k = kv[v.index]
        else: k = min(ks) if min(ks) > 0 else min(ks) if max(ks) <= 0 else 0.   # minimo sulle facce: niente sbavature sulle facce piane grandi
        cvx = min(1., max(0., k - K1) / (K0 - K1)) ** .7; cav = min(1., max(0., -k - K1) / (K0 - K1))   # curvature dolci (colonne, vasi, corpi) = neutre
        n = v.normal
        if n.length < .5: op = .5
        else:
            t1 = n.orthogonal().normalized(); t2 = n.cross(t1); o = v.co + n * .0006; occ = 0.; tot = 0.
            for d0 in D:
                d = t1 * d0.x + t2 * d0.y + n * d0.z; w = d0.z; tot += w; h = bvh.ray_cast(o, d, dist)
                if h[0] is not None: occ += w * (1 - h[3] / dist) ** .5
            op = max(0., 1 - occ / tot)
        top = max(0., min(1., (n.y - .55) / .4))
        # convenzione dello shader: 0.5 = neutro; sopra ~0.72 spigoli convessi e zone d'appoggio; sotto ~0.35 cavita' e parti riparate
        ex = min(1., .95 * cvx + .25 * top * op) * op ** .5
        sh = min(1., max(0., (1 - op) - .25) / .6 + .8 * cav)   # la sola vicinanza di altre parti resta neutra: basso solo dove e' davvero riparato
        a = max(0., min(1., .5 + .48 * ex - .46 * sh * (1 - .5 * ex)))
        for l in v.link_loops:
            q = l[col_layer]
            aa = a if (slots is None or slots[l.face.material_index] in MASK_SLOTS) else .5   # vetro, carta, stoffa, foglie...: neutro
            l[col_layer] = (q[0], q[1], q[2], aa)


def boxuv(tb, sc, g):
    L = tb.loops.layers.uv.verify(); ou, ov = rnd(), rnd()
    for f in tb.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); o = [i for i in range(3) if i != ax]
        if g in o: vi = g; ui = o[0] if o[1] == g else o[1]
        else: ui, vi = o
        for l in f.loops: l[L].uv = (l.vert.co[ui] * sc + ou, l.vert.co[vi] * sc + ov)

def cyluv(tb, sc, r):
    L = tb.loops.layers.uv.verify(); ou, ov = rnd(), rnd()
    for f in tb.faces:
        if abs(f.normal.y) > .9:
            for l in f.loops: l[L].uv = (l.vert.co.x * sc + ou, l.vert.co.z * sc + ov)
            continue
        a0 = None
        for l in f.loops:
            a = math.atan2(l.vert.co.z, l.vert.co.x)
            if a0 is None: a0 = a
            while a - a0 > PI: a -= 2 * PI
            while a - a0 < -PI: a += 2 * PI
            l[L].uv = (a * r * sc + ou, l.vert.co.y * sc + ov)

def frame(o, ydir, zhint):
    y = Vector(ydir).normalized(); x = y.cross(Vector(zhint))
    if x.length < 1e-6: x = y.cross(Vector((1, 0, 0)))
    x.normalize(); z = x.cross(y)
    M = Matrix.Identity(4)
    for i in range(3): M[i][0] = x[i]; M[i][1] = y[i]; M[i][2] = z[i]; M[i][3] = o[i]
    return M

WEAR = True   # v3: maschera di esposizione all'usura in COLOR_0.a (False = alfa 1 come prima)
CUT = .075   # v3: passo dei tagli trasversali sulle tavole (per le sbrecciature)
SEGE = {'BRASS': .0042, 'VESSEL': .0028, 'RICE': .0032, 'FLAME': .003, 'MIRROR': .003, 'RED': .0026, 'BLACK': .0026, 'BAMBOO': .0034}
def nseg(r, slot, lo=8, hi=64):
    # numero di lati di un tornito: lato di circa 2,6 mm (legno) o piu' lungo sui pezzi piccoli in ottone
    n = int(math.ceil(2 * PI * r / SEGE.get(slot, .0026) / 4)) * 4; return max(lo, min(hi, n))

def rich(prof):
    # profilo piu' ricco: nei tratti curvi inserisce un punto intermedio sulla spline che passa per i punti dati
    n = len(prof); out = [prof[0]]
    def ang(i):
        if i <= 0 or i >= n - 1: return 9.
        a = Vector(prof[i]) - Vector(prof[i - 1]); b = Vector(prof[i + 1]) - Vector(prof[i])
        return a.angle(b) if a.length > 1e-9 and b.length > 1e-9 else 9.
    for i in range(n - 1):
        p1, p2 = prof[i], prof[i + 1]; a1, a2 = ang(i), ang(i + 1)
        if math.hypot(p2[0] - p1[0], p2[1] - p1[1]) > .004 and max(a1, a2) < .95 and max(a1, a2) > .12:
            p0, p3 = prof[i - 1], prof[i + 2]
            out.append((max(1e-4, (-p0[0] + 9 * p1[0] + 9 * p2[0] - p3[0]) / 16), (-p0[1] + 9 * p1[1] + 9 * p2[1] - p3[1]) / 16))
        out.append(p2)
    return out

class Piece:
    def __init__(s, name, wn=True):
        s.name = name; s.bm = newbm(); s.slots = []; s.bm.loops.layers.float_color.new('Col'); s.wn = wn; s.hi = name not in ('kitsune', 'komainu')   # hi: versione ad alta definizione (non per i pezzi del collega)
        random.seed('k85' + name); s.nb = sum(ord(c) * (i + 1) for i, c in enumerate(name)) % 997 * .731   # seme fisso per l'usura
        s.cmax = 32; s.wdist = .06   # raggio entro cui si cerca riparo per la maschera d'usura
    def si(s, n):
        if n not in s.slots: s.slots.append(n)
        return s.slots.index(n)
    def merge(s, tb, slot, M=None, smooth=True, col=None):
        i = s.si(slot); tb.loops.layers.uv.verify()
        C = tb.loops.layers.float_color.get('Col') or tb.loops.layers.float_color.new('Col')
        c = col or (tint() if slot in WOOD else WHITE)
        for f in tb.faces:
            f.material_index = i; f.smooth = smooth
            for l in f.loops: l[C] = c
        if M is not None: bmesh.ops.transform(tb, matrix=M, verts=tb.verts)
        me = bpy.data.meshes.new('tmp'); tb.to_mesh(me); tb.free(); s.bm.from_mesh(me); bpy.data.meshes.remove(me)
    def box(s, w, h, d, x, y, z, slot='MAIN', rot=None, bev=.003, grain=None, M=None, seg=None, smooth=True, warp=False, cuts=True):
        tb = newbm(); bmesh.ops.create_cube(tb, size=1.0)
        for v in tb.verts: v.co.x *= w; v.co.y *= h; v.co.z *= d
        wood = s.hi and slot in WOOD; dims = (w, h, d); g = grain if grain is not None else dims.index(max(dims))
        if wood and bev:   # v3: legno con spigolo sempre un po' arrotondato, mai vivo
            bev = max(bev, min(.0032, min(dims) * .16))
        bevd = 0.
        if bev and min(w, h, d) > bev * 2.6:
            sg = seg or (2 if bev >= .003 else 1)
            if s.hi: sg = max(sg, 3 if bev >= .004 else 2 if bev >= .002 else 1)   # smussi: 3 segmenti sui pezzi grandi, 2 sui medi
            if wood: sg = 1 if min(dims) < .008 else max(sg, 3 if (bev >= .0018 and min(dims) >= .02) else 2)
            bmesh.ops.bevel(tb, geom=tb.edges[:], offset=bev, segments=sg, affect='EDGES', profile=.5); bevd = bev
        wp = None
        if wood and bevd and cuts and dims[g] > .12:
            # v3: tagli trasversali fitti (circa ogni 3 cm) perche' gli spigoli possano avere sbrecciature lungo la tavola
            nc = min(s.cmax, int(dims[g] / CUT)); no = [0, 0, 0]; no[g] = 1
            for i in range(1, nc + 1):
                co = [0, 0, 0]; co[g] = -dims[g] / 2 + dims[g] * i / (nc + 1)
                bmesh.ops.bisect_plane(tb, geom=tb.verts[:] + tb.edges[:] + tb.faces[:], dist=1e-6, plane_co=co, plane_no=no)
        if warp and s.hi and dims[g] > .1:
            # tavola vera: suddivisa lungo la fibra, con un filo di imbarcamento e spigoli appena ondulati (sotto 0,8 mm)
            nc = min(6, int(dims[g] / .1)); no = [0, 0, 0]; no[g] = 1
            if not (wood and bevd):
                for i in range(1, nc + 1):
                    co = [0, 0, 0]; co[g] = -dims[g] / 2 + dims[g] * i / (nc + 1)
                    bmesh.ops.bisect_plane(tb, geom=tb.verts[:] + tb.edges[:] + tb.faces[:], dist=1e-6, plane_co=co, plane_no=no)
            th = dims.index(min(dims)); wa = [i for i in range(3) if i not in (g, th)]
            if wa and dims[th] < .05:
                wp = (th, wa[0], (.0003 + .0004 * rnd()) * (1 if rnd() > .5 else -1), .5 + rnd(), rnd() * PI, (rnd() - .5) * .0006, .00012 + .0002 * rnd(), 1 + 2 * rnd(), rnd() * 6)
        tb.normal_update()
        boxuv(tb, uvs(slot), g)
        if wood and bevd: chip_box(tb, dims, bevd, g, s.nb + x * 7.3 + y * 3.1 + z * 5.7)
        if wp:
            th, wa, bow, kk, ph, cup, ew, ff, ph2 = wp
            for v in tb.verts:
                tt = v.co[g] / dims[g] + .5; u = v.co[wa] / dims[wa]
                v.co[th] += bow * .6 * math.sin(PI * kk * tt + ph) + cup * (4 * u * u - .33)
                v.co[wa] += ew * 2 * u * math.sin(2 * PI * ff * tt + ph2)
        m = T(x, y, z) @ (rot if rot is not None else I4)
        s.merge(tb, slot, (M @ m) if M is not None else m, smooth=smooth)
    def planks(s, w, h, d, x, y, z, slot='MAIN', L=0, A=2, n=None, pw=.055, gap=.0008, bev=.0015, seg=None, M=None, rot=None):
        # scatola w,h,d fatta di tavole: fibra lungo l'asse L, affiancate lungo l'asse A, con piccole fughe
        dims = [w, h, d]; tot = dims[A]; n = n or max(2, int(round(tot / pw)))
        ws = [1 + (rnd() - .5) * .3 for _ in range(n)]; k = tot / sum(ws); pos = -tot / 2
        base = (M if M is not None else I4) @ T(x, y, z) @ (rot if rot is not None else I4)
        for q in ws:
            ww = q * k; dd = list(dims); dd[A] = ww - gap; c = [0, 0, 0]; c[A] = pos + ww / 2
            s.box(dd[0], dd[1], dd[2], c[0], c[1], c[2], slot, bev=bev, grain=L, M=base, seg=seg, warp=True); pos += ww
    def cyl(s, r1, r2, h, x, y, z, slot='MAIN', rot=None, seg=None, M=None):
        r = max(r1, r2)
        if s.hi and slot in WOOD and r1 == r2 and h > .012 and r >= .005:
            # v3: colonna/perno di legno con le teste arrotondate (niente spigolo vivo), lati in base al raggio
            c = min(.0022, r * .2, h * .12); pr = [(.0001, 0), (r - c, 0), (r, c), (r, h - c), (r - c, h), (.0001, h)]
            m = T(x, y, z) @ (rot if rot is not None else I4) @ T(0, -h / 2, 0)
            return s.lathe(pr, 0, 0, 0, slot, seg=nseg(r, slot), M=(M @ m) if M is not None else m, raw=True)
        if s.hi: seg = nseg(r, slot)
        else: seg = seg or (32 if r >= .0095 else 16)
        tb = newbm(); bmesh.ops.create_cone(tb, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
        bmesh.ops.transform(tb, matrix=R(-PI / 2, 'X'), verts=tb.verts); tb.normal_update(); cyluv(tb, uvs(slot), max(r1, r2))
        m = T(x, y, z) @ (rot if rot is not None else I4)
        s.merge(tb, slot, (M @ m) if M is not None else m)
    def lathe(s, prof, x, y, z, slot='VESSEL', seg=48, M=None, rip=None, hs=None, raw=False):
        # prof: punti (raggio, y). rip=(n, ampiezza): scanalature radiali. hs: numero di lati imposto nella versione hi
        if s.hi and seg > 8 and not raw:
            r0 = max(q[0] for q in prof)
            if r0 >= .012 and slot != 'BRASS': prof = rich(prof)
            seg = hs or nseg(r0, slot, hi=64 if r0 >= .05 else 40)   # v3: lati in base al raggio (errore di corda costante)
        tb = newbm(); L = tb.loops.layers.uv.verify(); rings = []; cl = [0]
        for i in range(1, len(prof)): cl.append(cl[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
        rm = max(p[0] for p in prof); sc = uvs(slot); ou, ov = rnd(), rnd()
        for (r, yy) in prof:
            ring = []
            for i in range(seg):
                an = 2 * PI * i / seg; rr = max(r, 2e-4)
                if rip and r > 1e-3: rr *= 1 + rip[1] * math.cos(rip[0] * an)
                ring.append(tb.verts.new((rr * math.cos(an), yy, -rr * math.sin(an))))
            rings.append(ring)
        for a in range(len(prof) - 1):
            for i in range(seg):
                j = (i + 1) % seg
                f = tb.faces.new((rings[a][i], rings[a][j], rings[a + 1][j], rings[a + 1][i]))
                for l, (ii, aa) in zip(f.loops, ((i, a), (i + 1, a), (i + 1, a + 1), (i, a + 1))):
                    l[L].uv = (ii / seg * 2 * PI * rm * sc + ou, cl[aa] * sc + ov)
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
        m = T(x, y, z); s.merge(tb, slot, (M @ m) if M is not None else m)
    def loft(s, secs, xs, slot='MAIN', M=None, gdir=None, swap=False, caps=True):
        # secs: poligoni chiusi di punti (z, y), uno per stazione xs; U lungo x, V lungo il perimetro (swap li scambia)
        tb = newbm(); L = tb.loops.layers.uv.verify(); sc = uvs(slot); n = len(secs[0])
        vs = [[tb.verts.new((x, p[1], p[0])) for p in sec] for sec, x in zip(secs, xs)]
        cl = [0]; p0 = secs[0]
        for i in range(1, n + 1): cl.append(cl[-1] + math.hypot(p0[i % n][0] - p0[i - 1][0], p0[i % n][1] - p0[i - 1][1]))
        ou, ov = rnd(), rnd()
        for k in range(len(secs) - 1):
            a, b = vs[k], vs[k + 1]; x0, x1 = xs[k], xs[k + 1]
            for i in range(n):
                j = (i + 1) % n; f = tb.faces.new((a[i], a[j], b[j], b[i]))
                for l, (xx, c) in zip(f.loops, ((x0, cl[i]), (x0, cl[i + 1]), (x1, cl[i + 1]), (x1, cl[i]))):
                    l[L].uv = (c * sc + ou, xx * sc + ov) if swap else (xx * sc + ou, c * sc + ov)
        if caps:
            gz, gy = gdir if gdir else (0, 1)
            for cap in (vs[0], vs[-1][::-1]):
                f = tb.faces.new(cap)
                for l in f.loops:
                    z, y = l.vert.co.z, l.vert.co.y
                    l[L].uv = ((z * gy - y * gz) * sc + ou, (z * gz + y * gy) * sc + ov)
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:]); bmesh.ops.triangulate(tb, faces=[f for f in tb.faces if len(f.verts) > 4])
        s.merge(tb, slot, M)
    def prism(s, poly, x0, x1, slot='MAIN', M=None, gdir=None, swap=False):
        s.loft([poly, poly], [x0, x1], slot, M, gdir, swap)
    def grid(s, fn, nu, nv, slot, M=None, su=.1, sv=.1):
        tb = newbm(); L = tb.loops.layers.uv.verify(); sc = uvs(slot); ou, ov = rnd(), rnd()
        vs = [[tb.verts.new(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv):
                f = tb.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
                for l, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[L].uv = (u / nu * su * sc + ou, v / nv * sv * sc + ov)
        tb.normal_update(); s.merge(tb, slot, M)
    def tube(s, pts, rad, slot, seg=8, M=None):
        # tubo lungo una spezzata; rad: funzione di t in 0..1 oppure numero. V lungo la lunghezza
        tb = newbm(); L = tb.loops.layers.uv.verify(); sc = uvs(slot); ou = rnd()
        pts = [Vector(q) for q in pts]; n = len(pts); rf = rad if callable(rad) else (lambda t: rad)
        tg = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
        nr = tg[0].cross(Vector((0, 0, 1)))
        if nr.length < .1: nr = tg[0].cross(Vector((1, 0, 0)))
        nr.normalize(); rings = []; cl = [0]
        for i in range(n):
            if i:
                cl.append(cl[-1] + (pts[i] - pts[i - 1]).length); nr = (nr - tg[i] * nr.dot(tg[i])).normalized()
            bn = tg[i].cross(nr); r = max(rf(i / (n - 1)), 1e-4)
            rings.append([tb.verts.new(pts[i] + (nr * math.cos(2 * PI * j / seg) + bn * math.sin(2 * PI * j / seg)) * r) for j in range(seg)])
        rm = max(rf(i / (n - 1)) for i in range(n))
        for i in range(n - 1):
            for j in range(seg):
                f = tb.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % seg], rings[i][(j + 1) % seg]))
                for l, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[L].uv = (jj / seg * 2 * PI * rm * sc + ou, cl[ii] * sc)
        for ring in (rings[0], rings[-1]):
            if len(ring) > 2: tb.faces.new(ring)
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:]); s.merge(tb, slot, M)
    def rail(s, pts, w, h, slot='MAIN', M=None, up=(0, 1, 0)):
        # listello a sezione rettangolare (w di lato, h lungo 'up') lungo una spezzata; V lungo la lunghezza
        tb = newbm(); L = tb.loops.layers.uv.verify(); sc = uvs(slot); ou, ov = rnd(), rnd(); up = Vector(up)
        pts = [Vector(q) for q in pts]; n = len(pts); rings = []; cl = [0]; pu = [0, w, w + h, 2 * w + h, 2 * w + 2 * h]
        for i in range(n):
            tg = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); sd = tg.cross(up).normalized(); u2 = sd.cross(tg).normalized()
            if i: cl.append(cl[-1] + (pts[i] - pts[i - 1]).length)
            rings.append([tb.verts.new(pts[i] + sd * a * w / 2 + u2 * b * h / 2) for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for i in range(n - 1):
            for j in range(4):
                f = tb.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % 4], rings[i][(j + 1) % 4]))
                for l, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[L].uv = (pu[jj] * sc + ou, cl[ii] * sc + ov)
        for ring in (rings[0], rings[-1]):
            f = tb.faces.new(ring)
            for l, q in zip(f.loops, ((0, 0), (w, 0), (w, h), (0, h))): l[L].uv = (q[0] * sc + ou, q[1] * sc + ov)
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:]); s.merge(tb, slot, M, smooth=False)
    def ball(s, c, r, slot, sc3=(1, 1, 1), rot=None, sub=2, M=None):
        from mathutils import Euler
        tb = newbm(); bmesh.ops.create_icosphere(tb, subdivisions=sub, radius=1.0); L = tb.loops.layers.uv.verify(); sc = uvs(slot); ou = rnd()
        m = T(*c) @ (Euler(rot, 'XYZ').to_matrix().to_4x4() if rot else I4) @ Matrix.Diagonal((r * sc3[0], r * sc3[1], r * sc3[2], 1))
        bmesh.ops.transform(tb, matrix=m, verts=tb.verts); bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
        for f in tb.faces:
            for l in f.loops: l[L].uv = ((l.vert.co.x + l.vert.co.z * .5) * sc + ou, l.vert.co.y * sc)
        s.merge(tb, slot, M)
    def blob(s, elems, slot, res=.002, tris=7000, M=None, smooth=8):
        # elems: (centro, raggio, scala xyz | None, rotazione euler | None, negativo)
        mb = bpy.data.metaballs.new('mb'); mb.resolution = res; mb.threshold = .6
        for e in elems:
            el = mb.elements.new(type='ELLIPSOID'); el.co = e[0]; el.radius = 2.0
            sc3 = e[2] if len(e) > 2 and e[2] else (1, 1, 1)
            el.size_x, el.size_y, el.size_z = [e[1] * q * KB for q in sc3]
            if len(e) > 3 and e[3]:
                from mathutils import Euler
                el.rotation = Euler(e[3], 'XYZ').to_quaternion()
            if len(e) > 4 and e[4]: el.use_negative = True
        ob = bpy.data.objects.new('mbo', mb); bpy.context.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob); bpy.data.metaballs.remove(mb)
        me.calc_loop_triangles(); nt = len(me.loop_triangles)
        o2 = bpy.data.objects.new('dec', me); bpy.context.collection.objects.link(o2)
        sm = o2.modifiers.new('s', 'SMOOTH'); sm.iterations = smooth; sm.factor = .6
        de = o2.modifiers.new('d', 'DECIMATE'); de.ratio = min(1.0, tris / max(nt, 1))
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me2 = bpy.data.meshes.new_from_object(o2.evaluated_get(dg))
        bpy.data.objects.remove(o2); bpy.data.meshes.remove(me)
        tb = newbm(); tb.from_mesh(me2); bpy.data.meshes.remove(me2); L = tb.loops.layers.uv.verify(); sc = uvs(slot)
        for f in tb.faces:
            for l in f.loops: l[L].uv = ((l.vert.co.x + l.vert.co.z * .5) * sc, l.vert.co.y * sc)
        s.merge(tb, slot, M)
        return s
    def export(s):
        if WEAR: wear_mask(s.bm, s.bm.loops.layers.float_color['Col'], dist=s.wdist, slots=s.slots)
        bmesh.ops.transform(s.bm, matrix=R(PI / 2, 'X'), verts=s.bm.verts)
        me = bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free()
        for n in s.slots: me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
        me.set_sharp_from_angle(angle=math.radians(50))
        ca = me.color_attributes['Col']; me.color_attributes.active_color = ca; me.color_attributes.render_color_index = me.color_attributes.find('Col')
        me.calc_loop_triangles(); nf = len(me.loop_triangles)
        ob = bpy.data.objects.new(s.name, me); bpy.context.collection.objects.link(ob)
        if s.wn:
            wm = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); wm.keep_sharp = True; wm.weight = 50
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        fp = os.path.join(OUT, s.name + '.glb')
        bpy.ops.export_scene.gltf(filepath=fp, export_format='GLB', use_selection=True, export_yup=True, export_apply=True,
                                  export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
        bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        print('%-26s %6d tri %7.1f KB  %s' % (s.name, nf, os.path.getsize(fp) / 1024, ','.join(s.slots)), flush=True)

# --- taratura dei metaball: raggio reale di una sfera nominale 1
def _calib():
    mb = bpy.data.metaballs.new('c'); mb.resolution = .05; mb.threshold = .6
    el = mb.elements.new(type='ELLIPSOID'); el.radius = 2.0; el.size_x = el.size_y = el.size_z = 1.0
    ob = bpy.data.objects.new('c', mb); bpy.context.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    r = max(v.co.length for v in me.vertices); bpy.data.objects.remove(ob); bpy.data.metaballs.remove(mb); bpy.data.meshes.remove(me)
    return r
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
KB = 1.0 / _calib()

# ================= STRUTTURE =================
def shelf():
    if not want('mensola'): return
    p = Piece('mensola'); p.planks(1.9, .035, .8, 0, -.0175, 0, 'SHELF', L=0, A=2, n=4, bev=.003, seg=2)
    p.box(1.9, .02, .022, 0, -.046, .384, 'SHELF', grain=0)
    for z in (-.25, .1): p.box(1.86, .016, .05, 0, -.043, z, 'SHELF', grain=0, bev=.002, cuts=False)   # sotto la mensola: niente tagli
    br = [(-.4, -.035), (.16, -.035), (.16, -.062), (.148, -.074)]
    for i in range(15):
        t = i / 14; br.append((.135 - .445 * t, -.082 - .258 * t ** 1.55 + .012 * math.sin(2 * PI * t)))
    br += [(-.31, -.34), (-.4, -.34)]
    for sx in (-.7, .7):
        p.prism(br, sx - .018, sx + .018, 'SHELF')
        for (y, z) in ((-.078, .03), (-.165, -.27)): p.cyl(.0055, .0055, .046, sx, y, z, 'SHELF', rot=R(PI / 2, 'Z'), seg=16)   # spine a vista
    p.export()

def cornice():
    if not want('cornice'): return
    p = Piece('cornice'); p.cmax = 12; ty = 1.04
    p.planks(1.94, .03, .82, 0, ty + .015, 0, 'SHELF', L=0, A=2, n=4, bev=.003, seg=2)
    for sx in (-1, 1):
        p.box(.035, ty, .035, sx * .95, ty / 2, -.38, 'SHELF', bev=.004); p.box(.028, ty, .028, sx * .95, ty / 2, .38, 'SHELF', bev=.004)
    n = 96; pts = [(-.97, 0), (.97, 0)]
    for i in range(n + 1):
        x = .97 - 1.94 * i / n; pts.append((x, -.075 - .045 * abs(math.sin(3 * PI * i / n)) ** .7))
    p.prism(pts, -.01, .01, 'SHELF', M=T(0, ty, .4) @ R(-PI / 2, 'Y'), gdir=(1, 0))
    med = [(.0001, .0045), (.006, .0045), (.009, .003), (.013, .003), (.016, .0052), (.024, .0052), (.027, .004), (.03, .003), (.03, 0)]
    for x in (-.647, 0, .647): p.lathe(med, 0, 0, 0, 'BRASS', seg=32, M=T(x, ty - .04, .41) @ R(PI / 2, 'X'))
    p.export()

def teca():
    if not want('teca'): return
    p = Piece('teca'); p.cmax = 10; ty = 1.04
    p.planks(1.94, .03, .82, 0, ty + .015, 0, 'SHELF', L=0, A=2, n=4, bev=.003, seg=2)
    for sx in (-1, 1):
        p.planks(.02, ty, .82, sx * .96, ty / 2, 0, 'SHELF', L=1, A=2, n=5); p.box(.04, ty, .03, sx * .95, ty / 2, .4, 'SHELF', bev=.004)
    p.box(1.94, .04, .03, 0, ty - .02, .4, 'SHELF', grain=0); p.box(1.86, .02, .02, 0, .01, .4, 'SHELF', grain=0)
    p.box(1.86, ty - .06, .003, 0, (ty - .04) / 2 + .01, .4, 'GLASS', bev=0)
    p.export()

# ================= FRONTALI =================
FR = {'issha': (.62, [(0, .3)], True, .07, .3), 'sansha': (1.1, [(-.335, .24), (0, .24), (.335, .24)], True, .07, .3),
      'scala': (.7, [(0, .2)], True, .1, .28), 'moderno': (.84, [(0, .68)], False, .04, .36),
      'gosha': (1.5, [(-.56, .2), (-.28, .2), (0, .2), (.28, .2), (.56, .2)], True, .07, .3)}
KASUGA_TOP = .51; KASUGA_Z = .12   # v4: sommita' delle pareti nella struttura classica (Y0 + H) e asse z dei pilastrini della tettoia kasuga
ANTE = {'gosha': 1.66}   # angolo di apertura delle ante (rad); gli altri frontali 1.83
KNOB = [(.0001, .011), (.003, .0105), (.0052, .008), (.0058, .0055), (.004, .003), (.0035, .0015), (.0065, .001), (.007, 0)]

STUD = [(.0001, .0021), (.0019, .0017), (.003, .0006), (.0033, 0)]

def leaf(p, hx, yc, lw, oh, d, ang=1.83):
    M = T(hx, yc, ZF + .006) @ R(-d * ang, 'Y'); k = -d  # l'anta si estende verso -d dal cardine
    hh = oh - .008
    for sx in (.007, lw - .007): p.box(.014, hh, .012, k * sx, 0, 0, M=M, bev=.002, grain=1)
    for sy in (-hh / 2 + .007, 0, hh / 2 - .007): p.box(lw - .028, .014, .012, k * lw / 2, sy, 0, M=M, grain=0, bev=.002)
    p.planks(lw - .026, hh - .026, .005, k * lw / 2, 0, 0, M=M, L=1, A=0, n=2 if lw > .07 else 1, bev=.001, gap=.0006)
    for sy in (-hh * .32, hh * .32):
        p.box(.03, .012, .015, k * .014, sy, 0, 'BRASS', M=M, bev=.001)
        # v3: cerniera a tre nocche con il perno che spunta, e chiodini sulla bandella (davanti e dietro);
        # lo stato del generatore casuale e' salvato e ripristinato, cosi' le tinte delle tavole restano quelle di prima
        rs = random.getstate()
        for q in (-1, 0, 1): p.cyl(.004, .004, .0052, 0, sy + q * .006, .0, 'BRASS', M=M)
        p.cyl(.0016, .0016, .0215, 0, sy, .0, 'BRASS', M=M, seg=8)
        for sg in (-1, 1):
            for nx in (.019, .026): p.lathe(STUD, 0, 0, 0, 'BRASS', seg=6, M=M @ T(k * nx, sy, sg * .0075) @ R(sg * PI / 2, 'X') @ Matrix.Diagonal((.55, .55, .55, 1)))
        random.setstate(rs); rnd(); rnd()   # come il vecchio perno unico (2 estrazioni per le UV)
    for sg in (-1, 1):
        p.lathe(KNOB, 0, 0, 0, 'BRASS', seg=16, M=M @ T(k * (lw - .014), 0, sg * .006) @ R(sg * PI / 2, 'X'))
        for sx in (.007, lw - .007):    # borchie agli angoli del telaio
            for sy in (-hh / 2 + .007, hh / 2 - .007): p.lathe(STUD, 0, 0, 0, 'BRASS', seg=6, M=M @ T(k * sx, sy, sg * .006) @ R(sg * PI / 2, 'X'))

def front(shape, var):
    name = 'fronte_%s_%s' % (shape, var)
    if not want(name): return
    Wd, ops, doors, yb, oh = FR[shape]; H = .6 if var == 't' else .46; Y0 = .17 if var == 'r' else .05; TOP = Y0 + H; oh += H - .46
    p = Piece(name)
    p.box(Wd + .1, .023, D + .06, 0, .0185, ZC, bev=.004, grain=0); p.box(Wd + .06, .02, D + .03, 0, .04, ZC, grain=0)
    for fx in ([-1, 0, 1] if Wd > .9 else [-1, 1]): p.box(.034, .0085, D + .05, fx * (Wd / 2 + .018), .00425, ZC, grain=2, bev=.002)   # piedini a traversa
    if var == 'r':
        nx = 5 if Wd > 1.3 else 4 if Wd > .9 else 3
        for a in range(nx):
            for sz in (-1, 1): p.cyl(.017, .017, Y0 - .05, (a / (nx - 1) - .5) * (Wd - .06), (Y0 + .05) / 2, ZC + sz * (D / 2 - .03), seg=24)
        for sz in (-1, 1): p.box(Wd - .02, .016, .014, 0, .05 + (Y0 - .05) * .5, ZC + sz * (D / 2 - .03), grain=0, bev=.002)
        for sx in (-1, 1): p.box(.014, .016, D - .06, sx * (Wd / 2 - .03), .05 + (Y0 - .05) * .5 - .017, ZC, grain=2, bev=.002)
    p.box(Wd, yb, D, 0, Y0 + yb / 2, ZC, grain=0)
    p.planks(Wd + .04, .012, D + .03, 0, Y0 + yb - .006, ZC, L=0, A=2, n=5, bev=.002)
    fy = Y0 + yb; wh = H - yb
    for sx in (-1, 1):
        for z in (ZF - .016, ZC - D / 2 + .016): p.cyl(.016, .016, wh, sx * (Wd / 2 - .016), fy + wh / 2, z, seg=32)
        p.planks(.012, wh - .024, D - .03, sx * (Wd / 2 - .014), fy + (wh - .024) / 2, ZC, L=2, A=1, pw=.058)
    p.box(Wd - .03, wh, .01, 0, fy + wh / 2, ZC - D / 2 + .012, 'INNER', bev=0, grain=1)
    p.box(Wd + .03, .024, D + .03, 0, TOP - .012, ZC, grain=0, bev=.004)
    hT = H - yb - oh; yc = fy + oh / 2
    p.planks(Wd - .03, hT, .012, 0, fy + oh + hT / 2, ZF - .012, L=0, A=1, n=2 if hT > .07 else 1)
    for sx in (-1, 1):   # cunei a vista dell'incastro dell'architrave
        p.box(.007, .013, .012, sx * (Wd / 2 - .016), fy + oh + .011, ZF + .008, bev=.0015, grain=2)
    p.box(Wd + .01, .022, .026, 0, fy + oh + .011, ZF - .008, grain=0); p.box(Wd + .01, .014, .026, 0, fy + .007, ZF - .008, grain=0)
    def panel(x0, x1):
        if x1 - x0 > .004: p.planks(x1 - x0, oh, .012, (x0 + x1) / 2, yc, ZF - .012, L=1, A=0, n=max(1, int(round((x1 - x0) / .048))))
    x = -Wd / 2 + .016
    for (ox, ow) in ops:
        panel(x, ox - ow / 2); x = ox + ow / 2
        if doors or shape == 'moderno':
            for sx in (-1, 1): p.cyl(.011, .011, oh, ox + sx * (ow / 2 + .006), yc, ZF - .01, seg=24)
    panel(x, Wd / 2 - .016)
    if doors:
        for (ox, ow) in ops:
            for d in (-1, 1): leaf(p, ox + d * ow / 2, yc, ow / 2 - .003, oh, -d, ANTE.get(shape, 1.83))
    if shape == 'scala':
        py = fy; p.planks(Wd + .16, .022, .13, 0, py - .011, ZF + .065, L=0, A=2, n=3, bev=.002)
        for sx in (-1, 1):
            for px in (Wd / 2 + .06, .0): p.cyl(.012, .012, py - .05 - .022, sx * px if px else 0, (py - .022 + .05) / 2, ZF + .1, seg=24)
        rx = Wd / 2 + .065; rz = ZF + .12
        gib = [(.0001, -.002), (.0085, -.002), (.0092, 0), (.0092, .003), (.007, .0045), (.0052, .007), (.0052, .009), (.0072, .011), (.0086, .015),
               (.0084, .019), (.0066, .0235), (.004, .027), (.0018, .0305), (.0001, .033)]
        for sx in (-1, 1):
            for px in (rx, .115):
                p.cyl(.007, .007, .08, sx * px, py + .04, rz, seg=16); p.lathe(gib, sx * px, py + .08, rz, 'BRASS', seg=24)
            p.cyl(.007, .007, .08, sx * rx, py + .04, ZF + .012, seg=16)
            for ry in (.03, .066):
                p.box(rx - .115, .008, .008, sx * (rx + .115) / 2, py + ry, rz, grain=0, bev=.0015); p.box(.008, .008, .11, sx * rx, py + ry, ZF + .066, bev=.0015)
        for i in range(3):
            sh = py * (3 - i) / 4; p.box(.2, .012, .034, 0, sh - .006, ZF + .13 + .015 + i * .03, grain=0, bev=.002)
        for sx in (-1, 1):
            p.prism([(ZF + .13, 0), (ZF + .13, py - .012), (ZF + .135, py - .012), (ZF + .225, py * .2), (ZF + .225, 0)], sx * .1 - .006, sx * .1 + .006,
                    gdir=(.76, -.65))
    if shape == 'moderno':
        for sx in (-1, 1):
            for i in range(5): p.box(.008, oh, .012, sx * (.33 - i * .024), yc, ZF - .004, bev=.0015)
    p.export()

# ================= TETTI =================
def mkpt(a, L, c):
    ca, sa = math.cos(a), math.sin(a)
    def pt(s, off=0.):  # punto (z, y) a distanza s dal colmo lungo la falda, spostato di off verso l'interno
        return (s * ca - off * sa, -s * sa - c * math.sin(PI * min(max(s, 0), L) / L) - off * ca)
    return pt
def lin(a, b, n): return [a + (b - a) * i / (n - 1) for i in range(n)]

def intradosso(bvh, x, z, ymin=-.02):
    # v4: quota della superficie piu' bassa del tetto sopra y = ymin nel punto (x, z), None se non c'e' tetto
    o = Vector((x, 1.5, z)); yb = None
    for _ in range(80):
        h = bvh.ray_cast(o, Vector((0, -1, 0)), 3.)
        if h[0] is None or h[0].y < ymin: break
        yb = h[0].y; o = h[0] - Vector((0, 1e-4, 0))
    return yb

def spike(tb, L, base, d, ln, w, sc, out=(0, 1, 0)):
    # stelo: lama a V (2 triangoli) con la costa verso l'esterno
    d = Vector(d).normalized(); base = Vector(base); o = Vector(out); o = (o - d * o.dot(d)).normalized(); sd = d.cross(o); u0 = rnd()
    vs = [tb.verts.new(base - sd * w * .5), tb.verts.new(base + o * w * .16), tb.verts.new(base + sd * w * .5), tb.verts.new(base + d * ln + o * w * .1)]
    uv = [(u0, 0), (u0 + w * sc, 0), (u0 + 2 * w * sc, 0), (u0 + w * sc, ln * sc)]
    for (i, j) in ((0, 1), (1, 2)):
        f = tb.faces.new((vs[i], vs[j], vs[3]))
        if f.normal.dot(o) < 0 or True: f.normal_update()
        if f.normal.dot(o) < 0: f.normal_flip()
        for l in f.loops: l[L].uv = uv[vs.index(l.vert)]

def thatch(p, a, L, t, c, RW, Mk):
    # falda di paglia: corsi sovrapposti a dente di sega, gronda spessa tagliata netta, fianchi arrotondati, frangia di steli
    pt = mkpt(a, L, c); ca, sa = math.cos(a), math.sin(a); e = .022; nc = 5; r = .032; sb = .078 / ca + .012; ta = sa / ca
    def sec(dl, js):
        te = t - dl; P = [pt(dl * ta, dl), pt(sb + js[0] + .003, dl), pt(sb + js[0] + .004, dl + e * .5)]
        bd = [sb + js[0]] + [sb + (L - sb) * k / nc + js[k] for k in range(1, nc)] + [L]
        for k in range(nc):
            b0, b1 = bd[k], bd[k + 1]
            P += [pt(b0, dl + e), pt(b0 * .6 + b1 * .4, dl + e * .5), pt(b1 + (.003 if k < nc - 1 else 0), dl)]
            if k < nc - 1: P.append(pt(b1 + .004, dl + e * .5))
        # v3: faccia di taglio a fasci (tre gradini irregolari) invece di un piano unico
        jj = [.0025 * vnoise(cx[0] * 23 + q * 3.7, q, 0, p.nb) for q in range(3)]
        P += [pt(L - .008, dl + te * .36), pt(L - .011 - jj[0], dl + te * .38), pt(L - .009 - jj[1], dl + te * .55), pt(L - .013 - jj[1], dl + te * .58),
              pt(L - .012 - jj[2], dl + te * .74), pt(L - .02, t - .014), pt(L - .032, t)]
        P += [pt(L * .66, t), pt(L * .33, t), pt(t * ta, t)]
        return P, bd
    xs = []; secs = []; bds = []; hw = RW / 2 - r; ni = max(8, int(round(2 * hw / .036))); cx = [0.]
    js = [0.0] * nc; dw = [.003]
    def step():
        for k in range(nc): js[k] = max(-.005, min(.005, js[k] + (rnd() - .5) * .005))
    for q in (90, 60, 30):
        an = math.radians(q); step(); xs.append(-hw - r * math.sin(an)); s_, b_ = sec(r * (1 - math.cos(an)), js); secs.append(s_); bds.append(b_)
    for i in range(ni + 1):
        step(); dw[0] = max(0, min(.007, dw[0] + (rnd() - .5) * .005)); xs.append(-hw + 2 * hw * i / ni); cx[0] = xs[-1]; s_, b_ = sec(dw[0], js); secs.append(s_); bds.append(b_)
    for q in (30, 60, 90):
        an = math.radians(q); step(); xs.append(hw + r * math.sin(an)); s_, b_ = sec(r * (1 - math.cos(an)), js); secs.append(s_); bds.append(b_)
    p.loft(secs, xs, 'ROOF', M=Mk, gdir=(ca, -sa))
    # frangia: steli che sporgono dalla gronda, dai corsi e dai fianchi
    tb = newbm(); Lu = tb.loops.layers.uv.verify(); sc = uvs('ROOF')
    def P3(x, s, off): z, y = pt(s, off); return (x, y, z)
    def dr(b, jx=0.): return (jx, -math.sin(a + b), math.cos(a + b))
    nrm = (0, ca, sa)
    fd = min(1., 1.2 / RW)   # sui tetti larghi la frangia e' un po' meno fitta per restare nel peso
    for i in range(int(fd * RW / .0048)):   # dalla faccia di gronda
        x = (rnd() - .5) * (RW - .05); off = .003 + rnd() * t * .85
        spike(tb, Lu, P3(x, L - .012 - off / t * .022, off), dr(rnd() * .45 - .05, (rnd() - .5) * .4), .014 + rnd() * .02, .0028 + rnd() * .0022, sc, (0, ca - .6, sa + .5))
    for k in range(0, nc):            # dal bordo di ogni corso
        for i in range(int(fd * RW / .012)):
            x = (rnd() - .5) * (RW - .07); j = min(range(len(xs)), key=lambda q: abs(xs[q] - x))
            spike(tb, Lu, P3(x, bds[j][k] - .008, .005 + rnd() * .012), dr(-.04 + rnd() * .16, (rnd() - .5) * .35), .014 + rnd() * .016, .0028 + rnd() * .0022, sc, nrm)
    for sx in (-1, 1):                # dai fianchi
        for i in range(int(L / .008)):
            s = .13 + rnd() * (L - .15); off = r + .004 + rnd() * (t - r) * .7
            spike(tb, Lu, P3(sx * (RW / 2 - .008), s, off), (sx, -.5 - rnd() * .5, (rnd() - .5) * .5), .014 + rnd() * .014, .003 + rnd() * .002, sc, (sx * .3, ca, sa))
    tb.normal_update(); p.merge(tb, 'ROOF', Mk)

def roof(shape, fshape):
    name = 'tetto_%s_%s' % (shape, fshape)
    if not want(name): return
    Wd = FR[fshape][0]; p = Piece(name)
    if shape == 'piano':
        M = T(0, .04, ZC + .03) @ R(.07, 'X')
        p.box(Wd + .28, .03, D + .26, 0, 0, 0, 'ROOF', M=M, bev=.004, grain=2)
        p.box(Wd + .3, .012, .02, 0, -.005, (D + .26) / 2 + .008, 'MAIN', M=M, grain=0, bev=.002)
        for sx in (-1, 1): p.box(.014, .034, D + .27, sx * (Wd + .28 + .014) / 2, 0, .002, 'MAIN', M=M, grain=2, bev=.002)
        # v4: il tavolato d'appoggio copre tutto il cappello delle pareti (prima era 5 cm meno profondo e lasciava luce davanti e ai lati)
        p.planks(Wd + .14, .03, D + .04, 0, .012, ZC, 'MAIN', L=0, A=2, n=3)
        for i in range(7): p.box(.014, .02, D + .2, (i / 6 - .5) * (Wd + .1), -.024, 0, 'MAIN', M=M, bev=.002)
        # v4: fianchi chiusi: tavola sagomata tra il tavolato e l'intradosso inclinato della copertura
        from mathutils.bvhtree import BVHTree
        bvh = BVHTree.FromBMesh(p.bm); zs = lin(ZC - (D + .04) / 2 + .004, ZC + (D + .04) / 2 - .004, 13)
        for sx in (-1, 1):
            xc = sx * ((Wd + .14) / 2 - .008)
            top = [min(intradosso(bvh, xc + dx, z, ymin=.028) or 9 for dx in (-.006, .006)) + .003 for z in zs]
            p.prism([(zs[0] - ZC, .02), (zs[-1] - ZC, .02)] + [(z - ZC, y) for z, y in zip(zs[::-1], top[::-1])], xc - .006, xc + .006, 'MAIN', M=T(0, 0, ZC), gdir=(1, 0))
        p.export(); return
    if shape == 'irimoya': return irimoya(p, Wd)
    P = {'shinmei': dict(a=.7, t=.032, ov=.12, ff=1, c=0, orn=1), 'nagare': dict(a=.49, t=.036, ov=.1, ff=1.5, c=.022),
         'kirizuma': dict(a=.66, t=.06, ov=.1, ff=1, c=0), 'kayabuki': dict(a=.82, t=.1, ov=.07, ff=1, c=-.012),
         'kasuga': dict(a=.45 if Wd > .9 else .62, t=.032, ov=.1, ff=1, c=.014, orn=1, turn=1),
         'taisha': dict(a=math.atan(min(.93, .31 / (Wd / 2))), t=.055, ov=.13, ff=1, c=.02, orn=1, turn=1, big=1)}[shape]
    turn = P.get('turn'); ln = D if turn else Wd; span = Wd if turn else D; big = P.get('big')
    RW = ln + (.2 if big else .14 if turn else .26); zr = (-.378 + RW / 2) if big else (-.39 + RW / 2) if turn else ZC; off = zr - ZC
    Mr = T(0, 0, zr) @ (R(PI / 2, 'Y') if turn else I4)
    a = P['a']; t = P['t']; rise = span / 2 * math.tan(a); ry = rise + t / math.cos(a); L = (span / 2 + P['ov']) / math.cos(a)
    ca, sa = math.cos(a), math.sin(a)
    for k, Lk in ((0, L * P['ff']), (1, L)):
        Mk = Mr @ (R(PI, 'Y') if k else I4) @ T(0, ry, 0); cc = P['c'] * (1 if not k else .6)
        if shape == 'kayabuki':
            thatch(p, a, Lk, t, cc, RW, Mk); continue
        pt = mkpt(a, Lk, cc); n = 18 if cc else 6; st = .018
        poly = [pt(s) for s in lin(0, Lk, n + 1)] + [pt(Lk, t * .5), pt(Lk - st, t * .5)] + [pt(s, t) for s in lin(Lk - st, t * sa / ca, n + 1)]
        if p.hi:   # falda suddivisa, con un filo di irregolarita' in superficie e la linea di gronda non perfettamente dritta
            n2 = 18 if cc else 10; xs = lin(-RW / 2, RW / 2, max(6, int(RW / .04) + 1)); f1, f2, f3 = 5 + 4 * rnd(), 9 + 6 * rnd(), 8 + 6 * rnd(); q1, q2, q3 = rnd() * 6, rnd() * 6, rnd() * 6
            def eave(x, le0):
                # v3: gronda a strati (come le scandole sovrapposte): tre lamine con una piccola fuga, la seconda e la terza
                # rientrano di poco e in modo irregolare lungo il colmo
                q = []; nl = 3; sd = p.nb + k * 13.7
                for i in range(nl):
                    y0 = t * .5 * i / nl; y1 = t * .5 * (i + 1) / nl
                    le = le0 - (0 if i == 0 else .001 + .0026 * vnoise(x * 17 + i * 5.3, i * 1.7, 0, sd))
                    if i: q.append(pt(le, y0 + .0003))
                    q += [pt(le, y1 - .0006), pt(le - .0016, y1)]
                return q
            def sec(x):
                wn = 1 - (2 * x / RW) ** 6; e = .0008 * wn * (math.sin(x * f3 + q3) + .5 * math.sin(x * f3 * 2.7 + q1)) / 1.5
                def o(s): return -.0006 * wn * math.sin(x * f1 + q1 + s * 7) * math.sin(x * f2 + q2 - s * 4)
                return [pt(s, o(s)) for s in lin(0, Lk + e, n2 + 1)] + eave(x, Lk + e) + [pt(Lk + e - st, t * .5)] + [pt(s, t) for s in lin(Lk + e - st, t * sa / ca, n2 + 1)]
            p.loft([sec(x) for x in xs], xs, 'ROOF', M=Mk)
        else: p.prism(poly, -RW / 2, RW / 2, 'ROOF', M=Mk)
        p.box(RW - .03, .01, .014, 0, -t * .5 - .005, Lk - st * .5 + .001, 'MAIN', M=Mk @ R(a, 'X'), grain=0, bev=.0015)
        # tavole di bordo (hafu), piu' alte al colmo
        band = [pt(s, -.006) for s in lin(-.006 * sa / ca, Lk + .004, n + 1)] + [pt(s, (.078 if big else .052) - .016 * s / Lk) for s in lin(Lk + .004, .05 * sa / ca, n + 1)]
        for sx in (-1, 1): p.prism(band, sx * (RW / 2 + .003) - .007, sx * (RW / 2 + .003) + .007, 'MAIN', M=Mk, gdir=(ca, -sa))
        # travetti
        s0 = (span / 2 - .02) / ca; s1 = Lk - st - .006; nr = max(3, int(RW / .058))
        for i in range(nr + 1):
            x = (i / nr - .5) * (RW - .05)
            if cc:
                rb = [pt(s, t + .0005) for s in lin(s0, s1, 6)] + [pt(s, t + .0145) for s in lin(s1, s0, 6)]
                p.prism(rb, x - .006, x + .006, 'MAIN', M=Mk, gdir=(ca, -sa))
            else: p.box(.012, .014, s1 - s0, x, -t - .0072, (s0 + s1) / 2, 'MAIN', M=Mk @ R(a, 'X'), bev=.0015)
    tri = [(-span / 2, 0), (span / 2, 0), (0, rise)]
    if shape == 'kayabuki':
        # v4: la paglia e' spessa e bombata: il timpano segue l'intradosso vero (misurato sulla geometria) invece del triangolo
        # teorico, cosi' tra timpano e paglia non resta una fessura di 3-4 cm lungo le falde
        from mathutils.bvhtree import BVHTree
        bvh = BVHTree.FromBMesh(p.bm); zs = lin(-span / 2, span / 2, 41)
        def tim(x0):
            q = [min(intradosso(bvh, x0 + dx, zr + z) for dx in (.001, .01, .019)) + .004 for z in zs]
            return [(-span / 2, 0), (span / 2, 0)] + [(z, y) for z, y in zip(zs[::-1], q[::-1])]
    gg = [(0, -.05), (.012, -.036), (.03, -.022), (.034, -.004), (.02, .012), (0, .02), (-.02, .012), (-.034, -.004), (-.03, -.022), (-.012, -.036)]
    for sx in (-1, 1):
        x0 = off + (ln / 2 - .02 if sx > 0 else -ln / 2); p.prism(tim(x0) if shape == 'kayabuki' else tri, x0, x0 + .02, 'MAIN', M=Mr, gdir=(1, 0))
        if shape != 'kayabuki':
            p.prism([(z, y + ry - .058) for (z, y) in gg], sx * (RW / 2 + .012) - .005, sx * (RW / 2 + .012) + .005, 'MAIN', M=Mr)
    top_y = ry
    if shape == 'kayabuki':
        wz = .078; ta = sa / ca
        def ark(w, up, th):
            zs = lin(-w, w, 15); inn = [(z, -math.sqrt(z * z * ta * ta + .004 ** 2) + .004 + up) for z in zs]
            return [(z, y + th) for (z, y) in inn] + inn[::-1]
        Mt = Mr @ T(0, top_y, 0)
        p.prism(ark(wz, .003, .011), -RW * .5 - .004, RW * .5 + .004, 'BARK', M=Mt)
        p.prism(ark(wz * .62, .014, .008), -RW * .5 - .001, RW * .5 + .001, 'BARK', M=Mt)
        # canne di bambu' con nodi
        bl = RW * 1.02; nn = max(5, int(bl / .11)); prof = [(.0001, -bl / 2), (.0098, -bl / 2 + .0005)]
        for i in range(1, nn):
            y = -bl / 2 + bl * i / nn + (rnd() - .5) * .02; prof += [(.0098, y - .004), (.0112, y), (.0098, y + .004)]
        prof += [(.0098, bl / 2 - .0005), (.0001, bl / 2)]
        for e in (-1, 1):
            z = e * (wz - .014); y = -abs(z) * ta + .003 + .011 + .0098
            p.lathe(prof, 0, 0, 0, 'BAMBOO', seg=14, hs=18, M=Mt @ T(0, y, z) @ R(PI / 2, 'Z') @ R(rnd() * 6, 'Y'))
            z = e * .026; y = -abs(z) * ta + .014 + .008 + .0105
            p.lathe(prof, 0, 0, 0, 'BAMBOO', seg=14, hs=18, M=Mt @ T(0, y, z) @ R(-PI / 2, 'Z') @ R(rnd() * 6, 'Y'))
        # cavalletti incrociati a cavallo del colmo
        nk = max(4, int(round(RW / .2)) + 1)
        for j in range(nk):
            for k in (0, 1):
                Mc = Mt @ T((j / (nk - 1) - .5) * RW * .84 + (.0125 if k else -.0125), 0, 0) @ (R(PI, 'Y') if k else I4) @ R(a, 'X')
                p.box(.024, .02, .135, 0, .0445, .045, 'MAIN', M=Mc, bev=.003, seg=1)
    else:
        p.box(RW + .03, .022, .075, 0, top_y + .006, 0, 'MAIN', M=Mr, grain=0, bev=.004)
        if not P.get('orn'): p.box(RW + .0, .02, .045, 0, top_y + .026, 0, 'MAIN', M=Mr, grain=0, bev=.004)
    if P.get('orn'):
        n = 3 if big else 9 if RW > 1.6 else 7 if RW > 1.2 else 5 if RW > .7 else 3
        kq = .3 if big else .74; Sg = Matrix.Diagonal((1.25, 1.12, 1.25, 1)) if big else I4
        log = [(.0166, -.076), (.0192, -.04), (.0204, 0), (.0192, .04), (.0166, .076)]
        cap = [(.0001, .0925), (.006, .0925), (.008, .0905), (.014, .0905), (.0172, .0885), (.0184, .086), (.0184, .073), (.0172, .0725)]
        for i in range(n):
            Mg = Mr @ T((i / (n - 1) - .5) * RW * kq, top_y + (.043 if big else .038), 0) @ R(PI / 2, 'X') @ Sg
            p.lathe(log, 0, 0, 0, 'MAIN', seg=24, M=Mg)
            for e in (-1, 1): p.lathe([(r, e * y) for (r, y) in cap], 0, 0, 0, 'BRASS', seg=24, M=Mg)
        cl, cc2 = (.34, -.04) if turn else (.44, -.07); h = .034; th = .01
        if big: h = .046; th = .013; cl = .112 / sa + .15; cc2 = .15 - cl / 2   # chigi grandi: circa 0.10 sopra il colmo
        z0 = cc2 - cl / 2; z1 = cc2 + cl / 2; ct = h / math.tan(a); hh = h / 2 + .0015
        for sx in (-1, 1):
            for k in (0, 1):
                Mc = Mr @ T(sx * (RW / 2 - (.115 if big else .05)) + (th + .003 if k else -th - .003), top_y + .008, 0) @ (R(PI, 'Y') if k else I4) @ R(a, 'X')
                p.prism([(z1, -h / 2), (z1, h / 2), (z0 + ct, h / 2), (z0, -h / 2)], -th, th, 'MAIN', M=Mc, gdir=(1, 0))
                zb = z0 + ct + .024; zt = z0 - .003
                p.prism([(zb, -hh), (zb, hh), (zt + 2 * hh / math.tan(a), hh), (zt, -hh)], -th - .0015, th + .0015, 'BRASS', M=Mc)
    if shape == 'kayabuki':
        # v4: trave di banchina (keta) davanti e dietro, sopra il cappello delle pareti, alta fino all'intradosso della paglia:
        # chiude la luce di ~4 cm tra pareti e gronda
        from mathutils.bvhtree import BVHTree
        bvh = BVHTree.FromBMesh(p.bm)
        for e in (-1, 1):
            zi = ZC + e * (D / 2 - .005); zo = ZC + e * (D / 2 + .021)   # sporge 6 mm oltre il cappello delle pareti
            yt = max(intradosso(bvh, x, z) for x in lin(-ln / 2, ln / 2, 25) for z in (zi, (zi + zo) / 2)) + .004
            p.box(ln + .012, yt, abs(zo - zi), 0, yt / 2, (zi + zo) / 2, 'MAIN', grain=0, bev=.003)
    if shape == 'kasuga':
        Lc = .22; pt = mkpt(.35, Lc, .008); tc = .022; Mc = T(0, -.02, ZF - .005)
        poly = [pt(s) for s in lin(0, Lc, 13)] + [pt(Lc, tc * .5), pt(Lc - .014, tc * .5)] + [pt(s, tc) for s in lin(Lc - .014, 0, 13)]
        p.prism(poly, -Wd * .36, Wd * .36, 'ROOF', M=Mc)
        band = [pt(s, -.004) for s in lin(0, Lc + .003, 13)] + [pt(s, .03) for s in lin(Lc + .003, 0, 13)]
        for sx in (-1, 1):
            p.prism(band, sx * (Wd * .36 + .003) - .006, sx * (Wd * .36 + .003) + .006, 'MAIN', M=Mc, gdir=(.94, -.34))
            rb = [pt(s, tc + .0005) for s in lin(.0, Lc - .02, 6)] + [pt(s, tc + .0145) for s in lin(Lc - .02, .0, 6)]
            p.prism(rb, sx * Wd * .33 - .007, sx * Wd * .33 + .007, 'MAIN', M=Mc, gdir=(.94, -.34))
            p.prism(rb, sx * Wd * .11 - .006, sx * Wd * .11 + .006, 'MAIN', M=Mc, gdir=(.94, -.34))
        # v4: la tettoia (kohai) non e' piu' sospesa: due pilastrini sotto i travetti esterni, con la traversa
        # (kashiranuki) che porta i travetti; i pilastrini scendono fino alla mensola per la struttura classica
        # (sommita' delle pareti a KASUGA_TOP sopra la mensola). Per «slanciata» e «rialzata» il gioco aggiunge il tratto
        # mancante sotto (vedi nota nel rapporto v4). Asse dei pilastrini: z = KASUGA_Z davanti al corpo, fuori da
        # gradini, balaustra e ballatoio della facciata «scala».
        from mathutils.bvhtree import BVHTree
        bvh = BVHTree.FromBMesh(p.bm); xp = Wd * .33; zp = KASUGA_Z; ps = .022
        def basso(x, z):
            h = bvh.ray_cast(Vector((x, -.4, z)), Vector((0, 1, 0)), 1.); return h[0].y
        yr = min(basso(sx * xp + dx, zp + dz) for sx in (-1, 1) for dx in (-.005, .005) for dz in (-.008, .008))   # fondo dei travetti
        yb = -KASUGA_TOP; Lp = yr - yb
        for sx in (-1, 1):
            p.box(ps, Lp, ps, sx * xp, yb + Lp / 2, zp, 'MAIN', grain=1, bev=.003)
            p.box(.03, .008, .03, sx * xp, yr - .004, zp, 'MAIN', grain=0, bev=.002, cuts=False)          # dado sotto i travetti
        p.box(2 * xp + .06, .018, .018, 0, yr - .008 - .009, zp, 'MAIN', grain=0, bev=.003)            # traversa con le teste sporgenti
    p.export()

def irimoya(p, Wd):
    # irimoya-zukuri: gonna a quattro falde in basso, due falde con timpani laterali in alto, gronde rialzate agli angoli.
    # Il dietro del tetto e' tagliato sul piano della parete (z = -0.398).
    # v4: sporgenza ridotta (0.11 -> 0.075: ~21% della profondita' del corpo, 5-12% della larghezza), gonna piu' sottile,
    # angoli meno rialzati, intradosso a filo della sommita' delle pareti (niente luce), trave perimetrale e travetti fitti sotto la gronda
    a = .7; ca, sa = math.cos(a), math.sin(a); ta = sa / ca; ov = .075; t = .026; tv = t / ca; m1 = .115; cq = .01; og = .035
    ex = Wd / 2 + ov; ez = D / 2 + ov; gx = ex - m1; zg = ez - m1; sc = uvs('ROOF'); Mz = T(0, 0, ZC)
    def g(d): return ta * d - cq * math.sin(PI * min(max(d, 0), ez) / ez)
    ye = tv - g(ov) - .001; w1, w2, w3 = 6 + 4 * rnd(), 10 + 5 * rnd(), rnd() * 6
    def top(x, zl):
        dx = ex - abs(x); dz = ez - abs(zl); m = min(dx, dz, m1)
        return ye + g(m) + .022 * max(0, 1 - max(dx, dz) / .2) ** 2 * max(0, 1 - max(m, 0) / m1) + .0006 * math.sin(x * w1 + zl * 9 + w3) * math.sin(x * w2 - zl * 6) * min(1, dx / .05)
    # --- gonna a quattro falde: guscio con faccia sopra, frontalino di gronda e faccia sotto
    nx = max(18, int(round(2 * ex / .036))); nz = 14; nm = 10
    def ring(m):
        hx = ex - m; hz = ez - m; o = []
        o += [(-hx + 2 * hx * i / nx, hz, 0) for i in range(nx)]; o += [(hx, hz - 2 * hz * i / nz, 1) for i in range(nz)]
        o += [(hx - 2 * hx * i / nx, -hz, 2) for i in range(nx)]; o += [(-hx, -hz + 2 * hz * i / nz, 3) for i in range(nz)]
        return o
    tb = newbm(); L = tb.loops.layers.uv.verify(); ou, ovv = rnd(), rnd(); info = {}; TT = []; BB = []; N = 2 * (nx + nz)
    for j in range(nm + 1):
        m = m1 * j / nm; rt = []; rb = []
        for (x, zl, sec) in ring(m):
            y = top(x, zl); v1 = tb.verts.new((x, y, zl)); v2 = tb.verts.new((x, y - tv, zl)); info[v1] = info[v2] = (x, zl, m); rt.append(v1); rb.append(v2)
        TT.append(rt); BB.append(rb)
    secs = [q[2] for q in ring(0)]
    def face(vs, sec, want_n, fascia=False):
        f = tb.faces.new(vs); f.normal_update()
        if f.normal.dot(Vector(want_n)) < 0: f.normal_flip()
        for l in f.loops:
            x, zl, m = info[l.vert]; u = x if sec in (0, 2) else zl
            l[L].uv = (u * sc + ou, ((l.vert.co.y if fascia else m / ca)) * sc + ovv)
    outn = {0: (0, 0, 1), 1: (1, 0, 0), 2: (0, 0, -1), 3: (-1, 0, 0)}
    for k in range(N):
        k2 = (k + 1) % N; sec = secs[k]
        face((TT[0][k], TT[0][k2], BB[0][k2], BB[0][k]), sec, outn[sec], True)
        for j in range(nm):
            face((TT[j][k], TT[j][k2], TT[j + 1][k2], TT[j + 1][k]), sec, (0, 1, 0)); face((BB[j][k], BB[j][k2], BB[j + 1][k2], BB[j + 1][k]), sec, (0, -1, 0))
    p.merge(tb, 'ROOF', Mz)
    # --- tetto alto a due falde, in continuita' con le falde davanti e dietro
    n = 11; zs = lin(zg, 0, n) + lin(0, -zg, n)[1:]
    poly = [(z, ye + g(ez - abs(z))) for z in zs] + [(z, ye + g(ez - abs(z)) - tv) for z in zs[::-1]]
    xr = gx + og; xs = lin(-xr, xr, max(6, int(2 * xr / .07) + 1))
    def secb(x):
        def o(z): return .0006 * (1 - (x / xr) ** 6) * math.sin(x * w1 + z * 9 + w3) * math.sin(x * w2 - z * 6)
        return [(z, ye + g(ez - abs(z)) + o(z)) for z in zs] + [(z, ye + g(ez - abs(z)) - tv) for z in zs[::-1]]
    p.loft([secb(x) for x in xs], xs, 'ROOF', M=Mz)
    ytop = ye + g(ez); ybase = ye + g(m1)
    for sx in (-1, 1):
        # timpano con listelli verticali
        p.prism([(-zg, ybase - .012), (zg, ybase - .012), (0, ytop - tv + .004)], sx * gx - .008, sx * gx + .004, 'MAIN', M=Mz, gdir=(0, 1))
        for i in range(-4, 5):
            z = i * .03; hb = ye + g(ez - abs(z) - .005) - tv - .003 - ybase
            if hb > .018: p.box(.006, hb, .008, sx * (gx + .0055), ybase + hb / 2, z, 'MAIN', M=Mz, bev=.001, grain=1)
        p.box(.008, .014, 2 * zg - .03, sx * (gx + .006), ybase + .007, 0, 'MAIN', M=Mz, bev=.0015, grain=2)
        # tavole di bordo (hafu) e pendente
        for e in (-1, 1):
            zz = lin(0, e * (zg + .012), n)
            band = [(z, ye + g(ez - abs(z)) + .006) for z in zz] + [(z, ye + g(ez - abs(z)) - .05 + .014 * abs(z) / zg) for z in zz[::-1]]
            p.prism(band, sx * (xr + .003) - .007, sx * (xr + .003) + .007, 'MAIN', M=Mz, gdir=(e * ca, -sa))
        gg = [(0, -.05), (.012, -.036), (.03, -.022), (.034, -.004), (.02, .012), (0, .02), (-.02, .012), (-.034, -.004), (-.03, -.022), (-.012, -.036)]
        p.prism([(z, y + ytop - .05) for (z, y) in gg], sx * (xr + .012) - .005, sx * (xr + .012) + .005, 'MAIN', M=Mz)
        # displuvi sugli angoli
        for e in (-1, 1):
            p.rail([(sx * (ex - m), top(sx * (ex - m), e * (ez - m)) + .006, e * (ez - m)) for m in lin(-.004, m1 - .004, 10)], .02, .016, 'MAIN', M=Mz)
        # listello sotto la gronda e travetti dei lati
        p.rail([(sx * (ex - .013), top(sx * (ex - .013), z) - tv - .006, z) for z in lin(ez - .006, -ez + .006, 15)], .016, .014, 'MAIN', M=Mz)
        nr = max(3, int((2 * (ez - ov)) / .045)); Ms = Mz @ R(PI / 2, 'Y')
        for i in range(nr + 1):
            zl = (i / nr - .5) * 2 * (ez - ov - .012); ms = lin(.012, ov + .004, 5)
            rb = [(sx * (ex - m), top(sx * (ex - m), zl) - tv + .0005) for m in ms] + [(sx * (ex - m), top(sx * (ex - m), zl) - tv - .014) for m in ms[::-1]]
            p.prism(rb, -zl - .006, -zl + .006, 'MAIN', M=Ms, gdir=(sx * ca, -sa))
    # listello sotto la gronda davanti e travetti davanti
    p.rail([(x, top(x, ez - .013) - tv - .006, ez - .013) for x in lin(-ex + .006, ex - .006, max(15, nx))], .016, .014, 'MAIN', M=Mz)
    nr = max(4, int((2 * (ex - ov)) / .045))
    for i in range(nr + 1):
        x = (i / nr - .5) * 2 * (ex - ov - .012); ms = lin(.012, ov + .004, 5)
        rb = [(ez - m, top(x, ez - m) - tv + .0005) for m in ms] + [(ez - m, top(x, ez - m) - tv - .014) for m in ms[::-1]]
        p.prism(rb, x - .006, x + .006, 'MAIN', M=Mz, gdir=(ca, -sa))
    # v4: trave perimetrale d'appoggio (keta) contro le pareti, subito sotto il cappello del corpo (y da -0.044 a -0.024):
    # i travetti escono dal cappello e appoggiano su di essa; davanti e sui due fianchi, fino al piano della parete di fondo
    kw, kh = .02, .02; kx = Wd / 2 + .008; kz = D / 2 + .008; ky = -.024 - kh / 2
    p.box(2 * kx + kw, kh, kw, 0, ky, kz, 'MAIN', M=Mz, grain=0, bev=.003)
    for sx in (-1, 1): p.box(kw, kh, (kz + kw / 2) - (-.398 - ZC), sx * kx, ky, ((kz + kw / 2) + (-.398 - ZC)) / 2, 'MAIN', M=Mz, grain=2, bev=.003)
    # colmo: trave, tavola e terminali
    Lr = 2 * xr + .05
    p.box(Lr, .03, .07, 0, ytop + .006, 0, 'MAIN', M=Mz, grain=0, bev=.004); p.box(Lr + .02, .014, .05, 0, ytop + .028, 0, 'MAIN', M=Mz, grain=0, bev=.003)
    med = [(.0001, .0045), (.006, .0045), (.009, .003), (.013, .003), (.016, .0052), (.021, .0052), (.023, .003), (.023, 0)]
    for sx in (-1, 1):
        p.prism([(-.045, -.016), (.045, -.016), (.05, .0), (.03, .034), (.012, .05), (0, .062), (-.012, .05), (-.03, .034), (-.05, .0)], sx * (Lr / 2 + .004) - .007, sx * (Lr / 2 + .004) + .007,
                'MAIN', M=Mz @ T(0, ytop + .004, 0), gdir=(0, 1))
        p.lathe(med, 0, 0, 0, 'BRASS', seg=24, M=Mz @ T(sx * (Lr / 2 + .011), ytop + .018, 0) @ R(-sx * PI / 2, 'Z'))
    # taglio sul piano della parete
    geom = p.bm.verts[:] + p.bm.edges[:] + p.bm.faces[:]
    bmesh.ops.bisect_plane(p.bm, geom=geom, dist=1e-5, plane_co=(0, 0, -.398), plane_no=(0, 0, -1), clear_outer=True)
    p.export()

# ================= STANZA =================
# v5: sala giapponese ampia e alta attorno alla mensola. Scala: 1 unita' ~ 0,47 m (mensola 1,9 = circa 90 cm).
# La parete di fondo e' quella scelta nel gioco (piano a z = -0.4, largo 16): qui solo pilastri, kamoi, nageshi, cornice del soffitto,
# battiscopa e, nelle due campate esterne, fusuma con intonaco sopra (coprono anche la fine del piano della parete, a x = +-8).
# Misure scelte sui limiti della telecamera del gioco (OrbitControls: distanza 0,35-1,2 fitDist, azimut +-1,15, polare 0,85-1,78):
#  - pareti laterali oltre ogni posizione della camera, anche con l'area di gioco in verticale 9:16 (x della camera fino a 8,3);
#  - soffitto fuori campo anche nello sfondo per il telefono 9:19,5; facce del soffitto solo verso il basso (dall'alto non si vede);
#  - tatami molto sotto la mensola: non entra nelle inquadrature frontali.
ST_XW = 8.8     # filo interno delle pareti laterali (stanza larga circa 8,3 m = 9 moduli di tatami)
ST_ZB = -.4     # parete di fondo (piano della parete del gioco)
ST_ZF = -.4 + 6 * 2 * 8.8 / 9   # fine della stanza verso chi guarda (6 file di tatami, circa 11,3: sempre alle spalle della camera)
ST_YF = -4.40   # piano del tatami: mensola a circa 2,07 m dal pavimento
ST_YC = 4.50    # soffitto: circa 4,2 m dal pavimento, 2,1 m sopra la mensola
ST_KB = -.66    # sotto del kamoi = altezza delle aperture (circa 1,76 m dal tatami)
ST_NG = (-.57, -.36)   # nageshi: sotto e sopra (i bracci della mensola arrivano a -0.34)
ST_KEN = 4.0    # passo dei pilastri: circa 1,88 m
def stanza():
    if not want('stanza'): return
    p = Piece('stanza'); p.cmax = 3; RWD = 'ROOMWOOD'
    XW, ZB, ZF, YF, YC, KB = ST_XW, ST_ZB, ST_ZF, ST_YF, ST_YC, ST_KB; NB, NT = ST_NG
    YW = YC + .6   # pareti e pilastri continuano un poco sopra il soffitto (vista dall'alto: niente bordi)
    PLASTER = (.955, .935, .885, 1.0)    # intonaco chiaro (slot PAPER, tinta per vertice)
    FUSUMA = (.93, .905, .845, 1.0)      # carta dei fusuma, appena piu' calda
    DARK = (.5, .46, .44, 1.0)           # cornici dei fusuma (legno scurito; si somma alla tinta del legno della stanza)
    WOODK = (.78, .72, .66)              # legno della stanza piu' scuro e meno aranciato del legno del kamidana
    def quad(vs, slot, nrm, g=0, col=None, M=None):
        # faccia singola, visibile solo verso nrm; UV in scala reale
        tb = newbm(); v = [tb.verts.new(c) for c in vs]; f = tb.faces.new(v); tb.normal_update()
        if f.normal.dot(Vector(nrm)) < 0: f.normal_flip()
        tb.normal_update(); boxuv(tb, uvs(slot), g); p.merge(tb, slot, M, smooth=False, col=col)
    def plain(w, h, d, x, y, z, slot, g, col, M=None, drop_top=False):
        # scatola semplice (senza smussi), con tinta data; drop_top: senza la faccia in alto (dall'alto non si vede)
        tb = newbm(); bmesh.ops.create_cube(tb, size=1.0)
        for v in tb.verts: v.co.x *= w; v.co.y *= h; v.co.z *= d
        tb.normal_update()
        if drop_top: bmesh.ops.delete(tb, geom=[f for f in tb.faces if f.normal.y > .9], context='FACES'); tb.normal_update()
        boxuv(tb, uvs(slot), g); m = T(x, y, z); p.merge(tb, slot, (M @ m) if M is not None else m, smooth=False, col=col)
    def wallrect(a0, a1, y0, y1, col, M, z=-.004):
        # intonaco piano nella cornice locale della parete: x da a0 ad a1, y da y0 a y1, sul piano z
        a0, a1 = sorted((a0, a1)); quad([(a0, y0, z), (a1, y0, z), (a1, y1, z), (a0, y1, z)], 'PAPER', (0, 0, 1), g=0, col=col, M=M)
    def anta(kind, M, x0, x1, zf):
        # un'anta scorrevole fra shikii e kamoi, nella cornice locale (x lungo la parete, z verso la stanza)
        y0 = YF + .045; y1 = KB; h = y1 - y0; w = x1 - x0; xc = (x0 + x1) / 2
        if kind.startswith('shoji'):   # telaio, zoccolo in legno (koshi-ita), carta, kumiko 3 x 8
            st = .05
            for xx in (x0 + st / 2, x1 - st / 2): p.box(st, h, .04, xx, (y0 + y1) / 2, zf, RWD, grain=1, bev=.004, M=M)
            p.box(w - 2 * st, .06, .035, xc, y1 - .03, zf, RWD, grain=0, bev=.003, M=M)
            p.box(w - 2 * st, .07, .035, xc, y0 + .035, zf, RWD, grain=0, bev=.003, M=M)
            ko = .5; p.box(w - 2 * st, ko, .012, xc, y0 + .07 + ko / 2, zf - .004, RWD, grain=0, bev=0, M=M)
            p.box(w - 2 * st, .045, .035, xc, y0 + .07 + ko + .0225, zf, RWD, grain=0, bev=.003, M=M)
            yb = y0 + .07 + ko + .045; yt = y1 - .06; iw = w - 2 * st
            plain(iw, yt - yb, .004, xc, (yb + yt) / 2, zf - .012, 'PAPER', 1, WHITE, M=M)
            for i in range(1, 4): p.box(.018, yt - yb, .026, x0 + st + iw * i / 4, (yb + yt) / 2, zf - .002, RWD, grain=1, bev=0, M=M)
            for i in range(1, 9): p.box(iw, .018, .024, xc, yb + (yt - yb) * i / 9, zf - .002, RWD, grain=0, bev=0, M=M)
        else:                          # fusuma: carta liscia, cornice scura, maniglia incassata in ottone
            st = .045; hx = x1 - .16 if kind.endswith('_d') else x0 + .16
            plain(w - .01, h - .01, .03, xc, (y0 + y1) / 2, zf, 'PAPER', 1, FUSUMA, M=M)
            for xx in (x0 + st / 2, x1 - st / 2): plain(st, h, .036, xx, (y0 + y1) / 2, zf, RWD, 1, DARK, M=M)
            for yy in (y1 - .025, y0 + .025): plain(w - 2 * st, .05, .036, xc, yy, zf, RWD, 0, DARK, M=M)
            p.lathe([(.0001, .004), (.03, .004), (.034, .0), (.024, 0), (.0001, -.003)], 0, 0, 0, 'BRASS', seg=12, raw=True,
                    M=M @ T(hx, (y0 + y1) / 2 + .05, zf + .018) @ R(PI / 2, 'X'))
    def coppia(kind, M, a0, a1):
        # due ante su binari diversi, sovrapposte di 4 cm, fra le coordinate a0 e a1 della parete
        a0, a1 = sorted((a0, a1)); wp = (a1 - a0) / 2 + .02
        anta(kind + '_d', M, a0, a0 + wp, .03); anta(kind + '_s', M, a1 - wp, a1, .065)
    # ---- parete di fondo (cornice locale = mondo spostato sul piano della parete)
    MB = T(0, 0, ZB)
    PX = (-XW, -6.0, -ST_KEN / 2, ST_KEN / 2, 6.0, XW)
    for x in PX:   # pilastri (hashira): sporgono 5 cm dalla parete; quelli d'angolo entrano anche nelle pareti laterali
        w = .25; xc = x if abs(x) < XW - .01 else math.copysign(XW - w / 2 + .06, x)
        p.box(w, YW - YF, .12, xc, (YW + YF) / 2, ZB + .05 - .06, RWD, grain=1, bev=.008)
    p.box(2 * XW, .09, .07, 0, KB + .045, ZB + .035, RWD, grain=0, bev=.004)                      # kamoi (applicato dove non ci sono aperture)
    nag = [(ZB, NB), (ZB + .10, NB), (ZB + .105, NB + .012), (ZB + .075, NT - .008), (ZB + .06, NT), (ZB, NT)]
    p.prism(nag, -XW, XW, RWD, swap=True)                                                        # nageshi
    med = [(.0001, .0045), (.006, .0045), (.009, .003), (.013, .003), (.016, .0052), (.024, .0052), (.027, .004), (.03, .003), (.03, 0)]
    for x in PX[2:4]: p.lathe(med, 0, 0, 0, 'BRASS', seg=24, raw=True, M=T(x, (NB + NT) / 2, ZB + .088) @ R(PI / 2, 'X'))   # coprichiodi (kugikakushi)
    p.box(2 * XW, .045, .035, 0, YF + .0225, ZB + .0175, RWD, grain=0, bev=.003)                    # tatami-yose
    plain(2 * XW, .11, .11, 0, YC - .055, ZB + .055, RWD, 0, None, drop_top=True)                 # mawaribuchi
    for sx in (-1, 1):   # campate esterne: fusuma sotto, intonaco sopra il nageshi
        a0, a1 = sx * 6.125, sx * (XW - .19)
        coppia('fusuma', MB, a0, a1)
        p.box(abs(a1 - a0) + .1, .05, .10, (a0 + a1) / 2, YF + .02, ZB + .05, RWD, grain=0, bev=.004)   # shikii
        wallrect(a0, sx * (XW + .05), NT - .02, YW, PLASTER, MB, z=.004)
    # ---- pareti laterali: sinistra shoji, destra fusuma; sopra il nageshi intonaco (kokabe)
    for sx in (-1, 1):
        # cornice locale destrorsa: x lungo la parete, y in alto, z verso l'interno della stanza (a sinistra x locale = -z del mondo)
        M = T(sx * XW, 0, 0) @ R(-sx * PI / 2, 'Y')
        def L(zw, sx=sx): return zw if sx > 0 else -zw
        for zp in (ZB + ST_KEN, ZB + 2 * ST_KEN):
            p.box(.25, YW - YF, .12, L(zp), (YW + YF) / 2, -.01, RWD, grain=1, bev=.008, M=M)
        p.box(ZF - ZB, .09, .10, L((ZF + ZB) / 2), KB + .045, .05, RWD, grain=0, bev=.004, M=M)    # kamoi
        nl = [(-.01, NB), (.10, NB), (.105, NB + .012), (.075, NT - .008), (.06, NT), (-.01, NT)]
        a_, b_ = sorted((L(ZB + .05), L(ZF))); p.prism(nl, a_, b_, RWD, M=M, swap=True)          # nageshi
        plain(ZF - ZB, .11, .11, L((ZF + ZB) / 2), YC - .055, .055, RWD, 0, None, M=M, drop_top=True)   # mawaribuchi
        p.box(ZF - ZB, .05, .10, L((ZF + ZB) / 2), YF + .02, .05, RWD, grain=0, bev=.004, M=M)     # shikii
        wallrect(L(ZB - .05), L(ZF), NT - .02, YW, PLASTER, M)                                        # kokabe
        wallrect(L(ZB + ST_KEN), L(ZF), YF, KB + .01, PLASTER, M)                                     # oltre il primo ken: intonaco (mai inquadrato)
        for b in range(1):
            za = ZB + b * ST_KEN + (-.02 if b == 0 else .125); zb = ZB + (b + 1) * ST_KEN - .125
            coppia('shoji' if sx < 0 else 'fusuma', M, L(za), L(zb))
    # ---- soffitto (saobuchi tenjo): tavole lungo z, listelli lungo x; tutte facce verso il basso, nessuna verso l'alto
    nb = 20; bw = 2 * (XW + .05) / nb
    for i in range(nb):
        xa = -XW - .05 + i * bw; k = .9 + .1 * rnd()
        quad([(xa, YC, ZB - .05), (xa + bw, YC, ZB - .05), (xa + bw, YC, ZF), (xa, YC, ZF)], RWD, (0, -1, 0), g=2, col=(k, k * .985, k * .96, 1.))
    zz = ZB + .48
    while zz < ZF:
        quad([(-XW, YC - .03, zz - .02), (XW, YC - .03, zz - .02), (XW, YC - .03, zz + .02), (-XW, YC - .03, zz + .02)], RWD, (0, -1, 0), g=0, col=(.72, .66, .6, 1.))
        zz += .96
    # ---- tatami (modulo circa 0,92 x 1,84 m), a file sfalsate: mai quattro angoli in un punto; heri scuri sui lati lunghi
    nm = 9; m1 = 2 * XW / nm; m2 = 2 * m1; th = .12
    row = 0; z0 = ZB
    while z0 < ZF - .01:
        xs = [-XW]
        if row % 2: xs.append(-XW + m1)
        while xs[-1] + m2 <= XW + 1e-6: xs.append(xs[-1] + m2)
        if xs[-1] < XW - 1e-6: xs.append(XW)
        for xa, xb in zip(xs[:-1], xs[1:]):
            w = xb - xa; d = m1; cx = (xa + xb) / 2; cz = z0 + d / 2; kk = .93 + .07 * rnd(); col = (kk, kk, kk * (.96 + .04 * rnd()), 1.0)
            tb = newbm(); bmesh.ops.create_cube(tb, size=1.0)
            for v in tb.verts: v.co.x *= w - .004; v.co.y *= th; v.co.z *= d - .004
            bmesh.ops.bevel(tb, geom=tb.edges[:], offset=.006, segments=1, affect='EDGES', profile=.5)
            bmesh.ops.delete(tb, geom=[f for f in tb.faces if f.calc_center_median().y < -th / 2 + .001], context='FACES'); tb.normal_update()
            boxuv(tb, uvs('TATAMI'), 2); p.merge(tb, 'TATAMI', T(cx, YF - th / 2, cz), col=col)
            for e in (-1, 1):   # heri sui lati lunghi (lungo x); sulle mezze stuoie su due lati opposti
                plain(w - .006, .006, .06, cx, YF - .001, cz + e * (d / 2 - .032), 'CLOTH', 0, (.30, .27, .26, 1.0))
        z0 += d; row += 1
    # tinta del legno della stanza (moltiplica la tinta di ogni tavola)
    iw_ = p.slots.index(RWD); C_ = p.bm.loops.layers.float_color['Col']
    for f in p.bm.faces:
        if f.material_index == iw_:
            for l in f.loops: q = l[C_]; l[C_] = (q[0] * WOODK[0], q[1] * WOODK[1], q[2] * WOODK[2], q[3])
    p.export()

# ================= OGGETTI =================
def rope(kind):
    if not want('corda_' + kind): return
    p = Piece('corda_' + kind, wn=False); tb = newbm(); Lu = tb.loops.layers.uv.verify(); sc = uvs('ROPE')
    ns = 2 if kind == 'thin' else 3; N = 192; seg = 14; turns = 13
    co, cr = (.5, .62) if ns == 2 else (.58, .54)  # distanza dal centro e raggio del trefolo (raggio corda = 1.12 come nella pagina)
    def rad(u):
        e = min(1, (1 - abs(u)) * 12) ** .5
        return e * (.015 if kind == 'thin' else .009 + .016 * (u + 1) / 2 if kind == 'gobo' else .010 + .024 * (1 - u * u))
    for k in range(ns):
        rings = []
        for i in range(N + 1):
            u = i / N * 2 - 1; Rr = max(rad(u), .0006); ph = turns * 2 * PI * i / N + 2 * PI * k / ns
            y0 = -.05 * (1 - u * u) if kind == 'thin' else 0
            cy = y0 + Rr * co * math.cos(ph); cz = Rr * co * math.sin(ph); rs = Rr * cr
            fb = [1 - .06 * (.5 + .5 * math.cos(4 * 2 * PI * j / seg - 3 * ph)) for j in range(seg)]   # v3: fibre ritorte sul trefolo
            rings.append([tb.verts.new((u * .5, cy + rs * fb[j] * math.cos(2 * PI * j / seg), cz + rs * fb[j] * math.sin(2 * PI * j / seg))) for j in range(seg)])
        for i in range(N):
            for j in range(seg):
                f = tb.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % seg], rings[i][(j + 1) % seg]))
                for l, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[Lu].uv = (jj / seg * .12 * sc + k * .37, ii / N * 1.5 * sc)
    bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:]); p.merge(tb, 'ROPE'); p.export()

def paper(p, cx, cy, cz, w, h, tilt, curl=.004, M=None):
    def fn(u, v):
        x = (u - .5) * w; y = (v - .5) * h
        fold = .09 * w * (1 - 2 * abs(u - .5)) + .0012 * math.sin(v * 2 * PI + cx * 300)   # piega al centro e leggera onda
        return (cx + x, cy + y * math.cos(tilt), cz + y * math.sin(tilt) + curl * (4 * (u - .5) ** 2 - .5) + curl * .6 * math.sin(v * PI) + fold)
    p.grid(fn, 6, 8, 'PAPER', M=M, su=w, sv=h)

def small():
    if want('nappa'):
        p = Piece('nappa', wn=False)
        p.lathe([(.0001, 0), (.003, -.0005), (.0062, -.003), (.0078, -.007), (.0072, -.011), (.0052, -.0135)], 0, 0, 0, 'ROPE', seg=24)
        p.lathe([(.0052, -.0135), (.0066, -.0142), (.0066, -.0185), (.0054, -.0192)], 0, 0, 0, 'ROPE', seg=24)
        p.lathe([(.0054, -.0192), (.0085, -.024), (.012, -.038), (.0152, -.056), (.0172, -.07), (.018, -.0775), (.0165, -.078), (.0001, -.0765)], 0, 0, 0, 'ROPE', seg=48, rip=(16, .07))
        p.export()
    if want('shide'):
        p = Piece('shide', wn=False)
        for q in range(4): paper(p, q * .012 - .018, -.016 - q * .028, 0, .028, .033, (-1) ** q * .28)
        paper(p, -.0235, .003, -.0015, .009, .024, -.05, curl=.001); p.export()
    if want('sakaki'): sakaki()
    # offerte: riso, sale, acqua
    dish = [(.0001, .0045), (.012, .0045), (.022, .0062), (.032, .0105), (.039, .0148), (.0415, .016), (.0428, .0158), (.0425, .0146), (.038, .011),
            (.03, .0062), (.021, .0028), (.0195, .0008), (.0185, 0), (.016, 0), (.0155, .002), (.0001, .0022)]
    if want('shinsen'):
        p = Piece('shinsen', wn=False)
        p.lathe(dish, 0, 0, .26); p.lathe([(.029, .011), (.0285, .017), (.026, .023), (.021, .029), (.014, .033), (.007, .0352), (.0001, .036)], 0, 0, .26, 'RICE', seg=32, rip=(9, .025))
        p.lathe(dish, .085, 0, .35); p.lathe([(.025, .011), (.0245, .014), (.019, .026), (.011, .04), (.004, .049), (.0012, .0508), (.0001, .051)], .085, 0, .35, 'RICE', seg=32)
        p.lathe([(.0001, 0), (.015, 0), (.0165, .0015), (.017, .005), (.0225, .01), (.028, .017), (.0315, .025), (.0322, .032), (.0305, .04), (.026, .047), (.02, .0525),
                 (.0145, .0555), (.013, .057), (.013, .0595), (.0165, .061), (.0165, .0625), (.012, .065), (.007, .0675), (.0045, .0695), (.0055, .072), (.0045, .0745), (.0001, .0755)], -.085, 0, .35)
        p.export()
    if want('sake'):
        p = Piece('sake', wn=False)
        p.lathe([(.0001, 0), (.018, 0), (.02, .0015), (.021, .005), (.026, .012), (.0298, .022), (.031, .034), (.0302, .046), (.027, .058), (.021, .07), (.015, .08), (.011, .088), (.0095, .095),
                 (.0102, .101), (.0125, .1045), (.0155, .1065), (.0155, .1085), (.012, .1105), (.0075, .113), (.005, .115), (.0058, .1175), (.004, .1195), (.0001, .12)], 0, 0, 0); p.export()
    if want('lanterna'):
        p = Piece('lanterna')
        p.box(.075, .0105, .075, 0, .00875, 0, grain=0); p.box(.05, .008, .05, 0, .018, 0, grain=0, bev=.002)
        for fx in (-1, 1):
            for fz in (-1, 1): p.box(.014, .004, .014, fx * .027, .002, fz * .027, bev=.001)   # piedini
        p.lathe([(.0125, 0), (.0115, .003), (.009, .009), (.0078, .03), (.0078, .055), (.009, .074), (.0115, .081), (.0125, .084)], 0, .022, 0, 'MAIN', seg=20)
        p.box(.078, .01, .078, 0, .111, 0, grain=0, bev=.003); p.box(.05, .062, .05, 0, .147, 0, 'GLOW', bev=0)
        for cx in (-1, 1):
            for cz in (-1, 1): p.box(.008, .066, .008, cx * .028, .149, cz * .028, bev=.0015)
            for yy in (.1195, .1765):
                p.box(.05, .007, .007, 0, yy, cx * .028, bev=.001, grain=0); p.box(.007, .007, .05, cx * .028, yy, 0, bev=.001, grain=2)
            p.box(.052, .0035, .052, 0, .147 + cx * .016, 0, bev=0, grain=0)
        p.box(.0035, .055, .052, 0, .147, 0, bev=0, grain=1); p.box(.052, .055, .0035, 0, .147, 0, bev=0, grain=1)
        kasa = [(.0001, -.001), (.06, -.001), (.066, 0), (.068, .002), (.0675, .0045), (.06, .008), (.045, .0135), (.03, .022), (.017, .032), (.009, .04), (.006, .044), (.0001, .0445)]
        p.lathe(kasa, 0, .181, 0, 'MAIN', seg=4, M=R(PI / 4, 'Y')); p.box(.058, .004, .058, 0, .1805, 0, grain=0, bev=.001)
        p.lathe([(.0001, 0), (.0062, 0), (.0066, .0025), (.0045, .005), (.004, .007), (.0074, .011), (.0077, .0145), (.0054, .019), (.0022, .0225), (.0001, .024)], 0, .224, 0, 'BRASS', seg=24)
        p.export()
    if want('candela'):
        p = Piece('candela', wn=False)
        p.lathe([(.0001, 0), (.027, 0), (.029, .002), (.029, .004), (.024, .0065), (.015, .0105), (.009, .016), (.006, .022), (.005, .03), (.0052, .04), (.0075, .044), (.0092, .048), (.0075, .052),
                 (.005, .055), (.0048, .06), (.008, .064), (.016, .068), (.0195, .0715), (.02, .075), (.018, .0755), (.012, .074), (.0001, .074)], 0, 0, 0, 'BRASS')
        p.lathe([(.0001, 0), (.0052, 0), (.0053, .012), (.0062, .04), (.0071, .0495), (.0066, .0515), (.0014, .052), (.0011, .0565), (.0001, .057)], 0, .074, 0, 'RICE', seg=24)
        p.lathe([(.0001, 0), (.0028, .002), (.0047, .0065), (.005, .0105), (.004, .016), (.0021, .021), (.0006, .0248), (.0001, .026)], 0, .128, 0, 'FLAME', seg=16); p.export()
    if want('torii'):  # stile myojin
        p = Piece('torii', wn=False)
        for sx in (-1, 1):
            Mp = T(sx * .15, 0, 0) @ R(sx * .045, 'Z')
            p.lathe([(.0132, .012), (.0136, .06), (.013, .14), (.0118, .22), (.0108, .275)], 0, 0, 0, 'RED', seg=32, M=Mp)
            p.lathe([(.0001, 0), (.0172, 0), (.0178, .002), (.0176, .011), (.0158, .0145), (.0136, .015)], 0, 0, 0, 'BLACK', seg=32, M=Mp)
            p.lathe([(.0108, .2575), (.0142, .258), (.0148, .26), (.0148, .264), (.0142, .266), (.0108, .2665)], 0, 0, 0, 'BLACK', seg=32, M=Mp)
            for q in (.1262, .1548): p.box(.007, .006, .021, sx * q, .2235, 0, 'RED', bev=.001)
        n = 36
        def bar(y0, h, half, curve, cut):
            up = [(-half + 2 * half * i / n, y0 + h + curve * (abs(i / n * 2 - 1) ** 2.2)) for i in range(n + 1)]
            lo = [(x * cut, y0 + curve * (abs(x / half) ** 2.2)) for (x, y) in up]
            return up + lo[::-1]
        p.prism(bar(.272, .016, .205, .016, .975), -.015, .015, 'RED', M=R(-PI / 2, 'Y')); p.prism(bar(.288, .013, .215, .018, .965), -.019, .019, 'BLACK', M=R(-PI / 2, 'Y'))
        p.box(.36, .017, .013, 0, .212, 0, 'RED', grain=0, bev=.002); p.box(.022, .046, .012, 0, .244, 0, 'RED', bev=.002)
        p.export()
    if want('specchio'):  # specchio sacro su supporto a nuvola
        p = Piece('specchio', wn=False); r = .058; Ms = T(0, r + .05, 0) @ R(PI / 2, 'X')
        p.lathe([(.0001, .0036), (r * .5, .0033), (r * .85, .0027), (r, .002), (r, -.0025), (.0001, -.0025)], 0, 0, 0, 'MIRROR', seg=64, M=Ms)
        p.lathe([(r - .0005, .0026), (r + .001, .0044), (r + .003, .0052), (r + .0052, .004), (r + .006, .0015), (r + .006, -.002), (r + .0045, -.0042), (r + .002, -.005), (r - .0005, -.0035)],
                0, 0, 0, 'BRASS', seg=64, M=Ms)
        lob = [(-.053, .012, .02), (-.03, .028, .019), (0, .034, .022), (.03, .028, .019), (.053, .012, .02)]
        top = []
        for x in lin(-.073, .073, 49):
            y = 0.
            for (cx, cy, cr) in lob:
                if abs(x - cx) < cr: y = max(y, cy + math.sqrt(cr * cr - (x - cx) ** 2))
            y = min(y, .012 + .0052 * 0 + (r + .05) - math.sqrt(max((r + .0075) ** 2 - x * x, 0)) if abs(x) < r else y)
            top.append((x, y))
        p.prism(top[::-1] + [(-.073, 0), (.073, 0)], -.011, .011, 'MAIN', M=R(-PI / 2, 'Y'), gdir=(1, 0))
        p.box(.11, .012, .05, 0, .006, 0, 'MAIN', grain=0); p.box(.13, .006, .04, 0, .003, 0, 'MAIN', grain=0, bev=.0015)
        p.export()
    if want('gohei'):
        p = Piece('gohei'); gh = .22
        p.box(.08, .0085, .05, 0, .00775, 0, grain=0); p.box(.05, .01, .035, 0, .017, 0, grain=0)
        for fx in (-1, 1): p.box(.012, .004, .044, fx * .03, .002, 0, bev=.001, grain=2)   # piedini
        p.box(.0085, gh, .0085, 0, .02 + gh / 2, 0, bev=.0015, grain=1)
        paper(p, 0, gh + .002, .006, .034, .036, .0, curl=.002); paper(p, 0, gh + .002, -.006, .034, .036, .0, curl=-.002)
        for sx in (-1, 1):
            for q in range(4): paper(p, sx * (.027 + q * .011), gh - .03 - q * .036, .007, .032, .041, (-1) ** q * .25, curl=.004)
        p.export()
    if want('tobari'):  # tende tobari (apertura unitaria: larghezza 1, altezza 1, da scalare)
        p = Piece('tobari', wn=False)
        for sx in (-1, 1):
            def cl(u, v, sx=sx):
                pinch = 1 - .45 * math.sin(PI * min(1, max(0, (v - .15) / .6))) ** 2
                x = sx * (.5 - (1 - u) * .27 * pinch); return (x, v, .012 * math.sin(u * 5 * PI + v * 1.2) * (.4 + .6 * pinch) + .003 * math.sin(u * 13 * PI))
            p.grid(cl, 40, 22, 'CLOTH', su=.1, sv=.3)
            p.box(.05, .02, .02, sx * .4, .45, .0, 'BRASS', bev=.002, seg=1)
            p.lathe([(.0001, 0), (.012, -.004), (.014, -.014), (.008, -.022), (.012, -.03), (.018, -.07), (.0001, -.071)], sx * .4, .44, .012, 'BRASS', seg=16)
        def val(u, v): return (u - .5, .87 + v * .13, .006 * math.sin(u * 9 * PI) * (1 - v) + .002)
        p.grid(val, 54, 5, 'CLOTH', su=.25, sv=.04); p.export()

def sakaki():
    p = Piece('sakaki', wn=False)
    p.lathe([(.0001, 0), (.027, 0), (.03, .002), (.031, .005), (.0345, .012), (.037, .022), (.0372, .032), (.0355, .045), (.031, .062), (.0255, .08), (.0205, .096), (.0172, .11),
             (.0162, .12), (.017, .128), (.02, .135), (.0215, .138), (.02, .1392), (.017, .135), (.0142, .127), (.0135, .118), (.0001, .116)], 0, 0, 0, 'VESSEL')
    def leaf_at(o, d, nrm, Lf):
        o = Vector(o); d = Vector(d).normalized(); p.tube([o, o + d * .0045, o + d * .009], .0011, 'STEM', seg=5)   # picciolo
        M = frame(o + d * .007, d, nrm); w = Lf * (.19 + rnd() * .04); bend = .1 + rnd() * .25
        def lf(u, v):
            prof = math.sin(PI * min(1, v * 1.04) ** .85) ** .75; x = (u - .5) * 2 * w * prof
            cu = (2 * u - 1) ** 2   # v3: bordo arricciato verso il basso, punta che si piega
            return (x, v * Lf, abs(x) * .42 - .035 * Lf * cu * prof - bend * Lf * v * v - .02 * Lf * max(0, v - .75) ** 2 * 16 + .0015 * math.sin(v * 9) * (1 if u in (0, 1) else 0))
        p.grid(lf, 6, 8, 'LEAF', M=M, su=2 * w, sv=Lf)
    def branch(o, d, ln, r0, nl, up=.25, plane=None):
        o = Vector(o); d = Vector(d).normalized(); n = 9
        side = d.cross(Vector((0, 1, 0)))
        if side.length < .2: side = Vector((math.cos(rnd() * 6), 0, math.sin(rnd() * 6)))
        side.normalize(); nrm = side.cross(d).normalized()
        if plane is not None: nrm = Vector(plane).normalized(); side = d.cross(nrm).normalized()
        wob = (rnd() - .5) * .25
        pts = [o + d * ln * t + Vector((0, 1, 0)) * up * ln * t * t + side * wob * ln * math.sin(t * PI) for t in lin(0, 1, n)]
        p.tube(pts, lambda t: r0 * (1 - .65 * t), 'STEM', seg=8)
        for i in range(nl):
            t = .22 + .78 * i / (nl - 1); k = min(int(t * (n - 1)), n - 2); f = t * (n - 1) - k
            q = pts[k].lerp(pts[k + 1], f); tg = (pts[k + 1] - pts[k]).normalized(); sg = 1 if i % 2 else -1
            if i == nl - 1: dl = tg + side * (rnd() - .5) * .3
            else: dl = tg * (.75 + rnd() * .2) + side * sg * (.85 + rnd() * .2) + nrm * (rnd() - .35) * .3
            leaf_at(q, dl, nrm + side * sg * .25 + tg * (rnd() - .5) * .3, .046 + rnd() * .018 - (.008 if i == nl - 1 else 0))
        return pts
    main = branch((0, .1, 0), (.03, 1, .02), .215, .0046, 9, up=0, plane=(0, 0, 1))
    for (t, ya, pa, ln, nl) in ((.2, .3, .8, .135, 8), (.3, 2.5, .85, .125, 8), (.42, 4.4, .7, .12, 8), (.5, 1.4, .75, .105, 7), (.6, 5.5, .65, .1, 7), (.72, 3.4, .6, .09, 6), (.82, .9, .55, .075, 5)):
        q = main[0].lerp(main[-1], t); d = Vector((math.sin(pa) * math.cos(ya), math.cos(pa), math.sin(pa) * math.sin(ya)))
        branch(q, d, ln, .003, nl, up=.3)
    p.export()

def E(x, y, z, r, s=None, rot=None, neg=False): return (Vector((x, y, z)), r, s, rot, neg)

def animals():
    if want('kitsune') and not os.path.exists(os.path.join(OUT, 'kitsune.glb')):
        p = Piece('kitsune', wn=False); p.box(.075, .018, .11, 0, .009, -.01, 'STONE', bev=.003, smooth=False)
        e = [E(0, .05, -.024, .035, (1.0, .88, 1.2)), E(0, .082, -.008, .0255, (.9, 1.45, .82), (-.3, 0, 0)), E(0, .104, .012, .0235, (.92, 1.15, .9)),
             E(0, .128, .018, .0155, (.85, 1.5, .85), (-.15, 0, 0)), E(0, .152, .024, .0195, (1.0, .92, 1.05)),
             E(0, .148, .044, .0115, (.85, .72, 1.4)), E(0, .1455, .058, .0075, (.75, .7, 1.4)), E(0, .1445, .068, .0042),
             E(0, .04, -.052, .016), E(0, .07, -.068, .02, (.9, 1.3, .9)), E(0, .105, -.078, .0255, (.9, 1.4, .95)), E(0, .145, -.077, .0245, (.85, 1.45, .9)),
             E(0, .178, -.068, .0165, (.8, 1.4, .8)), E(0, .198, -.06, .007)]
        for sx in (-1, 1):
            e += [E(sx * .0145, .058, .03, .0092, (.85, 4.3, .85)), E(sx * .0145, .0245, .038, .0092, (1, .65, 1.5)),
                  E(sx * .027, .048, -.014, .021, (.6, 1.0, 1.1)), E(sx * .03, .0255, .012, .0098, (.85, .62, 2.0)),
                  E(sx * .0115, .146, .03, .0105, (.75, .9, .9))]
        p.blob(e, 'VESSEL', res=.002, tris=6400)
        ear = [(.0105, 0), (.0098, .008), (.0072, .02), (.003, .032), (.0001, .037)]
        for sx in (-1, 1):
            p.lathe(ear, 0, 0, 0, 'VESSEL', seg=12, M=T(sx * .0125, .164, .018) @ R(-sx * .2, 'Z') @ R(-.12, 'X') @ Matrix.Diagonal((.95, 1, .78, 1)))
        p.blob([E(0, .112, .0235, .02, (1.3, .95, .6), (-.25, 0, 0)), E(0, .099, .027, .015, (1.5, .8, .6), (-.1, 0, 0))], 'RED', res=.0015, tris=700)
        ring = [(.0168 * math.cos(q), .1285 + .004 * math.sin(q), .0185 + .0168 * math.sin(q)) for q in lin(0, 2 * PI, 25)]
        p.tube(ring[:-1] + [ring[0]], .0026, 'RED', seg=8)
        p.export()
    if want('komainu') and not os.path.exists(os.path.join(OUT, 'komainu.glb')):
        p = Piece('komainu', wn=False); p.box(.09, .02, .12, 0, .01, -.005, 'STONE', bev=.003, smooth=False)
        hc = Vector((0, .143, .018))
        e = [E(0, .058, -.03, .04, (1.05, .85, 1.05)), E(0, .092, .004, .036, (1.08, 1.3, .88), (-.25, 0, 0)), E(0, .118, -.004, .026),
             E(hc.x, hc.y, hc.z, .031, (1.06, .95, 1.0)), E(0, .134, .044, .0185, (1.2, .8, .9)), E(0, .1195, .038, .0135, (1.1, .55, 1.0)),
             E(0, .1265, .06, .011, (1.7, .2, 1.0), None, True),
             E(0, .098, -.068, .018, (.95, 1.6, .85)), E(0, .138, -.074, .0165, (.95, 1.5, .85)), E(0, .168, -.068, .009), E(0, .052, .0, .03, (1.0, .8, 1.1))]
        for sx in (-1, 1):
            e += [E(sx * .0235, .06, .028, .0125, (1, 3.0, 1)), E(sx * .0235, .0295, .035, .0135, (1.05, .62, 1.35)),
                  E(sx * .039, .046, -.02, .0205, (.7, .95, 1.2)), E(sx * .04, .0285, .01, .0105, (.9, .62, 1.6)), E(sx * .03, .04, .006, .016)]
        p.blob(e, 'STONE', res=.002, tris=3600)
        # criniera a riccioli: sfere schiacciate in tre giri attorno al muso, piu' collo e petto
        for row, (dz, rr, n, br) in enumerate(((.008, .0295, 14, .0072), (-.003, .0315, 14, .0076), (-.015, .0305, 12, .0078), (-.026, .026, 9, .0078))):
            for i in range(n):
                an = math.radians(-48 + 276 * (i + (row % 2) * .5) / n)
                p.ball((rr * math.cos(an), hc.y + rr * math.sin(an), hc.z + dz), br, 'STONE', (1, 1, .8), (0, 0, an))
        for (x, y, z, r) in ((0, .108, .034, .0095), (-.014, .104, .03, .0085), (.014, .104, .03, .0085), (0, .093, .033, .0075), (0, .128, -.03, .0095), (0, .11, -.034, .009),
                             (-.016, .12, -.03, .0085), (.016, .12, -.03, .0085)):
            p.ball((x, y, z), r, 'STONE', (1, 1, .8))
        for sx in (-1, 1):
            p.ball((sx * .0125, .1485, .0462), .0048, 'STONE'); p.ball((sx * .013, .1555, .0425), .0082, 'STONE', (1.25, .42, .75), (.35, 0, -sx * .3))
            p.ball((sx * .0285, .163, .008), .011, 'STONE', (.42, 1.0, .85), (-.3, 0, -sx * .35))
            p.ball((sx * .0075, .1305, .0575), .0075, 'STONE', (1.0, .7, .7))
            for (y, z, r) in ((.088, -.076, .0085), (.108, -.081, .009), (.128, -.083, .0085), (.148, -.08, .0075)): p.ball((sx * .0075, y, z), r, 'STONE', (.7, 1.1, 1))
            for (y, r) in ((.0285, .0052),): 
                for q in (-1, 0, 1): p.ball((sx * .0235 + q * .0075, y - .003, .05), r, 'STONE', (.9, .9, 1.2))
        p.ball((0, .1395, .0605), .0062, 'STONE', (1.35, .8, .8))
        p.export()

shelf(); cornice(); teca()
for sh in FR:
    for v in 'ntr': front(sh, v)
TETTI = ('shinmei', 'nagare', 'kirizuma', 'kayabuki', 'kasuga', 'piano', 'irimoya', 'taisha')
for rs in TETTI:
    for sh in FR: roof(rs, sh)
stanza()
for k in ('thin', 'gobo', 'izumo'): rope(k)
small(); animals()
fl = [f for f in os.listdir(OUT) if f.endswith('.glb')]
tot = sum(os.path.getsize(os.path.join(OUT, f)) for f in fl)
print('TOTALE %d file, %.2f MB' % (len(fl), tot / 1e6))

# ---- controllo automatico dei GLB: UV non degeneri e COLOR_0 presente in ogni primitiva
SLOT = set('MAIN ROOF INNER SHELF BRASS PAPER VESSEL LEAF STEM STONE RED BLACK ROPE GLOW FLAME RICE BARK BAMBOO MIRROR GLASS CLOTH'.split())
SLOT_STANZA = {'ROOMWOOD', 'TATAMI'}   # ammessi solo nel file stanza
ATTESI = (['mensola', 'cornice', 'teca', 'stanza'] + ['fronte_%s_%s' % (sh, v) for sh in FR for v in 'ntr'] + ['tetto_%s_%s' % (rs, sh) for rs in TETTI for sh in FR]
          + ['corda_thin', 'corda_gobo', 'corda_izumo', 'nappa', 'shide', 'sakaki', 'shinsen', 'sake', 'lanterna', 'candela', 'torii', 'specchio', 'gohei', 'tobari', 'kitsune', 'komainu'])
def controlla(cartella):
    import json, struct
    bad = []; nprim = 0; ALFA = {}; global PERC; PERC = {}; nomi = set(f[:-4] for f in fl)
    if not ONLY:
        for n in ATTESI:
            if n not in nomi: bad.append((n + '.glb', 'file atteso mancante'))
    altri = sorted(nomi - set(ATTESI))
    if altri: print('File non in elenco (di altri script, controllati lo stesso): ' + ', '.join(altri))
    for f in sorted(fl):
        if os.path.getsize(os.path.join(cartella, f)) > 1900 * 1000: bad.append((f, 'oltre 1,9 MB'))   # v3: limite alzato da 1,2 MB per il dettaglio in piu' (va compresso per il sito)
        b = open(os.path.join(cartella, f), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bin0 = 20 + n + 8
        if len(j['meshes']) != 1 or len(j['nodes']) != 1: bad.append((f, 'piu\' di una mesh/nodo'))
        if j.get('images') or j.get('textures'): bad.append((f, 'texture nel GLB'))
        for pr in j['meshes'][0]['primitives']:
            nprim += 1; at = pr['attributes']; mn = j['materials'][pr['material']]['name']
            if mn not in SLOT and not (mn in SLOT_STANZA and f == 'stanza.glb'): bad.append((f, mn + ': slot non ammesso'))
            if 'COLOR_0' not in at: bad.append((f, mn + ': manca COLOR_0'))
            else:   # v3: COLOR_0 deve essere RGBA (alfa = maschera d'usura 0..1)
                ac = j['accessors'][at['COLOR_0']]
                if ac['type'] != 'VEC4': bad.append((f, mn + ': COLOR_0 senza alfa'))
                elif WEAR:
                    cf = {5126: 'f', 5123: 'H', 5121: 'B'}[ac['componentType']]; cs = {5126: 1., 5123: 65535., 5121: 255.}[ac['componentType']]
                    bc = j['bufferViews'][ac['bufferView']]; st = bc.get('byteStride', struct.calcsize(cf) * 4); o0 = bin0 + bc.get('byteOffset', 0) + ac.get('byteOffset', 0)
                    al = [struct.unpack_from('<' + cf, b, o0 + i * st + 3 * struct.calcsize(cf))[0] / cs for i in range(ac['count'])]
                    # peso di ogni vertice = un terzo dell'area dei triangoli che lo usano (la distribuzione si giudica sulla superficie)
                    pa_ = j['accessors'][at['POSITION']]; bp = j['bufferViews'][pa_['bufferView']]; op_ = bin0 + bp.get('byteOffset', 0) + pa_.get('byteOffset', 0); sp_ = bp.get('byteStride', 12)
                    P_ = [struct.unpack_from('<3f', b, op_ + i * sp_) for i in range(pa_['count'])]
                    ia = j['accessors'][pr['indices']]; bi = j['bufferViews'][ia['bufferView']]; fi = {5123: 'H', 5125: 'I', 5121: 'B'}[ia['componentType']]
                    I_ = struct.unpack_from('<%d%s' % (ia['count'], fi), b, bin0 + bi.get('byteOffset', 0) + ia.get('byteOffset', 0)); w_ = [0.] * len(al)
                    for t in range(0, len(I_), 3):
                        A_, B_, C_ = P_[I_[t]], P_[I_[t + 1]], P_[I_[t + 2]]; u_ = [B_[q] - A_[q] for q in range(3)]; v_ = [C_[q] - A_[q] for q in range(3)]
                        ar = .5 * math.sqrt((u_[1] * v_[2] - u_[2] * v_[1]) ** 2 + (u_[2] * v_[0] - u_[0] * v_[2]) ** 2 + (u_[0] * v_[1] - u_[1] * v_[0]) ** 2) / 3
                        for q in I_[t:t + 3]: w_[q] += ar
                    ALFA.setdefault(f, []).extend(zip(al, w_))
            if 'TEXCOORD_1' in at: bad.append((f, mn + ': secondo set UV inatteso'))
            if 'TEXCOORD_0' not in at: bad.append((f, mn + ': manca TEXCOORD_0')); continue
            a = j['accessors'][at['TEXCOORD_0']]; bv = j['bufferViews'][a['bufferView']]
            d = struct.unpack_from('<%df' % (a['count'] * 2), b, bin0 + bv.get('byteOffset', 0) + a.get('byteOffset', 0))
            u = d[0::2]; v = d[1::2]
            if max(u) - min(u) < 1e-4 or max(v) - min(v) < 1e-4: bad.append((f, mn + ': UV degeneri'))
            elif len(set(zip(u, v))) < max(3, a['count'] // 20): bad.append((f, mn + ': UV quasi tutte uguali'))
    for f, al in sorted(ALFA.items()):
        sa = sorted(al); W_ = sum(q[1] for q in sa) or 1.; acc = 0.; pc = {}
        for (q, w) in sa:
            acc += w / W_
            for P in (.1, .5, .9):
                if P not in pc and acc >= P: pc[P] = q
        med = pc.get(.5, .5); neutro = max(abs(q[0] - .5) for q in sa) < .01; al = [q[0] for q in sa]
        PERC[f] = (pc.get(.1, 0), med, pc.get(.9, 1), min(al), max(al))
        if min(al) < 0 or max(al) > 1: bad.append((f, 'maschera d\'usura (COLOR_0.a) fuori 0..1'))
        elif not neutro and (max(al) - min(al) < .2 or not .3 <= med <= .7): bad.append((f, 'maschera d\'usura non centrata su 0.5 (mediana %.2f)' % med))
    for f in ('mensola.glb', 'fronte_sansha_n.glb', 'tetto_shinmei_sansha.glb', 'kitsune.glb', 'sakaki.glb'):
        if f in PERC: print('  maschera d\'usura %-24s p10 %.2f  mediana %.2f  p90 %.2f  (min %.2f max %.2f, pesata sull\'area)' % ((f,) + PERC[f]))
    print('CONTROLLO UV/COLORE: %d file, %d primitive, %d problemi' % (len(fl), nprim, len(bad)))
    for x in bad: print('  NON PASSA: %s -> %s' % x)
controlla(OUT)
