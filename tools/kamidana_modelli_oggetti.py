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

class Piece:
    def __init__(s, name, wn=True):
        s.name = name; s.bm = newbm(); s.slots = []; s.bm.loops.layers.float_color.new('Col'); s.wn = wn
        random.seed('k85' + name); s.nb = sum(ord(c) * (i + 1) for i, c in enumerate(name)) % 997 * .731   # seme fisso per l'usura
        s.org = name.startswith(('kitsune', 'komainu')); s.wdist = .028 if s.org else .06   # raggio entro cui si cerca riparo (maschera d'usura)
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
    def box(s, w, h, d, x, y, z, slot='MAIN', rot=None, bev=.003, grain=None, M=None, seg=None, smooth=True):
        tb = newbm(); bmesh.ops.create_cube(tb, size=1.0)
        for v in tb.verts: v.co.x *= w; v.co.y *= h; v.co.z *= d
        dims = (w, h, d); g = grain if grain is not None else dims.index(max(dims)); wood = slot in WOOD; bevd = 0.
        if wood and bev: bev = max(bev, min(.0032, min(dims) * .16))   # v3: spigolo del legno mai vivo
        if bev and min(w, h, d) > bev * 2.6:
            sg = seg or (2 if bev >= .003 else 1)
            if wood: sg = max(sg, 2)
            bmesh.ops.bevel(tb, geom=tb.edges[:], offset=bev, segments=sg, affect='EDGES', profile=.5); bevd = bev
        if wood and bevd and dims[g] > .12:   # v3: tagli trasversali per le sbrecciature lungo gli spigoli
            nc = min(12, int(dims[g] / .075)); no = [0, 0, 0]; no[g] = 1
            for i in range(1, nc + 1):
                co = [0, 0, 0]; co[g] = -dims[g] / 2 + dims[g] * i / (nc + 1)
                bmesh.ops.bisect_plane(tb, geom=tb.verts[:] + tb.edges[:] + tb.faces[:], dist=1e-6, plane_co=co, plane_no=no)
        tb.normal_update()
        boxuv(tb, uvs(slot), g)
        if wood and bevd: chip_box(tb, dims, bevd, g, s.nb + x * 7.3 + y * 3.1 + z * 5.7)
        m = T(x, y, z) @ (rot if rot is not None else I4)
        s.merge(tb, slot, (M @ m) if M is not None else m, smooth=smooth)
    def planks(s, w, h, d, x, y, z, slot='MAIN', L=0, A=2, n=None, pw=.055, gap=.0008, bev=.0015, seg=None, M=None, rot=None):
        # scatola w,h,d fatta di tavole: fibra lungo l'asse L, affiancate lungo l'asse A, con piccole fughe
        dims = [w, h, d]; tot = dims[A]; n = n or max(2, int(round(tot / pw)))
        ws = [1 + (rnd() - .5) * .3 for _ in range(n)]; k = tot / sum(ws); pos = -tot / 2
        base = (M if M is not None else I4) @ T(x, y, z) @ (rot if rot is not None else I4)
        for q in ws:
            ww = q * k; dd = list(dims); dd[A] = ww - gap; c = [0, 0, 0]; c[A] = pos + ww / 2
            s.box(dd[0], dd[1], dd[2], c[0], c[1], c[2], slot, bev=bev, grain=L, M=base, seg=seg); pos += ww
    def cyl(s, r1, r2, h, x, y, z, slot='MAIN', rot=None, seg=None, M=None):
        seg = seg or (32 if max(r1, r2) >= .0095 else 16)
        tb = newbm(); bmesh.ops.create_cone(tb, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
        bmesh.ops.transform(tb, matrix=R(-PI / 2, 'X'), verts=tb.verts); tb.normal_update(); cyluv(tb, uvs(slot), max(r1, r2))
        m = T(x, y, z) @ (rot if rot is not None else I4)
        s.merge(tb, slot, (M @ m) if M is not None else m)
    def lathe(s, prof, x, y, z, slot='VESSEL', seg=48, M=None, rip=None):
        # prof: punti (raggio, y). rip=(n, ampiezza): scanalature radiali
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
        if WEAR: wear_mask(s.bm, s.bm.loops.layers.float_color['Col'], dist=s.wdist, K0=520. if s.org else 320., K1=150. if s.org else 90., organic=s.org, slots=s.slots)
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

# =====================================================================================
# OGGETTI E PERSONAGGI (3D artist): kitsune, komainu, komainu_un, sanbo, kagamimochi,
# specchio_grande, masakaki. Uso: python3 gen_oggetti.py out_oggetti [filtro]
# =====================================================================================
from mathutils import Euler
from mathutils.bvhtree import BVHTree
SLOT_OK = {'MAIN', 'BRASS', 'PAPER', 'VESSEL', 'LEAF', 'STEM', 'STONE', 'RED', 'BLACK', 'ROPE', 'RICE', 'MIRROR', 'CLOTH', 'EYE', 'GOLD', 'ORANGE'}
ATTESI = ('kitsune', 'komainu', 'komainu_un', 'sanbo', 'kagamimochi', 'specchio_grande', 'masakaki', 'tre_inari')
WEAR = True        # v3: maschera di esposizione all'usura in COLOR_0.a (False = alfa 1 come prima)
AO = True          # ombra di contatto/cavita' cotta in COLOR_0 sui due animali (False = COLOR_0 bianco)
ZAX = Vector((0, 0, 1)); XAX = Vector((1, 0, 0)); YAX = Vector((0, 1, 0))
def lin(a, b, n): return [a + (b - a) * i / (n - 1) for i in range(n)]
def srgb(r, g, b): return (r ** 2.2, g ** 2.2, b ** 2.2, 1.0)   # COLOR_0 e' lineare nel glTF

def crom(P, k):
    out = []; n = len(P)
    for i in range(n - 1):
        p0 = P[max(i - 1, 0)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(i + 2, n - 1)]
        for j in range(k):
            t = j / k; t2 = t * t; t3 = t2 * t
            out.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (3 * p1 - p0 - 3 * p2 + p3) * t3))
    out.append(P[-1].copy()); return out

def _obj(tb, name='tmp'):
    me = bpy.data.meshes.new(name); tb.to_mesh(me); tb.free()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); return ob
def _apply(ob):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); old = ob.data; ob.modifiers.clear(); ob.data = me; bpy.data.meshes.remove(old); return ob
def _kill(ob):
    me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)

def sframe(loc, n, roll=0., up=YAX):
    # riferimento sulla superficie: x orizzontale, y verso l'alto lungo la superficie, z = normale
    z = Vector(n).normalized(); x = Vector(up).cross(z)
    if x.length < 1e-3: x = XAX.cross(z)
    x.normalize(); y = z.cross(x); M = Matrix.Identity(4)
    for i in range(3): M[i][0] = x[i]; M[i][1] = y[i]; M[i][2] = z[i]; M[i][3] = loc[i]
    return M @ R(roll, 'Z')

