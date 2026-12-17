# Modelli «dettaglio» (legno, metalli, ferramenta) per il gioco «Costruisci il tuo kamidana» (shintoinitalia.it).
# Nato come prototipo 2 (proto2/gen_d.py); riusa le primitive del generatore di base senza modificarlo.
#
# COME SI LANCIA (serve il modulo bpy di Blender per Python 3, come per kamidana_modelli.py):
#   python3 kamidana_modelli_dettaglio.py <cartella_uscita> fronti [filtro]
#       le 15 facciate (5 forme x 3 varianti) a porte aperte e a porte chiuse = 30 file:
#       fronte_<issha|sansha|gosha|scala|moderno>_<n|t|r>.glb  e  fronte_<forma>_<var>_c.glb
#       filtro facoltativo: parti di nome separate da virgole (es. «sansha_n,gosha»)
#   python3 kamidana_modelli_dettaglio.py <cartella_uscita> [chiuso]      (modo del prototipo, per i tetti del collega)
#       fronte_sansha_d.glb (+ fronte_sansha_d_chiuso.glb con «chiuso») e i tetti di gen_d_tetti.py, se il file c'e'
#   python3 kamidana_modelli_dettaglio.py <cartella_uscita> tetti         solo i tetti di gen_d_tetti.py
# Il generatore di base si cerca, nell'ordine: variabile KAMIDANA_BASE, kamidana_modelli.py accanto a questo file,
# /home/claude/kgen/gen.py. Alla fine gira il controllo automatico del generatore di base (UV, COLOR_0 RGBA, slot, usura).
# Per il sito i file vanno compressi con tools/kamidana_comprimi.py.
#
# Slot nuovi (il gioco li deve conoscere: vedi la patch dei materiali in proto2/sito_d.py):
#   ENDGRAIN  facce di testa del legno (UV ad anelli centrate sul midollo del pezzo, texture testa_*)
#   BRASSP    fondo punzonato opaco delle piastre di ottone (texture punzone_*), l'orlo resta BRASS lucido
#   KAYATESTA facce di taglio della paglia (canne viste di testa, texture canne_*)          [solo tetti]
#   STRAW     carte con alfa per i ciuffi di paglia (texture paglia_a, alphaTest, doppia faccia) [solo tetti]
import sys, os, math, time, random
QUI = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]; MODO = sys.argv[2] if len(sys.argv) > 2 else ''; CHIUSO = 'chiuso' in sys.argv[2:]
FILTRO = sys.argv[3] if (MODO == 'fronti' and len(sys.argv) > 3) else ''
BASE = os.environ.get('KAMIDANA_BASE') or next((f for f in (os.path.join(QUI, 'kamidana_modelli.py'), '/home/claude/kgen/gen.py') if os.path.exists(f)), None)
src = open(BASE, encoding='utf-8').read().split('\n')
cut = next(i for i, l in enumerate(src) if l.startswith('shelf(); cornice(); teca()'))
end = next(i for i, l in enumerate(src) if l.startswith('fl = [f for f in os.listdir(OUT)'))
src = src[:cut] + ["TETTI = ('shinmei', 'nagare', 'kirizuma', 'kayabuki', 'kasuga', 'piano', 'irimoya', 'taisha')"] + src[end + 3:-2]
sys.argv = ['gen.py', OUT, 'd']
G = {'__name__': 'gen'}; exec(compile('\n'.join(src), 'gen.py', 'exec'), G)
globals().update({k: v for k, v in G.items() if not k.startswith('__')})
NEW = {'ENDGRAIN', 'BRASSP', 'KAYATESTA', 'STRAW'}
G['SLOT'] |= NEW; G['MASK_SLOTS'] |= {'ENDGRAIN', 'BRASSP', 'KAYATESTA'}; G['WOOD'] = ('MAIN', 'SHELF', 'ROOMWOOD')
# ---- livello «medio»: meno tagli lungo le tavole, torniti con meno lati, smussi a un segmento ----
G['CUT'] = .16
for k in list(G['SEGE']): G['SEGE'][k] *= 1.7
G['SEGE']['MAIN'] = .0026 * 1.7; G['SEGE']['ROOF'] = .0026 * 1.7
def nseg_m(r, slot, lo=8, hi=64): return max(lo, min(hi, int(math.ceil(2 * PI * r / G['SEGE'].get(slot, .0044) / 4)) * 4))
G['nseg'] = nseg_m
import bmesh as _bm
class _Ops:
    def __getattr__(self, k): return getattr(_bm.ops, k)
    def bevel(self, tb, **kw): kw['segments'] = 1; return _bm.ops.bevel(tb, **kw)   # smussi a 45 gradi (mentori): un segmento prende luce come una listella
class _BM:
    ops = _Ops()
    def __getattr__(self, k): return getattr(_bm, k)
G['bmesh'] = _BM()
# ---- tinte: piu' differenza tra pezzi contigui (tavole e travi dello stesso legno non sono mai uguali) ----
def tint_d():
    l = .80 + .2 * rnd(); d = (rnd() - .5) * .09; r = (rnd() - .5) * .04
    return (min(1, l * (1 + d + r)), l, min(1, l * (1 - d)), 1.0)
G['tint'] = tint_d

# ---------------- occlusione ambientale per vertice ----------------
AO_DIST = .075; AO_N = 20; AO_K = float(os.environ.get('AO_K', .8))
def _hemi(n):
    out = []
    for i in range(n):
        r = math.sqrt((i + .5) / n); a = i * 2.39996; x, y = r * math.cos(a), r * math.sin(a)
        out.append(Vector((x, y, math.sqrt(max(0., 1 - x * x - y * y)))))
    return out
def bake_ao(bm, C, skip=()):
    from mathutils.bvhtree import BVHTree
    t0 = time.time(); bm.normal_update(); bvh = BVHTree.FromBMesh(bm); D = _hemi(AO_N); cache = {}; nr = 0
    for f in bm.faces:
        fn = f.normal; carta = f.material_index in skip
        for l in f.loops:
            if carta: continue
            v = l.vert; n = v.normal if (f.smooth and v.normal.dot(fn) > .7) else fn
            key = (v.index, round(n.x, 2), round(n.y, 2), round(n.z, 2))
            k = cache.get(key)
            if k is None:
                t1 = n.orthogonal().normalized(); t2 = n.cross(t1); o = v.co + n * .0007 + fn * .0003; occ = 0.
                for d0 in D:
                    d = t1 * d0.x + t2 * d0.y + n * d0.z; h = bvh.ray_cast(o, d, AO_DIST); nr += 1
                    if h[0] is not None and h[1].dot(d) < 0: occ += (1 - h[3] / AO_DIST) ** .6
                ao = 1 - occ / len(D); k = 1 - AO_K * (1 - ao); cache[key] = k
            q = l[C]; l[C] = (q[0] * k, q[1] * k, q[2] * k, q[3])
    print('  AO: %d punti, %.0f s' % (len(cache), time.time() - t0), flush=True)

