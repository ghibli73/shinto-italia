# Scena 3D «La via nel tempo» per storia.html — Shinto in Italia
# Versione per SHINTO 3D STUDIO (Windows, GPU OptiX).
# Uso: blender.exe -b -P C:\Shinto3D\Scripts\storia_via_3d.py -- <cartella_out> <frame_ini> <frame_fine> [campioni] [scala%]
# Genera un sentiero notturno che sale a un torii, con cinque lanterne (kanji delle ere).
import bpy, bmesh, math, random, sys, json, os
from mathutils import Vector, noise, Matrix
from bpy_extras.object_utils import world_to_camera_view

ARGS = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]; F0 = int(ARGS[1]); F1 = int(ARGS[2])
SAMPLES = int(ARGS[3]) if len(ARGS) > 3 else 128
SCALE = int(ARGS[4]) if len(ARGS) > 4 else 100
NF = 72            # fotogrammi di mezza oscillazione (0..NF): il video va avanti e indietro
RES = (960, 840)
FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Assets', 'Fonts', 'NotoSerifCJK-Bold.ttc')
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
D = bpy.data

# ---------- utilità ----------
def mat(name):
    m = D.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, nt, out

def principled(nt, out, **kw):
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    for k, v in kw.items(): b.inputs[k].default_value = v
    nt.links.new(b.outputs[0], out.inputs[0])
    return b

def rgb(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(pow(x, 2.2) for x in c) + (a,)

def obj_from_bm(bm, name, material=None, smooth=True):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = D.objects.new(name, me); S.collection.objects.link(o)
    if material: me.materials.append(material)
    return o

def box(bm, sx, sy, sz, loc=(0, 0, 0), rot=None):
    r = bmesh.ops.create_cube(bm, size=1.0)
    vs = r['verts']
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=vs)
    if rot: bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=rot, verts=vs)
    bmesh.ops.translate(bm, vec=loc, verts=vs)
    return vs

def cyl(bm, r1, r2, h, loc=(0, 0, 0), seg=24, rot=None):
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    vs = r['verts']
    bmesh.ops.translate(bm, vec=(0, 0, h/2), verts=vs)
    if rot: bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=rot, verts=vs)
    bmesh.ops.translate(bm, vec=loc, verts=vs)
    return vs

# ---------- terreno e sentiero ----------
TORII_Y = 18.0
def path_x(y):
    return 1.25*math.sin((TORII_Y - y)*2*math.pi/14.0)*min(1.0, max(0.0, (TORII_Y - y)/5.0))
def path_w(y):
    return 1.05 if y > 12 else 1.2
def sstep(a, b, x):
    t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
def ground_h(x, y):
    base = 2.4*sstep(-6, 19, y) - 4.5*sstep(20.5, 32, y)
    side = 0.05*abs(x)**1.5 * sstep(2.5, 9, abs(x))
    n = 0.22*noise.noise(Vector((x*0.18, y*0.18, 0.0))) + 0.05*noise.noise(Vector((x*0.9, y*0.9, 3.0)))
    d = abs(x - path_x(y))
    pathdip = -0.06*(1 - sstep(0.6, 1.6, d)) if y < TORII_Y+1.5 else 0
    flat = sstep(0.8, 2.6, d) if y < TORII_Y+1.5 else 1.0
    return base + side + n*(0.25 + 0.75*flat) + pathdip