class Sculpt:
    """Scultura per unione di volumi: forme chiuse sovrapposte -> remesh a voxel -> levigatura -> decimazione."""
    def __init__(s): s.bm = bmesh.new(); s.cutbm = bmesh.new(); s.ob = None
    def _add(s, tb, cut=False):
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
        me = bpy.data.meshes.new('t'); tb.to_mesh(me); tb.free(); (s.cutbm if cut else s.bm).from_mesh(me); bpy.data.meshes.remove(me)
    def ell(s, c, r, rot=None, cut=False, sub=3, M=None):
        tb = bmesh.new(); bmesh.ops.create_icosphere(tb, subdivisions=sub, radius=1.0)
        if isinstance(r, (int, float)): r = (r, r, r)
        m = (M if M is not None else T(*c) @ (Euler(rot, 'XYZ').to_matrix().to_4x4() if rot else I4)) @ Matrix.Diagonal((r[0], r[1], r[2], 1))
        bmesh.ops.transform(tb, matrix=m, verts=tb.verts); s._add(tb, cut)
    def cap(s, pts, rad, fl=(1, 1), cut=False, seg=16, k=6, ref=ZAX):
        # tubo affusolato lungo una curva liscia; fl schiaccia la sezione (larghezza, spessore lungo ref)
        if isinstance(rad, (int, float)): rad = [rad] * len(pts)
        P = crom([Vector((q[0], q[1], q[2], r)) for q, r in zip(pts, rad)], k)
        C = [Vector(q[:3]) for q in P]; Rr = [max(q[3], 2e-4) for q in P]; n = len(C); tb = bmesh.new()
        tg = [(C[min(i + 1, n - 1)] - C[max(i - 1, 0)]).normalized() for i in range(n)]
        nr = tg[0].cross(Vector(ref))
        if nr.length < .1: nr = tg[0].cross(XAX)
        rings = []; fr = []
        for i in range(n):
            nr = (nr - tg[i] * nr.dot(tg[i])).normalized(); bn = tg[i].cross(nr); fr.append((nr.copy(), bn.copy()))
            rings.append([tb.verts.new(C[i] + (nr * math.cos(2 * PI * j / seg) * fl[0] + bn * math.sin(2 * PI * j / seg) * fl[1]) * Rr[i]) for j in range(seg)])
        for i in range(n - 1):
            for j in range(seg): tb.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % seg], rings[i][(j + 1) % seg]))
        tb.faces.new(rings[0]); tb.faces.new(rings[-1]); s._add(tb, cut)
        for i in (0, n - 1):
            if Rr[i] < 6e-4: continue
            M = Matrix.Identity(4); cols = (fr[i][0] * fl[0], tg[i] * min(fl), fr[i][1] * fl[1])
            for a in range(3):
                for b in range(3): M[a][b] = cols[b][a]
                M[a][3] = C[i][a]
            s.ell(None, Rr[i], cut=cut, sub=2, M=M)
    def stage(s, voxel, smooth, fac=.5):
        if s.ob is not None: s.bm.from_mesh(s.ob.data); _kill(s.ob)
        ob = _obj(s.bm); s.bm = bmesh.new()
        m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.adaptivity = 0; _apply(ob)
        if len(s.cutbm.verts):
            co = _obj(s.cutbm); s.cutbm = bmesh.new()
            m = co.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.adaptivity = 0; _apply(co)
            b = ob.modifiers.new('b', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = co; b.solver = 'EXACT'; _apply(ob); _kill(co)
        if smooth:
            sm = ob.modifiers.new('s', 'SMOOTH'); sm.iterations = smooth; sm.factor = fac; _apply(ob)
        s.ob = ob; return s
    def bvh(s):
        tb = bmesh.new(); tb.from_mesh(s.ob.data); t = BVHTree.FromBMesh(tb); tb.free(); return t
    def done(s, tris, keep=None, kf=3.0):
        ob = s.ob; me = ob.data; me.calc_loop_triangles(); nt = len(me.loop_triangles)
        de = ob.modifiers.new('d', 'DECIMATE'); de.ratio = min(1.0, tris / max(nt, 1))
        if keep:
            vg = ob.vertex_groups.new(name='k')
            for v in me.vertices: vg.add([v.index], max(0., min(1., 1 - keep(v.co))), 'REPLACE')
            de.vertex_group = 'k'; de.vertex_group_factor = kf
        _apply(ob); tb = newbm(); tb.from_mesh(ob.data); _kill(ob); s.ob = None
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:]); tb.normal_update()
        L = tb.loops.layers.uv.verify(); sc = 2.0; UV = {0: (2, 1), 1: (0, 2), 2: (0, 1)}
        for f in tb.faces:   # proiezione a scatola
            nn = f.normal; ax = max(range(3), key=lambda i: abs(nn[i])); ui, vi = UV[ax]
            for l in f.loops: l[L].uv = (l.vert.co[ui] * sc + ax * .37, l.vert.co[vi] * sc + ax * .21)
        return tb

def ray(bvh, o, tgt):
    o = Vector(o); d = (Vector(tgt) - o).normalized(); h = bvh.ray_cast(o, d)
    if h[0] is None: raise RuntimeError('raggio a vuoto %s -> %s' % (tuple(o), tuple(tgt)))
    return h[0], h[1]
def bvh_of(tb): return BVHTree.FromBMesh(tb)

def bake_ao(p, dist=.028, lo=.42, n=40, gain=1.25):
    # occlusione ambientale per vertice, moltiplicata in COLOR_0
    bm = p.bm; bm.normal_update(); bvh = BVHTree.FromBMesh(bm); C = bm.loops.layers.float_color['Col']
    dirs = []
    for i in range(n * 2):
        y = 1 - 2 * (i + .5) / (n * 2); r = math.sqrt(1 - y * y); a = i * 2.39996; dirs.append(Vector((r * math.cos(a), y, r * math.sin(a))))
    for v in bm.verts:
        nn = v.normal; o = v.co + nn * .0007; occ = 0.; tot = 0.
        for d in dirs:
            c = d.dot(nn)
            if c < .08: continue
            tot += c; h = bvh.ray_cast(o, d, dist)
            if h[0] is not None: occ += c * (1 - h[3] / dist) ** .6
        val = lo + (1 - lo) * max(0., 1 - gain * occ / max(tot, 1e-6))
        for l in v.link_loops:
            q = l[C]; l[C] = (q[0] * val, q[1] * val, q[2] * val, q[3])

def paint(tb, c, rad, col):
    C = tb.loops.layers.float_color.get('Col') or tb.loops.layers.float_color.new('Col'); c = Vector(c)
    for f in tb.faces:
        for l in f.loops:
            if (l.vert.co - c).length < rad: l[C] = col

def on_surface(p, bvh, o, tgt, rad, slot, sink=.35, roll=0., sub=2):
    # ellissoide appoggiato sulla superficie nel punto colpito dal raggio o->tgt; rad = (orizzontale, verticale, sporgenza)
    loc, n = ray(bvh, o, tgt); M = sframe(loc - n * rad[2] * sink, n, roll)
    p.ball((0, 0, 0), 1.0, slot, sc3=rad, sub=sub, M=M); return loc, n

def spiral(p, M, Rr, slot, hand=1, turns=1.6, dome=.45, seg=6, per=10, th=.23, ph=0.):
    # ricciolo: tubo a spirale adagiato su una cupola di raggio Rr (centro alto)
    n = max(6, int(turns * per)); pts = []
    for i in range(n + 1):
        t = i / n; rho = Rr * (.1 + .7 * t); a = hand * 2 * PI * turns * t + ph
        e = max(0., (t - .82) / .18)
        pts.append((rho * math.cos(a), rho * math.sin(a), dome * Rr * math.sqrt(max(0., 1 - (rho / Rr) ** 2)) + th * Rr * (.55 - 1.3 * e * e)))
    p.tube(pts, lambda t: Rr * th * (.6 + .5 * t) * (1 if t < .82 else max(.12, 1 - ((t - .82) / .18) ** 2)), slot, seg=seg, M=M)