# orli lucidi dell'ottone: la maschera d'usura (COLOR_0.a) sugli orli resta sotto questo valore, cosi' il gioco non li rende
# a specchio (riflettevano l'ambiente grigio e sembravano argentati). 1.0 = nessun limite.
RIM_A = float(os.environ.get('RIM_A', .7))
TILE_EG = .16   # lato in unita' di gioco della texture testa_c (anelli centrati)
def tris(bm): return sum(len(f.verts) - 2 for f in bm.faces)
class PieceD(Piece):
    def __init__(s, name):
        Piece.__init__(s, name); s.hi = True; s.conti = []; s.t0 = 0
    def sez(s, nome):   # contabilita' dei triangoli per sezione
        t = tris(s.bm); s.conti.append((nome, t - s.t0)); s.t0 = t
    def export(s):
        s.sez('(resto)'); bake_ao(s.bm, s.bm.loops.layers.float_color['Col'], {i for i, n in enumerate(s.slots) if n == 'STRAW'})
        Piece.export(s)
        print('   triangoli per sezione: ' + ', '.join('%s %d' % q for q in s.conti if q[1]), flush=True)
    # ---- facce di testa: le facce nuove perpendicolari alla fibra passano allo slot ENDGRAIN con UV ad anelli ----
    def endgrain(s, n0, Mw, gl, a1l, dims=None, pith=None, cos=.9):
        bm = s.bm; bm.faces.ensure_lookup_table(); R3 = Mw.to_3x3()
        gw = (R3 @ Vector(gl)).normalized(); a1 = (R3 @ Vector(a1l)); a1 = (a1 - gw * a1.dot(gw)).normalized(); a2 = gw.cross(a1)
        an = rnd() * 2 * PI; b1 = a1 * math.cos(an) + a2 * math.sin(an); b2 = gw.cross(b1)
        C = Mw @ Vector((0, 0, 0))
        if pith is None and dims:
            w1, w2 = dims
            if max(w1, w2) / max(1e-6, min(w1, w2)) < 1.9: pith = ((rnd() - .5) * .5 * w1, (rnd() - .5) * .5 * w2)   # trave squadrata: midollo vicino al centro
            else:   # tavola: midollo fuori dalla sezione, dal lato dello spessore
                th = 0 if w1 < w2 else 1; ww = max(w1, w2); o = (.55 + rnd() * 1.3) * ww * (1 if rnd() > .5 else -1)
                o = max(-.07, min(.07, o)); pith = (o, (rnd() - .5) * .3 * ww) if th == 0 else ((rnd() - .5) * .3 * ww, o)
        if pith: C = C + a1 * pith[0] + a2 * pith[1]
        ie = s.si('ENDGRAIN'); L = bm.loops.layers.uv.verify(); n = 0
        for f in bm.faces[n0:]:
            f.normal_update()
            if abs(f.normal.dot(gw)) > cos and s.slots[f.material_index] in WOOD:
                f.material_index = ie; n += 1
                for l in f.loops:
                    d = l.vert.co - C; l[L].uv = (.5 + d.dot(b1) / TILE_EG, .5 + d.dot(b2) / TILE_EG)
        return n
    def box(s, w, h, d, x, y, z, slot='MAIN', rot=None, bev=.003, grain=None, M=None, seg=None, smooth=True, warp=False, cuts=True, eg=True, open_ends=False, drop=None):
        # open_ends: toglie le due facce di testa (pezzo che entra in altri pezzi alle due estremita': listelli delle grate, colonnine)
        n0 = len(s.bm.faces)
        Piece.box(s, w, h, d, x, y, z, slot, rot, bev, grain, M, seg, smooth, warp, cuts)
        dims = (w, h, d); g = grain if grain is not None else dims.index(max(dims))
        m = T(x, y, z) @ (rot if rot is not None else I4); Mw = (M @ m) if M is not None else m
        e = [Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))]
        if open_ends or drop is not None:   # drop: direzione (mondo) della faccia nascosta da togliere (es. contro un tavolato)
            bm = s.bm; bm.faces.ensure_lookup_table(); gw = (Mw.to_3x3() @ e[g]).normalized(); kill = []
            for f in bm.faces[n0:]:
                f.normal_update()
                if (open_ends and abs(f.normal.dot(gw)) > .99) or (drop is not None and f.normal.dot(Vector(drop)) > .99): kill.append(f)
            if kill: bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY'); bm.faces.ensure_lookup_table()
            if open_ends: return
        if eg and slot in WOOD and sorted(dims)[1] <= .07:
            o = [i for i in range(3) if i != g]
            s.endgrain(n0, Mw, e[g], e[o[0]], dims=(dims[o[0]], dims[o[1]]))
    def planks(s, w, h, d, x, y, z, slot='MAIN', L=0, A=2, n=None, pw=.055, gap=.0013, bev=.0018, seg=None, M=None, rot=None, step=.0007):
        # come Piece.planks, con fughe un po' piu' larghe (gola) e tavole non complanari (scarto nello spessore e lieve rotazione)
        dims = [w, h, d]; tot = dims[A]; n = n or max(2, int(round(tot / pw))); th = 3 - L - A
        ws = [1 + (rnd() - .5) * .3 for _ in range(n)]; k = tot / sum(ws); pos = -tot / 2
        base = (M if M is not None else I4) @ T(x, y, z) @ (rot if rot is not None else I4)
        for q in ws:
            ww = q * k; dd = list(dims); dd[A] = ww - gap; c = [0, 0, 0]; c[A] = pos + ww / 2
            c[th] = (rnd() - .5) * step if dims[th] < .03 else 0.
            rr = R((rnd() - .5) * .006, 'XYZ'[L]) if (dims[th] < .03 and step) else I4
            s.box(dd[0], dd[1], dd[2], c[0], c[1], c[2], slot, bev=bev, grain=L, M=base @ T(*c) @ rr @ T(*[-q_ for q_ in c]), seg=seg, warp=True); pos += ww
    def lathe(s, prof, x, y, z, slot='VESSEL', seg=48, M=None, rip=None, hs=None, raw=False):
        # come Piece.lathe; i punti del profilo con raggio nullo all'inizio o alla fine diventano un polo (ventaglio di triangoli)
        if s.hi and seg > 8 and not raw:
            r0 = max(q[0] for q in prof)
            if r0 >= .012 and slot != 'BRASS': prof = rich(prof)
            seg = hs or G['nseg'](r0, slot, hi=64 if r0 >= .05 else 40)
        tb = newbm(); L = tb.loops.layers.uv.verify(); rings = []; cl = [0]; last = len(prof) - 1
        for i in range(1, len(prof)): cl.append(cl[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
        rm = max(q[0] for q in prof); sc = uvs(slot); ou, ov = rnd(), rnd()
        for a, (r, yy) in enumerate(prof):
            if r <= 2e-4 and a in (0, last): rings.append([tb.verts.new((0, yy, 0))] * seg); continue
            ring = []
            for i in range(seg):
                an = 2 * PI * i / seg; rr = max(r, 2e-4)
                if rip and r > 1e-3: rr *= 1 + rip[1] * math.cos(rip[0] * an)
                ring.append(tb.verts.new((rr * math.cos(an), yy, -rr * math.sin(an))))
            rings.append(ring)
        for a in range(len(prof) - 1):
            for i in range(seg):
                j = (i + 1) % seg; q = ((rings[a][i], (i, a)), (rings[a][j], (i + 1, a)), (rings[a + 1][j], (i + 1, a + 1)), (rings[a + 1][i], (i, a + 1)))
                vv = []; uu = []
                for v, t in q:
                    if v not in vv: vv.append(v); uu.append(t)
                if len(vv) < 3: continue
                f = tb.faces.new(vv)
                for l, (ii, aa) in zip(f.loops, uu): l[L].uv = (ii / seg * 2 * PI * rm * sc + ou, cl[aa] * sc + ov)
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
        m = T(x, y, z); s.merge(tb, slot, (M @ m) if M is not None else m)
    def merge(s, tb, slot, M=None, smooth=True, col=None):
        if M is not None and M.to_3x3().determinant() < 0: bmesh.ops.reverse_faces(tb, faces=tb.faces[:])
        Piece.merge(s, tb, slot, M, smooth, col)
    def mergeS(s, tb, fslots, M=None, col=None):
        # come merge, ma con uno slot per faccia
        tb.loops.layers.uv.verify(); C = tb.loops.layers.float_color.get('Col') or tb.loops.layers.float_color.new('Col')
        tb.faces.ensure_lookup_table()
        for f, sl in zip(tb.faces, fslots):
            f.material_index = s.si(sl); f.smooth = True
            for l in f.loops: l[C] = col or WHITE
        if M is not None:
            if M.to_3x3().determinant() < 0: bmesh.ops.reverse_faces(tb, faces=tb.faces[:])
            bmesh.ops.transform(tb, matrix=M, verts=tb.verts)
        me = bpy.data.meshes.new('tmp'); tb.to_mesh(me); tb.free(); s.bm.from_mesh(me); bpy.data.meshes.remove(me)

# limite della maschera d'usura sugli orli d'ottone: si aggancia a wear_mask del generatore di base (stessa firma)
_wear0 = G['wear_mask']
def _wear_rim(bm, col_layer, *a, **kw):
    _wear0(bm, col_layer, *a, **kw)
    sl = kw.get('slots')
    if RIM_A >= 1 or not sl or 'BRASS' not in sl or 'BRASSP' not in sl: return
    ib = sl.index('BRASS'); ip = sl.index('BRASSP')
    # orlo = facce BRASS della stessa piastra di un fondo punzonato (tre anelli: fianco, orlo esterno, orlo interno)
    vs = set(v for f in bm.faces if f.material_index == ip for v in f.verts); fb = [f for f in bm.faces if f.material_index == ib]; rim = set()
    for it in range(3):
        nuovi = [f for f in fb if f not in rim and any(v in vs for v in f.verts)]
        rim.update(nuovi); vs.update(v for f in nuovi for v in f.verts)
    for f in rim:
            for l in f.loops:
                q = l[col_layer]
                if q[3] > RIM_A: l[col_layer] = (q[0], q[1], q[2], RIM_A + (q[3] - RIM_A) * .25)
G['wear_mask'] = _wear_rim

# ================= FERRAMENTA =================
def inset(poly, dd):
    # poligono (antiorario) spostato verso l'interno di dd (giunzione a spigolo vivo)
    n = len(poly); out = []
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e0 = (p1 - p0).normalized(); e1 = (p2 - p1).normalized()
        n0 = Vector((-e0.y, e0.x)); n1 = Vector((-e1.y, e1.x)); b = (n0 + n1)
        if b.length < 1e-6: b = n0
        b.normalize(); k = dd / max(.35, b.dot(n0)); q = p1 + b * k; out.append((q.x, q.y))
    return out
def area2(poly): return sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly))) / 2
def plate(p, poly, M, th=.0011, rw=.0013, rh=.00045, ground='BRASSP', rim=True):
    """Piastra d'ottone sagomata: spessore visibile, orlo ribattuto lucido (BRASS) e fondo incassato punzonato (ground).
    poly: contorno (x, y) nel piano della piastra; la piastra sta su z = 0 e sporge verso +z. Nessuna faccia sotto.
    v4: orlo basso e quasi piano (le due facce dell'orlo restano entro ~25 gradi dal piano della piastra): prima le facce
    erano ripide, a luce radente prendevano il riflesso grigio dell'ambiente e l'orlo sembrava argentato."""
    if area2(poly) < 0: poly = poly[::-1]
    tb = newbm(); L = tb.loops.layers.uv.verify(); sc = 2.0; ou, ov = rnd(), rnd(); fs = []
    if rim:
        rhe = rh * .62; rw = rw * .85
        prof = [(0, 0), (0, th), (max(rw * .45, rhe * 2.3), th + rhe), (rw, th + rhe * .1)]
    else:
        prof = [(0, 0), (0, th * .8), (rw * .3, th)]
    rings = [[tb.verts.new((q[0], q[1], z)) for q in inset(poly, dd)] for (dd, z) in prof]
    n = len(poly)
    for a in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n; f = tb.faces.new((rings[a][i], rings[a][j], rings[a + 1][j], rings[a + 1][i])); fs.append('BRASS')
    cap = tb.faces.new(rings[-1]); fs.append(ground if rim else 'BRASS')
    for f in tb.faces:
        for l in f.loops: l[L].uv = (l.vert.co.x * sc + ou, l.vert.co.y * sc + ov)
    # il coperchio va triangolato (puo' essere concavo); le facce nuove ereditano lo slot del coperchio
    nb = len(tb.faces); res = bmesh.ops.triangulate(tb, faces=[cap]); tb.faces.ensure_lookup_table()
    fs = fs[:-1]; fl = list(tb.faces); slots = []
    capset = set(res['faces'])
    for f in fl: slots.append((ground if rim else 'BRASS') if f in capset else None)
    k = 0
    for i, f in enumerate(fl):
        if slots[i] is None: slots[i] = fs[k]; k += 1
    p.mergeS(tb, slots, M)
