# Genera i modelli .glb del gioco "Costruisci il tuo kamidana" (Shinto in Italia).
# Uso: python3 tools/kamidana_modelli.py media/kamidana
# Richiede Blender come modulo Python (pip install bpy): e' l'unico strumento del repository che non usa solo la libreria standard.
# Coordinate di lavoro: x a destra, y in alto, z verso chi guarda (come nella pagina). 1 unita' = larghezza della mensola / 1.9.
import bpy, bmesh, math, os, sys, random
from mathutils import Matrix, Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
os.makedirs(OUT, exist_ok=True)
PI = math.pi
D = .36; ZF = -.03; ZC = ZF - D / 2
random.seed(85)

def T(x, y, z): return Matrix.Translation((x, y, z))
def R(a, ax): return Matrix.Rotation(a, 4, ax)
I4 = Matrix()
def uvs(slot): return 2.2 if slot == 'ROOF' else 3.0

def boxuv(tb, sc, g):
    L = tb.loops.layers.uv.verify(); ou, ov = random.random(), random.random()
    for f in tb.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); o = [i for i in range(3) if i != ax]
        if g in o: vi = g; ui = o[0] if o[1] == g else o[1]
        else: ui, vi = o
        for l in f.loops: l[L].uv = (l.vert.co[ui] * sc + ou, l.vert.co[vi] * sc + ov)

def cyluv(tb, sc, r):
    L = tb.loops.layers.uv.verify(); ou = random.random()
    for f in tb.faces:
        if abs(f.normal.y) > .9:
            for l in f.loops: l[L].uv = (l.vert.co.x * sc, l.vert.co.z * sc)
            continue
        a0 = None
        for l in f.loops:
            a = math.atan2(l.vert.co.z, l.vert.co.x)
            if a0 is None: a0 = a
            while a - a0 > PI: a -= 2 * PI
            while a - a0 < -PI: a += 2 * PI
            l[L].uv = (a * r * sc + ou, l.vert.co.y * sc)

