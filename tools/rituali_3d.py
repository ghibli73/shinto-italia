# SHINTO 3D STUDIO - apertura dei Rituali: «Un santuario nell'anno dei riti».
# Lo stesso santuario in cinque momenti: 0 Hatsumode (notte, neve), 1 Aoi Matsuri (maggio), 2 Nagoshi no Harae (chinowa),
# 3 Shichi-Go-San (autunno), 4 Oharae (crepuscolo, neve). Ogni scena dura 4 s + 0,8 s di dissolvenza: 115 fotogrammi (k = 0..114).
# Uso: blender.exe -b -P C:\Shinto3D\Scripts\rituali_3d.py -- <cartella_out> <k_ini> <k_fine> <campioni> <scala%> <scena 0..4>
import os, sys
_here = os.path.dirname(os.path.abspath(__file__))
def _leggi(n): return open(os.path.join(_here, n), encoding='utf8').read()
_src = _leggi([n for n in ('storia_via_3d.py', 'storia_scena_3d.py') if os.path.exists(os.path.join(_here, n))][0])
SC = int(sys.argv[sys.argv.index('--')+1:][5])
MOON_DIR = (.0875, 1.0, .404)
_src = _src.replace("d = Vector((.078, 1.0, .178)).normalized()", "d = Vector(MOON_DIR).normalized()")
_defs = _src[:_src.index('# ---------- costruzione ----------')]
_rend = _src[_src.index("S.render.engine = 'CYCLES'"):_src.index("S.render.use_persistent_data = True")]
exec(compile(_defs, 'storia_defs', 'exec'), globals())
_ap = _leggi('aperture_3d.py'); exec(compile(_ap[_ap.index('def firs_at(spots):'):_ap.index('# ---------- luci dei kami ----------')], 'aperture_defs', 'exec'), globals())
_lg = _leggi('leggende_3d.py'); exec(compile(_lg[_lg.index('def lathe('):_lg.index('def m_seta():')], 'leggende_defs', 'exec'), globals())
rnd = random.Random(31 + SC)
NOTTE = SC in (0, 4)

# ---------- terreno: cortile con viale diritto ----------
TORII_Y = 17.5
def path_x(y): return 0.0
def path_w(y): return 1.7
def ground_h(x, y):
    base = 1.2*sstep(-10, 10, y) - 3.0*sstep(46, 60, y)
    side = 0.04*abs(x)**1.5 * sstep(9, 16, abs(x))
    n = 0.16*noise.noise(Vector((x*0.18, y*0.18, 0.0))) + 0.04*noise.noise(Vector((x*0.9, y*0.9, 3.0)))
    flat = sstep(1.2, 3.2, abs(x)) * (sstep(5.5, 8.5, max(abs(x), abs(y-21)*0.9)) if 12 < y < 30 else 1.0)
    return base + side + n*(0.2 + 0.8*flat)

def pmat(name, col, rough=.6, **kw):
    m, nt, out = mat(name); d = {'Base Color': col, 'Roughness': rough}; d.update(kw); principled(nt, out, **d); return m