NAIL = lambda r: [(r, 0), (r * .62, r * .55), (.0001, r * .75)]
def nail(p, M, r=.0011, seg=6):
    # testa di chiodo a calotta (la faccia guarda verso +z del riferimento M). seg >= 8: calotta liscia (lati sotto i 50 gradi)
    p.lathe(NAIL(r), 0, 0, 0, 'BRASS', seg=seg, M=M @ R(PI / 2, 'X'), raw=True)
def rect(w, h, c=0.):
    # rettangolo centrato con angoli smussati di c
    x, y = w / 2, h / 2
    if not c: return [(-x, -y), (x, -y), (x, y), (-x, y)]
    return [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)]
def spade(w, Lg, tip):
    # bandella che si assottiglia e termina a punta di lancia arrotondata (sagoma semplice, nessun motivo)
    w2 = w * .82; return [(0, -w / 2), (Lg, -w2 / 2), (Lg + tip * .45, -w2 * .62), (Lg + tip, 0), (Lg + tip * .45, w2 * .62), (Lg, w2 / 2), (0, w / 2)]
def lplate(a, b, w, c=.0012):
    # piastra d'angolo a L: braccio lungo x (a) e lungo y (b), larghezza w, estremita' smussate
    return [(0, 0), (a - c, 0), (a, c), (a, w - c), (a - c, w), (w, w), (w, b - c), (w - c, b), (c, b), (0, b - c)]
def F(x, y, z, nrm='z', s=1, spin=0.):
    # riferimento per piastre e chiodi: origine (x, y, z), faccia verso +nrm (s=1) o -nrm
    base = {'z': I4 if s > 0 else R(PI, 'Y'), 'x': R(PI / 2, 'Y') if s > 0 else R(-PI / 2, 'Y'), 'y': R(-PI / 2, 'X') if s > 0 else R(PI / 2, 'X')}[nrm]
    return T(x, y, z) @ base @ R(spin, 'Z')
