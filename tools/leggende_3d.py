# SHINTO 3D STUDIO - scena di apertura delle Leggende: «La notte prima della luce».
# Izanagi e Izanami, di spalle e senza volto, sul ponte fluttuante del cielo con la lancia; sotto, il mare e la prima isola.
# Uso: blender.exe -b -P C:\Shinto3D\Scripts\leggende_3d.py -- <cartella_out> <f_ini> <f_fine> <campioni> <scala%>
import os, sys
import numpy as np
_here = os.path.dirname(os.path.abspath(__file__))
_base = [n for n in ('storia_via_3d.py', 'storia_scena_3d.py') if os.path.exists(os.path.join(_here, n))][0]
_src = open(os.path.join(_here, _base), encoding='utf8').read()
_defs = _src[:_src.index('# ---------- costruzione ----------')]
_rend = _src[_src.index("S.render.engine = 'CYCLES'"):_src.index("S.render.use_persistent_data = True")]
exec(compile(_defs, 'storia_defs', 'exec'), globals())
NTOT = 144
STEP = 1
rnd = random.Random(4)

def emis(name, col, strength):
    m, nt, out = mat(name); e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = col; e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0]); return m, e.inputs['Strength']

# ---------- mare ----------
GX = np.arange(-46, 46.01, .5); GY = np.arange(-24, 72.01, .5)
XX, YY = np.meshgrid(GX, GY); ISO = (0.0, 2.4)
RR = np.sqrt((XX-ISO[0])**2 + (YY-ISO[1])**2)
WAVES = [(rnd.uniform(.35, 1.1), rnd.uniform(0, 6.28), rnd.choice((1, 1, 2, 2, 3)), rnd.uniform(0, 6.28), rnd.uniform(.02, .055)) for _ in range(9)]
def sea_z(ph):
    z = np.zeros_like(XX)
    for k, ang, n, p0, amp in WAVES:
        z += amp*np.sin(k*(XX*math.cos(ang) + YY*math.sin(ang)) - 2*math.pi*n*ph + p0)
    z += .045*np.sin(2.6*RR - 2*math.pi*4*ph)*np.exp(-RR/6.5)       # cerchi che si allargano dall'isola
    return z
def build_sea():
    bm = bmesh.new(); ny, nx = XX.shape
    vs = [[bm.verts.new((float(XX[j, i]), float(YY[j, i]), 0.0)) for i in range(nx)] for j in range(ny)]
    for j in range(ny-1):
        for i in range(nx-1): bm.faces.new((vs[j][i], vs[j][i+1], vs[j+1][i+1], vs[j+1][i]))
    m, nt, out = mat('mare'); N = nt.nodes
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 5
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .18; bp.inputs['Distance'].default_value = .05; nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    b = principled(nt, out, **{'Base Color': rgb('#04060c'), 'Roughness': .10, 'IOR': 1.33}); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    o = obj_from_bm(bm, 'mare', m)
    far = bmesh.new(); fv = [far.verts.new(p) for p in ((-1500, -300, -.03), (1500, -300, -.03), (1500, 2500, -.03), (-1500, 2500, -.03))]; far.faces.new(fv)
    obj_from_bm(far, 'mare_lontano', m, smooth=False)
    return o
SEA = None

# ---------- ponte fluttuante ----------
def zc(x): return 5.2 - 1.5*(x/9.0)**2
def arc(bmx, x0, x1, y0, y1, zlo, zhi, n=96):
    rings = []
    for i in range(n+1):
        x = x0 + (x1-x0)*i/n; z = zc(x)
        rings.append([bmx.verts.new((x, y, z + dz)) for y, dz in ((y0, zlo), (y1, zlo), (y1, zhi), (y0, zhi))])
    for i in range(n):
        for k in range(4): bmx.faces.new((rings[i][k], rings[i+1][k], rings[i+1][(k+1) % 4], rings[i][(k+1) % 4]))
    bmx.faces.new(rings[0][::-1]); bmx.faces.new(rings[n])