# ---------- persone, di spalle e senza volto ----------
PEOPLE = []
def person(x, y, h, robe, hair='corti', sash=None, hat=None, name='persona', arm=None, manica=.22):
    S_ = h/1.74
    cloth = bmesh.new(); hb = bmesh.new(); sb = bmesh.new(); skin = bmesh.new()
    lathe(cloth, [(0, .255), (.04, .265), (.4, .225), (.8, .19), (1.0, .178), (1.15, .185), (1.30, .218), (1.39, .2), (1.455, .11), (1.5, .066)], seg=40, sy=.66)
    for v in cloth.verts:                      # pieghe verticali della veste, piu' marcate verso l'orlo
        if v.co.z < 1.0:
            a_ = math.atan2(v.co.y, v.co.x); kf = 1 + .05*math.sin(a_*11 + x*5)*(1 - v.co.z)**1.3
            v.co.x *= kf; v.co.y *= kf
    for sx in (-1, 1):
        sh = (sx*.225, 0, 1.36)
        if arm and sx == arm[0]: el = (sx*.34, .12, 1.22); ha = (sx*.40, .30, 1.42)
        else: el = (sx*.262, .02, 1.07); ha = (sx*.262, .05, .80)
        limb(cloth, sh, el, .066, .06); limb(cloth, el, ha, .058, .045); ellips(skin, ha, (.036, .04, .05), 2)
        # manica: un pannello di stoffa che pende dall'avambraccio (maniche larghe del kimono e della veste del sacerdote)
        if manica: box(cloth, .035, manica*.9, manica*1.5, loc=((el[0] + ha[0])/2, (el[1] + ha[1])/2 - .02, (el[2] + ha[2])/2 - manica*.55 + .1))
    limb(skin, (0, 0, 1.47), (0, 0, 1.56), .046, .044); ellips(skin, (0, .01, 1.64), (.092, .102, .112))
    if hair == 'lunghi': ellips(hb, (0, -.012, 1.66), (.112, .118, .118)); ellips(hb, (0, -.12, 1.42), (.105, .045, .26))
    elif hair == 'raccolti': ellips(hb, (0, -.012, 1.66), (.112, .118, .118)); ellips(hb, (0, -.11, 1.72), (.06, .06, .055), 2)
    else: ellips(hb, (0, -.012, 1.665), (.11, .116, .112))
    if sash: lathe(sb, [(.92, .222), (.94, .232), (1.08, .232), (1.10, .222)], sy=.69); box(sb, .24, .07, .2, loc=(0, -.17, 1.02))
    if hat == 'eboshi': ellips(hb, (0, -.01, 1.80), (.085, .10, .13)); box(hb, .15, .02, .16, loc=(0, -.09, 1.86))
    if hat == 'berretto': ellips(sb, (0, 0, 1.70), (.118, .124, .10))
    root = D.objects.new(name, None); S.collection.objects.link(root)
    mats = (('veste', cloth, pmat(name + '_veste', robe, .75)), ('capelli', hb, pmat(name + '_capelli', rgb('#08080b'), .35)),
            ('fascia', sb, pmat(name + '_fascia', sash or rgb('#333333'), .6)), ('pelle', skin, pmat(name + '_pelle', rgb('#d9b89a'), .6)))
    for nm, b_, mt in mats:
        if not len(b_.verts): b_.free(); continue
        bmesh.ops.recalc_face_normals(b_, faces=b_.faces[:])
        o = obj_from_bm(b_, name + '_' + nm, mt); o.parent = root
        ms = o.modifiers.new('s', 'SUBSURF'); ms.levels = 1; ms.render_levels = 1
    root.scale = (S_, S_, S_); root.location = (x, y, ground_h(x, y))
    return root
def walker(root, y0, y1, ph=0.0):
    PEOPLE.append((root, root.location.x, y0, y1, ph))

# ---------- cose che volano: neve, foglie di aoi, foglie d'acero ----------
FLY = []
def flake_field(n, kind):
    cols = {'neve': [(1, 1, 1, 1)], 'aoi': [rgb('#4f8a3a'), rgb('#6aa64a'), rgb('#3f7a34')], 'acero': [rgb('#c2301c'), rgb('#e0621c'), rgb('#a3201a'), rgb('#e8a020')]}[kind]
    ms = []
    for i, c in enumerate(cols):
        if kind == 'neve':
            m, nt, out = mat('neve'); b = principled(nt, out, **{'Base Color': c, 'Roughness': .6}); b.inputs['Emission Color'].default_value = (.8, .86, 1, 1); b.inputs['Emission Strength'].default_value = .5 if NOTTE else .0
        else: m = pmat('%s_%d' % (kind, i), c, .55)
        ms.append(m)
    for i in range(n):
        bm = bmesh.new()
        if kind == 'neve': bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(.018, .034))
        else:
            if kind == 'aoi': pts = [(.11*(16*math.sin(t)**3)/16, .11*(13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t))/16) for t in [2*math.pi*k/28 for k in range(28)]]
            else: pts = [((.13 if k % 2 == 0 else .05)*math.sin(math.pi*k/7), (.13 if k % 2 == 0 else .05)*math.cos(math.pi*k/7)) for k in range(14)]
            vs = [bm.verts.new((px, py, .012*math.sin(px*20))) for px, py in pts]; bm.faces.new(vs)
        o = obj_from_bm(bm, '%s_%d' % (kind, i), ms[i % len(ms)], smooth=(kind == 'neve')); o.visible_shadow = (kind != 'neve')
        y = rnd.uniform(-13, 16); half = 1.2 + .42*(y + 16.5)
        FLY.append(dict(o=o, kind=kind, x=rnd.uniform(-half, half), y=y, z=rnd.uniform(0, 1), sp=rnd.uniform(.7, 1.3), ph=rnd.uniform(0, 6.28), ax=(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))))