def rosetta(p, M, sc=1., seg=12):
    # borchia a rosetta (kugikakushi): coppa a otto lobi lievi, piu' cupola centrale; profilo con orlo
    pr = [(.007, 0), (.0063, .001), (.0043, .0013), (.0027, .0024), (.0001, .0029)]
    p.lathe([(r * sc, y * sc) for (r, y) in pr], 0, 0, 0, 'BRASS', seg=seg, M=M @ R(PI / 2, 'X'), rip=(8, .07) if seg >= 12 else None, raw=True)
def stud(p, M, sc=.6): nail(p, M, .0033 * sc * .9)
def peg(p, M, r=.0019, out=.0016, L=.01):
    # perno (komisen) che attraversa l'incastro: la testa sporge di poco, ha lo spigolo smussato e mostra la venatura di testa
    c = min(.0005, r * .3); n0 = len(p.bm.faces)
    p.lathe([(r, -L), (r, out - c), (r - c, out), (.0001, out)], 0, 0, 0, 'MAIN', seg=6, M=M @ R(PI / 2, 'X'), raw=True)
    p.endgrain(n0, M, (0, 0, 1), (1, 0, 0), pith=(0, 0), cos=.8)

def hinge(p, M, k, sg_list, H=.026, nk=5, rk=.0034, strap=.034, w=.0105, nn=3, nseg=6, kb=3):
    # cerniera: nocche alternate con fessure, perno con testine a calotta sopra e sotto; bandelle sagomate con orlo e chiodi.
    # M: riferimento sull'asse del cardine (y lungo l'asse, x verso l'anta con segno k). nn: chiodi per bandella (0..3)
    hk = H / nk
    for i in range(nk):
        y0 = -H / 2 + hk * i + .00025
        pr = [(rk * .9, y0), (rk, y0 + .0004), (rk, y0 + hk - .0009), (rk * .9, y0 + hk - .0005)] if kb == 3 else [(rk, y0), (rk, y0 + hk - .0009), (rk * .9, y0 + hk - .0005)]
        p.lathe(pr, 0, 0, 0, 'BRASS', seg=8, M=M, raw=True)
    for e in (-1, 1): p.lathe(NAIL(rk * .55), 0, 0, 0, 'BRASS', seg=8, M=M @ T(0, e * (H / 2 + .0001), 0) @ (I4 if e > 0 else R(PI, 'X')), raw=True)
    for sg in sg_list:   # bandella sulla faccia sg (+1 dentro, -1 fuori) dell'anta
        # v4: la bandella guarda fuori dalla faccia sg e si allunga verso l'anta (segno k); prima su una delle due ante della
        # coppia la bandella esterna era girata verso il legno e non si vedeva
        Mb = M @ T(0, 0, sg * .0065) @ (I4 if sg > 0 else R(PI, 'Y')) @ (I4 if (k * sg) > 0 else Matrix.Diagonal((-1, 1, 1, 1)))
        plate(p, spade(w, strap * .62, strap * .38), Mb @ T(rk * .7, 0, 0))
        if sg < 0:
            for xx in (strap * .3, strap * .62, strap * .86)[3 - nn:]: nail(p, Mb @ T(rk * .7 + xx, 0, .0013), seg=nseg)

def ringpull(p, M, R0=.0082, rr=.0011, rs=16, rseg=6):
    # bocchetta tonda (zagane) con orlo e fondo punzonato, occhiello e maniglia ad anello che pende
    poly = [(R0 * math.cos(2 * PI * i / 16), R0 * math.sin(2 * PI * i / 16)) for i in range(16)]
    plate(p, poly, M, th=.001, rw=.0015, rh=.0005)
    p.lathe([(.0022, .0016), (.0018, .0029), (.0001, .0031)], 0, 0, 0, 'BRASS', seg=8, M=M @ R(PI / 2, 'X'), raw=True)   # borchia centrale
    p.tube([(0, -.0004 - .0022 * (1 - math.cos(PI * t / 6)), .0021 + .0026 * math.sin(PI * t / 6)) for t in range(5)], .0006, 'BRASS', seg=4, M=M)   # occhiello
    # anello: pende verso il basso, lievemente staccato dalla piastra
    Rr = .0068; cy = -.0024 - Rr
    p.tube([(Rr * math.sin(2 * PI * t / rs), cy + Rr * math.cos(2 * PI * t / rs), .0036 + .0006 * math.cos(2 * PI * t / rs)) for t in range(rs + 1)], rr, 'BRASS', seg=rseg, M=M)

def capbeam(p, Mw, w, h, sl=.009, nails=True, ground='BRASSP', nseg=6):
    # copritestata di una trave: piastra frontale con orlo e fondo punzonato, maniche sui quattro lati con chiodi.
    # Mw: riferimento sulla faccia di testa, +z fuori dalla trave, x lungo la larghezza w, y lungo l'altezza h
    e = .0007
    plate(p, rect(w + 2 * e, h + 2 * e, min(w, h) * .12), Mw, th=.0011, rw=min(.0022, min(w, h) * .16), rh=.0005, ground=ground)
    for (ww, hh, xx, yy) in ((w + 2 * e, .0009, 0, h / 2 + e - .00045), (w + 2 * e, .0009, 0, -h / 2 - e + .00045), (.0009, h, w / 2 + e - .00045, 0), (.0009, h, -w / 2 - e + .00045, 0)):
        p.box(ww, hh, sl, xx, yy, -sl / 2 + .0006, 'BRASS', M=Mw, bev=.0003, eg=False)
    if nails:
        for (xx, yy, nrm, sg) in ((0, h / 2 + e, 'y', 1), (0, -h / 2 - e, 'y', -1), (w / 2 + e, 0, 'x', 1), (-w / 2 - e, 0, 'x', -1)):
            for t in ((-.25, .25) if (nrm == 'y' and w > .03) or (nrm == 'x' and h > .03) else (0,)):
                ox = t * w if nrm == 'y' else 0; oy = t * h if nrm == 'x' else 0
                nail(p, Mw @ F(xx + ox, yy + oy, -sl * .55, nrm, sg), .0009, seg=nseg)

def koshi(p, x0, x1, y0, y1, z, dep, M, cell=.0122, bw=.0027, drop=None):
    # grata koshi: listelli verticali passanti e orizzontali a mezzo legno (geometria vera); le teste stanno nel telaio
    w, h = x1 - x0, y1 - y0; nv = max(1, int(round(w / cell)) - 1); nh = max(1, int(round(h / cell)) - 1)
    for i in range(1, nv + 1):
        p.box(bw, h, dep, x0 + w * i / (nv + 1), (y0 + y1) / 2, z, M=M, bev=0, grain=1, cuts=False, eg=False, open_ends=True, drop=drop)
    for j in range(1, nh + 1):
        p.box(w, bw, dep * .78, (x0 + x1) / 2, y0 + h * j / (nh + 1), z, M=M, bev=0, grain=0, cuts=False, eg=False, open_ends=True, drop=drop)

# ---- parametri della facciata in costruzione (li imposta front_d) ----
CL = False      # ante chiuse: la ferramenta della faccia interna non si vede e non si fa
LIGHT = False   # gosha (dieci ante): ferramenta alleggerita per anta
NS = 8          # lati delle teste dei chiodi in vista