class Piece:
    def __init__(s, name):
        s.name = name; s.bm = bmesh.new(); s.slots = []; s.bm.loops.layers.uv.new('UVMap')
    def si(s, n):
        if n not in s.slots: s.slots.append(n)
        return s.slots.index(n)
    def merge(s, tb, slot, M=None, smooth=True):
        i = s.si(slot); tb.loops.layers.uv.verify()
        for f in tb.faces: f.material_index = i; f.smooth = smooth
        if M is not None: bmesh.ops.transform(tb, matrix=M, verts=tb.verts)
        me = bpy.data.meshes.new('tmp'); tb.to_mesh(me); tb.free(); s.bm.from_mesh(me); bpy.data.meshes.remove(me)
    def box(s, w, h, d, x, y, z, slot='MAIN', rot=None, bev=.003, grain=None, M=None):
        tb = bmesh.new(); bmesh.ops.create_cube(tb, size=1.0)
        for v in tb.verts: v.co.x *= w; v.co.y *= h; v.co.z *= d
        if bev and min(w, h, d) > bev * 2.6:
            bmesh.ops.bevel(tb, geom=tb.edges[:], offset=bev, segments=1, affect='EDGES', profile=.5)
        tb.normal_update(); dims = (w, h, d)
        boxuv(tb, uvs(slot), grain if grain is not None else dims.index(max(dims)))
        m = T(x, y, z) @ (rot if rot is not None else I4)
        s.merge(tb, slot, (M @ m) if M is not None else m)
    def cyl(s, r1, r2, h, x, y, z, slot='MAIN', rot=None, seg=20, M=None):
        tb = bmesh.new(); bmesh.ops.create_cone(tb, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=h)
        bmesh.ops.transform(tb, matrix=R(-PI / 2, 'X'), verts=tb.verts); tb.normal_update(); cyluv(tb, uvs(slot), max(r1, r2))
        m = T(x, y, z) @ (rot if rot is not None else I4)
        s.merge(tb, slot, (M @ m) if M is not None else m)
    def lathe(s, prof, x, y, z, slot='VESSEL', seg=28, M=None):
        tb = bmesh.new(); L = tb.loops.layers.uv.new('UVMap'); rings = []; cl = [0]
        for i in range(1, len(prof)): cl.append(cl[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
        rm = max(p[0] for p in prof); sc = uvs(slot)
        for (r, yy) in prof:
            r = max(r, 2e-4); rings.append([tb.verts.new((r * math.cos(2 * PI * i / seg), yy, -r * math.sin(2 * PI * i / seg))) for i in range(seg)])
        for a in range(len(prof) - 1):
            for i in range(seg):
                j = (i + 1) % seg
                f = tb.faces.new((rings[a][i], rings[a][j], rings[a + 1][j], rings[a + 1][i]))
                for l, (ii, aa) in zip(f.loops, ((i, a), (i + 1, a), (i + 1, a + 1), (i, a + 1))):
                    l[L].uv = (ii / seg * 2 * PI * rm * sc, cl[aa] * sc)
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
        m = T(x, y, z); s.merge(tb, slot, (M @ m) if M is not None else m)
    def prism(s, poly, x0, x1, slot='MAIN', M=None):
        # poly: punti (z, y); estrusione lungo x
        tb = bmesh.new(); L = tb.loops.layers.uv.new('UVMap'); sc = uvs(slot); n = len(poly)
        a = [tb.verts.new((x0, p[1], p[0])) for p in poly]; b = [tb.verts.new((x1, p[1], p[0])) for p in poly]
        cl = [0]
        for i in range(1, n + 1): cl.append(cl[-1] + math.hypot(poly[i % n][0] - poly[i - 1][0], poly[i % n][1] - poly[i - 1][1]))
        ou = random.random()
        for i in range(n):
            j = (i + 1) % n; f = tb.faces.new((a[i], a[j], b[j], b[i]))
            for l, (xx, c) in zip(f.loops, ((x0, cl[i]), (x0, cl[i + 1]), (x1, cl[i + 1]), (x1, cl[i]))): l[L].uv = (xx * sc + ou, c * sc)
        for cap in (a, b[::-1]):
            f = tb.faces.new(cap)
            for l in f.loops: l[L].uv = (l.vert.co.z * sc, l.vert.co.y * sc)
        bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:]); bmesh.ops.triangulate(tb, faces=[f for f in tb.faces if len(f.verts) > 4])
        s.merge(tb, slot, M)
    def grid(s, fn, nu, nv, slot, M=None, sc=3.0):
        tb = bmesh.new(); L = tb.loops.layers.uv.new('UVMap')
        vs = [[tb.verts.new(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
        for i in range(nu):
            for j in range(nv):
                f = tb.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
                for l, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[L].uv = (u / nu * sc * .3, v / nv * sc * .3)
        tb.normal_update(); s.merge(tb, slot, M)
    def blob(s, elems, slot, res=.005, ratio=.3, M=None):
        mb = bpy.data.metaballs.new('mb'); mb.resolution = res; mb.threshold = .6
        for e in elems:
            el = mb.elements.new(type='ELLIPSOID'); el.co = e[0]; el.radius = 2.0
            el.size_x, el.size_y, el.size_z = [e[1] * q * KB for q in (e[2] if len(e) > 2 else (1, 1, 1))]
        ob = bpy.data.objects.new('mbo', mb); bpy.context.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob); bpy.data.metaballs.remove(mb)
        o2 = bpy.data.objects.new('dec', me); bpy.context.collection.objects.link(o2)
        sm = o2.modifiers.new('s', 'SMOOTH'); sm.iterations = 6; sm.factor = .6
        de = o2.modifiers.new('d', 'DECIMATE'); de.ratio = ratio
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me2 = bpy.data.meshes.new_from_object(o2.evaluated_get(dg))
        bpy.data.objects.remove(o2); bpy.data.meshes.remove(me)
        tb = bmesh.new(); tb.from_mesh(me2); bpy.data.meshes.remove(me2); L = tb.loops.layers.uv.verify()
        for f in tb.faces:
            for l in f.loops: l[L].uv = (l.vert.co.x * 6 + l.vert.co.z * 3, l.vert.co.y * 6)
        s.merge(tb, slot, M)
        return s
    def export(s):
        bmesh.ops.transform(s.bm, matrix=R(PI / 2, 'X'), verts=s.bm.verts)
        me = bpy.data.meshes.new(s.name); s.bm.to_mesh(me); nf = len(s.bm.faces); s.bm.free()
        for n in s.slots: me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
        me.set_sharp_from_angle(angle=math.radians(38))
        ob = bpy.data.objects.new(s.name, me); bpy.context.collection.objects.link(ob)
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        fp = os.path.join(OUT, s.name + '.glb')
        bpy.ops.export_scene.gltf(filepath=fp, export_format='GLB', use_selection=True, export_yup=True, export_apply=True)
        bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        print('%-26s %6d facce %7.1f KB  %s' % (s.name, nf, os.path.getsize(fp) / 1024, ','.join(s.slots)))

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
    p = Piece('mensola'); p.box(1.9, .035, .8, 0, -.0175, 0, 'SHELF', bev=.006, grain=0)
    p.box(1.9, .018, .02, 0, -.045, .385, 'SHELF', grain=0)
    for sx in (-.7, .7):
        p.prism([(-.4, -.035), (.16, -.035), (.16, -.07), (.02, -.1), (-.2, -.2), (-.31, -.34), (-.4, -.34)], sx - .018, sx + .018, 'SHELF')
    p.export()

def cornice():
    p = Piece('cornice'); ty = 1.04
    p.box(1.94, .03, .82, 0, ty + .015, 0, 'SHELF', bev=.005, grain=0)
    for sx in (-1, 1):
        p.box(.035, ty, .035, sx * .95, ty / 2, -.38, 'SHELF'); p.box(.028, ty, .028, sx * .95, ty / 2, .38, 'SHELF')
    n = 60; pts = [(-.97, 0), (.97, 0)]
    for i in range(n + 1):
        x = .97 - 1.94 * i / n; pts.append((x, -.075 - .045 * abs(math.sin(3 * PI * i / n)) ** .7))
    p.prism(pts, -.01, .01, 'SHELF', M=T(0, ty, .4) @ R(-PI / 2, 'Y'))
    for x in (-.647, 0, .647): p.cyl(.03, .03, .006, x, ty - .04, .413, 'BRASS', rot=R(PI / 2, 'X'), seg=28)
    p.export()

def teca():
    p = Piece('teca'); ty = 1.04
    p.box(1.94, .03, .82, 0, ty + .015, 0, 'SHELF', bev=.005, grain=0)
    for sx in (-1, 1):
        p.box(.02, ty, .82, sx * .96, ty / 2, 0, 'SHELF', grain=1); p.box(.04, ty, .03, sx * .95, ty / 2, .4, 'SHELF')
    p.box(1.94, .04, .03, 0, ty - .02, .4, 'SHELF', grain=0); p.box(1.86, .02, .02, 0, .01, .4, 'SHELF', grain=0)
    p.box(1.86, ty - .06, .003, 0, (ty - .04) / 2 + .01, .4, 'GLASS', bev=0)
    p.export()

# ================= FRONTALI =================
FR = {'issha': (.62, [(0, .3)], True, .07, .3), 'sansha': (1.1, [(-.335, .24), (0, .24), (.335, .24)], True, .07, .3),
      'scala': (.7, [(0, .2)], True, .1, .28), 'moderno': (.84, [(0, .68)], False, .04, .36)}

def leaf(p, hx, yc, lw, oh, d):
    M = T(hx, yc, ZF + .006) @ R(-d * 1.83, 'Y'); k = -d  # l'anta si estende verso -d dal cardine
    hh = oh - .008
    for sx in (.007, lw - .007): p.box(.014, hh, .012, k * sx, 0, 0, M=M)
    for sy in (-hh / 2 + .007, 0, hh / 2 - .007): p.box(lw - .028, .014, .012, k * lw / 2, sy, 0, M=M, grain=0)
    p.box(lw - .026, hh - .026, .005, k * lw / 2, 0, 0, M=M, grain=1, bev=0)
    for sy in (-hh * .32, hh * .32): p.box(.03, .012, .015, k * .014, sy, 0, 'BRASS', M=M, bev=.001)
    p.cyl(.006, .006, .016, k * (lw - .014), 0, 0, 'BRASS', rot=R(PI / 2, 'X'), M=M, seg=12)

def front(shape, var):
    Wd, ops, doors, yb, oh = FR[shape]; H = .6 if var == 't' else .46; Y0 = .17 if var == 'r' else .05; TOP = Y0 + H; oh += H - .46
    p = Piece('fronte_%s_%s' % (shape, var))
    p.box(Wd + .1, .03, D + .06, 0, .015, ZC, bev=.004, grain=0); p.box(Wd + .06, .02, D + .03, 0, .04, ZC, grain=0)
    if var == 'r':
        nx = 4 if Wd > .9 else 3
        for a in range(nx):
            for sz in (-1, 1): p.cyl(.017, .017, Y0 - .05, (a / (nx - 1) - .5) * (Wd - .06), (Y0 + .05) / 2, ZC + sz * (D / 2 - .03))
        for sz in (-1, 1): p.box(Wd - .02, .016, .014, 0, .05 + (Y0 - .05) * .5, ZC + sz * (D / 2 - .03), grain=0)
    p.box(Wd, yb, D, 0, Y0 + yb / 2, ZC, grain=0); p.box(Wd + .04, .012, D + .03, 0, Y0 + yb - .006, ZC, grain=0)
    fy = Y0 + yb; wh = H - yb
    for sx in (-1, 1):
        for z in (ZF - .016, ZC - D / 2 + .016): p.cyl(.016, .016, wh, sx * (Wd / 2 - .016), fy + wh / 2, z)
        p.box(.012, wh, D - .03, sx * (Wd / 2 - .014), fy + wh / 2, ZC, grain=1)
    p.box(Wd - .03, wh, .01, 0, fy + wh / 2, ZC - D / 2 + .012, 'INNER', bev=0, grain=1)
    p.box(Wd + .03, .024, D + .03, 0, TOP - .012, ZC, grain=0)
    hT = H - yb - oh; yc = fy + oh / 2
    p.box(Wd - .03, hT, .012, 0, fy + oh + hT / 2, ZF - .012, grain=0)
    p.box(Wd + .01, .022, .026, 0, fy + oh + .011, ZF - .008, grain=0); p.box(Wd + .01, .014, .026, 0, fy + .007, ZF - .008, grain=0)
    x = -Wd / 2 + .016
    for (ox, ow) in ops:
        l = ox - ow / 2
        if l - x > .004: p.box(l - x, oh, .012, (x + l) / 2, yc, ZF - .012, grain=1)
        x = ox + ow / 2
        if doors or shape == 'moderno':
            for sx in (-1, 1): p.cyl(.011, .011, oh, ox + sx * (ow / 2 + .006), yc, ZF - .01, seg=14)
    if Wd / 2 - .016 - x > .004: p.box(Wd / 2 - .016 - x, oh, .012, (x + Wd / 2 - .016) / 2, yc, ZF - .012, grain=1)
    if doors:
        for (ox, ow) in ops:
            for d in (-1, 1): leaf(p, ox + d * ow / 2, yc, ow / 2 - .003, oh, -d)
    if shape == 'scala':
        py = fy; p.box(Wd + .16, .022, .13, 0, py - .011, ZF + .065, grain=0)
        for sx in (-1, 1):
            for px in (Wd / 2 + .06, .0): p.cyl(.012, .012, py - .05 - .022, sx * px if px else 0, (py - .022 + .05) / 2, ZF + .1, seg=12)
        rx = Wd / 2 + .065; rz = ZF + .12
        gib = [(.0001, 0), (.008, 0), (.008, .004), (.005, .008), (.0075, .016), (.004, .024), (.0001, .03)]
        for sx in (-1, 1):
            for px in (rx, .115):
                p.cyl(.007, .007, .08, sx * px, py + .04, rz, seg=12); p.lathe(gib, sx * px, py + .08, rz, 'BRASS', seg=12)
            p.cyl(.007, .007, .08, sx * rx, py + .04, ZF + .012, seg=12)
            for ry in (.03, .066):
                p.box(rx - .115, .008, .008, sx * (rx + .115) / 2, py + ry, rz, grain=0, bev=.0015); p.box(.008, .008, .11, sx * rx, py + ry, ZF + .066, bev=.0015)
        for i in range(3):
            sh = py * (3 - i) / 4; p.box(.2, .012, .034, 0, sh - .006, ZF + .13 + .015 + i * .03, grain=0)
        for sx in (-1, 1):
            p.prism([(ZF + .13, 0), (ZF + .13, py - .012), (ZF + .135, py - .012), (ZF + .225, py * .2), (ZF + .225, 0)], sx * .1 - .006, sx * .1 + .006)
    if shape == 'moderno':
        for sx in (-1, 1):
            for i in range(5): p.box(.008, oh, .012, sx * (.33 - i * .024), yc, ZF - .004, bev=.0015)
    p.export()

# ================= TETTI =================
def slab(a, L, t, c, n=12):
    top = [(L * i / n * math.cos(a), -L * i / n * math.sin(a) - c * math.sin(PI * i / n)) for i in range(n + 1)]
    bot = [(z - t * math.sin(a), y - t * math.cos(a)) for (z, y) in top]
    return top, bot

def roof(shape, fshape):
    Wd = FR[fshape][0]; p = Piece('tetto_%s_%s' % (shape, fshape))
    if shape == 'piano':
        M = T(0, .04, ZC + .03) @ R(.07, 'X')
        p.box(Wd + .28, .03, D + .26, 0, 0, 0, 'ROOF', M=M, bev=.004, grain=2)
        p.box(Wd + .3, .012, .02, 0, -.005, (D + .26) / 2 + .008, 'MAIN', M=M, grain=0)
        p.box(Wd + .14, .03, D - .02, 0, .012, ZC, 'MAIN', grain=0)
        for i in range(7): p.box(.014, .02, D + .2, (i / 6 - .5) * (Wd + .1), -.024, 0, 'MAIN', M=M)
        p.export(); return
    P = {'shinmei': dict(a=.7, t=.032, ov=.12, ff=1, c=0, orn=1), 'nagare': dict(a=.49, t=.036, ov=.1, ff=1.5, c=.014),
         'kirizuma': dict(a=.66, t=.06, ov=.1, ff=1, c=0), 'kayabuki': dict(a=.82, t=.1, ov=.07, ff=1, c=-.012),
         'kasuga': dict(a=.45 if Wd > .9 else .62, t=.032, ov=.1, ff=1, c=.008, orn=1, turn=1)}[shape]
    turn = P.get('turn'); ln = D if turn else Wd; span = Wd if turn else D
    RW = ln + (.14 if turn else .26); zr = (-.39 + RW / 2) if turn else ZC; off = zr - ZC
    Mr = T(0, 0, zr) @ (R(PI / 2, 'Y') if turn else I4)
    a = P['a']; t = P['t']; rise = span / 2 * math.tan(a); ry = rise + t / math.cos(a); L = (span / 2 + P['ov']) / math.cos(a)
    for k, Lk in ((0, L * P['ff']), (1, L)):
        Mk = Mr @ (R(PI, 'Y') if k else I4) @ T(0, ry, 0); cc = P['c'] * (1 if not k else .6)
        top, bot = slab(a, Lk, t, cc)
        p.prism(top + bot[::-1], -RW / 2, RW / 2, 'ROOF', M=Mk)
        if shape != 'kayabuki':
            band = [(z, y + .004) for (z, y) in top] + [(z, y - .042) for (z, y) in top][::-1]
            for sx in (-1, 1): p.prism(band, sx * (RW / 2 + .003) - .007, sx * (RW / 2 + .003) + .007, 'MAIN', M=Mk)
            s0 = (span / 2 - .02) / math.cos(a); s1 = Lk - .014; nr = max(3, int(RW / .05))
            for i in range(nr + 1):
                p.box(.012, .014, s1 - s0, (i / nr - .5) * (RW - .05), -t - .006 - cc * .6, (s0 + s1) / 2, 'MAIN', M=Mk @ R(a, 'X'), bev=.002)
    tri = [(-span / 2, 0), (span / 2, 0), (0, rise)]
    for sx in (-1, 1):
        x0 = off + (ln / 2 - .02 if sx > 0 else -ln / 2); p.prism(tri, x0, x0 + .02, 'MAIN', M=Mr)
        if shape != 'kayabuki': p.box(.012, .05, .05, sx * (RW / 2 + .011), ry - .075, 0, 'MAIN', rot=R(PI / 4, 'X'), M=Mr, bev=.002)
    top_y = ry
    if shape == 'kayabuki':
        p.prism([(-.105, -.075), (0, .03), (.105, -.075), (.09, -.088), (0, .008), (-.09, -.088)], -RW * .49, RW * .49, 'BARK', M=Mr @ T(0, top_y, 0))
        for e in (-1, 1): p.cyl(.011, .011, RW * 1.02, 0, top_y + .0, e * .05, 'BAMBOO', rot=R(PI / 2, 'Z'), M=Mr @ T(0, -.012, 0), seg=12)
        for j in range(5):
            for e in (-1, 1): p.box(.026, .02, .13, (j / 4 - .5) * RW * .8, top_y - .005, e * .047, 'MAIN', rot=R(e * .78, 'X'), M=Mr)
    else:
        p.box(RW + .03, .022, .075, 0, top_y + .006, 0, 'MAIN', M=Mr, grain=0)
        if not P.get('orn'): p.box(RW + .0, .02, .045, 0, top_y + .026, 0, 'MAIN', M=Mr, grain=0)
    if P.get('orn'):
        n = 7 if RW > 1.2 else 5 if RW > .7 else 3
        for i in range(n):
            kx = (i / (n - 1) - .5) * RW * .74
            p.cyl(.02, .02, .17, kx, top_y + .038, 0, 'MAIN', rot=R(PI / 2, 'X'), M=Mr)
            for e in (-1, 1): p.cyl(.0206, .0206, .012, kx, top_y + .038, e * .086, 'BRASS', rot=R(PI / 2, 'X'), M=Mr)
        cl, cc2 = (.34, -.04) if turn else (.44, -.07)
        for sx in (-1, 1):
            for k in (0, 1):
                Mc = Mr @ T(sx * (RW / 2 - .05) + (.013 if k else -.013), top_y + .008, 0) @ (R(PI, 'Y') if k else I4) @ R(a, 'X')
                p.box(.02, .032, cl, 0, 0, cc2, 'MAIN', M=Mc); p.box(.022, .034, .03, 0, 0, cc2 - cl / 2 + .012, 'BRASS', M=Mc, bev=.001)
    if shape == 'kasuga':
        top, bot = slab(.35, .22, .022, .008)
        p.prism(top + bot[::-1], -Wd * .36, Wd * .36, 'ROOF', M=T(0, -.02, ZF - .005))
        for sx in (-1, 1): p.box(.014, .014, .2, sx * Wd * .33, -.055, ZF + .09, 'MAIN', rot=R(.35, 'X'))
    p.export()

# ================= OGGETTI =================
def rope(kind):
    p = Piece('corda_' + kind); tb = bmesh.new(); Lu = tb.loops.layers.uv.new('UVMap')
    ns = 2 if kind == 'thin' else 3; N = 150; seg = 8; turns = 13
    def rad(u):
        e = min(1, (1 - abs(u)) * 12) ** .5
        return e * (.015 if kind == 'thin' else .009 + .016 * (u + 1) / 2 if kind == 'gobo' else .010 + .024 * (1 - u * u))
    for k in range(ns):
        rings = []
        for i in range(N + 1):
            u = i / N * 2 - 1; Rr = max(rad(u), .0006); ph = turns * 2 * PI * i / N + 2 * PI * k / ns
            y0 = -.05 * (1 - u * u) if kind == 'thin' else 0
            cy = y0 + Rr * .5 * math.cos(ph); cz = Rr * .5 * math.sin(ph); rs = Rr * .62
            rings.append([tb.verts.new((u * .5, cy + rs * math.cos(2 * PI * j / seg), cz + rs * math.sin(2 * PI * j / seg))) for j in range(seg)])
        for i in range(N):
            for j in range(seg):
                f = tb.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % seg], rings[i][(j + 1) % seg]))
                for l, (ii, jj) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[Lu].uv = (jj / seg, ii / N * 10)
    bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:]); p.merge(tb, 'ROPE'); p.export()