# ---------- chinowa: l'anello d'erba del Nagoshi no Harae ----------
def build_chinowa(y):
    z = ground_h(0, y); Rr = 1.55
    bm = bmesh.new(); seg = 96; tub = 14; rings = []
    for i in range(seg):
        a = 2*math.pi*i/seg; rr = .15*(1 + .12*math.sin(a*37) + .06*math.sin(a*91))
        rings.append([bm.verts.new(((Rr + rr*math.cos(2*math.pi*k/tub))*math.cos(a), rr*math.sin(2*math.pi*k/tub), Rr + .1 + (Rr + rr*math.cos(2*math.pi*k/tub))*math.sin(a))) for k in range(tub)])
    for i in range(seg):
        for k in range(tub): bm.faces.new((rings[i][k], rings[(i+1) % seg][k], rings[(i+1) % seg][(k+1) % tub], rings[i][(k+1) % tub]))
    m, nt, out = mat('chinowa'); N = nt.nodes
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 26; nz.inputs['Detail'].default_value = 8
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .3; e[0].color = rgb('#55702c'); e[1].position = .75; e[1].color = rgb('#a9ae58')
    nt.links.new(nz.outputs['Fac'], r.inputs['Fac'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = .03; nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    b = principled(nt, out, Roughness=.8); nt.links.new(r.outputs['Color'], b.inputs['Base Color']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    o = obj_from_bm(bm, 'chinowa', m); o.location = (0, y, z)
    bb = bmesh.new(); pm = pmat('bambu', rgb('#6f8f3e'), .4)
    for sx in (-1, 1): cyl(bb, .055, .05, 4.1, loc=(sx*1.95, 0, 0), seg=14)
    cyl(bb, .03, .03, 3.9, loc=(-1.95, 0, 3.85), seg=10, rot=Matrix.Rotation(math.radians(90), 4, 'Y'))
    obj_from_bm(bb, 'chinowa_pali', pm).location = (0, y, z)
    sh = bmesh.new()
    for i in range(4):
        xx = -1.3 + i*.87
        for j in range(3): box(sh, .11, .004, .13, loc=(xx + (.05 if j % 2 else -.05), -.02, 3.72 - j*.12))
    wm, wnt, wout = mat('shide'); wb = principled(wnt, wout, **{'Base Color': (1, 1, 1, 1), 'Roughness': .7})
    obj_from_bm(sh, 'shide', wm, smooth=False).location = (0, y, z)

# ---------- cielo e luci ----------
def sky(c_hor, c_mid, c_zen, strength, stars):
    w = D.worlds.new('cielo'); S.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; N = nt.nodes
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground')
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sx.inputs[0])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position = 0.0; e[0].color = rgb(c_hor); e[1].position = .5; e[1].color = rgb(c_zen); m = r.color_ramp.elements.new(.14); m.color = rgb(c_mid)
    nt.links.new(sx.outputs['Z'], r.inputs['Fac']); last = r.outputs['Color']
    if stars:
        vor = N.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 170; nt.links.new(tc.outputs['Generated'], vor.inputs['Vector'])
        st = N.new('ShaderNodeValToRGB'); e = st.color_ramp.elements; e[0].position = 0; e[0].color = (1, 1, 1, 1); e[1].position = .05; e[1].color = (0, 0, 0, 1)
        nt.links.new(vor.outputs['Distance'], st.inputs['Fac'])
        mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = stars; nt.links.new(st.outputs['Color'], mu.inputs[0])
        add = N.new('ShaderNodeMixRGB'); add.blend_type = 'ADD'; add.inputs['Fac'].default_value = 1
        nt.links.new(r.outputs['Color'], add.inputs['Color1']); nt.links.new(mu.outputs[0], add.inputs['Color2']); last = add.outputs['Color']
    nt.links.new(last, bg.inputs['Color']); bg.inputs['Strength'].default_value = strength; nt.links.new(bg.outputs[0], out.inputs[0])
def sun(elev, azim, energy, col, angle=2.0):
    ld = D.lights.new('sole', 'SUN'); ld.color = col; ld.energy = energy; ld.angle = math.radians(angle)
    lo = D.objects.new('sole', ld); S.collection.objects.link(lo)
    e = math.radians(elev); a = math.radians(azim)          # azim: 0 = da dietro la camera, 90 = da destra
    d = Vector((-math.sin(a)*math.cos(e), math.cos(a)*math.cos(e), -math.sin(e)))
    lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# ---------- costruzione del santuario (uguale in tutte le scene) ----------
build_ground()
_ty = TORII_Y; TORII_Y = 4.0
for o in build_torii(): o.scale = (1.6, 1.6, 1.6)
TORII_Y = _ty
build_shrine(22.0)
li = 0
for sx in (-1, 1):
    stone_lantern(sx*3.9, 1.2, 1.15, li); li += 1
    for yy in (8.5, 12.5, 16.5):
        stone_lantern(sx*2.6, yy, 1.0, li); li += 1
r8 = random.Random(8); spots = []
y = -3
while y < 46:
    for side in (-1, 1):
        for row in range(3):
            gap = (9.5 if y < 31 else 2.0) + row*3.8 + r8.uniform(-.5, 1.5)
            spots.append((side*gap, y + r8.uniform(-1.3, 1.3) + row, r8.randrange(3), r8.uniform(12, 16) if y > 30 else r8.uniform(13, 18), r8.uniform(0, 6.28)))
    y += 3.8
firs_at([s for s in spots if not (29.5 < s[1] < 37)])
far_hills()
if not NOTTE:      # di giorno le lanterne sono spente e le colline lontane prendono il colore dell'aria
    for sock, ld, e0, w0, i in LIGHTS: sock.default_value = .02; ld.energy = 0
    for o in D.objects:
        if o.name.startswith('colline'): o.active_material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = rgb('#5d7a8f')
    # di giorno il sottobosco e' verde: schiarisce i colori del terreno fuori dal viale
    if not terreno_pbr(tinta={1: (.78, 1.0, .62), 2: (.82, 1.0, .66), 3: (1.0, .92, .68)}[SC]):
        _r = [n for n in D.materials['terreno'].node_tree.nodes if n.type == 'VALTORGB']
        _r[0].color_ramp.elements[0].color = rgb('#4a5226' if SC != 3 else '#5a4a26'); _r[0].color_ramp.elements[1].color = rgb('#6f8a3a' if SC != 3 else '#7d7a36')
else: terreno_pbr()
sottobosco(110, 900 if not NOTTE else 420, 20, xr=(-15, 15), yr=(-10, 30), escl=lambda x, y: (abs(x) < 5.2 and 17 < y < 27.5) or (abs(x) < 4.6 and y < 18), seme=3)

CAM0 = Vector((0, -16.5, 1.5)); TGT = Vector((0, 14, 5.3))
EXPO = 1.7
if SC == 0:        # Hatsumode: notte di gennaio, luna, neve, quattro visitatori in fila
    mist_planes(); world(); moon(CAM0); flake_field(260, 'neve')
    for i, (x, y0, col, hair, hat) in enumerate(((-.55, -3.4, '#2f4f7a', 'corti', None), (.5, -1.6, '#7a3a2a', 'lunghi', None), (-.35, .4, '#3f6a4a', 'corti', 'berretto'), (.45, 2.4, '#2b2440', 'raccolti', None))):
        walker(person(x, y0, 1.68 - .06*(i % 2), rgb(col), hair, None, hat, 'visitatore%d' % i, manica=0), y0, y0 + 1.5, i*1.3)
elif SC == 1:      # Aoi Matsuri: mattina di maggio, foglie di aoi nell'aria
    sky('#dcebf5', '#a9cdec', '#3f7fc4', 1.5, 0); sun(48, 35, 4.2, (1.0, .96, .88)); flake_field(90, 'aoi'); EXPO = -.2
elif SC == 2:      # Nagoshi no Harae: pomeriggio di fine giugno, una persona attraversa il chinowa
    sky('#efe6d6', '#c9d6e2', '#7fa3c8', 1.4, 0); sun(34, -35, 3.4, (1.0, .9, .74), 4.0); build_chinowa(5.6); EXPO = -.15
    walker(person(0, 2.5, 1.66, rgb('#3b5f8a'), 'raccolti', rgb('#e9e4d6'), None, 'passante'), -1.5, 8.5, 0)
elif SC == 3:      # Shichi-Go-San: pomeriggio di novembre, foglie d'acero, una famiglia con la bambina
    sky('#f3dcb8', '#c8d3de', '#5f8fc4', 1.4, 0); sun(26, 40, 3.8, (1.0, .80, .55), 3.0); flake_field(150, 'acero'); EXPO = -.15
    walker(person(-.75, 2.0, 1.74, rgb('#26314f'), 'corti', rgb('#8a8f99'), None, 'padre'), -3.2, -.2, 0)
    walker(person(.75, 2.0, 1.62, rgb('#7b2d3f'), 'raccolti', rgb('#d8b45a'), None, 'madre'), -3.2, -.2, .6)
    walker(person(0, 2.1, 1.06, rgb('#c8392f'), 'raccolti', rgb('#f0d27a'), None, 'bambina'), -3.0, 0.0, 1.1)
else:              # Oharae: crepuscolo di fine dicembre, neve, il sacerdote agita l'onusa
    sky('#4a5a96', '#232d5e', '#0c1030', .7, 2.5); sun(25, 20, .35, (.6, .7, 1.0), 20); flake_field(260, 'neve'); EXPO = 1.5
    pr = person(-2.3, -6.5, 1.74, rgb('#f1eee6'), 'corti', None, 'eboshi', 'sacerdote', arm=(1,), manica=.3)
    # onusa: bacchetta con strisce di carta, imperniata sulla mano destra
    ONU = D.objects.new('onusa', None); S.collection.objects.link(ONU); ONU.parent = pr; ONU.location = (.40, .30, 1.42)
    ob = bmesh.new(); cyl(ob, .014, .012, 1.05, loc=(0, 0, -.12), seg=10)
    obj_from_bm(ob, 'onusa_asta', M_SCURO).parent = ONU
    sb_ = bmesh.new()
    for i in range(9):
        a = rnd.uniform(0, 6.28); 
        for j in range(4): box(sb_, .05, .003, .15, loc=(.05*math.cos(a) + (.02 if j % 2 else -.02), .05*math.sin(a), .9 - j*.14 - .07))
    obj_from_bm(sb_, 'onusa_carta', pmat('carta_bianca', (1, 1, 1, 1), .7), smooth=False).parent = ONU

cam_d = D.cameras.new('cam'); cam = D.objects.new('cam', cam_d); S.collection.objects.link(cam); S.camera = cam
cam_d.lens = 50; cam_d.sensor_width = 36; cam_d.clip_start = .5; cam_d.clip_end = 2000
tgt = D.objects.new('mira', None); S.collection.objects.link(tgt); tgt.location = TGT
tc_ = cam.constraints.new('TRACK_TO'); tc_.target = tgt; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
exec(compile(_rend, 'storia_render', 'exec'), globals())
S.view_settings.exposure = EXPO
S.render.use_persistent_data = True
if SC == 0: D.lights['chiaro_di_luna'].energy = 1.0

def set_frame(k):
    g = (SC*96 - 19 + k) % 480; tau = (k - 19)/24.0           # g: fotogramma nel giro di 20 s; tau: secondi dall'inizio della scena
    a = 2*math.pi*g/480; s = math.cos(a)
    cam.location = CAM0 + Vector((.6*s, 0, .1*(1 - s*s))); tgt.location = TGT + Vector((.1*s, 0, 0))
    u = min(1.0, max(0.0, (tau + .8)/4.8))
    if NOTTE:
        for sock, ld, e0, w0, i in LIGHTS:
            kf = 1 + .10*math.sin(3*tau + i*1.7) + .07*math.sin(7.3*tau + i*2.9) + .05*math.sin(13*tau + i*.6)
            sock.default_value = e0*kf; ld.energy = w0*kf
    for root, x, y0, y1, ph in PEOPLE:
        y = y0 + (y1 - y0)*u; st = tau*5.2 + ph
        root.location = (x + .015*math.sin(st), y, ground_h(x, y) + .018*abs(math.sin(st)))
        root.rotation_euler = (0, math.radians(1.6)*math.sin(st), 0)
    for q in FLY:
        if q['kind'] == 'neve':
            z = (q['z']*11 - tau*1.15*q['sp']) % 11; x = q['x'] + .25*math.sin(tau*1.3 + q['ph'])
            q['o'].location = (x, q['y'], z)
        elif q['kind'] == 'aoi':
            z = .4 + (q['z']*7 + tau*.55*q['sp']) % 7; x = q['x'] + .5*tau*q['sp'] + .3*math.sin(tau*1.1 + q['ph'])
            q['o'].location = (x, q['y'], z); q['o'].rotation_euler = (q['ax'][0]*tau*1.2 + q['ph'], q['ax'][1]*tau*1.2, q['ax'][2]*tau*1.5)
        else:
            z = (q['z']*9 - tau*1.0*q['sp']) % 9; x = q['x'] - .45*tau*q['sp'] + .4*math.sin(tau*1.6 + q['ph'])
            q['o'].location = (x, q['y'], z + .03); q['o'].rotation_euler = (q['ax'][0]*tau*2.4 + q['ph'], q['ax'][1]*tau*2.0, q['ax'][2]*tau*2.6)
    if SC == 4: ONU.rotation_euler = (0, math.radians(28)*math.sin(tau*3.6), 0)

os.makedirs(OUT, exist_ok=True)
STEP = int(os.environ.get('STEP', 1))
for k in ([67] if 'prova' in OUT else range(F0, F1+1, STEP)):
    fp = os.path.join(OUT, 'f%04d.png' % k)
    if os.path.exists(fp): continue
    set_frame(k)
    S.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    print('FATTO', k, flush=True)