def leaf_d(p, hx, yc, lw, oh, d, ang=1.83):
    # anta a grata: telaio con tenoni passanti e perni, grata in alto, pannello a due specchiature sotto; ferramenta
    M = T(hx, yc, ZF + .006) @ R(-d * ang, 'Y'); k = -d; hh = oh - .008
    def B(w, h, dd, x, y, z=0., **kw): p.box(w, h, dd, k * x, y, z, M=M, **kw)
    B(.013, hh, .013, .0065, 0, bev=.0018, grain=1); B(.013, hh, .013, lw - .0065, 0, bev=.0018, grain=1)
    ym = -hh / 2 + .108
    # traverse con il tenone che attraversa il montante: si vede la testa del tenone (venatura di testa) sul fianco del montante
    for (hy, yy) in ((.016, hh / 2 - .008), (.02, -hh / 2 + .01), (.014, ym)):
        B(lw - .026, hy, .013, lw / 2, yy, grain=0, bev=.0018)
        for xe in ((.0005, lw - .0005) if not LIGHT else (lw - .0005,)):
            B(.0012, hy * .55, .0055, xe, yy, grain=0, bev=0)          # testa del tenone a filo, appena rilevata
    yl0, yl1 = -hh / 2 + .02, ym - .007; ylc = (yl0 + yl1) / 2
    B(lw - .026, yl1 - yl0, .004, lw / 2, ylc, grain=1, bev=0)
    B(.008, yl1 - yl0, .011, lw / 2, ylc, grain=1, bev=.0015)
    pw = (lw - .026 - .008) / 2
    for c in (.013 + pw / 2, lw - .013 - pw / 2):
        B(pw - .009, yl1 - yl0 - .012, .0075, c, ylc, grain=1, bev=.0024)
    koshi(p, k * .013 if k > 0 else -(lw - .013), k * (lw - .013) if k > 0 else -.013, ym + .007, hh / 2 - .016, 0, .008, M, cell=.0145 if LIGHT else .0122)
    # perni nei giunti del telaio (faccia esterna)
    for yy in (hh / 2 - .008, -hh / 2 + .01, ym):
        for xe in ((.0065, lw - .0065) if not LIGHT else (lw - .0065,)): peg(p, M @ T(k * xe, yy, -.0065) @ R(PI, 'X'), r=.0013, out=.0009, L=.006)
    p.sez('ante: legno')
    # cerniere (due): bandella esterna; ad anta aperta anche quella interna (di sbieco si vede), tranne nella gosha.
    # Le piastre a L e la maniglia stanno solo fuori: aperta, la faccia interna e' quasi sempre nascosta dai pannelli
    for yh in (hh / 2 - .034, -hh / 2 + .042):
        hinge(p, M @ T(0, yh, 0), k, (-1,) if (CL or LIGHT) else (-1, 1), nk=3 if LIGHT else 5, nn=2 if LIGHT else 3, nseg=NS, kb=2 if LIGHT else 3)
    # piastre d'angolo a L sul montante di battuta, sulla faccia esterna (e interna se aperta)
    for sg in (-1,):
        for yy, e in ((hh / 2, -1), (-hh / 2, 1)):
            Mc = M @ T(k * lw, yy, sg * .0065) @ (I4 if sg > 0 else R(PI, 'Y')) @ Matrix.Diagonal(((-k if sg > 0 else k), e, 1, 1))
            plate(p, lplate(.026, .026, .0065), Mc, rw=.0011)
            for (xx, yy2) in ((((.0033, .0033), (.019, .0033), (.0033, .019)) if not LIGHT else ((.019, .0033), (.0033, .019))) if sg < 0 else ()):
                nail(p, Mc @ T(xx, yy2, .0012) @ Matrix.Diagonal(((-k if sg > 0 else k), e, 1, 1)), .0009, seg=NS)
        # bocchetta con maniglia ad anello sul montante di battuta
        if sg < 0: ringpull(p, M @ T(k * (lw - .0105), ym + .028, sg * .0065) @ R(PI, 'Y'), R0=.0074, rs=12 if LIGHT else 16, rseg=5 if LIGHT else 6)
    p.sez('ante: ferramenta')

TURNO = lambda r, h: TURN(r, h)[1:-1]
# tornito leggero (gosha): base e capitello con meno anelli
TURNL = lambda r, h: [(r * 1.28, 0), (r * 1.3, .004), (r * 1.08, .009), (r, .0125), (r, h - .044), (r * 1.13, h - .041), (r * 1.13, h - .034), (r, h - .031), (r, h)]   # tornito senza le due testate (nascoste: appoggio e incastro)
TURN = lambda r, h: [(.0001, 0), (r * 1.28, 0), (r * 1.33, .0025), (r * 1.3, .005), (r * 1.18, .0072), (r * 1.08, .009), (r, .0125),
                     (r, h - .046), (r * 1.06, h - .044), (r * 1.14, h - .041), (r * 1.14, h - .035), (r * 1.06, h - .032), (r, h - .03),
                     (r, h), (.0001, h)]
GIB = [(.0092, 0), (.0092, .003), (.0052, .007), (.0052, .009), (.0086, .015), (.0084, .019), (.0052, .026), (.0018, .0305), (.0001, .033)]
def nemaki(p, x, y, z, r, h=.0068, seg=16):
    # fascia d'ottone al piede di un pilastro (nemaki kanagu): bordo superiore smussato, si appoggia sul piano sottostante
    p.lathe([(r + .0013, 0), (r + .0016, .0005), (r + .0016, h - .0012), (r + .0009, h), (r - .0002, h)], x, y, z, 'BRASS', seg=seg, raw=True)