def small():
    p = Piece('nappa'); p.lathe([(.0001, .0), (.006, -.002), (.009, -.02), (.016, -.06), (.018, -.075), (.0001, -.078)], 0, 0, 0, 'ROPE', seg=14); p.export()
    p = Piece('shide')
    for q in range(4):
        p.box(.028, .032, .0012, q * .012 - .018, -.016 - q * .028, 0, 'PAPER', rot=R((-1) ** q * .28, 'X'), bev=0)
    p.box(.004, .02, .001, -.018, .005, 0, 'PAPER', bev=0); p.export()
    # sakaki
    p = Piece('sakaki')
    p.lathe([(.0001, 0), (.03, 0), (.036, .012), (.037, .03), (.03, .07), (.019, .1), (.016, .125), (.021, .138), (.0175, .138), (.013, .125), (.0001, .12)], 0, 0, 0, 'VESSEL')
    stems = [(I4, .3)]
    for (yy, ya, pa, ln) in ((.19, .4, .7, .13), (.23, 2.6, .8, .12), (.27, 4.5, .6, .1), (.2, 5.4, .9, .09)):
        stems.append((T(0, yy, 0) @ R(ya, 'Y') @ R(pa, 'X'), ln))
    for (Ms, ln) in stems:
        base = .12 if Ms is I4 else 0
        p.cyl(.004, .0025, ln - base, 0, base + (ln - base) / 2, 0, 'STEM', M=Ms, seg=6)
        nl = 14 if Ms is I4 else 8
        for i in range(nl):
            yy = base + .04 + (ln - base - .03) * i / nl if Ms is I4 else ln * (.25 + .8 * i / nl); Lf = .05 + random.random() * .02; w = Lf * .3
            Ml = Ms @ T(0, yy, 0) @ R(i * 2.4 + random.random(), 'Y') @ R(.85 + random.random() * .4, 'X')
            def lf(u, v, Lf=Lf, w=w):
                x = (u - .5) * 2 * w * math.sin(PI * min(1, v * 1.15)) ** .8; return (x, v * Lf, -abs(x) * .45 + .012 * math.sin(v * PI))
            p.grid(lf, 2, 5, 'LEAF', M=Ml)
    p.export()
    # offerte: riso, sale, acqua
    dish = [(.0001, .004), (.018, .004), (.038, .013), (.041, .0155), (.043, .015), (.04, .012), (.02, 0), (.0001, 0)]
    p = Piece('shinsen')
    p.lathe(dish, 0, 0, .26); p.lathe([(.028, .012), (.027, .02), (.02, .029), (.008, .034), (.0001, .035)], 0, 0, .26, 'RICE')
    p.lathe(dish, .085, 0, .35); p.lathe([(.024, .012), (.0001, .05)], .085, 0, .35, 'RICE', seg=20)
    p.lathe([(.0001, 0), (.016, 0), (.017, .005), (.027, .016), (.032, .03), (.03, .044), (.02, .054), (.013, .056), (.013, .06), (.016, .062), (.008, .068), (.005, .074), (.0001, .075)], -.085, 0, .35)
    p.export()
    p = Piece('sake')
    p.lathe([(.0001, 0), (.019, 0), (.021, .004), (.03, .02), (.031, .04), (.026, .062), (.013, .08), (.0095, .095), (.011, .104), (.016, .108), (.013, .112), (.006, .118), (.0001, .12)], 0, 0, 0); p.export()
    # lanterna
    p = Piece('lanterna')
    p.box(.075, .014, .075, 0, .007, 0, grain=0); p.box(.05, .008, .05, 0, .018, 0, grain=0); p.cyl(.01, .008, .085, 0, .064, 0, seg=10)
    p.box(.078, .01, .078, 0, .111, 0, grain=0); p.box(.05, .062, .05, 0, .147, 0, 'GLOW', bev=0)
    for cx in (-1, 1):
        for cz in (-1, 1): p.box(.008, .066, .008, cx * .028, .149, cz * .028, bev=.0015)
        p.box(.004, .062, .052, cx * .0, .147, 0, bev=0); p.box(.052, .004, .052, 0, .147 + cx * .016, 0, bev=0)
    p.box(.052, .062, .004, 0, .147, 0, bev=0)
    kasa = [(.068, 0), (.066, .006), (.04, .016), (.018, .034), (.006, .044), (.0001, .046)]
    p.lathe(kasa, 0, .181, 0, 'MAIN', seg=4, M=R(PI / 4, 'Y')); p.lathe([(.0001, 0), (.006, .002), (.008, .01), (.004, .018), (.0001, .024)], 0, .224, 0, 'BRASS', seg=12)
    p.export()
    p = Piece('candela')
    p.lathe([(.0001, 0), (.028, 0), (.029, .004), (.012, .012), (.006, .02), (.005, .05), (.009, .058), (.005, .064), (.018, .07), (.02, .075), (.0001, .074)], 0, 0, 0, 'BRASS')
    p.lathe([(.0001, 0), (.0065, 0), (.0055, .05), (.0001, .051)], 0, .075, 0, 'RICE', seg=12)
    p.lathe([(.0001, 0), (.004, .004), (.0052, .009), (.003, .018), (.0001, .026)], 0, .128, 0, 'FLAME', seg=10); p.export()
    # torii (stile myojin)
    p = Piece('torii')
    for sx in (-1, 1):
        Mp = T(sx * .15, 0, 0) @ R(sx * .045, 'Z')
        p.cyl(.013, .011, .275, 0, .1375, 0, 'RED', M=Mp, seg=18); p.cyl(.017, .016, .014, 0, .007, 0, 'BLACK', M=Mp, seg=18)
        p.cyl(.014, .014, .008, 0, .262, 0, 'BLACK', M=Mp, seg=18)
    n = 24
    def bar(y0, h, half, curve):
        up = [(-half + 2 * half * i / n, y0 + h + curve * (abs(i / n * 2 - 1) ** 2.2)) for i in range(n + 1)]
        lo = [(x, y0 + curve * (abs(x / half) ** 2.2)) for (x, y) in up]
        return up + lo[::-1]
    p.prism(bar(.272, .016, .205, .016), -.015, .015, 'RED', M=R(-PI / 2, 'Y')); p.prism(bar(.288, .013, .215, .018), -.019, .019, 'BLACK', M=R(-PI / 2, 'Y'))
    p.box(.36, .017, .013, 0, .212, 0, 'RED', grain=0, bev=.002); p.box(.022, .046, .012, 0, .244, 0, 'RED', bev=.002)
    for sx in (-1, 1): p.box(.006, .022, .02, sx * .142, .212, 0, 'RED', bev=.001)
    p.export()
    # specchio sacro
    p = Piece('specchio'); r = .058
    p.cyl(r, r, .005, 0, r + .05, 0, 'MIRROR', rot=R(PI / 2, 'X'), seg=48)
    tb = bmesh.new(); bmesh.ops.create_cone(tb, cap_ends=False, segments=48, radius1=r + .004, radius2=r + .004, depth=.009)
    bmesh.ops.transform(tb, matrix=R(-PI / 2, 'X'), verts=tb.verts); p.merge(tb, 'BRASS', T(0, r + .05, 0) @ R(PI / 2, 'X'))
    cloud = [(-.07, 0), (.07, 0), (.075, .012), (.06, .03), (.045, .026), (.035, .045), (.018, .04), (0, .056), (-.018, .04), (-.035, .045), (-.045, .026), (-.06, .03), (-.075, .012)]
    p.prism(cloud, -.012, .012, 'MAIN', M=R(-PI / 2, 'Y')); p.box(.11, .012, .05, 0, .006, 0, 'MAIN', grain=0)
    p.export()
    # gohei
    p = Piece('gohei'); gh = .22
    p.box(.08, .012, .05, 0, .006, 0, grain=0); p.box(.05, .01, .035, 0, .017, 0, grain=0); p.cyl(.0045, .0045, gh, 0, .02 + gh / 2, 0, seg=8)
    p.box(.03, .04, .002, 0, gh, .006, 'PAPER', bev=0)
    for sx in (-1, 1):
        for q in range(4): p.box(.032, .04, .0012, sx * (.027 + q * .011), gh - .03 - q * .036, .007, 'PAPER', rot=R((-1) ** q * .25, 'X'), bev=0)
    p.export()
    # tende tobari (apertura unitaria: larghezza 1, altezza 1, da scalare)
    p = Piece('tobari')
    for sx in (-1, 1):
        def cl(u, v, sx=sx):
            pinch = 1 - .45 * math.sin(PI * min(1, max(0, (v - .15) / .6))) ** 2
            x = sx * (.5 - (1 - u) * .27 * pinch); return (x, v, .012 * math.sin(u * 5 * PI) * (.4 + .6 * pinch))
        p.grid(cl, 14, 10, 'CLOTH')
        p.box(.05, .02, .02, sx * .4, .45, .0, 'BRASS', bev=.002)
    def val(u, v): return (u - .5, .87 + v * .13, .006 * math.sin(u * 9 * PI) * (1 - v))
    p.grid(val, 18, 2, 'CLOTH'); p.export()