def white(p, tb, slot, M=None, col=None, smooth=True):
    # merge con colore di vertice gia' presente nel bmesh (non sovrascrive)
    i = p.si(slot); C = tb.loops.layers.float_color.get('Col')
    for f in tb.faces: f.material_index = i; f.smooth = smooth
    if M is not None: bmesh.ops.transform(tb, matrix=M, verts=tb.verts)
    me = bpy.data.meshes.new('tmp'); tb.to_mesh(me); tb.free(); p.bm.from_mesh(me); bpy.data.meshes.remove(me)
def setcol(tb, col=WHITE):
    C = tb.loops.layers.float_color.get('Col') or tb.loops.layers.float_color.new('Col')
    for f in tb.faces:
        for l in f.loops: l[C] = col

# ================= KITSUNE =================
def sheet(p, rows, slot, col=None, flip_to=None, two=False):
    # telo da una griglia di punti rows[j][i]; flip_to = direzione verso cui devono guardare le normali
    tb = newbm(); L = tb.loops.layers.uv.verify(); vs = [[tb.verts.new(q) for q in r] for r in rows]; ou, ov = rnd(), rnd()
    cu = [[0.] for r in rows]
    for j, r in enumerate(rows):
        for i in range(1, len(r)): cu[j].append(cu[j][-1] + (Vector(r[i]) - Vector(r[i - 1])).length)
    cv = [0.]
    for j in range(1, len(rows)): cv.append(cv[-1] + (Vector(rows[j][len(rows[j]) // 2]) - Vector(rows[j - 1][len(rows[j]) // 2])).length)
    for j in range(len(rows) - 1):
        for i in range(len(rows[0]) - 1):
            f = tb.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            for l, (jj, ii) in zip(f.loops, ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))): l[L].uv = ((cu[jj][ii] - cu[jj][-1] / 2) * 2 + ou, -cv[jj] * 2 + ov)
    tb.normal_update()
    if flip_to is not None and sum((f.normal.dot(Vector(flip_to)) for f in tb.faces)) < 0: bmesh.ops.reverse_faces(tb, faces=tb.faces[:])
    if two:
        g = bmesh.ops.duplicate(tb, geom=tb.faces[:])['geom']; nf = [e for e in g if isinstance(e, bmesh.types.BMFace)]
        bmesh.ops.reverse_faces(tb, faces=nf); tb.normal_update()
        for v in {v for f in nf for v in f.verts}: v.co += v.normal * .0006
    tb.normal_update(); p.merge(tb, slot, col=col)

def bib(p, bvh, ytop, ybot, hw, off=.0022, nu=24, nv=28, zmin=.004):
    # bavaglino: telo calato dal davanti sul petto (raggi lungo -z), teso sui vuoti, con bordo rimboccato
    g = []
    for j in range(nv + 1):
        v = j / nv; y = ytop + (ybot - ytop) * v; w = hw(v); row = []
        for i in range(nu + 1):
            x = (i / nu * 2 - 1) * w; h = bvh.ray_cast(Vector((x, y, .2)), Vector((0, 0, -1))); row.append([x, y, h[0].z if h[0] is not None and h[0].z > zmin else None])
        g.append(row)
    for j in range(nv + 1):
        ok = [q[2] for q in g[j] if q[2] is not None]; m = max(ok) if ok else None
        for q in g[j]:
            if q[2] is None: q[2] = (m - .004) if m is not None else g[j - 1][nu // 2][2]
            elif m is not None: q[2] = max(q[2], m - .007)
    for it in range(6):
        z2 = [[q[2] for q in r] for r in g]
        for j in range(nv + 1):
            for i in range(nu + 1):
                nb = [z2[min(max(j + a, 0), nv)][min(max(i + b, 0), nu)] for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))]
                g[j][i][2] = max(z2[j][i], sum(nb) / 4)
    rows = []
    for j in range(nv + 1):
        v = j / nv; row = []
        for i in range(nu + 1):
            u = i / nu * 2 - 1; e = min(1., 4 * min(1 - abs(u), 1 - v, v + .25))
            row.append((g[j][i][0], g[j][i][1], g[j][i][2] + off * e + .0009 * (.5 + .5 * math.cos(u * PI * 3)) * min(1, v * 2.5) * (1 - u * u)))
        rows.append(row)
    sheet(p, rows, 'RED', flip_to=(0, 0, 1))

def collar(p, bvh, A, tilt=.3, r=.0023, R0=.05):
    # fascia attorno al collo che segue la superficie, con nodo e fiocco dietro la nuca
    A = Vector(A); pts = []
    for q in lin(0, 2 * PI, 41)[:-1]:
        d = Vector((math.cos(q), -tilt * math.sin(q), math.sin(q))).normalized(); h = bvh.ray_cast(A + d * R0, -d)
        pts.append(h[0] + d * r * .45)
    p.tube(pts + [pts[0], pts[1]], r, 'RED', seg=10)
    d = Vector((0, tilt, -1)).normalized(); k = bvh.ray_cast(A + d * R0, -d)[0] + d * .0028
    p.ball(tuple(k), 1., 'RED', sc3=(.0042, .0036, .0032), sub=3)
    for sx in (-1, 1):
        p.ball((k.x + sx * .0062, k.y + .0012, k.z - .0006), 1., 'RED', sc3=(.0052, .003, .0022), rot=(0, 0, sx * .45), sub=3)        # fiocco
        p.ball((k.x + sx * .0036, k.y - .0085, k.z - .0002), 1., 'RED', sc3=(.0023, .0082, .0013), rot=(.25, 0, sx * .28), sub=3)      # capi che pendono
    return k

def kitsune():
    p = Piece('kitsune', wn=False)
    p.box(.075, .012, .11, 0, .006, 0, 'STONE', bev=.003, smooth=False, seg=3); p.box(.068, .006, .103, 0, .015, 0, 'STONE', bev=.002, smooth=False, seg=2)
    S = Sculpt()
    tailc = [(0, .034, -.028), (0, .05, -.042), (0, .082, -.049), (0, .118, -.049), (0, .152, -.045), (0, .178, -.039), (0, .198, -.034)]
    tailr = [.009, .013, .0165, .0178, .0155, .0095, .0012]
    S.ell((0, .05, -.014), (.0235, .027, .03))                                               # groppa
    S.cap([(0, .052, -.012), (0, .08, .003), (0, .104, .016)], [.024, .0215, .019])          # tronco
    S.ell((0, .1, .0225), (.0165, .024, .0148), rot=(-.36, 0, 0))                            # petto in fuori
    S.cap([(0, .106, .016), (0, .13, .0185), (0, .151, .026)], [.0148, .0106, .0094])        # collo
    S.ell((0, .159, .03), (.0165, .0142, .0175))                                             # cranio
    S.cap([(0, .1565, .039), (0, .1528, .054), (0, .1495, .0675)], [.0105, .0066, .0034])    # muso
    for sx in (-1, 1):
        S.ell((sx * .0115, .1535, .03), (.0072, .0078, .0105))                               # guance
        S.cap([(sx * .012, .1, .02), (sx * .012, .06, .0285), (sx * .012, .028, .031)], [.009, .0062, .0056])   # zampa anteriore
        S.ell((sx * .012, .0235, .037), (.0066, .0058, .0098))
        S.ell((sx * .0215, .05, -.006), (.012, .025, .027), rot=(.35, 0, 0))                 # coscia
        S.cap([(sx * .025, .0245, -.012), (sx * .0255, .0235, .018)], [.0068, .0056])        # zampa posteriore
    S.cap(tailc, tailr)                                                                      # coda
    S.stage(.001, 18); b1 = S.bvh()
    for sx in (-1, 1):
        S.cap([(sx * .0105, .166, .026), (sx * .0128, .184, .0245), (sx * .0148, .2, .023)], [.0088, .0064, .0008], fl=(1, .5))            # orecchio
        S.cap([(sx * .0112, .1715, .0298), (sx * .0129, .185, .0272), (sx * .0143, .1955, .0252)], [.0068, .0048, .0005], fl=(1, .6), cut=True)  # incavo
        for dx in (-.0042, 0, .0042): S.ell((sx * .012 + dx, .0222, .0445), (.0024, .0032, .0042))   # dita
        mo = []                                                                              # taglio della bocca
        for t in lin(0, 1, 7):
            z = .0635 - .015 * t; y = .1476 + .0022 * t * t; h = b1.ray_cast(Vector((sx * .05, y, z)), Vector((-sx, 0, 0)))
            if h[0] is not None: mo.append(h[0])
        if len(mo) > 2: S.cap(mo, [.0009, .0009, .0009, .0008, .0007, .0006, .0004][:len(mo)], cut=True, seg=6, k=2)
    S.ell((0, .1499, .0688), (.0029, .0026, .0028))                                                           # naso
    TC = crom([Vector((q[0], q[1], q[2], r)) for q, r in zip(tailc, tailr)], 8)
    for g in range(7):                                                                       # solchi del pelo sulla coda
        f0 = 2 * PI * (g + .5) / 7; gr = []
        for i in range(8, len(TC) - 5, 2):
            c = TC[i]; f = f0 + 1.5 * i / len(TC); d = Vector((math.cos(f), .35, math.sin(f))).normalized()
            if d.z > .45: gr = []; continue
            h = b1.ray_cast(Vector(c[:3]) + d * .06, -d)
            if h[0] is not None: gr.append(h[0])
        if len(gr) > 3: S.cap(gr, [.0023 * math.sin(PI * (i + .5) / len(gr)) ** .5 for i in range(len(gr))], cut=True, seg=6, k=2)
    S.stage(.0008, 4)
    tb = S.done(18500); bvh = bvh_of(tb); setcol(tb); paint(tb, (0, .1499, .0702), .0033, (.06, .05, .05, 1))
    white(p, tb, 'VESSEL')
    for sx in (-1, 1):   # occhi allungati e obliqui
        on_surface(p, bvh, (sx * .034, .166, .075), (sx * .0098, .1615, .042), (.0047, .0017, .0011), 'EYE', sink=.3, roll=sx * .38, sub=3)
    bib(p, bvh, .1305, .084, lambda v: (.0078 + .0092 * min(1, v / .45) ** .8) * math.sqrt(max(.03, 1 - max(0, (v - .7) / .3) ** 2)))
    collar(p, bvh, (0, .1335, .019))
    if AO: bake_ao(p)
    p.export()

# ================= KOMAINU =================
def sph(th, a):
    th = math.radians(th); a = math.radians(a); return Vector((math.sin(th) * math.cos(a), math.sin(th) * math.sin(a), math.cos(th)))

def komainu(un=False):
    p = Piece('komainu_un' if un else 'komainu', wn=False)
    p.box(.092, .014, .125, 0, .007, 0, 'STONE', bev=.003, smooth=False, seg=3); p.box(.084, .006, .117, 0, .017, 0, 'STONE', bev=.002, smooth=False, seg=2)
    S = Sculpt(); hc = Vector((0, .152, .016))
    S.ell((0, .056, -.022), (.034, .035, .034))                                              # groppa
    S.cap([(0, .06, -.018), (0, .085, -.002), (0, .108, .01)], [.033, .032, .03])            # tronco
    S.ell((0, .097, .021), (.032, .03, .024), rot=(-.25, 0, 0))                              # petto
    S.ell((0, .13, .004), (.034, .03, .03))                                                  # collo e criniera
    S.ell(tuple(hc), (.031, .027, .03))                                                      # cranio
    S.ell((0, .147, .038), (.0215, .012, .018))                                              # muso
    if not un: S.ell((0, .1245, .033), (.0185, .0085, .0175))                                # mandibola (aperta)
    for sx in (-1, 1):
        S.ell((sx * .019, .14, .03), (.011, .012, .012))                                     # guance
        S.cap([(sx * .024, .1, .02), (sx * .024, .06, .032), (sx * .024, .04, .036)], [.016, .0128, .0122])   # zampa anteriore
        S.ell((sx * .024, .03, .043), (.0135, .0105, .0165))
        S.ell((sx * .032, .053, -.012), (.013, .027, .028), rot=(.3, 0, 0))                  # coscia
        S.ell((sx * .0345, .0285, .012), (.0095, .0085, .019))                               # zampa posteriore
    S.stage(.001, 14); b1 = S.bvh()
    # --- criniera: posizioni dei riccioli sul cranio (file sfalsate) e su collo e petto
    sites = []; ear = [sph(108, 172), sph(108, 8)]
    for (th, n, st, Rr) in ((80, 11, 25.5, .0082), (103, 10, 26, .0086), (127, 9, 27, .0086), (152, 6, 36, .0086), (176, 1, 0, .0086)):
        for i in range(n):
            d = sph(th, 90 + (i - (n - 1) / 2) * st)
            if min(d.angle(e) for e in ear) < math.radians(23): continue
            h = b1.ray_cast(hc + d * .09, -d)
            if h[0] is not None: sites.append((h[0], h[1], Rr, 1 if d.x >= 0 else -1))
    for (cy, cz, a0, a1, st, Rr) in ((.121, .003, 62, 298, 23.6, .0086), (.105, 0, 112, 248, 27.2, .0086)):
        for az in [a0 + st * i for i in range(int(round((a1 - a0) / st)) + 1)]:
            d = Vector((math.sin(math.radians(az)), .12, math.cos(math.radians(az)))).normalized(); c = Vector((0, cy, cz)); h = b1.ray_cast(c + d * .09, -d)
            if h[0] is not None: sites.append((h[0], h[1], Rr, 1 if d.x >= 0 else -1))
    extra = [((0, .112, .2), (0, 0, -1), .0085), ((-.014, .116, .2), (0, 0, -1), .008), ((.014, .116, .2), (0, 0, -1), .008), ((-.008, .1, .2), (0, 0, -1), .0075), ((.008, .1, .2), (0, 0, -1), .0075)]
    for (o, d, Rr) in extra:
        h = b1.ray_cast(Vector(o), Vector(d))
        if h[0] is not None: sites.append((h[0], h[1], Rr, 1 if h[0].x >= 0 else -1))
    for (loc, n, Rr, hd) in sites: S.ell(None, (Rr * .98, Rr * .98, Rr * .6), M=sframe(loc - n * Rr * .08, n))
    S.cap([(0, .04, -.046), (0, .075, -.055), (-.003, .115, -.058), (.002, .148, -.056), (.007, .17, -.053), (.001, .187, -.05)], [.013, .019, .0195, .0145, .008, .0012], fl=(1, .6))   # coda a fiamma
    for sx in (-1, 1):
        S.cap([(sx * .008, .05, -.052), (sx * .021, .075, -.056), (sx * .027, .105, -.057), (sx * .025, .132, -.056), (sx * .03, .15, -.055)], [.009, .0125, .011, .0065, .001], fl=(1, .6))
        S.cap([(sx * .012, .036, -.048), (sx * .03, .05, -.053), (sx * .036, .074, -.054), (sx * .035, .094, -.054), (sx * .041, .107, -.053)], [.008, .0095, .008, .0045, .001], fl=(1, .6))
    for sx in (-1, 1):
        S.ell((sx * .031, .1535, .006), (.0065, .0155, .0115), rot=(.25, 0, sx * .22))                                         # orecchie pendenti
        S.cap([(sx * .0035, .1575, .047), (sx * .012, .1625, .0445), (sx * .022, .1605, .036), (sx * .0265, .1545, .0275)], [.0036, .0046, .004, .003])   # sopracciglia
        S.ell((sx * .0078, .1492, .054), (.0046, .0042, .0042))                                                                 # narici
        S.ell((sx * .0052, .1478, .0594), (.0026, .0019, .0022), cut=True, rot=(0, 0, sx * .4))
        for dx in (-.0096, -.0032, .0032, .0096): S.ell((sx * .024 + dx, .0262, .0555), (.0034, .0046, .006))                   # dita anteriori
        for dx in (-.0058, 0, .0058): S.ell((sx * .0345 + dx, .025, .0285), (.003, .004, .005))                                 # dita posteriori
    S.ell((0, .151, .0555), (.0092, .0064, .0056))                                                                              # naso largo
    if un:
        S.ell((0, .1305, .031), (.0182, .0092, .016))                                                                           # mandibola chiusa sotto il labbro
        S.ell((0, .1372, .04), (.0205, .0009, .019), cut=True, rot=(.1, 0, 0))                                                  # linea della bocca
        for sx in (-1, 1): S.cap([(sx * .0165, .1368, .0385), (sx * .0205, .1345, .032), (sx * .0225, .129, .027)], [.0012, .0013, .0008], cut=True, seg=6, k=3)
    else:
        S.ell((0, .1335, .047), (.0172, .0062, .0165), cut=True)                                                                # bocca aperta
    S.stage(.0008, 4)
    tb = S.done(10800); bvh = bvh_of(tb); setcol(tb); white(p, tb, 'STONE')
    for (loc, n, Rr, hd) in sites: spiral(p, sframe(loc - n * Rr * .08, n), Rr, 'STONE', hand=hd, ph=rnd() * 6, seg=8, per=9)
    for sx in (-1, 1): on_surface(p, bvh, (sx * .016, .151, .09), (sx * .0125, .153, .04), (.0037, .0037, .0032), 'EYE', sink=.5, sub=3)
    if not un:
        p.ball((0, .1292, .041), 1., 'STONE', sc3=(.0095, .0034, .0125), sub=2)                                                 # lingua
        tooth = lambda h, r: [(r, 0), (r * .85, h * .55), (.0002, h)]
        for k in range(-3, 4):
            f = k * .36; big = abs(k) == 2
            for (rx, zc, rz, up, hh, rr) in ((.0158, .0375, .0138, 1, -.0052 if big else -.003, .0019 if big else .0015), (.0138, .033, .0128, -1, .0048 if big else .0028, .0018 if big else .0014)):
                x = rx * math.sin(f); z = zc + rz * math.cos(f); h = bvh.ray_cast(Vector((x, .1335, z)), Vector((0, up, 0)))
                if h[0] is None or abs(h[0].y - .1335) > .01: continue
                p.lathe(tooth(hh, rr), x, h[0].y + up * .0006, z, 'STONE', seg=8)
    if AO: bake_ao(p)
    p.export()

# ================= LEGNO: tavole smussate, pareti forate, sagome =================
def holed(p, w, h, d, hole, M, slot='MAIN', bev=.002, seg=2, grain=0):
    # tavola w x h x d (sottile lungo z) con un foro passante di contorno hole [(x, y)]
    tb = newbm(); bmesh.ops.create_cube(tb, size=1.0)
    for v in tb.verts: v.co.x *= w; v.co.y *= h; v.co.z *= d
    bmesh.ops.bevel(tb, geom=tb.edges[:], offset=bev, segments=seg, affect='EDGES', profile=.5)
    ob = _obj(tb); cb = bmesh.new()
    a = [cb.verts.new((x, y, -d)) for (x, y) in hole]; b = [cb.verts.new((x, y, d)) for (x, y) in hole]; n = len(hole)
    cb.faces.new(a); cb.faces.new(b[::-1])
    for i in range(n): cb.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(cb, faces=cb.faces[:]); co = _obj(cb)
    m = ob.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = co; m.solver = 'EXACT'; _apply(ob); _kill(co)
    tb = newbm(); tb.from_mesh(ob.data); _kill(ob); tb.normal_update(); boxuv(tb, 2.0, grain); p.merge(tb, slot, M)

def slab(p, poly, th, slot='MAIN', M=None, bev=.002, seg=2, grain=0):
    # sagoma piana poly [(x, y)] spessa th lungo z, con i bordi delle due facce smussati
    tb = newbm(); n = len(poly); a = [tb.verts.new((x, y, -th / 2)) for (x, y) in poly]; b = [tb.verts.new((x, y, th / 2)) for (x, y) in poly]
    fa = tb.faces.new(a); fb = tb.faces.new(b[::-1])
    for i in range(n): tb.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
    if bev: bmesh.ops.bevel(tb, geom=list(fa.edges) + list(fb.edges), offset=bev, segments=seg, affect='EDGES', profile=.5)
    bmesh.ops.triangulate(tb, faces=[f for f in tb.faces if len(f.verts) > 4]); tb.normal_update(); boxuv(tb, 2.0, grain); p.merge(tb, slot, M)

def giboshi(r, cy, n=56):
    out = []
    for i in range(n):
        th = -PI + 2 * PI * i / n; rho = r * (1 + .8 * math.exp(-abs(th) / .34)); out.append((rho * math.sin(th), cy + rho * math.cos(th) - r * .3))
    return out

def sanbo_build(p, L, H, box, rimh, tw=.005, tf=.005, tr=.0048):
    hb = H - rimh; hole = giboshi(box * .15, -hb * .04)
    holed(p, box, hb, tw, hole, T(0, hb / 2, box / 2 - tw / 2))                                     # davanti
    for sx in (-1, 1): holed(p, box - 2 * tw + .0006, hb, tw, hole, T(sx * (box / 2 - tw / 2), hb / 2, 0) @ R(PI / 2, 'Y'))   # fianchi
    p.box(box, hb, tw, 0, hb / 2, -(box / 2 - tw / 2), bev=.002, seg=2, grain=0)                    # dietro: lato senza foro, verso il kami
    p.box(box + .008, .004, box + .008, 0, hb - .002, 0, bev=.0015, seg=2, grain=0)                 # listello sotto il vassoio
    p.planks(L - .003, tf, L - .003, 0, hb + tf / 2, 0, L=0, A=2, n=3, bev=.0015, seg=2)            # fondo del vassoio (oshiki)
    for sz in (-1, 1): p.box(L, rimh, tr, 0, hb + rimh / 2, sz * (L / 2 - tr / 2), bev=.0018, seg=3, grain=0)
    for sx in (-1, 1): p.box(tr, rimh, L - 2 * tr + .0006, sx * (L / 2 - tr / 2), hb + rimh / 2, 0, bev=.0018, seg=3, grain=2)
    return hb + tf

def sanbo():
    p = Piece('sanbo'); sanbo_build(p, .16, .11, .105, .028); p.export()

# ================= FOGLIE E RAMI =================
LOD = {}   # v4: risoluzione ridotta di foglie, rami e drappi (solo masakaki); vuoto = come prima
def foglia(p, o, d, nrm, Lf, wk=.2, bend=.2, pet=.16):
    M = frame(o, d, nrm); w = Lf * (wk + rnd() * .04); lp = Lf * pet; nu, nv, nn, sn, sp = LOD.get('foglia', (6, 10, 7, 4, 5))
    def lf(u, v):
        prof = math.sin(PI * min(1, v * 1.03) ** .8) ** .7; x = (u - .5) * 2 * w * prof
        return (x, lp + v * Lf, abs(x) * .4 - bend * Lf * v * v + .0014 * math.sin(v * 11) * abs(u - .5) * 2)
    p.grid(lf, nu, nv, 'LEAF', M=M, su=2 * w, sv=Lf)
    p.tube([(0, lp + v * Lf, -bend * Lf * v * v + w * .03) for v in lin(0, .93, nn)], lambda t: w * .075 * (1 - .8 * t), 'LEAF', seg=sn, M=M)   # nervatura
    p.tube([(0, -.001, 0), (0, lp * .5, w * .01), (0, lp * 1.1, w * .03)], w * .07, 'STEM', seg=sp, M=M)                                      # picciolo

def ramo(p, o, d, ln, r0, nl, up=.25, plane=None, lf=.05):
    o = Vector(o); d = Vector(d).normalized(); n = 9; side = d.cross(YAX)
    if side.length < .2: side = Vector((math.cos(rnd() * 6), 0, math.sin(rnd() * 6)))
    side.normalize(); nrm = side.cross(d).normalized()
    if plane is not None: nrm = Vector(plane).normalized(); side = d.cross(nrm).normalized()
    wob = (rnd() - .5) * .25
    pts = [o + d * ln * t + YAX * up * ln * t * t + side * wob * ln * math.sin(t * PI) for t in lin(0, 1, n)]
    p.tube(pts, lambda t: r0 * (1 - .65 * t), 'STEM', seg=LOD.get('ramo', 8))
    for i in range(nl):
        t = .2 + .8 * i / (nl - 1); k = min(int(t * (n - 1)), n - 2); f = t * (n - 1) - k
        q = pts[k].lerp(pts[k + 1], f); tg = (pts[k + 1] - pts[k]).normalized(); sg = 1 if i % 2 else -1
        if i == nl - 1: dl = tg + side * (rnd() - .5) * .3
        else: dl = tg * (.75 + rnd() * .2) + side * sg * (.85 + rnd() * .2) + nrm * (rnd() - .35) * .3
        foglia(p, q, dl, nrm + side * sg * .25 + tg * (rnd() - .5) * .3, lf * (.9 + rnd() * .3) - (.006 if i == nl - 1 else 0))
    return pts

# ================= KAGAMI MOCHI =================
def bun(Rr, h, n=22, k=.55):
    return [(max(.0001, Rr * math.sin(PI * i / n) ** k), h * (.5 - .5 * math.cos(PI * i / n)) ** 1.18) for i in range(n + 1)]

def kagamimochi():
    p = Piece('kagamimochi'); L = .13; H = .085; yf = sanbo_build(p, L, H, .085, .024) + .0008; a = .096
    def ph(x, z):
        d = max(abs(x), abs(z)); top = H + .0012
        if d < .047: return yf
        if d < .0605: t = (d - .047) / .0135; return yf + (top - yf) * t * t * (3 - 2 * t)
        if d < .068: return top
        return top - 5.5 * (d - .068) ** 1.55
    rows = [[((u - v) * a, ph((u - v) * a, (u + v - 1) * a) + .0006 * math.sin(u * 9 + v * 7), (u + v - 1) * a) for u in lin(0, 1, 45)] for v in lin(0, 1, 45)]
    sheet(p, rows, 'PAPER', flip_to=(0, 1, 0), two=True)
    p.lathe(bun(.05, .037), 0, 0, 0, 'RICE', seg=64, rip=(3, .012), M=T(.001, yf, 0) @ R(.4, 'Y') @ R(.012, 'X') @ Matrix.Diagonal((1.02, 1, .985, 1)))
    p.lathe(bun(.0385, .031), 0, 0, 0, 'RICE', seg=64, rip=(2, .014), M=T(-.0015, yf + .0352, .001) @ R(1.9, 'Y') @ R(-.015, 'X') @ Matrix.Diagonal((.99, 1, 1.02, 1)))
    yd = yf + .0352 + .0298; rd = .018
    dai = [(.0001, .0022), (.003, .0012), (.007, .0006)] + [(rd * math.sin(q), rd * .93 * (1 - math.cos(q))) for q in lin(.45, PI - .4, 20)] + [(.0055, rd * 1.86 - .0006), (.0025, rd * 1.86 - .0022), (.0001, rd * 1.86 - .003)]
    p.lathe(dai, 0, 0, 0, 'ORANGE', seg=64, rip=(5, .012), M=T(0, yd, .0005) @ R(.05, 'Z'))
    yt = yd + rd * 1.86 - .003
    p.lathe([(.0001, .0014), (.0028, .0012), (.0048, .0003), (.0001, 0)], 0, yt + .0004, 0, 'LEAF', seg=20, rip=(5, .3))          # calice
    p.tube([(0, yt, 0), (.0004, yt + .004, 0), (.0016, yt + .0075, .0004)], lambda t: .0011 * (1 - .3 * t), 'STEM', seg=8)
    foglia(p, (.0012, yt + .0062, .0003), (.85, .22, .4), (-.2, 1, .1), .03, wk=.24, bend=.4)
    p.export()

# ================= SPECCHIO GRANDE =================
def specchio_grande():
    p = Piece('specchio_grande'); r = .065; cy = .128; Ms = T(0, cy, 0) @ R(PI / 2, 'X')
    p.lathe([(.0001, .0046), (r * .3, .0044), (r * .6, .0039), (r * .85, .0032), (r, .0024), (r, -.002), (.0001, -.002)], 0, 0, 0, 'MIRROR', seg=64, M=Ms)
    p.lathe([(.0001, -.0052), (.006, -.0052), (.0085, -.0044), (.01, -.003), (.022, -.003), (.024, -.0036), (.026, -.003), (r * .78, -.003), (r * .8, -.0036), (r * .82, -.003), (r - .0005, -.003),
             (r - .0005, -.0015), (.0001, -.0015)], 0, 0, 0, 'BRASS', seg=64, M=Ms)                                                                # retro con borchia
    fr = [(r - .0012, .0026), (r - .0004, .0042), (r + .0008, .0048), (r + .0016, .0044), (r + .0022, .0056), (r + .0038, .0064), (r + .0056, .0056), (r + .0066, .0036), (r + .007, .001),
          (r + .007, -.0024), (r + .0062, -.0046), (r + .0044, -.0058), (r + .002, -.006), (r - .0002, -.005), (r - .0012, -.0034)]
    p.lathe(fr + [fr[0]], 0, 0, 0, 'BRASS', seg=64, M=Ms)
    p.box(.172, .012, .062, 0, .006, 0, bev=.003, seg=3, grain=0); p.box(.152, .008, .046, 0, .016, 0, bev=.0025, seg=3, grain=0)
    y0 = .02; lob = [(sx * cx, cyl, cr) for sx in (-1, 1) for (cx, cyl, cr) in ((.066, .034, .018), (.043, .05, .021), (.015, .056, .022))]
    def top(x):
        y = y0 + .003
        for (cx, cyl, cr) in lob:
            if abs(x - cx) < cr: y = max(y, cyl + math.sqrt(cr * cr - (x - cx) ** 2))
        return y
    xs = lin(-.084, .084, 113); out = [(x, top(x)) for x in xs][::-1] + [(-.084, y0), (.084, y0)]
    seat = [(x, min(top(x), cy - math.sqrt(max((r + .0072) ** 2 - x * x, 0)) if abs(x) < r + .0072 else 9)) for x in lin(-.078, .078, 81)][::-1] + [(-.078, y0), (.078, y0)]
    for sz in (-1, 1): slab(p, out, .008, M=T(0, 0, sz * .0105), bev=.0022, seg=3)
    slab(p, seat, .0135, bev=0)
    for sz in (-1, 1):   # volute intagliate sulle due facce
        for (cx, cyl, cr) in lob:
            spiral(p, T(cx, cyl - cr * .05, sz * .0142) @ (I4 if sz > 0 else R(PI, 'Y')), cr * .74, 'MAIN', hand=(1 if cx > 0 else -1) * sz, turns=1.75, dome=.1, seg=8, per=14, th=.2, ph=PI / 2)
    p.export()

# ================= MASAKAKI =================
SETA = (('blu', (.12, .27, .62)), ('giallo', (.95, .78, .16)), ('rosso', (.80, .12, .12)), ('bianco', (.96, .95, .92)), ('viola', (.42, .18, .56)))
def masakaki():
    # v4: da ~20.500 a meno di 9.000 triangoli: drappi 4x24 riquadri (erano 8x48), foglie 4x6 con nervatura a 3 lati,
    # rami a 6 lati, asta a 32 lati. Posizioni, sagome e sequenza casuale invariate.
    global LOD; LOD = {'foglia': (4, 6, 5, 3, 4), 'ramo': 6}
    p = Piece('masakaki')
    p.box(.085, .02, .085, 0, .01, 0, bev=.003, seg=3, grain=0); p.box(.056, .014, .056, 0, .027, 0, bev=.0025, seg=3, grain=0)
    p.lathe([(.0095, 0), (.0095, .004), (.0075, .007), (.0062, .012), (.0058, .03), (.0054, .32), (.0054, .333), (.004, .336), (.0001, .3365)], 0, .034, 0, 'MAIN', seg=32)
    yb = .334; zb = .0092
    p.lathe([(.0001, -.066), (.0028, -.0655), (.0036, -.064), (.0036, .064), (.0028, .0655), (.0001, .066)], 0, 0, 0, 'MAIN', seg=24, M=T(0, yb, zb) @ R(PI / 2, 'Z'))   # traversa
    for i, (nome, c) in enumerate(SETA):
        xc = (i - 2) * .0246; wd = .0238; ln = .2; f1 = rnd() * 6; f2 = rnd() * 6
        def pt(u, v):
            x = xc + (u - .5) * wd * (1 - .05 * math.sin(v * PI)) + .0035 * v * math.sin(2.2 * v * PI + f1)
            z = zb + .0042 + .0032 * min(1, v * 4) * math.sin((u * 1.3 + .2) * PI + f2) * (.4 + .6 * v) + .0045 * v * math.sin(v * 5 + f1) + .004 * v * v * math.sin(f2)
            if v < .06: z = zb + .0042 * math.sin(v / .06 * PI / 2); return (x, yb + .0038 * math.cos(v / .06 * PI / 2), z)
            return (x, yb - (v - .06) / .94 * ln, z)
        rows = [[pt(u, v) for u in lin(0, 1, 5)] for v in lin(0, 1, 25)]
        sheet(p, rows, 'CLOTH', col=srgb(*c), flip_to=(0, 0, 1), two=True)
    main = ramo(p, (0, .366, 0), (.02, 1, .02), .05, .0042, 8, up=0, plane=(0, 0, 1), lf=.027)
    for (t, ya, pa, ln, nl) in ((.05, .4, 1.0, .05, 7), (.12, 2.6, 1.0, .048, 7), (.2, 4.5, .9, .046, 7), (.35, 1.5, .8, .042, 6), (.5, 5.6, .7, .038, 6), (.65, 3.5, .6, .033, 5), (.8, .9, .5, .029, 5)):
        q = main[0].lerp(main[-1], t); d = Vector((math.sin(pa) * math.cos(ya), math.cos(pa), math.sin(pa) * math.sin(ya)))
        ramo(p, q, d, ln, .0026, nl, up=.3, lf=.027)
    p.export(); LOD = {}

# ================= TRE OFUDA CON INARI =================
# v4: i tre ofuda dell'interno «tre» del gioco (che li disegna nel browser: tavoletta 0,068 x h x 0,008 inclinata di -0,06 rad,
# zoccolo 0,085 x 0,012 x 0,03, scritta su tela 128 x 512 px in Shippori Mincho B1 / Noto Serif CJK JP grassetto, sigillo rosso),
# con 稲荷大神 nel posto di sinistra (di chi guarda) al posto di 崇敬神社. Disposizione del frontale «issha» (una porta, h = 0,3 x 0,78):
# centro 天照皇大神宮 davanti, destra 氏神神社 2,5 cm dietro, sinistra 稲荷大神 5 cm dietro, a +-0,0425 dal centro.
# Origine = base dello zoccolo dell'ofuda centrale (dove il gioco chiama ofuda(L[0], h, mid.x, zc, y)). Scritte e sigillo sono
# geometria (niente texture nel GLB): faccine sopra la carta, colore nel COLOR_0 dello slot PAPER.
FONT_CJK = [f for f in ('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 'C:/Windows/Fonts/NotoSerifCJKjp-Bold.otf',
                        'C:/Windows/Fonts/YuMincho.ttc') if os.path.exists(f)]
OFUDA_H = .3 * .78
def lin_c(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
def _sopra_carta(hexcol):   # colore lineare voluto / colore del materiale carta del gioco (0xfbf9f2)
    c = lin_c(hexcol); k = (0xfb / 255, 0xf9 / 255, 0xf2 / 255); return (c[0] / k[0], c[1] / k[1], c[2] / k[2], 1.0)
_GLIFI = {}
def _em():
    # larghezza dell'em in unita' Blender (i caratteri CJK sono a passo pieno: avanzamento = 1 em)
    if 'em' not in _GLIFI:
        a = glifo('一', raw=True); b = glifo('一一', raw=True)
        _GLIFI['em'] = max(v.co.x for v in b.vertices) - max(v.co.x for v in a.vertices)
    return _GLIFI['em']
def glifo(ch, raw=False):
    # contorno pieno del carattere (dimensione 1 em), linea di base a y = 0
    if ch in _GLIFI: return _GLIFI[ch]
    if not FONT_CJK: raise SystemExit('Manca un carattere giapponese (Noto Serif CJK JP Bold): impossibile generare tre_inari')
    cu = bpy.data.curves.new('g', 'FONT'); cu.body = ch; cu.font = bpy.data.fonts.load(FONT_CJK[0], check_existing=True)
    cu.size = 1.; cu.resolution_u = 2; cu.fill_mode = 'BOTH'
    ob = bpy.data.objects.new('g', cu); bpy.context.collection.objects.link(ob); dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    if raw: return me
    em = _em()
    for v in me.vertices: v.co /= em      # 1 em = 1 unita', linea di base a y = 0
    _GLIFI[ch] = me; return me
def ofuda_glb(p, label, x, z, h):
    M = T(x, .012 + h / 2, z) @ R(-.06, 'X')          # come m.position / m.rotation.x nel gioco
    tb = newbm(); bmesh.ops.create_cube(tb, size=1.0)
    for v in tb.verts: v.co.x *= .068; v.co.y *= h; v.co.z *= .008
    tb.normal_update(); boxuv(tb, uvs('PAPER'), 1); p.merge(tb, 'PAPER', M, smooth=False, col=_sopra_carta('f3eee0'))
    def quad(x0, x1, y0, y1, zz, col):
        tb = newbm(); L = tb.loops.layers.uv.verify(); vs = [tb.verts.new((a, b, zz)) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        f = tb.faces.new(vs)
        for l in f.loops: l[L].uv = (l.vert.co.x * 2, l.vert.co.y * 2)
        p.merge(tb, 'PAPER', M, smooth=False, col=col)
    W, Hp = 128., 512.; ku, kv = .068 / W, h / Hp      # da pixel della tela a unita' (la tela e' stirata come nel gioco)
    def px(cx, cy): return ((cx - W / 2) * ku, (Hp / 2 - cy) * kv)
    quad(-.034, .034, -h / 2, h / 2, .004 + .0002, _sopra_carta('f8f4e9'))   # faccia davanti color carta della tela
    n = len(label); fs = min(84, (Hp - 150) / n)
    for i, ch in enumerate(label):
        cx, cy = px(W / 2, 50 + fs / 2 + i * fs); me = glifo(ch)
        tb = newbm(); tb.from_mesh(me); L = tb.loops.layers.uv.verify()
        # textBaseline 'middle' = centro del quadrato em; per Noto CJK l'em va da -0,12 a 0,88 sopra la linea di base
        for v in tb.verts: v.co.x = cx + (v.co.x - .5) * fs * ku; v.co.y = cy + (v.co.y - .38) * fs * kv; v.co.z = .004 + .0008
        bmesh.ops.triangulate(tb, faces=tb.faces[:])
        for f in tb.faces:
            for l in f.loops: l[L].uv = (l.vert.co.x * 2, l.vert.co.y * 2)
        p.merge(tb, 'PAPER', M, smooth=False, col=_sopra_carta('17140f'))
    x0, y0 = px(W / 2 - 26, Hp - 88); x1, y1 = px(W / 2 + 26, Hp - 36)
    quad(x0, x1, y1, y0, .004 + .0006, _sopra_carta('b8382a'))                   # sigillo
    p.box(.085, .012, .03, x, .006, z, 'MAIN', bev=.002, grain=0)                  # zoccolo (nel gioco: hinoki)
def tre_inari():
    p = Piece('tre_inari'); h = OFUDA_H; dx = .085
    ofuda_glb(p, '稲荷大神', -dx * .5, -.05, h)        # sinistra di chi guarda (nel gioco era 崇敬神社)
    ofuda_glb(p, '氏神神社', dx * .5, -.025, h)        # destra
    ofuda_glb(p, '天照皇大神宮', 0, 0, h)               # centro, davanti
    p.export()

# ================= MAIN =================
GEN = {'kitsune': kitsune, 'komainu': lambda: komainu(False), 'komainu_un': lambda: komainu(True), 'sanbo': sanbo, 'kagamimochi': kagamimochi,
       'specchio_grande': specchio_grande, 'masakaki': masakaki, 'tre_inari': tre_inari}
for k, f in GEN.items():
    if (not ONLY) or k in ONLY.split(','): f()
fl = [f for f in os.listdir(OUT) if f.endswith('.glb')]

def controlla(cartella):
    import json, struct
    bad = []; nprim = 0; ALFA = {}; global PERC; PERC = {}
    for nome in ATTESI:
        if nome + '.glb' not in fl: bad.append((nome, 'file mancante'))
    for f in sorted(fl):
        if f[:-4] not in ATTESI: bad.append((f, 'nome non atteso'))
        sz = os.path.getsize(os.path.join(cartella, f))
        if sz > 900 * 1024: bad.append((f, 'oltre 900 KB'))
        b = open(os.path.join(cartella, f), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bin0 = 20 + n + 8
        if len(j['meshes']) != 1 or len(j['nodes']) != 1: bad.append((f, 'piu\' di una mesh/nodo'))
        if j.get('images') or j.get('textures'): bad.append((f, 'texture nel GLB'))
        if 'KHR_draco_mesh_compression' in j.get('extensionsUsed', []): bad.append((f, 'Draco'))
        lo = [1e9] * 3; hi = [-1e9] * 3; tri = 0; slots = []
        for pr in j['meshes'][0]['primitives']:
            nprim += 1; at = pr['attributes']; mn = j['materials'][pr['material']]['name']; slots.append(mn)
            if mn not in SLOT_OK: bad.append((f, mn + ': slot non ammesso'))
            pa = j['accessors'][at['POSITION']]; tri += j['accessors'][pr['indices']]['count'] // 3
            for i in range(3): lo[i] = min(lo[i], pa['min'][i]); hi[i] = max(hi[i], pa['max'][i])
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
        print('  %-18s %6d tri %6.1f KB  x %.3f..%.3f  y %.3f..%.3f  z %.3f..%.3f  %s' % (f[:-4], tri, sz / 1024, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], ','.join(slots)))
    for f, al in sorted(ALFA.items()):
        sa = sorted(al); W_ = sum(q[1] for q in sa) or 1.; acc = 0.; pc = {}
        for (q, w) in sa:
            acc += w / W_
            for P in (.1, .5, .9):
                if P not in pc and acc >= P: pc[P] = q
        med = pc.get(.5, .5); neutro = max(abs(q[0] - .5) for q in sa) < .01; al = [q[0] for q in sa]
        PERC[f] = (pc.get(.1, 0), med, pc.get(.9, 1), min(al), max(al))
        if min(al) < 0 or max(al) > 1: bad.append((f, 'maschera d\'usura (COLOR_0.a) fuori 0..1'))
        elif not neutro and (max(al) - min(al) < .2 or (not .3 <= med <= .7 and f not in ('sanbo.glb',))):   # sanbo: cassa chiusa, l'interno (nascosto) e' riparato e quindi basso
            bad.append((f, 'maschera d\'usura non centrata su 0.5 (mediana %.2f)' % med))
    for f in ('mensola.glb', 'fronte_sansha_n.glb', 'tetto_shinmei_sansha.glb', 'kitsune.glb', 'sakaki.glb'):
        if f in PERC: print('  maschera d\'usura %-24s p10 %.2f  mediana %.2f  p90 %.2f  (min %.2f max %.2f, pesata sull\'area)' % ((f,) + PERC[f]))
    print('CONTROLLO UV/COLORE: %d file, %d primitive, %d problemi' % (len(fl), nprim, len(bad)))
    for x in bad: print('  NON PASSA: %s -> %s' % x)
controlla(OUT)