# ================= FACCIATE =================
def front_d(shape, var, closed=False, nome=None):
    """Facciata «dettaglio»: stessa origine, ingombro d'appoggio e aperture di front() del generatore di base."""
    global CL, LIGHT, NS
    CL = closed; LIGHT = shape == 'gosha'; NS = 8; G['CUT'] = .26 if LIGHT else .16
    MOD = shape == 'moderno'; SC = shape == 'scala'
    Wd, ops, doors, yb, oh = FR[shape]; H = .6 if var == 't' else .46; Y0 = .17 if var == 'r' else .05; TOP = Y0 + H; oh += H - .46
    nome = nome or 'fronte_%s_%s%s' % (shape, var, '_c' if closed else '')
    p = PieceD(nome); p.si('MAIN'); p.si('INNER')
    # --- zoccolo ---
    for fx in ((-1, 0, 1) if Wd > .9 else (-1, 1)): p.box(.034, .0085, D + .05, fx * (Wd / 2 + .018), .00425, ZC, grain=2, bev=.002)
    if MOD:   # due fasce e una fuga d'ombra: niente modanature
        p.box(Wd + .1, .0215, D + .06, 0, .0085 + .01075, ZC, bev=.003, grain=0)
        p.box(Wd + .084, .004, D + .044, 0, .03 + .002, ZC, bev=0, grain=0)
        p.box(Wd + .06, .0165, D + .03, 0, .034 + .00825, ZC, bev=.002, grain=0)
    else:     # zoccolo a modanature
        p.box(Wd + .1, .0135, D + .06, 0, .0085 + .00675, ZC, bev=.004, grain=0)
        p.box(Wd + .088, .004, D + .049, 0, .022 + .002, ZC, bev=.0012, grain=0)
        p.box(Wd + .076, .0125, D + .039, 0, .026 + .00625, ZC, bev=.0052, grain=0)
        p.box(Wd + .062, .0035, D + .031, 0, .0385 + .00175, ZC, bev=.001, grain=0)
        p.box(Wd + .052, .0085, D + .026, 0, .042 + .00425, ZC, bev=.0025, grain=0)
    p.sez('zoccolo')
    # --- variante rialzata: pilastri con fascia d'ottone al piede, nuki passanti con testa a vista, cunei e perni ---
    if var == 'r':
        nx = 5 if Wd > 1.3 else 4 if Wd > .9 else 3; y0p = .0505; hp = Y0 - y0p
        xs_ = [(a / (nx - 1) - .5) * (Wd - .06) for a in range(nx)]; zs_ = [ZC + sz * (D / 2 - .03) for sz in (-1, 1)]
        for x in xs_:
            for z in zs_:
                p.lathe([(.017, 0), (.017, hp)], x, y0p, z, 'MAIN', seg=G['nseg'](.017, 'MAIN'), raw=True)   # testate nascoste
                if MOD: continue
                nemaki(p, x, y0p, z, .017, seg=12 if LIGHT else 16)
        yn = y0p + hp * .5; ys = yn - .017
        for z in zs_:
            p.box(Wd - .002, .016, .012, 0, yn, z, grain=0, bev=.002)
            if not MOD:
                for sx in (-1, 1): p.box(.0035, .023, .0068, sx * (Wd / 2 - .0075), yn, z, grain=1, bev=.0006)   # cuneo
        for sx in (-1, 1):
            p.box(.012, .016, D - .01, sx * (Wd / 2 - .03), ys, ZC, grain=2, bev=.002)
            if not MOD:
                for sz in (-1, 1): p.box(.0068, .023, .0035, sx * (Wd / 2 - .03), ys, ZC + sz * (D / 2 - .0105), grain=1, bev=.0006)
        if not MOD:
            for x in xs_: peg(p, T(x, yn, zs_[1] + .006), r=.0016, out=.0011, L=.008)
        p.sez('pilastri (rialzata)')
    # --- basamento ---
    zf = ZC + D / 2
    if MOD:   # due fasce con una fuga d'ombra
        h1 = yb * .5 - .0015
        p.box(Wd, h1, D, 0, Y0 + h1 / 2, ZC, grain=0, bev=.002)
        p.box(Wd - .004, .003, D - .004, 0, Y0 + h1 + .0015, ZC, grain=0, bev=0)
        p.box(Wd, yb - h1 - .003, D, 0, Y0 + h1 + .003 + (yb - h1 - .003) / 2, ZC, grain=0, bev=.002)
    else:
        p.box(Wd, yb - .006, D, 0, Y0 + (yb - .006) / 2, ZC, grain=0)
        for yy in (Y0 + .006, Y0 + yb - .016): p.box(Wd, .009, .005, 0, yy, zf + .0025, grain=0, bev=.0012)
        nx = max(4, int(round(Wd / (.17 if LIGHT else .1375)))); xs = [-Wd / 2 + .006 + (Wd - .012) * i / nx for i in range(nx + 1)]
        for i, x in enumerate(xs):
            p.box(.011, yb - .03, .005, x, Y0 + (yb - .006) / 2 - .0015, zf + .0025, grain=1, bev=.0012)
            if i < nx: p.box(xs[i + 1] - x - .022, yb - .046, .0042, (x + xs[i + 1]) / 2, Y0 + (yb - .006) / 2 - .0015, zf + .0021, grain=0, bev=.0018)
        for sx in (-1, 1):   # piastre d'angolo che abbracciano lo spigolo del basamento (davanti e fianco), con chiodi
            for yy in (Y0 + .0025, Y0 + yb - .0285):
                Mf = T(sx * Wd / 2, yy, zf + .005) @ Matrix.Diagonal((-sx, 1, 1, 1))
                plate(p, rect(.03, .019, .002), Mf @ T(.015, .0095, 0), rw=.0012)
                Ms = T(sx * (Wd / 2 + .0002), yy, zf + .005) @ R(sx * PI / 2, 'Y') @ Matrix.Diagonal((sx, 1, 1, 1))
                plate(p, rect(.03, .019, .002), Ms @ T(.015, .0095, 0), rw=.0012)
                for q in (.006, .022):
                    for r_ in ((.005, .014) if not LIGHT else (.0095,)):
                        nail(p, Mf @ T(q, r_, .0013), .001, seg=NS); nail(p, Ms @ T(q, r_, .0013), .001, seg=NS)
    p.sez('basamento')
    # --- ballatoio: tavolato con gole e tavole non complanari, bordo profilato; perni di fissaggio sulle tavole ---
    z1d = ZF if SC else -.004
    p.planks(Wd + .04, .010, z1d - (ZC - .195), 0, Y0 + yb - .005, (z1d + ZC - .195) / 2, L=0, A=2, n=6 if LIGHT else 8, bev=.0018)
    if not SC: p.box(Wd + .05, .007, .007, 0, Y0 + yb - .0085, z1d - .0035, grain=0, bev=.0025)
    if not MOD:
        for sx in (-1, 1):
            for zz in lin(ZC - .19, z1d - .012, 4 if LIGHT else 6): peg(p, T(sx * (Wd / 2 + .008), Y0 + yb, zz) @ R(-PI / 2, 'X'), r=.0012, out=.0004, L=.006)
    p.sez('ballatoio')
    yd = Y0 + yb
    # --- balaustra (koran) sul ballatoio: aperta davanti alla porta centrale ---
    if not MOD and not SC:
        zr = -.0105; hr = .036; xr = Wd / 2 + .022
        def post(x, z):
            p.box(.0095, hr + .006, .0095, x, yd + (hr + .006) / 2, z, grain=1, bev=.0015)
            p.lathe(GIB, 0, 0, 0, 'BRASS', seg=8 if LIGHT else 10, raw=True, M=T(x, yd + hr + .006, z) @ Matrix.Diagonal((.62, .62, .62, 1)))
            if not LIGHT: p.box(.0103, .0045, .0103, x, yd + hr + .0008, z, 'BRASS', bev=.0004, eg=False)
        def baluster(x, z): p.box(.0035, hr - .015, .0035, x, yd + .0115 + (hr - .015) / 2, z, grain=1, bev=0, cuts=False, eg=False, open_ends=True)
        def rail(xa, xb, z):
            L_ = abs(xb - xa); c = (xa + xb) / 2
            p.box(L_, .0055, .0065, c, yd + hr - .0005, z, grain=0, bev=.0015)
            p.box(L_, .004, .004, c, yd + .012, z, grain=0, bev=.001)
            n = max(1, int(L_ / (.04 if LIGHT else .028)))
            for i in range(1, n): baluster(xa + (xb - xa) * i / n, z)
        gap = dict(ops)[0] / 2 + .015
        for sx in (-1, 1):
            rail(sx * gap, sx * (xr - .005), zr); post(sx * gap, zr); post(sx * xr, zr)
            zb = ZC + .01
            p.box(.0065, .0055, zr - zb, sx * xr, yd + hr - .0005, (zr + zb) / 2, grain=2, bev=.0015)
            p.box(.004, .004, zr - zb, sx * xr, yd + .012, (zr + zb) / 2, grain=2, bev=.001)
            nn = int((zr - zb) / .028)
            for i in range(1, nn): baluster(sx * xr, zb + (zr - zb) * i / nn)
            post(sx * xr, zb)
        p.sez('balaustra')
    # --- corpo ---
    fy = Y0 + yb; wh = H - yb
    for sx in (-1, 1):
        for z in (ZF - .016, ZC - D / 2 + .016):
            if MOD: p.cyl(.016, .016, wh, sx * (Wd / 2 - .016), fy + wh / 2, z)
            else: p.lathe(TURNL(.0155, wh) if (LIGHT and z < ZC) else TURNO(.0155, wh), sx * (Wd / 2 - .016), fy, z, 'MAIN', seg=16 if (z > ZC and not LIGHT) else 12, raw=True)
        p.planks(.012, wh - .024, D - .03, sx * (Wd / 2 - .014), fy + (wh - .024) / 2, ZC, L=2, A=1, pw=.072 if LIGHT else .058, gap=.0009, step=.0005)
        if not MOD:
            # nuki passante sul fianco: esce dai pilastri d'angolo con la testa a vista e un cuneo (kusabi) che lo blocca
            p.box(.007, .016, D + .012, sx * (Wd / 2 - .005), fy + wh * .55, ZC, grain=2, bev=.0018)
            for zz in (ZF - .016, ZC - D / 2 + .016):
                ze = zz + (.0145 if zz > ZC else -.0145)
                p.box(.0085, .0065, .0034, sx * (Wd / 2 - .005), fy + wh * .55 + .0115, ze, grain=1, bev=.0006)   # cuneo
                peg(p, T(sx * (Wd / 2 + .0005), fy + wh * .55, zz + (.025 if zz > ZC else -.025)) @ R(sx * PI / 2, 'Y'), r=.0016, out=.001, L=.008)
    p.box(Wd - .03, wh, .01, 0, fy + wh / 2, ZC - D / 2 + .012, 'INNER', bev=0, grain=1)
    p.sez('corpo')
    # --- trave di sommita' (keta): testate a vista (venatura di testa), piastre d'angolo a L sui due lati con chiodi ---
    p.box(Wd + .03, .024, D + .03, 0, TOP - .012, ZC, grain=0, bev=.004)
    zt = ZC + (D + .03) / 2
    posts = [sx * (Wd / 2 - .016) for sx in (-1, 1)] + [ox + sx * (ow / 2 + .006) for (ox, ow) in ops for sx in (-1, 1)]
    if MOD:
        p.box(Wd + .02, .003, .004, 0, TOP - .0245, zt - .0035, grain=0, bev=0)   # fuga sotto la keta
    else:
        p.box(Wd + .036, .006, .006, 0, TOP - .021, zt - .001, grain=0, bev=.002)
        for sx in (-1, 1):
            xe = sx * (Wd + .03) / 2
            Mf = T(xe, TOP - .0235, zt) @ Matrix.Diagonal((-sx, 1, 1, 1))
            plate(p, lplate(.036, .023, .0085, .0015), Mf, rw=.0013)
            Ms = T(xe, TOP - .0235, zt) @ R(sx * PI / 2, 'Y') @ Matrix.Diagonal((sx, 1, 1, 1))
            plate(p, lplate(.036, .023, .0085, .0015), Ms, rw=.0013)
            for (q, r_) in ((.0042, .0042), (.017, .0042), (.03, .0042), (.0042, .017)):
                nail(p, Mf @ T(q, r_, .0013), .001, seg=NS); nail(p, Ms @ T(q, r_, .0013), .001, seg=NS)
        for x in posts: p.box(.026, .011, .022, x, TOP - .0295, ZF - .004, grain=0, bev=.0025)
        xs = [(-Wd / 2 + .02) + i * .0275 for i in range(int((Wd - .04) / .0275) + 1)]
        for x in xs:   # dentelli (travetti di gronda finti) con copritestata a manica e chiodo
            if min(abs(x - q) for q in posts) < .02: continue
            p.box(.0085, .0085, .011, x, TOP - .024 - .0043, zt - .0055, grain=2, bev=0, cuts=False)
            p.box(.0093, .0093, .0032, x, TOP - .024 - .0043, zt - .0011, 'BRASS', bev=0 if LIGHT else .0004, eg=False)
            if not LIGHT: nail(p, F(x, TOP - .024 - .0043, zt + .0005), .0009, seg=NS)
    p.sez('keta e dentelli')
    # --- architrave (nageshi) con copritestata d'ottone, soglia, cunei; borchie ai pilastri ---
    hT = H - yb - oh; yc = fy + oh / 2
    p.planks(Wd - .03, hT, .012, 0, fy + oh + hT / 2, ZF - .017, L=0, A=1, n=2 if hT > .07 else 1, gap=.0009, step=.0005)
    yl = fy + oh + .011
    p.box(Wd + .034, .022, .026, 0, yl, ZF - .008, grain=0, bev=.004)
    p.box(Wd + .02, .014, .026, 0, fy + .007, ZF - .008, grain=0, bev=.003)
    for sx in (-1, 1):
        p.box(.007, .013, .012, sx * (Wd / 2 - .016), fy + oh + .011, ZF + .008, bev=.0015, grain=2)
        capbeam(p, T(sx * (Wd + .034) / 2, yl, ZF - .008) @ R(sx * PI / 2, 'Y'), .026, .022, nails=not MOD, nseg=NS, ground='BRASS' if MOD else 'BRASSP')
    if not MOD:
        for x in posts:
            if LIGHT: nail(p, F(x, yl, ZF + .005), .0042, seg=10)   # gosha: borchia a calotta semplice
            else: rosetta(p, F(x, yl, ZF + .005))
            if not LIGHT: rosetta(p, F(x, fy + .007, ZF + .005), .75)
            else: nail(p, F(x, fy + .007, ZF + .005), .0026, seg=10)
    p.sez('nageshi e borchie')
    yr0, yr1 = yl + .011, TOP - .035
    if not MOD and yr1 - yr0 > .018:
        for (ox, ow) in ops:
            x0, x1 = ox - ow / 2 + .004, ox + ow / 2 - .004
            for yy in (yr0 + .003, yr1 - .003): p.box(x1 - x0, .006, .008, ox, yy, ZF - .011, grain=0, bev=.0012)
            koshi(p, x0, x1, yr0 + .006, yr1 - .006, ZF - .0115, .006, I4, cell=.016 if LIGHT else .0135, drop=(0, 0, -1))
        for x in posts: p.box(.014, yr1 - yr0, .012, x, (yr0 + yr1) / 2, ZF - .011, grain=1, bev=.002)
    p.sez('sopraporta')
    def bay(x0, x1):
        if x1 - x0 < .02: return
        c = (x0 + x1) / 2; w = x1 - x0
        p.planks(w, oh, .012, c, yc, ZF - .02, L=1, A=0, n=max(1, int(round(w / .048))), gap=.0009, step=.0005)
        if MOD: return
        ym = fy + .014 + .11
        for yy in (fy + .017, ym, fy + oh - .004): p.box(w, .008, .009, c, yy, ZF - .0105, grain=0, bev=.0015)
        for xx in (x0 + .004, x1 - .004): p.box(.008, oh - .01, .009, xx, yc, ZF - .0105, grain=1, bev=.0015)
        p.box(w - .022, ym - fy - .036, .006, c, (fy + .021 + ym - .004) / 2, ZF - .0115, grain=1, bev=.0024)
        koshi(p, x0 + .008, x1 - .008, ym + .004, fy + oh - .008, ZF - .0105, .007, I4, cell=.0145 if LIGHT else .0122, drop=(0, 0, -1))
        for xx in ((x0 + .004, x1 - .004) if not LIGHT else ()):
            for yy in (fy + .017, fy + oh - .004): peg(p, T(xx, yy, ZF - .006), r=.0012, out=.0007, L=.005)
    x = -Wd / 2 + .032
    for (ox, ow) in ops:
        bay(x, ox - ow / 2 - .017); x = ox + ow / 2 + .017
        for sx in (-1, 1):
            if MOD: p.cyl(.011, .011, oh, ox + sx * (ow / 2 + .006), yc, ZF - .01)
            else: p.lathe(TURNL(.0105, oh) if LIGHT else TURNO(.0105, oh), ox + sx * (ow / 2 + .006), fy, ZF - .01, 'MAIN', seg=10 if LIGHT else 12, raw=True)
    bay(x, Wd / 2 - .032)
    if MOD:   # listelli verticali ai lati dell'apertura (come l'attuale), con un traversino passante discreto
        for sx in (-1, 1):
            for i in range(5): p.box(.008, oh, .012, sx * (.33 - i * .024), yc, ZF - .004, bev=.0015, grain=1)
            p.box(.1045, .005, .005, sx * .28275, fy + oh * .62, ZF - .011, grain=0, bev=.001)
    p.sez('pannelli e pilastri')
    if doors:
        for (ox, ow) in ops:
            for d in (-1, 1): leaf_d(p, ox + d * ow / 2, yc, ow / 2 - .003, oh, -d, PI if closed else ANTE.get(shape, 1.83))
    if SC: scala_d(p, Wd, fy)
    p.export()