def animals():
    def Q(l): return [(Vector(c), r) + ((s,) if s else ()) for (c, r, s) in l]
    p = Piece('kitsune'); p.box(.075, .018, .11, 0, .009, -.01, 'STONE', bev=.003)
    e = [((0, .055, -.022), .04, (1, .85, 1.1)), ((0, .088, -.004), .033, (.85, 1.35, .8)), ((0, .1, .014), .027, (.9, 1.1, .8)),
         ((0, .128, .016), .02, (.8, 1.2, .8)), ((0, .152, .022), .024, (.95, .9, 1.0)), ((0, .146, .048), .0125, (.7, .65, 1.6)), ((0, .143, .064), .006, None),
         ((0, .075, -.06), .02, None), ((0, .112, -.074), .026, (.9, 1.5, .9)), ((0, .156, -.072), .021, (.8, 1.4, .8)), ((0, .187, -.064), .012, None)]
    for sx in (-1, 1):
        e += [((sx * .016, .052, .03), .011, (.8, 3.0, .8)), ((sx * .016, .026, .04), .011, (1, .6, 1.4)), ((sx * .031, .028, .012), .013, (.8, .6, 1.8))]
    p.blob(Q(e), 'VESSEL', res=.004, ratio=.22)
    for sx in (-1, 1):
        p.lathe([(.011, 0), (.007, .014), (.0001, .032)], 0, 0, 0, 'VESSEL', seg=4, M=T(sx * .0135, .168, .014) @ R(-sx * .22, 'Z') @ R(-.12, 'X') @ Matrix.Scale(.55, 4, (0, 0, 1)))
    p.blob(Q([((0, .121, .031), .016, (1.25, .85, .5)), ((0, .11, .037), .007, None)]), 'RED', res=.003, ratio=.4)
    p.export()
    p = Piece('komainu'); p.box(.09, .02, .12, 0, .01, -.005, 'STONE', bev=.003)
    e = [((0, .058, -.02), .045, (1, .85, 1.15)), ((0, .092, .012), .04, (.95, 1.2, .85)), ((0, .14, .03), .034, (1.05, .95, 1)), ((0, .13, .058), .02, (1.15, .8, .9)),
         ((0, .156, .05), .016, (1.6, .5, .6)), ((0, .125, -.012), .03, None), ((0, .1, -.062), .022, None), ((0, .14, -.07), .017, None), ((0, .17, -.062), .011, None)]
    for i in range(11):
        an = PI * (.0 + i / 10); e.append(((.041 * math.cos(an), .136 + .036 * math.sin(an) * .9, .008), .013, None))
    for sx in (-1, 1):
        e += [((sx * .023, .05, .04), .015, (.9, 2.6, .9)), ((sx * .023, .03, .052), .016, (1, .6, 1.3)), ((sx * .04, .032, .0), .016, (.8, .6, 1.7)), ((sx * .031, .166, .02), .01, (.5, 1, 1))]
    p.blob(Q(e), 'STONE', res=.004, ratio=.22); p.export()

shelf(); cornice(); teca()
for sh in FR:
    for v in 'ntr': front(sh, v)
for rs in ('shinmei', 'nagare', 'kirizuma', 'kayabuki', 'kasuga', 'piano'):
    for sh in FR: roof(rs, sh)
for k in ('thin', 'gobo', 'izumo'): rope(k)
small(); animals()
tot = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
print('TOTALE %d file, %.2f MB' % (len(os.listdir(OUT)), tot / 1e6))