def build_bridge():
    bm = bmesh.new(); arc(bm, -16, 16, -1.25, 1.25, -.18, .17)
    m, nt, out = mat('ponte'); N = nt.nodes
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 6
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.4, 5, 5); nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .3; e[0].color = rgb('#d9cdb0'); e[1].position = .8; e[1].color = rgb('#fbf4e2')
    nt.links.new(nz.outputs['Fac'], r.inputs['Fac'])
    b = principled(nt, out, Roughness=.45); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(r.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .04
    o = obj_from_bm(bm, 'ponte', m, smooth=False)
    md = o.modifiers.new('b', 'BEVEL'); md.width = .03; md.segments = 3; md.limit_method = 'ANGLE'
    g = bmesh.new()
    for y0, y1 in ((-1.31, -1.2), (1.2, 1.31)): arc(g, -16, 16, y0, y1, -.20, .19)
    gm, gnt, gout = mat('oro'); principled(gnt, gout, **{'Base Color': rgb('#d2a94e'), 'Metallic': 1.0, 'Roughness': .3})
    og = obj_from_bm(g, 'ponte_oro', gm, smooth=False)
    return gm

# ---------- figure (di spalle, senza volto) ----------
def lathe(bm, prof, seg=28, sy=1.0, off=(0, 0, 0)):
    rings = []
    for z, r in prof:
        rings.append([bm.verts.new((off[0] + r*math.cos(2*math.pi*k/seg), off[1] + sy*r*math.sin(2*math.pi*k/seg), off[2] + z)) for k in range(seg)])
    for a in range(len(rings)-1):
        for k in range(seg): bm.faces.new((rings[a][k], rings[a][(k+1) % seg], rings[a+1][(k+1) % seg], rings[a+1][k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
def ellips(bm, c, s, sub=3):
    r = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    for v in r['verts']: v.co = Vector((c[0] + v.co.x*s[0], c[1] + v.co.y*s[1], c[2] + v.co.z*s[2]))
def limb(bm, a, b, r1, r2, seg=14):
    a = Vector(a); b = Vector(b); d = b - a
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=d.length)
    q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.translate(bm, vec=(0, 0, d.length/2), verts=r['verts']); bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=q, verts=r['verts']); bmesh.ops.translate(bm, vec=a, verts=r['verts'])
def m_seta():
    m, nt, out = mat('seta'); N = nt.nodes
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90; nz.inputs['Detail'].default_value = 4
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .12; bp.inputs['Distance'].default_value = .004; nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    b = principled(nt, out, **{'Base Color': rgb('#efe6d2'), 'Roughness': .55}); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    try: b.inputs['Sheen Weight'].default_value = .4
    except Exception: pass
    return m
def figure(x, y, kind, sash_col, hands):
    S_ = 2.9/1.74; z0 = zc(x) + .17
    cloth = bmesh.new(); hair = bmesh.new(); sash = bmesh.new(); skin = bmesh.new()
    lathe(cloth, [(0, .33), (.05, .34), (.3, .285), (.7, .215), (.98, .182), (1.12, .188), (1.3, .222), (1.39, .2), (1.455, .11), (1.5, .066)], seg=40, sy=.68)
    # pieghe della veste: leggere ondulazioni verticali
    for v in cloth.verts:
        if v.co.z < .95:
            a = math.atan2(v.co.y, v.co.x); k = 1 + .06*math.sin(a*11 + x*3)*(1 - v.co.z/.95)**1.3
            v.co.x *= k; v.co.y *= k
    for sx in (-1, 1):
        sh = (sx*.225, .0, 1.37); el = (sx*.31, .15, 1.12)
        ha = ((hands[0] - x)/S_ + sx*.04, (hands[1] - y)/S_, (hands[2] - z0)/S_ + sx*.05)
        limb(cloth, sh, el, .066, .062); limb(cloth, el, ha, .06, .046)
        # manica larga che pende dal braccio: un telo piatto e allungato
        mid = ((el[0]+ha[0])/2, (el[1]+ha[1])/2, (el[2]+ha[2])/2)
        box(cloth, .035, .24, .40, loc=(el[0]*.7 + mid[0]*.3, mid[1]*.55, mid[2] - .2))
        ellips(skin, ha, (.045, .05, .05), 2)
    lathe(sash, [(.94, .212), (.96, .222), (1.04, .222), (1.06, .212)], sy=.71)
    limb(skin, (0, 0, 1.47), (0, 0, 1.56), .05, .048)
    ellips(skin, (0, .01, 1.645), (.098, .108, .118))
    ellips(hair, (0, -.012, 1.66), (.112, .118, .118))
    if kind == 'lunga':      # capelli lunghi sciolti sulla schiena, legati in basso
        ellips(hair, (0, -.135, 1.22), (.125, .05, .46)); ellips(hair, (0, -.16, .86), (.07, .035, .2))
        box(sash, .13, .05, .035, loc=(0, -.165, 1.0))
    else:                    # mizura: due nodi di capelli ai lati della testa
        for sx in (-1, 1):
            ellips(hair, (sx*.13, .0, 1.60), (.04, .045, .085), 2); box(sash, .05, .05, .02, loc=(sx*.13, 0, 1.60))
        ellips(hair, (0, -.09, 1.56), (.085, .04, .09), 2)
    sm, snt, sout = mat('fascia_' + kind); principled(snt, sout, **{'Base Color': sash_col, 'Roughness': .5})
    hm, hnt, hout = mat('capelli'); principled(hnt, hout, **{'Base Color': rgb('#07070a'), 'Roughness': .32})
    km, knt, kout = mat('pelle'); principled(knt, kout, **{'Base Color': rgb('#d9b89a'), 'Roughness': .6})
    root = D.objects.new('figura_' + kind, None); S.collection.objects.link(root)
    for b_, nm, mt in ((cloth, 'veste', SETA), (hair, 'capelli', hm), (sash, 'fascia', sm), (skin, 'pelle', km)):
        bmesh.ops.recalc_face_normals(b_, faces=b_.faces[:])
        o = obj_from_bm(b_, nm + '_' + kind, mt); o.parent = root
        ms = o.modifiers.new('s', 'SUBSURF'); ms.levels = 1; ms.render_levels = 1
    root.location = (x, y, z0); root.scale = (S_, S_, S_)
    return root

# ---------- lancia ----------
def build_spear(top, tip, gm):
    top = Vector(top); tip = Vector(tip); d = (tip - top).normalized()
    sh = bmesh.new(); limb(sh, top, tip - d*.62, .038, .034, seg=18)
    wm = m_legno('asta', '#5a1810', '#8a2a1a', rough=.35, scale=1.0)
    obj_from_bm(sh, 'lancia_asta', wm)
    g = bmesh.new()
    for t in (.25, .75, 1.5, 2.6, 3.4):
        limb(g, top + d*t, top + d*(t+.07), .052, .052, seg=18)
    limb(g, tip - d*.70, tip - d*.60, .05, .06, seg=18)
    ellips(g, top - d*.06, (.075, .075, .075), 2)
    obj_from_bm(g, 'lancia_oro', gm)
    bl = bmesh.new()
    q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    prof = [(0, .012), (.08, .075), (.22, .085), (.42, .05), (.60, 0.003)]
    rings = []
    for z, r in prof:
        rings.append([bl.verts.new((r*math.cos(2*math.pi*k/4), .28*r*math.sin(2*math.pi*k/4), z)) for k in range(4)])
    for a in range(len(rings)-1):
        for k in range(4): bl.faces.new((rings[a][k], rings[a][(k+1) % 4], rings[a+1][(k+1) % 4], rings[a+1][k]))
    bl.faces.new(rings[0][::-1]); bl.faces.new(rings[-1])
    bmesh.ops.rotate(bl, cent=(0, 0, 0), matrix=q, verts=bl.verts); bmesh.ops.translate(bl, vec=tip - d*.60, verts=bl.verts)
    bm_, bnt, bout = mat('lama'); principled(bnt, bout, **{'Base Color': rgb('#e8e8ee'), 'Metallic': 1.0, 'Roughness': .18})
    obj_from_bm(bl, 'lancia_lama', bm_, smooth=False)

# ---------- nuvole ----------
PUFFS = []
def puff(c, r, strength, col=(.50, .56, .86, 1)):
    bm = bmesh.new(); res = bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    sd = rnd.uniform(0, 50)
    for v in res['verts']:
        k = 1 + .32*noise.noise(v.co*1.6 + Vector((sd, 0, 0))) + .12*noise.noise(v.co*4.5 + Vector((0, sd, 0)))
        v.co = Vector((v.co.x*r*1.5*k, v.co.y*r*k, v.co.z*r*.62*k))
    m, nt, out = mat('nuvola'); N = nt.nodes
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.8; nt.links.new(inv.outputs[0], pw.inputs[0])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = .62; nt.links.new(pw.outputs[0], mu.inputs[0])
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = col; e.inputs['Strength'].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    o = obj_from_bm(bm, 'nuvola', m); o.visible_shadow = False; o.location = c
    PUFFS.append((o, Vector(c), rnd.uniform(0, 6.28), rnd.uniform(.1, .3)))

# ---------- costruzione ----------
SETA = m_seta()
SEA = build_sea()
GOLD = build_bridge()
DECK = zc(0) + .17
HANDS = (0.0, 1.12, DECK + 2.08)    # punto in cui le mani tengono la lancia
figure(-.82, .45, 'mizura', rgb('#b3261b'), HANDS)
figure(.82, .45, 'lunga', rgb('#c9a24a'), HANDS)
TOP = (0, .62, DECK + 4.1); TIP = (0, 2.4, 2.25)
build_spear(TOP, TIP, GOLD)
# prima isola: uno scoglio scuro che affiora
ib = bmesh.new(); res = bmesh.ops.create_icosphere(ib, subdivisions=4, radius=1.0)
for v in res['verts']:
    k = 1 + .22*noise.noise(v.co*2.2) + .08*noise.noise(v.co*7)
    v.co = Vector((v.co.x*1.5*k, v.co.y*1.5*k, max(v.co.z, -.3)*.62*k))
im = m_pietra('isola', '#0c0d10', '#3a3a36')
obj_from_bm(ib, 'isola', im).location = (ISO[0], ISO[1], -.05)
# goccia e bagliore
dm, DROP_E = emis('goccia', (1.0, .68, .22, 1), 2.2)
db = bmesh.new(); res = bmesh.ops.create_uvsphere(db, u_segments=16, v_segments=12, radius=.085)
for v in res['verts']:
    if v.co.z > 0: v.co.z *= 1.7; v.co.x *= (1 - .45*v.co.z/.15); v.co.y *= (1 - .45*v.co.z/.15)
DROP = obj_from_bm(db, 'goccia', dm); DROP.visible_shadow = False
gl = D.lights.new('bagliore', 'POINT'); gl.color = (1.0, .74, .34); gl.energy = 260; gl.shadow_soft_size = .5
GLOW = D.objects.new('bagliore', gl); S.collection.objects.link(GLOW); GLOW.location = (ISO[0], ISO[1], 1.7)
hm_, HALO_E = emis('alone', (1.0, .7, .3, 1), 1.0)
# nuvole ai capi del ponte e bassa foschia all'orizzonte
for sx in (-1, 1):
    for i in range(16):
        puff((sx*rnd.uniform(9.5, 17), rnd.uniform(-3.5, 4.5), zc(11) + rnd.uniform(-1.6, 1.5)), rnd.uniform(1.6, 3.2), rnd.uniform(.10, .2))
for i in range(22):
    puff((rnd.uniform(-90, 90), rnd.uniform(70, 150), rnd.uniform(.5, 5)), rnd.uniform(6, 14), rnd.uniform(.04, .08), col=(.42, .40, .75, 1))
world()
# luci: chiarore del cielo da dietro la camera, controluce freddo sulle figure
for nm, col, en, rot in (('cielo', (.55, .66, 1.0), .55, (math.radians(52), 0, 0)), ('contro', (.7, .78, 1.0), .9, (math.radians(-58), 0, math.radians(14)))):
    ld = D.lights.new(nm, 'SUN'); ld.color = col; ld.energy = en; ld.angle = math.radians(12)
    lo = D.objects.new(nm, ld); S.collection.objects.link(lo); lo.rotation_euler = rot

cam_d = D.cameras.new('cam'); cam = D.objects.new('cam', cam_d); S.collection.objects.link(cam); S.camera = cam
cam_d.lens = 45; cam_d.sensor_width = 36; cam_d.clip_start = .5; cam_d.clip_end = 4000
CAM0 = Vector((0, -21, 1.5)); TGT = Vector((0, 0, 5.4))
tgt = D.objects.new('mira', None); S.collection.objects.link(tgt); tgt.location = TGT
tc_ = cam.constraints.new('TRACK_TO'); tc_.target = tgt; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
exec(compile(_rend, 'storia_render', 'exec'), globals())
S.render.use_persistent_data = False

TIPV = Vector(TIP); FALL = TIPV.z - .12 - .5
def set_frame(f):
    ph = f/NTOT; a = 2*math.pi*ph; s = math.cos(a)
    cam.location = CAM0 + Vector((.5*s, 0, .08*(1 - s*s))); tgt.location = TGT + Vector((.08*s, 0, 0))
    z = sea_z(ph); co = np.stack([XX, YY, z], axis=-1).astype(np.float32).ravel()
    SEA.data.vertices.foreach_set('co', co); SEA.data.update()
    # goccia: due cadute per ciclo (ogni 3 secondi). Cresce sulla punta, cade, tocca l'isola.
    u = (ph*2) % 1.0; flash = 0.0
    if u < .62:
        g = (u/.62)**.7; DROP.location = TIPV - Vector((0, 0, .1)); DROP.scale = (g, g, g)
    else:
        t = (u - .62)/.38*.60                      # secondi dall'inizio della caduta (0.60 s in tutto)
        dz = .5*9.8*t*t
        if dz < FALL: DROP.location = TIPV - Vector((0, 0, .1 + dz)); DROP.scale = (1, 1, 1.25)
        else: DROP.scale = (.001, .001, .001); flash = max(0.0, 1 - (dz - FALL)/.6)
    pul = 1 + .12*math.sin(2*a) + .9*flash
    GLOW.data.energy = 260*pul
    for o, c, p0, amp in PUFFS:
        o.location = c + Vector((amp*math.sin(a + p0), 0, .35*amp*math.sin(a + p0*1.7)))

os.makedirs(OUT, exist_ok=True)
for f in range(F0, F1+1, STEP):
    fp = os.path.join(OUT, 'f%04d.png' % f)
    if os.path.exists(fp): continue
    set_frame(f)
    S.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    print('FATTO', f, flush=True)