def scala_d(p, Wd, py):
    # veranda con scalinata e balaustra (forma «scala»): stesse posizioni dell'attuale, arricchite
    # veranda: tavolato con gole, trave di bordo sotto il fronte con copritestate, pilastrini con nemaki e dado
    p.planks(Wd + .16, .022, .13, 0, py - .011, ZF + .065, L=0, A=2, n=3, bev=.002)
    p.box(Wd + .14, .012, .012, 0, py - .022 - .006, ZF + .124, grain=0, bev=.002)   # trave di bordo (sotto il fronte del tavolato)
    for sx in (-1, 1): capbeam(p, T(sx * (Wd + .14) / 2, py - .028, ZF + .124) @ R(sx * PI / 2, 'Y'), .012, .012, sl=.006, nails=False)
    hp = py - .05 - .022 - .008
    for sx in (-1, 1):
        for px in (Wd / 2 + .06, .0):
            if sx < 0 and not px: continue
            x = sx * px
            p.cyl(.012, .012, hp, x, .05 + hp / 2, ZF + .1); nemaki(p, x, .05, ZF + .1, .012, h=.006, seg=12)
            p.box(.03, .008, .03, x, py - .022 - .004, ZF + .1, grain=0, bev=.002)   # dado sotto il tavolato
    p.sez('veranda')
    # balaustra: pilastrini con fascetta e giboshi d'ottone, corrimano e traversa bassa con colonnine
    rx = Wd / 2 + .065; rz = ZF + .12
    gib = [(.0001, -.002), (.0085, -.002), (.0092, 0), (.0092, .003), (.007, .0045), (.0052, .007), (.0052, .009), (.0072, .011), (.0086, .015),
           (.0084, .019), (.0066, .0235), (.004, .027), (.0018, .0305), (.0001, .033)]
    def rpost(x, z):
        p.cyl(.007, .007, .08, x, py + .04, z); p.lathe(gib, x, py + .08, z, 'BRASS', seg=12, raw=True)
        p.lathe([(.0078, 0), (.0081, .0006), (.0081, .0042), (.0076, .0048), (.0068, .0048)], x, py + .072, z, 'BRASS', seg=12, raw=True)   # fascetta
    def bal(x, z): p.box(.004, .03, .004, x, py + .048, z, grain=1, bev=0, cuts=False, eg=False, open_ends=True)
    for sx in (-1, 1):
        for px in (rx, .115): rpost(sx * px, rz)
        rpost(sx * rx, ZF + .012)
        p.box(rx - .115, .0065, .0075, sx * (rx + .115) / 2, py + .066, rz, grain=0, bev=.0018)    # corrimano
        p.box(rx - .115, .006, .006, sx * (rx + .115) / 2, py + .03, rz, grain=0, bev=.0012)       # traversa bassa
        p.box(.0075, .0065, .11, sx * rx, py + .066, ZF + .066, grain=2, bev=.0018)
        p.box(.006, .006, .11, sx * rx, py + .03, ZF + .066, grain=2, bev=.0012)
        n = max(1, int((rx - .115) / .03))
        for i in range(1, n): bal(sx * (.115 + (rx - .115) * i / n), rz)
        for i in range(1, 4): bal(sx * rx, ZF + .012 + .108 * i / 4)
    p.sez('balaustra della veranda')
    # scalinata: gradini con naso smussato e testa a vista nei cosciali, perni sui cosciali, scarpe d'ottone al piede
    for i in range(3):
        sh = py * (3 - i) / 4; p.box(.2, .012, .034, 0, sh - .006, ZF + .13 + .015 + i * .03, grain=0, bev=.002)
    for sx in (-1, 1):
        p.prism([(ZF + .13, 0), (ZF + .13, py - .012), (ZF + .135, py - .012), (ZF + .225, py * .2), (ZF + .225, 0)], sx * .1 - .006, sx * .1 + .006,
                gdir=(.76, -.65))
        for i in range(3):
            sh = py * (3 - i) / 4; peg(p, F(sx * .106, sh - .006, ZF + .145 + i * .03, 'x', sx), r=.0015, out=.0008, L=.008)
        hs = min(.018, py * .2 * .7)
        Ms = F(sx * .106, hs / 2 + .001, ZF + .2135, 'x', sx)
        plate(p, rect(.019, hs, .0015), Ms, rw=.0011)
        for yy in (-hs * .28, hs * .28): nail(p, Ms @ T(.0045, yy, .0012), .0009, seg=NS)
    p.sez('scalinata')