def build_ground():
    bm = bmesh.new()
    x0, x1, y0, y1, st = -26, 26, -30, 44, 0.16
    nx = int((x1-x0)/st); ny = int((y1-y0)/st)
    vs = [[None]*(nx+1) for _ in range(ny+1)]
    col = bm.loops.layers.color.new('path')
    for j in range(ny+1):
        y = y0 + j*st
        for i in range(nx+1):
            x = x0 + i*st
            vs[j][i] = bm.verts.new((x, y, ground_h(x, y)))
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new((vs[j][i], vs[j][i+1], vs[j+1][i+1], vs[j+1][i]))
            for l in f.loops:
                x, y = l.vert.co.x, l.vert.co.y
                d = abs(x - path_x(y)) + 0.22*noise.noise(Vector((x*1.3, y*1.3, 9.0)))
                w = 1 - sstep(path_w(y)*0.62, path_w(y)*1.05, d)
                if y > TORII_Y + 1.2: w *= 1 - sstep(TORII_Y+1.2, TORII_Y+2.6, y)
                l[col] = (w, w, w, 1)
    m, nt, out = mat('terreno')
    N = nt.nodes
    tc = N.new('ShaderNodeTexCoord')
    vc = N.new('ShaderNodeVertexColor'); vc.layer_name = 'path'
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 2.2; n1.inputs['Detail'].default_value = 8
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 38; n2.inputs['Detail'].default_value = 6
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 26
    nt.links.new(tc.outputs['Object'], n1.inputs['Vector']); nt.links.new(tc.outputs['Object'], n2.inputs['Vector'])
    nt.links.new(tc.outputs['Object'], vor.inputs['Vector'])
    # suolo del bosco: terra scura e muschio
    r1 = N.new('ShaderNodeValToRGB'); e = r1.color_ramp.elements
    e[0].position = .35; e[0].color = rgb('#1d1a12'); e[1].position = .68; e[1].color = rgb('#27331a')
    nt.links.new(n1.outputs['Fac'], r1.inputs['Fac'])
    # ghiaia chiara del sentiero
    r2 = N.new('ShaderNodeValToRGB'); e = r2.color_ramp.elements
    e[0].position = .0; e[0].color = rgb('#6d6250'); e[1].position = 1; e[1].color = rgb('#c9b996')
    nt.links.new(vor.outputs['Color'], r2.inputs['Fac'])
    mix = N.new('ShaderNodeMixRGB'); nt.links.new(vc.outputs['Color'], mix.inputs['Fac'])
    nt.links.new(r1.outputs['Color'], mix.inputs['Color1']); nt.links.new(r2.outputs['Color'], mix.inputs['Color2'])
    # rilievo: ghiaia a grana fine sul sentiero, aghi e zolle fuori
    bmix = N.new('ShaderNodeMixRGB'); nt.links.new(vc.outputs['Color'], bmix.inputs['Fac'])
    nt.links.new(n2.outputs['Fac'], bmix.inputs['Color1']); nt.links.new(vor.outputs['Distance'], bmix.inputs['Color2'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .4; bump.inputs['Distance'].default_value = .05
    nt.links.new(bmix.outputs['Color'], bump.inputs['Height'])
    b = principled(nt, out, Roughness=.95)
    b.inputs['Specular IOR Level'].default_value = .08
    nt.links.new(mix.outputs['Color'], b.inputs['Base Color']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return obj_from_bm(bm, 'terreno', m)

# ---------- materiali comuni ----------
def m_legno(name, c1, c2, rough=.6, scale=3.0):
    m, nt, out = mat(name); N = nt.nodes
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale*6, scale*6, scale*.5)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3; n.inputs['Detail'].default_value = 9; n.inputs['Distortion'].default_value = 1.2
    nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position = .3; e[0].color = rgb(c1); e[1].position = .75; e[1].color = rgb(c2)
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .35; bump.inputs['Distance'].default_value = .01
    nt.links.new(n.outputs['Fac'], bump.inputs['Height'])
    b = principled(nt, out, Roughness=rough)
    nt.links.new(r.outputs['Color'], b.inputs['Base Color']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

def m_pietra(name, c1, c2):
    m, nt, out = mat(name); N = nt.nodes
    tc = N.new('ShaderNodeTexCoord')
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 10
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position = .3; e[0].color = rgb(c1); e[1].position = .8; e[1].color = rgb(c2)
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .6; bump.inputs['Distance'].default_value = .02
    nt.links.new(n.outputs['Fac'], bump.inputs['Height'])
    b = principled(nt, out, Roughness=.85)
    nt.links.new(r.outputs['Color'], b.inputs['Base Color']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

M_VERM = m_legno('vermiglio', '#a8301c', '#d2482c', rough=.42, scale=1.2)
M_NERO = m_legno('nero', '#0d0c0b', '#1c1a18', rough=.5)
M_SCURO = m_legno('legno_scuro', '#1e150e', '#3a2a1c', rough=.65)
M_PIETRA = m_pietra('pietra', '#3a3c3a', '#74746c')

# ---------- torii (myōjin) ----------
def build_torii():
    y0 = TORII_Y; z0 = ground_h(0, y0) - 0.05
    H = 4.0; W = 3.3  # altezza colonne, distanza fra gli assi
    bm = bmesh.new(); bk = bmesh.new(); st = bmesh.new()
    for sx in (-1, 1):
        tilt = Matrix.Rotation(math.radians(-3.0*sx), 4, 'Y')
        cyl(bm, .25, .215, H, loc=(sx*W/2, 0, .25), seg=40, rot=tilt)
        cyl(bk, .30, .27, .55, loc=(sx*W/2*1.008, 0, .12), seg=40)      # nemaki nero
        cyl(st, .52, .46, .22, loc=(sx*W/2*1.012, 0, -.06), seg=40)     # kamebara di pietra
        cyl(bk, .285, .30, .09, loc=(sx*(W/2-.24), 0, H+.2), seg=40)    # daiwa
    # nuki (traversa) con cunei
    box(bm, W+1.1, .2, .36, loc=(0, 0, H-.95))
    for sx in (-1, 1):
        box(bm, .1, .26, .2, loc=(sx*(W/2-.52), 0, H-.95)); box(bm, .1, .26, .2, loc=(sx*(W/2+.02), 0, H-.95))
    box(bm, .3, .16, .62, loc=(0, 0, H-.47))                             # gakuzuka
    # shimaki + kasagi curvi
    def curved(bmx, length, depth, h0, h1, zc, lift, flare=0.0):
        n = 48; rings = []
        for i in range(n+1):
            t = i/n*2-1; x = t*length/2
            z = zc + lift*t*t*abs(t)**.3
            hh = (h0 + (h1-h0)*abs(t)); dd = depth*(1+flare*abs(t))
            rings.append([bmx.verts.new((x, sy*dd/2, z + sz*hh/2)) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for i in range(n):
            for k in range(4):
                bmx.faces.new((rings[i][k], rings[i+1][k], rings[i+1][(k+1) % 4], rings[i][(k+1) % 4]))
        bmx.faces.new(rings[0][::-1]); bmx.faces.new(rings[n])
    curved(bm, W+1.75, .34, .26, .28, H+.42, .30)
    curved(bk, W+2.05, .46, .20, .24, H+.66, .36, .08)
    objs = []
    for b_, nm, mt, sm in ((bm, 'torii', M_VERM, True), (bk, 'torii_nero', M_NERO, True), (st, 'torii_pietra', M_PIETRA, True)):
        o = obj_from_bm(b_, nm, mt, smooth=sm); o.location = (0, y0, z0)
        md = o.modifiers.new('b', 'BEVEL'); md.width = .015; md.segments = 2; md.limit_method = 'ANGLE'
        for p in o.data.polygons: p.use_smooth = True
        objs.append(o)
    return objs

# ---------- lanterne ----------
ERE = [('原', 'lt-e0', 1.0, -1), ('古', 'lt-e1', 4.6, 1), ('中', 'lt-e2', 8.2, -1), ('近', 'lt-e3', 11.8, 1), ('現', 'lt-e4', 15.2, -1)]
LAMPS = []
EXTRA = [.7, 1.3, 0, -.3, 0]
def m_carta():
    m, nt, out = mat('washi'); N = nt.nodes
    tc = N.new('ShaderNodeTexCoord')
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60; n.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    g = N.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.3, 2.3, 2.0); mp.inputs['Location'].default_value = (0, 0, .12)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], g.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position = 0; e[0].color = rgb('#d2600c'); e[1].position = .85; e[1].color = rgb('#ffb23e')
    nt.links.new(g.outputs['Fac'], r.inputs['Fac'])
    mul = N.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs['Fac'].default_value = .35
    nt.links.new(r.outputs['Color'], mul.inputs['Color1']); nt.links.new(n.outputs['Fac'], mul.inputs['Color2'])
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.25
    nt.links.new(mul.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs[0])
    return m, em

def build_lantern(kanji, y, side, idx):
    x = path_x(y) + side*(path_w(y) + .75 + EXTRA[idx]); z = ground_h(x, y)
    PH = 1.2; B = .74; BH = .82   # palo, lato e altezza della cassa
    wood = bmesh.new(); stone = bmesh.new()
    cyl(stone, .26, .21, .16, loc=(0, 0, -.04), seg=8)
    box(wood, .11, .11, PH, loc=(0, 0, PH/2))
    box(wood, B+.16, B+.16, .05, loc=(0, 0, PH)); box(wood, B+.06, B+.06, .05, loc=(0, 0, PH+.05))
    zb = PH + .075
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(wood, .045, .045, BH, loc=(sx*B/2, sy*B/2, zb+BH/2))
    for zz in (zb+.02, zb+BH-.02):
        for sx in (-1, 1):
            box(wood, .035, B, .04, loc=(sx*B/2, 0, zz)); box(wood, B, .035, .04, loc=(0, sx*B/2, zz))
    # tetto a padiglione con gronde rialzate
    zr = zb + BH
    n = 12; R = B*.5 + .26
    ring0 = []; ring1 = []; ring2 = []
    for k in range(4*n):
        t = k/(4*n)*4; s = int(t); u = t - s
        cx = [(1, -1), (1, 1), (-1, 1), (-1, -1)]; a = cx[s]; b = cx[(s+1) % 4]
        px = a[0] + (b[0]-a[0])*u; py = a[1] + (b[1]-a[1])*u
        corner = abs(u-.5)*2
        ring0.append(wood.verts.new((px*R, py*R, zr + .02 + .09*corner**2.2)))
        ring1.append(wood.verts.new((px*R, py*R, zr + .07 + .09*corner**2.2)))
        ring2.append(wood.verts.new((px*R*.22, py*R*.22, zr + .40)))
    m = 4*n
    for k in range(m):
        k2 = (k+1) % m
        wood.faces.new((ring0[k], ring0[k2], ring1[k2], ring1[k]))
        wood.faces.new((ring1[k], ring1[k2], ring2[k2], ring2[k]))
    wood.faces.new(ring0[::-1]); wood.faces.new(ring2)
    box(wood, .14, .14, .10, loc=(0, 0, zr+.44)); cyl(wood, .05, .09, .09, loc=(0, 0, zr+.49), seg=12)
    ow = obj_from_bm(wood, 'lanterna_legno_%d' % idx, M_NERO, smooth=False)
    md = ow.modifiers.new('b', 'BEVEL'); md.width = .006; md.segments = 2; md.limit_method = 'ANGLE'
    os_ = obj_from_bm(stone, 'lanterna_base_%d' % idx, M_PIETRA, smooth=False)
    # pannelli di carta
    pm, em = m_carta()
    paper = bmesh.new(); box(paper, B-.03, B-.03, BH-.05, loc=(0, 0, zb+BH/2))
    op = obj_from_bm(paper, 'lanterna_carta_%d' % idx, pm, smooth=False)
    op.visible_shadow = False
    # kanji
    cu = D.curves.new('kj%d' % idx, 'FONT'); cu.body = kanji; cu.font = KFONT; cu.size = .66; cu.offset = .004
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = .004
    ok = D.objects.new('kanji_%d' % idx, cu); S.collection.objects.link(ok)
    km, knt, kout = mat('kanji'); principled(knt, kout, **{'Base Color': rgb('#5a0f08'), 'Roughness': .8})
    cu.materials.append(km)
    ok.rotation_euler = (math.radians(90), 0, 0); ok.location = (0, -(B-.03)/2 - .006, zb + BH/2 - .03)
    ok.visible_shadow = False
    bpy.context.view_layer.update(); dm = max(ok.dimensions.x, ok.dimensions.y, 1e-4); kk = .56/dm; ok.scale = (kk, kk, 1); print('KANJI', kanji, tuple(ok.dimensions), kk)
    # luce
    ld = D.lights.new('luce_%d' % idx, 'POINT'); ld.color = (1.0, .58, .24); ld.energy = 85; ld.shadow_soft_size = .16
    ol = D.objects.new('luce_%d' % idx, ld); S.collection.objects.link(ol); ol.location = (0, 0, zb + BH/2)
    root = D.objects.new('lanterna_%d' % idx, None); S.collection.objects.link(root)
    for o in (ow, os_, op, ok, ol): o.parent = root
    root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(-side*7))
    LAMPS.append(dict(idx=idx, root=root, em=em, light=ld, centre=Vector((x, y, z + zb + BH/2)), B=B, BH=BH, top=z + zr + .55, bottom=z))

# ---------- alberi (cryptomeria stilizzate ma irregolari) ----------
def m_aghi():
    m, nt, out = mat('aghi'); N = nt.nodes
    tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 14; n.inputs['Detail'].default_value = 10
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position = .3; e[0].color = rgb('#0a120c'); e[1].position = .8; e[1].color = rgb('#1f3320')
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 1.0; bump.inputs['Distance'].default_value = .08
    nt.links.new(n.outputs['Fac'], bump.inputs['Height'])
    b = principled(nt, out, Roughness=.75)
    nt.links.new(r.outputs['Color'], b.inputs['Base Color']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m
M_AGHI = m_aghi(); M_TRONCO = m_legno('tronco', '#191009', '#3b2a1c', rough=.9, scale=.6)

def make_tree(seed, H):
    rnd = random.Random(seed)
    tb = bmesh.new(); cyl(tb, .34, .03, H, seg=14)
    for v in tb.verts:
        v.co.x += .05*noise.noise(Vector((v.co.z*.5, seed, 0))); v.co.y += .05*noise.noise(Vector((v.co.z*.5, seed, 5)))
    trunk = obj_from_bm(tb, 'tronco', M_TRONCO)
    fb = bmesh.new()
    levels = int(H*3.0); zstart = H*.26
    for i in range(levels):
        t = i/(levels-1); z = zstart + (H-zstart)*t**.92
        R = (H*.19)*(1-t)**.8 + .18
        nb = max(5, int(12 - 6*t)); off = rnd.random()*6.28
        for k in range(nb):
            a = off + k*6.283/nb + rnd.uniform(-.25, .25)
            L = R*rnd.uniform(.6, 1.2); droop = rnd.uniform(.2, .55)
            r = bmesh.ops.create_icosphere(fb, subdivisions=2, radius=1.0)
            vs = r['verts']
            for v in vs:
                p = v.co
                nz = noise.noise(Vector((p.x*2.3+seed, p.y*2.3+i, p.z*2.3+k)))
                u = (p.x+1)/2                              # 0 al tronco, 1 in punta
                w = (L*.16+.1)*(1-u*.7)*(1+.7*nz)
                x = u*L; y = p.y*w; zz = p.z*w*.8 - droop*L*u*u + .15*nz
                ca, sa = math.cos(a), math.sin(a)
                v.co = Vector((x*ca - y*sa, x*sa + y*ca, z + zz))
    r = bmesh.ops.create_cone(fb, cap_ends=True, segments=10, radius1=.42, radius2=0.0, depth=1.3)
    bmesh.ops.translate(fb, vec=(0, 0, H+.35), verts=r['verts'])
    fol = obj_from_bm(fb, 'chioma', M_AGHI)
    fol.parent = trunk
    return trunk

def load_firs():
    """Abeti scansionati di Poly Haven (CC0), se presenti in Assets: un livello di dettaglio per albero."""
    import glob, re
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    files = glob.glob(os.path.join(root, 'Assets', 'PolyHaven', 'models', 'fir_tree_01', '*.blend'))
    if not files: return []
    with bpy.data.libraries.load(files[0], link=False) as (src, dst):
        names = list(src.objects); pick = []
        for lod in (int(os.environ.get('FIR_LOD', 1)), 2, 0):
            pick = [n for n in names if re.match(r'^fir_tree_01_[abc]_LOD%d$' % lod, n)]
            if pick: break
        print('ABETI', pick, 'fra', len(names), 'oggetti', flush=True)
        dst.objects = pick
    out = []
    for o in dst.objects:
        if o is None or o.type != 'MESH': continue
        o.parent = None; o.location = (0, 0, 0)
        zs = [Vector(c).z*o.scale.z for c in o.bound_box]; h = max(max(zs)-min(zs), 1e-3)
        c = D.collections.new('ABETE__' + o.name); c.objects.link(o)
        out.append((c, h, min(zs)))
        print('ABETE', o.name, 'altezza %.2f' % h, 'poligoni', len(o.data.polygons), flush=True)
    return out

def place_trees():
    firs = load_firs()
    protos = [] if firs else [make_tree(3, 11.0), make_tree(11, 13.5), make_tree(23, 9.5)]
    for p in protos: p.location = (0, -200, -50)
    spots = []
    rnd = random.Random(5)
    y = -3
    while y < 40:
        for side in (-1, 1):
            for row in range(4):
                gap = 5.6 + row*3.4 + rnd.uniform(-.7, 1.2)
                if y > 14 and row == 0: gap += 1.0
                if y > 21: gap = 5.0 + row*3.6 + rnd.uniform(0, 2.5)
                x = path_x(min(y, TORII_Y)) + side*gap
                yy = y + rnd.uniform(-1.2, 1.2) + row*.9
                if 19.5 < yy < 27 and abs(x) < 4.0: continue
                spots.append((x, yy, rnd.randrange(3), rnd.uniform(.8, 1.25), rnd.uniform(0, 6.28)))
        y += 3.4
    for i, (x, yy, k, s, rz) in enumerate(spots):
        if firs:
            c, h, zmin = firs[k % len(firs)]
            sc = 12.0*s/h
            e = D.objects.new('abete_%d' % i, None); e.instance_type = 'COLLECTION'; e.instance_collection = c
            S.collection.objects.link(e)
            e.location = (x, yy, ground_h(x, yy) - .15 - zmin*sc); e.scale = (sc, sc, sc); e.rotation_euler = (0, 0, rz)
        else:
            p = protos[k]
            t = D.objects.new('albero_%d' % i, p.data); S.collection.objects.link(t)
            c = D.objects.new('chioma_%d' % i, p.children[0].data); S.collection.objects.link(c); c.parent = t
            t.location = (x, yy, ground_h(x, yy) - .2); t.scale = (s, s, s); t.rotation_euler = (0, 0, rz)

# ---------- sassi lungo il sentiero ----------
def place_stones():
    rnd = random.Random(2); bm = bmesh.new()
    for i in range(170):
        y = rnd.uniform(-14, TORII_Y+.5); side = rnd.choice((-1, 1))
        x = path_x(y) + side*(path_w(y) + rnd.uniform(-.12, .35)); z = ground_h(x, y)
        s = rnd.uniform(.07, .22)
        r = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
        for v in r['verts']:
            n_ = 1 + .3*noise.noise(v.co*6 + Vector((i, 0, 0)))
            v.co = Vector((v.co.x*n_*rnd.uniform(.9, 1.4), v.co.y*n_, v.co.z*n_*.6))
        bmesh.ops.translate(bm, vec=(x, y, z + s*.15), verts=r['verts'])
    obj_from_bm(bm, 'sassi', M_PIETRA)

# ---------- colline lontane, foschia, cielo, luna ----------
def far_hills():
    for k, (yd, hh, colr) in enumerate(((120, 26, '#151226'), (190, 44, '#1d1933'))):
        bm = bmesh.new(); n = 200; top = []; bot = []
        for i in range(n+1):
            x = -320 + 640*i/n
            z = hh*(.45 + .55*abs(noise.noise(Vector((x*.017 + k*7, k*3.1, 0))))) + 5*noise.noise(Vector((x*.03, k, 2)))
            top.append(bm.verts.new((x, yd, z - 6))); bot.append(bm.verts.new((x, yd, -40)))
        for i in range(n): bm.faces.new((bot[i], bot[i+1], top[i+1], top[i]))
        m, nt, out = mat('colline%d' % k); principled(nt, out, **{'Base Color': rgb(colr), 'Roughness': 1.0})
        obj_from_bm(bm, 'colline%d' % k, m, smooth=False)

def mist_planes():
    for k, (yd, a) in enumerate(((30, .12), (70, .30))):
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((-90, yd, -6), (90, yd, -6), (90, yd, 26), (-90, yd, 26))]; bm.faces.new(vs)
        m, nt, out = mat('foschia%d' % k); N = nt.nodes
        tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = ground_h(0, min(yd, 19)) + 9; mr.inputs['From Max'].default_value = ground_h(0, min(yd, 19)) - .5
        nt.links.new(sx.outputs['Z'], mr.inputs['Value'])
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .12; nz.inputs['Detail'].default_value = 5
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(mr.outputs[0], mu.inputs[0]); nt.links.new(nz.outputs['Fac'], mu.inputs[1])
        mu2 = N.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; mu2.inputs[1].default_value = a*2; nt.links.new(mu.outputs[0], mu2.inputs[0])
        em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = rgb('#6f6aa8'); em.inputs['Strength'].default_value = .16
        tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
        nt.links.new(mu2.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
        o = obj_from_bm(bm, 'foschia%d' % k, m, smooth=False); o.visible_shadow = False

def world():
    w = D.worlds.new('cielo'); S.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; N = nt.nodes
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground')
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sx.inputs[0])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position = 0.0; e[0].color = rgb('#4d4379'); e[1].position = .42; e[1].color = rgb('#0e0c1e')
    m = r.color_ramp.elements.new(.12); m.color = rgb('#28244d')
    nt.links.new(sx.outputs['Z'], r.inputs['Fac'])
    vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 170
    nt.links.new(tc.outputs['Generated'], vor.inputs['Vector'])
    st = N.new('ShaderNodeValToRGB'); e = st.color_ramp.elements; e[0].position = 0; e[0].color = (1, 1, 1, 1); e[1].position = .05; e[1].color = (0, 0, 0, 1)
    nt.links.new(vor.outputs['Distance'], st.inputs['Fac'])
    sc = N.new('ShaderNodeSeparateColor'); nt.links.new(vor.outputs['Color'], sc.inputs[0])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3; nt.links.new(sc.outputs[0], pw.inputs[0])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(st.outputs['Color'], mu.inputs[0]); nt.links.new(pw.outputs[0], mu.inputs[1])
    mu2 = N.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; mu2.inputs[1].default_value = 30.0; nt.links.new(mu.outputs[0], mu2.inputs[0])
    add = N.new('ShaderNodeMixRGB'); add.blend_type = 'ADD'; add.inputs['Fac'].default_value = 1
    nt.links.new(r.outputs['Color'], add.inputs['Color1']); nt.links.new(mu2.outputs[0], add.inputs['Color2'])
    nt.links.new(add.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = .3
    nt.links.new(bg.outputs[0], out.inputs[0])

def moon(cam_loc):
    d = Vector((.078, 1.0, .178)).normalized(); pos = cam_loc + d*420
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=12.5)
    m, nt, out = mat('luna'); N = nt.nodes
    tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .14; n.inputs['Detail'].default_value = 5
    nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .38; e[0].color = rgb('#b9b3a2'); e[1].position = .62; e[1].color = rgb('#fbf3dd')
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.7
    nt.links.new(r.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs[0])
    o = obj_from_bm(bm, 'luna', m); o.location = pos; o.visible_shadow = False
    sd = D.lights.new('chiaro_di_luna', 'SUN'); sd.color = (.55, .66, 1.0); sd.energy = 1.45; sd.angle = math.radians(2.5)
    so = D.objects.new('chiaro_di_luna', sd); S.collection.objects.link(so)
    so.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    # luce di riempimento fredda dal davanti, molto bassa
    fd = D.lights.new('riemp', 'SUN'); fd.color = (.45, .5, .9); fd.energy = .38; fd.angle = math.radians(40)
    fo = D.objects.new('riemp', fd); S.collection.objects.link(fo); fo.rotation_euler = (math.radians(55), 0, math.radians(-20))

# ---------- lucciole ----------
FLIES = []
def fireflies():
    rnd = random.Random(12)
    m, nt, out = mat('lucciola'); N = nt.nodes; em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (.55, 1.0, .2, 1); em.inputs['Strength'].default_value = 7
    nt.links.new(em.outputs[0], out.inputs[0])
    for i in range(11):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.02)
        o = obj_from_bm(bm, 'lucciola%d' % i, m); o.visible_shadow = False
        y = rnd.uniform(-3, 16); x = path_x(y) + rnd.choice((-1, 1))*rnd.uniform(.4, 4.2)
        FLIES.append((o, Vector((x, y, ground_h(x, y) + rnd.uniform(.4, 2.2))), [rnd.uniform(.3, .9) for _ in range(3)], [rnd.uniform(0, 6.28) for _ in range(3)], rnd.choice((1, 1, 2))))

# ---------- rifinitura: terreno con texture Poly Haven e sottobosco (felci, erba, sassi con muschio) ----------
def _ph(*p):
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Assets', 'PolyHaven', *p)
def terreno_pbr(tinta=(1.0, 1.0, 1.0), scala_bosco=.30, scala_ghiaia=.55):
    """Sostituisce i colori generati del terreno con le texture scansionate (CC0): sottobosco fuori dal viale, ghiaia sul viale."""
    import glob
    def tf(asset, key):
        h = glob.glob(_ph('textures', asset, '*_%s_*' % key)); return h[0] if h else None
    if not (tf('forest_ground_04', 'diff') and tf('gravel_ground_01', 'diff')): print('TEXTURE TERRENO MANCANTI', flush=True); return False
    nt = D.materials['terreno'].node_tree; N = nt.nodes
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], out.inputs[0])
    tc = N.new('ShaderNodeTexCoord'); vc = N.new('ShaderNodeVertexColor'); vc.layer_name = 'path'
    def img(asset, key, color, sc):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sc, sc, sc); nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        n = N.new('ShaderNodeTexImage'); n.image = D.images.load(tf(asset, key), check_existing=True)
        n.image.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; nt.links.new(mp.outputs['Vector'], n.inputs['Vector']); return n
    def mix(a, c):
        m = N.new('ShaderNodeMixRGB'); nt.links.new(vc.outputs['Color'], m.inputs['Fac']); nt.links.new(a, m.inputs['Color1']); nt.links.new(c, m.inputs['Color2']); return m
    fd = img('forest_ground_04', 'diff', True, scala_bosco); gd = img('gravel_ground_01', 'diff', True, scala_ghiaia)
    ti = N.new('ShaderNodeMixRGB'); ti.blend_type = 'MULTIPLY'; ti.inputs['Fac'].default_value = 1.0; ti.inputs['Color2'].default_value = tuple(tinta) + (1,)
    nt.links.new(fd.outputs['Color'], ti.inputs['Color1'])
    nt.links.new(mix(ti.outputs['Color'], gd.outputs['Color']).outputs['Color'], b.inputs['Base Color'])
    fr = img('forest_ground_04', 'rough', False, scala_bosco); gr = img('gravel_ground_01', 'rough', False, scala_ghiaia)
    nt.links.new(mix(fr.outputs['Color'], gr.outputs['Color']).outputs['Color'], b.inputs['Roughness'])
    fh = img('forest_ground_04', 'disp', False, scala_bosco); gh = img('gravel_ground_01', 'disp', False, scala_ghiaia)
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .7; bp.inputs['Distance'].default_value = .06
    nt.links.new(mix(fh.outputs['Color'], gh.outputs['Color']).outputs['Color'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Specular IOR Level'].default_value = .15
    return True

def carica_modello(asset):
    """Mesh di un modello Poly Haven al massimo dettaglio, ognuna in una sua collection (per le istanze)."""
    import glob, re
    files = glob.glob(_ph('models', asset, '*.blend'))
    if not files: return []
    with bpy.data.libraries.load(files[0], link=False) as (src, dst):
        names = list(src.objects); pick = [n for n in names if not re.search(r'_LOD[1-9]$', n)]
        dst.objects = pick
    out = []
    for o in dst.objects:
        if o is None or o.type != 'MESH': continue
        o.parent = None; o.location = (0, 0, 0)
        zs = [Vector(c).z*o.scale.z for c in o.bound_box]; h = max(max(zs)-min(zs), 1e-3)
        c = D.collections.new('PH__' + o.name); c.objects.link(o); out.append((c, h, min(zs)))
    print('MODELLO', asset, len(out), 'pezzi', ['%.2f' % q[1] for q in out][:8], flush=True)
    return out

def sottobosco(n_felci=110, n_erba=420, n_rocce=22, xr=(-15, 15), yr=(-12, 30), escl=None, seme=3):
    """Felci, ciuffi d'erba e sassi con muschio sparsi fuori dal viale."""
    r = random.Random(seme); k = 0
    for asset, n, hmin, hmax, marg in (('fern_02', n_felci, .45, .85, .7), ('grass_medium_01', n_erba, .22, .42, .35), ('rock_moss_set_01', n_rocce, .35, .9, 1.2)):
        parti = carica_modello(asset) if n else []
        if not parti: continue
        fatti = 0; prove = 0
        while fatti < n and prove < n*30:
            prove += 1
            x = r.uniform(*xr); y = r.uniform(*yr)
            if abs(x - path_x(y)) < path_w(y) + marg: continue
            if escl and escl(x, y): continue
            c, h, zmin = r.choice(parti); sc = r.uniform(hmin, hmax)/h
            e = D.objects.new('sb_%d' % k, None); k += 1; e.instance_type = 'COLLECTION'; e.instance_collection = c; S.collection.objects.link(e)
            e.location = (x, y, ground_h(x, y) - zmin*sc - (.06 if asset.startswith('rock') else .0)); e.scale = (sc, sc, sc); e.rotation_euler = (0, 0, r.uniform(0, 6.28)); fatti += 1
    print('SOTTOBOSCO', k, 'istanze', flush=True)

# ---------- costruzione ----------
KFONT = D.fonts.load(FONT)
build_ground(); build_torii()
for i, (kj, hid, y, side) in enumerate(ERE): build_lantern(kj, y, side, i)
place_trees(); place_stones(); far_hills(); mist_planes(); world(); fireflies()
terreno_pbr(); sottobosco(120, 420, 24, xr=(-13, 13), yr=(-14, 22), escl=lambda x, y: any(abs(x - L['centre'].x) < .8 and abs(y - L['centre'].y) < .8 for L in LAMPS))

cam_d = D.cameras.new('cam'); cam = D.objects.new('cam', cam_d); S.collection.objects.link(cam); S.camera = cam
cam_d.lens = float(os.environ.get('LENS', 80)); cam_d.sensor_width = 36; cam_d.clip_start = .5; cam_d.clip_end = 2000
CAM0 = Vector((0.0, float(os.environ.get('CY', -21.5)), float(os.environ.get('CZ', 3.9)))); TGT = Vector((0.0, 9.5, float(os.environ.get('TGZ', 4.35))))
tgt = D.objects.new('mira', None); S.collection.objects.link(tgt); tgt.location = TGT
tc_ = cam.constraints.new('TRACK_TO'); tc_.target = tgt; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
moon(CAM0)

S.render.engine = 'CYCLES'; S.cycles.samples = SAMPLES
# GPU: OptiX se disponibile, altrimenti CUDA; se non c'e' nessuna GPU si resta su CPU
S.cycles.device = 'CPU'
try:
    cp = bpy.context.preferences.addons['cycles'].preferences
    for tipo in ('OPTIX', 'CUDA'):
        try:
            cp.compute_device_type = tipo; cp.get_devices()
            gpu = [d for d in cp.devices if d.type == tipo]
            if gpu:
                for d in cp.devices: d.use = (d.type == tipo)
                S.cycles.device = 'GPU'; print('GPU', tipo, [d.name for d in gpu], flush=True); break
        except Exception as ex: print('gpu', tipo, ex)
except Exception as ex: print('gpu', ex)
print('DISPOSITIVO', S.cycles.device, flush=True)
S.cycles.use_denoising = True
try: S.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as ex: print('denoiser', ex)
S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transparent_max_bounces = 24
S.cycles.sample_clamp_indirect = 4.0; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .015
S.render.threads_mode = 'AUTO'
S.render.resolution_x, S.render.resolution_y = RES; S.render.resolution_percentage = SCALE
S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGB'
S.view_settings.view_transform = 'AgX'
try: S.view_settings.look = 'AgX - Medium High Contrast'
except Exception as ex: print('look', ex)
S.view_settings.exposure = float(os.environ.get('EXP', 1.7))
S.render.use_persistent_data = True

def flick(i, ph):
    # tremolio morbido, periodico sul ciclo completo (2*NF fotogrammi)
    a = ph*2*math.pi
    return 1 + .10*math.sin(3*a + i*1.7) + .07*math.sin(7*a + i*2.9) + .05*math.sin(13*a + i*.6)

def set_frame(f):
    ph = f/(2*NF)                         # 0..0.5 nel mezzo ciclo
    s = math.cos(ph*2*math.pi)            # +1 → -1
    cam.location = CAM0 + Vector((.62*s, .0, .10*(1 - s*s)))
    tgt.location = TGT + Vector((.10*s, 0, 0))
    for L in LAMPS:
        k = flick(L['idx'], ph)
        L['em'].inputs['Strength'].default_value = 1.25*k; L['light'].energy = 85*k
    for o, p, amp, phs, mult in FLIES:
        a = ph*2*math.pi*mult
        o.location = p + Vector((amp[0]*math.sin(a + phs[0]), amp[1]*math.sin(a*1 + phs[1]), .5*amp[2]*math.sin(a + phs[2])))
        o.scale = (1, 1, 1) if math.sin(a*2 + phs[0]) > -.3 else (.01, .01, .01)

os.makedirs(OUT, exist_ok=True)
# posizioni a schermo delle lanterne (per i punti cliccabili), su tutta l'oscillazione
hot = []
for L in LAMPS:
    xs = []; ys = []
    for f in (0, NF//2, NF):
        set_frame(f); bpy.context.view_layer.update()
        for dz in (L['top'], L['bottom']):
            for dx in (-L['B']*.75, L['B']*.75):
                c = world_to_camera_view(S, cam, Vector((L['centre'].x + dx, L['centre'].y, dz)))
                xs.append(c.x); ys.append(1 - c.y)
    hot.append(dict(i=L['idx'], x0=min(xs), x1=max(xs), y0=min(ys), y1=max(ys)))
json.dump(hot, open(os.path.join(OUT, 'hot.json'), 'w'), indent=1)

for f in range(F0, F1+1, int(os.environ.get('STEP', 1))):
    fp = os.path.join(OUT, 'f%04d.png' % f)
    if os.path.exists(fp): continue
    set_frame(f)
    S.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    print('FATTO', f, flush=True)