# ================= AVVIO =================
TETTI_F = os.path.join(QUI, 'gen_d_tetti.py')
def _tetti():
    if not os.path.exists(TETTI_F): print('(gen_d_tetti.py non c\'e\': niente tetti)'); return
    exec(open(TETTI_F, encoding='utf-8').read(), globals())
    if 'main_tetti' in globals(): globals()['main_tetti']()
    else: roof_shinmei_d(); roof_kaya_d()

t0 = time.time()
if MODO == 'fronti':
    for sh in ('issha', 'sansha', 'scala', 'moderno', 'gosha'):
        for v in 'ntr':
            for c in (False, True):
                nm = 'fronte_%s_%s%s' % (sh, v, '_c' if c else '')
                if FILTRO and not any(k in nm for k in FILTRO.split(',')): continue
                front_d(sh, v, c)
elif MODO == 'tetti': _tetti()
else:   # modo del prototipo 2
    front_d('sansha', 'n', False, 'fronte_sansha_d')
    if CHIUSO: front_d('sansha', 'n', True, 'fronte_sansha_d_chiuso')
    _tetti()
fl = [f for f in os.listdir(OUT) if f.endswith('.glb')]
G['fl'] = fl; G['controlla'](OUT)
print('tempo %.0f s' % (time.time() - t0))
