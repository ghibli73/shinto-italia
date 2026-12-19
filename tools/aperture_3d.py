# SHINTO 3D STUDIO - scene di apertura in 3D per le pagine del sito (kami, templi).
# Riusa materiali e modelli di storia_via_3d.py (torii, terreno, abeti Poly Haven, cielo).
# Uso: blender.exe -b -P C:\Shinto3D\Scripts\aperture_3d.py -- <cartella_out> <f_ini> <f_fine> <campioni> <scala%> <scena>
import os, sys
_here = os.path.dirname(os.path.abspath(__file__))
_base = [n for n in ('storia_via_3d.py', 'storia_scena_3d.py') if os.path.exists(os.path.join(_here, n))][0]   # nome nello studio / nel repository
_src = open(os.path.join(_here, _base), encoding='utf8').read()
SCENA = sys.argv[sys.argv.index('--')+1:][5]
MOON_DIR = {'kami': (.95, 1.0, .5), 'templi': (.0875, 1.0, .404)}[SCENA]
_src = _src.replace("d = Vector((.078, 1.0, .178)).normalized()", "d = Vector(MOON_DIR).normalized()")
_defs = _src[:_src.index('# ---------- costruzione ----------')]
_rend = _src[_src.index("S.render.engine = 'CYCLES'"):_src.index("S.render.use_persistent_data = True")]
exec(compile(_defs, 'storia_defs', 'exec'), globals())

# ---------- terreno: viale diritto ----------
if SCENA == 'kami':
    TORII_Y = 14.0
    def path_x(y): return 0.0
    def path_w(y): return 1.25
    def ground_h(x, y):
        base = 2.6*sstep(-8, 15, y) - 5.0*sstep(16.5, 30, y)
        side = 0.05*abs(x)**1.5 * sstep(2.5, 9, abs(x))
        n = 0.22*noise.noise(Vector((x*0.18, y*0.18, 0.0))) + 0.05*noise.noise(Vector((x*0.9, y*0.9, 3.0)))
        d = abs(x); flat = sstep(0.8, 2.6, d) if y < TORII_Y+1.5 else 1.0
        return base + side + n*(0.25 + 0.75*flat) - (0.06*(1 - sstep(0.6, 1.6, d)) if y < TORII_Y+1.5 else 0)
else:
    TORII_Y = 17.5          # fin dove arriva il viale (davanti alla scalinata)
    def path_x(y): return 0.0
    def path_w(y): return 1.7
    def ground_h(x, y):
        base = 1.2*sstep(-10, 10, y) - 3.0*sstep(46, 60, y)
        side = 0.04*abs(x)**1.5 * sstep(9, 16, abs(x))
        n = 0.16*noise.noise(Vector((x*0.18, y*0.18, 0.0))) + 0.04*noise.noise(Vector((x*0.9, y*0.9, 3.0)))
        flat = sstep(1.2, 3.2, abs(x)) * (sstep(5.5, 8.5, max(abs(x), abs(y-21)*0.9)) if 12 < y < 30 else 1.0)
        return base + side + n*(0.2 + 0.8*flat)

def firs_at(spots):
    firs = load_firs()
    if not firs: print('ABETI MANCANTI', flush=True); return
    for i, (x, y, k, hgt, rz) in enumerate(spots):
        c, h, zmin = firs[k % len(firs)]; sc = hgt/h
        e = D.objects.new('abete_%d' % i, None); e.instance_type = 'COLLECTION'; e.instance_collection = c
        S.collection.objects.link(e)
        e.location = (x, y, ground_h(x, y) - .15 - zmin*sc); e.scale = (sc, sc, sc); e.rotation_euler = (0, 0, rz)

LIGHTS = []   # (emission socket, luce, forza base emissione, energia base, indice)
ORBS = []

# ---------- lanterna di pietra (ishi-doro) ----------
def stone_lantern(x, y, s=1.0, idx=0):
    z = ground_h(x, y) - .03
    st = bmesh.new()
    cyl(st, .46, .40, .16, loc=(0, 0, 0), seg=6)
    cyl(st, .34, .30, .10, loc=(0, 0, .16), seg=6)
    cyl(st, .15, .13, .95, loc=(0, 0, .26), seg=16)
    cyl(st, .17, .40, .13, loc=(0, 0, 1.21), seg=6)
    cyl(st, .40, .40, .05, loc=(0, 0, 1.34), seg=6)
    for k in range(6):
        a = math.radians(60*k); box(st, .05, .05, .34, loc=(.27*math.cos(a), .27*math.sin(a), 1.39+.17))
    cyl(st, .34, .34, .04, loc=(0, 0, 1.73), seg=6)
    # tetto (kasa) con falde leggermente rialzate e gioiello (hoju)
    n = 6; r0 = .60; ring0 = []; ring1 = []; ring2 = []
    for k in range(n*8):
        t = k/(n*8)*n; i0 = int(t); u = t - i0
        a0 = math.radians(60*i0); a1 = math.radians(60*(i0+1))
        px = math.cos(a0) + (math.cos(a1)-math.cos(a0))*u; py = math.sin(a0) + (math.sin(a1)-math.sin(a0))*u
        corner = abs(u-.5)*2
        ring0.append(st.verts.new((px*r0, py*r0, 1.77 + .07*corner**2.2)))
        ring1.append(st.verts.new((px*r0, py*r0, 1.83 + .07*corner**2.2)))
        ring2.append(st.verts.new((px*.12, py*.12, 2.08)))
    m_ = n*8
    for k in range(m_):
        k2 = (k+1) % m_
        st.faces.new((ring0[k], ring0[k2], ring1[k2], ring1[k])); st.faces.new((ring1[k], ring1[k2], ring2[k2], ring2[k]))
    st.faces.new(ring0[::-1]); st.faces.new(ring2)
    cyl(st, .10, .13, .06, loc=(0, 0, 2.08), seg=12)
    r = bmesh.ops.create_uvsphere(st, u_segments=16, v_segments=10, radius=.10)
    for v in r['verts']: v.co.z = v.co.z*(1.25 if v.co.z > 0 else 1.0) + 2.22
    o = obj_from_bm(st, 'ishidoro_%d' % idx, M_PIETRA, smooth=False)
    pm, em = m_carta(); em.inputs['Strength'].default_value = 1.6
    pb = bmesh.new(); cyl(pb, .245, .245, .32, loc=(0, 0, 1.40), seg=6)
    op = obj_from_bm(pb, 'ishidoro_carta_%d' % idx, pm, smooth=False); op.visible_shadow = False
    ld = D.lights.new('fiamma_%d' % idx, 'POINT'); ld.color = (1.0, .58, .24); ld.energy = 55; ld.shadow_soft_size = .12
    ol = D.objects.new('fiamma_%d' % idx, ld); S.collection.objects.link(ol); ol.location = (0, 0, 1.56)
    root = D.objects.new('ishidoro_root_%d' % idx, None); S.collection.objects.link(root)
    for q in (o, op, ol): q.parent = root
    root.location = (x, y, z); root.scale = (s, s, s); root.rotation_euler = (0, 0, math.radians(30))
    LIGHTS.append((em.inputs['Strength'], ld, 1.6, 55*s*s, idx))

# ---------- santuario in stile shinmei (ingresso sul lato lungo) ----------
def build_shrine(y0):
    z0 = ground_h(0, y0)
    M_HINOKI = m_legno('hinoki', '#a98450', '#d8b67c', rough=.55, scale=1.0)
    km, knt, kout = mat('kaya'); N = knt.nodes
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.5, 40, 40)
    knt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4; nz.inputs['Detail'].default_value = 8
    knt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    rr = N.new('ShaderNodeValToRGB'); e = rr.color_ramp.elements
    e[0].position = .3; e[0].color = rgb('#2b241b'); e[1].position = .8; e[1].color = rgb('#6b5a41')
    knt.links.new(nz.outputs['Fac'], rr.inputs['Fac'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = .04
    knt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    bb = principled(knt, kout, Roughness=.9); knt.links.new(rr.outputs['Color'], bb.inputs['Base Color']); knt.links.new(bp.outputs['Normal'], bb.inputs['Normal'])
    gm, gnt, gout = mat('ottone'); principled(gnt, gout, **{'Base Color': rgb('#c9a24a'), 'Metallic': 1.0, 'Roughness': .35})
    W, Dp, FH, WH = 5.0, 4.2, 1.15, 2.4     # profondita' (lungo il colmo), larghezza della facciata, pavimento, pareti
    w = bmesh.new(); k = bmesh.new(); g = bmesh.new(); d = bmesh.new()
    # sistema locale: colmo lungo x, facciata (timpano con la porta) sul lato -x; alla fine si ruota di 90 gradi
    for ix in range(5):
        for iy in (-1, 0, 1):
            cyl(w, .12, .12, FH, loc=(-W/2 + ix*W/4, iy*Dp/2, 0), seg=14)
    box(w, W+1.5, Dp+1.5, .14, loc=(0, 0, FH+.07))
    box(w, W, Dp, WH, loc=(0, 0, FH+.14+WH/2))
    for ix in range(5):
        for iy in (-1, 1):
            cyl(w, .13, .13, WH+.05, loc=(-W/2 + ix*W/4, iy*Dp/2, FH+.14), seg=14)
    for iy in (-.5, .5):
        cyl(w, .13, .13, WH+.05, loc=(-W/2, iy*Dp/2, FH+.14), seg=14)
    for zz in (FH+.6, FH+1.2, FH+1.8):
        box(w, W+.06, Dp+.06, .06, loc=(0, 0, zz+.14))
    rz = FH+.14; EX = W/2+.7; EY = Dp/2+.7
    for hz in (.34, .62):
        for sy in (-1, 1):
            box(w, 2*EX, .07, .07, loc=(0, sy*EY, rz+hz))
            box(w, .07, EY-.95, .07, loc=(-EX, sy*(.95+(EY-.95)/2), rz+hz))
        box(w, .07, 2*EY, .07, loc=(EX, 0, rz+hz))
    for t in range(6):
        for sy in (-1, 1): box(w, .08, .08, .72, loc=(-EX + t*2*EX/5, sy*EY, rz+.36))
    for t in range(4): box(w, .08, .08, .72, loc=(EX, -EY + (t+.5)*2*EY/4, rz+.36))
    for sy in (-1, 1): box(w, .08, .08, .72, loc=(-EX, sy*.95, rz+.36))
    ns = 7
    for i in range(ns):
        box(w, .30, 1.8, .08, loc=(-(W/2+.75) - .30*(ns-1-i) - .15, 0, (i+1)*(FH+.14)/ns - .04))
    box(d, .06, 1.5, 1.8, loc=(-W/2-.03, 0, FH+.14+.92))
    box(w, .10, 1.8, .12, loc=(-W/2-.04, 0, FH+.14+1.88)); box(w, .10, .10, 1.85, loc=(-W/2-.04, -.85, FH+.14+.92)); box(w, .10, .10, 1.85, loc=(-W/2-.04, .85, FH+.14+.92))
    box(g, .03, .02, 1.75, loc=(-W/2-.07, 0, FH+.14+.92))
    for sy in (-1, 1):
        for zz in (.35, .92, 1.5):
            box(g, .02, .30, .05, loc=(-W/2-.07, sy*.58, FH+.14+zz))
    top = FH+.14+WH; ang = math.radians(40); SL = 4.0; TH = .36; RH = SL*math.sin(ang) + .12
    for sy in (-1, 1):
        rot = Matrix.Rotation(-sy*ang, 4, 'X')
        cy = sy*(SL/2)*math.cos(ang); cz = top + RH - (SL/2)*math.sin(ang)
        vs = box(k, W+2.2, SL, TH); bmesh.ops.rotate(k, cent=(0, 0, 0), matrix=rot, verts=vs); bmesh.ops.translate(k, vec=(0, cy, cz), verts=vs)
        vs = box(w, W+1.9, SL-.25, .08); bmesh.ops.rotate(w, cent=(0, 0, 0), matrix=rot, verts=vs); bmesh.ops.translate(w, vec=(0, cy*.98, cz-.25), verts=vs)
    for sx in (-1, 1):
        tv = [w.verts.new((sx*W/2, -Dp/2-.02, top)), w.verts.new((sx*W/2, Dp/2+.02, top)), w.verts.new((sx*W/2, 0, top + (Dp/2)*math.tan(ang)))]
        w.faces.new(tv if sx > 0 else tv[::-1])
    box(w, W+2.4, .36, .24, loc=(0, 0, top+RH+.10))
    for i in range(5):
        cyl(w, .16, .16, 1.2, loc=(-W/2-.3 + i*(W+.6)/4, .6, top+RH+.38), seg=16, rot=Matrix.Rotation(math.radians(90), 4, 'X'))
        for sy in (-1, 1): cyl(g, .165, .165, .05, loc=(-W/2-.3 + i*(W+.6)/4, sy*.6 + .025, top+RH+.38), seg=16, rot=Matrix.Rotation(math.radians(90), 4, 'X'))
    for sx in (-1, 1):
        for sy in (-1, 1):
            rot = Matrix.Rotation(-sy*ang, 4, 'X'); L = SL + 2.0; off = -(SL/2) + 1.0
            vs = box(w, .12, L, .28); bmesh.ops.rotate(w, cent=(0, 0, 0), matrix=rot, verts=vs)
            bmesh.ops.translate(w, vec=(sx*(W/2+1.13) + sy*.07, -sy*off*math.cos(ang), top+RH + off*math.sin(ang) + .05), verts=vs)
            vs = box(g, .13, .24, .29); bmesh.ops.rotate(g, cent=(0, 0, 0), matrix=rot, verts=vs)
            bmesh.ops.translate(g, vec=(sx*(W/2+1.13) + sy*.07, -sy*(off+L/2-.1)*math.cos(ang), top+RH + (off+L/2-.1)*math.sin(ang) + .05), verts=vs)
    for b_, nm, mt in ((w, 'honden', M_HINOKI), (k, 'honden_tetto', km), (g, 'honden_ottone', gm), (d, 'honden_porta', M_SCURO)):
        o = obj_from_bm(b_, nm, mt, smooth=False); o.location = (0, y0, z0); o.rotation_euler = (0, 0, math.radians(90))
        md = o.modifiers.new('b', 'BEVEL'); md.width = .012; md.segments = 2; md.limit_method = 'ANGLE'
    for i, sx in enumerate((-1, 1)):
        pm, em = m_carta(); em.inputs['Strength'].default_value = 2.0
        pb = bmesh.new(); box(pb, .26, .26, .36, loc=(0, 0, 0)); op = obj_from_bm(pb, 'tsuri_carta_%d' % i, pm, smooth=False); op.visible_shadow = False
        fb = bmesh.new()
        for ax in (-1, 1):
            for ay in (-1, 1): box(fb, .03, .03, .40, loc=(ax*.13, ay*.13, 0))
        box(fb, .36, .36, .04, loc=(0, 0, .21)); box(fb, .30, .30, .03, loc=(0, 0, -.2)); box(fb, .015, .015, .6, loc=(0, 0, .5))
        of = obj_from_bm(fb, 'tsuri_%d' % i, M_NERO, smooth=False)
        ld = D.lights.new('tsuri_luce_%d' % i, 'POINT'); ld.color = (1.0, .6, .27); ld.energy = 110; ld.shadow_soft_size = .14
        ol = D.objects.new('tsuri_luce_%d' % i, ld); S.collection.objects.link(ol)
        for q in (op, of, ol): q.location = (sx*1.45, y0 - W/2 - .85, z0 + top - .15)
        LIGHTS.append((em.inputs['Strength'], ld, 2.0, 110, 20+i))

# ---------- luci dei kami ----------
def build_orbs(n=96):
    rnd = random.Random(21)
    for i in range(n):
        m, nt, out = mat('kami_luce_%d' % i); N = nt.nodes; em = N.new('ShaderNodeEmission')
        t = rnd.random(); em.inputs['Color'].default_value = (1.0, .50 + .22*t, .12 + .22*t, 1)
        nt.links.new(em.outputs[0], out.inputs[0])
        r = rnd.choice((.045, .055, .07, .07, .09, .12, .16))
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=r)
        o = obj_from_bm(bm, 'kami_luce_%d' % i, m); o.visible_shadow = False
        # alone morbido: sfera piu' grande, trasparente ai bordi
        hm, hnt, hout = mat('kami_alone_%d' % i); HN = hnt.nodes
        lw = HN.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .5
        inv = HN.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; hnt.links.new(lw.outputs['Facing'], inv.inputs[1])
        pw = HN.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.5; hnt.links.new(inv.outputs[0], pw.inputs[0])
        mu = HN.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = .22; hnt.links.new(pw.outputs[0], mu.inputs[0])
        he = HN.new('ShaderNodeEmission'); he.inputs['Color'].default_value = (1.0, .5, .14, 1); he.inputs['Strength'].default_value = .9
        tr = HN.new('ShaderNodeBsdfTransparent'); mx = HN.new('ShaderNodeMixShader')
        hnt.links.new(mu.outputs[0], mx.inputs[0]); hnt.links.new(tr.outputs[0], mx.inputs[1]); hnt.links.new(he.outputs[0], mx.inputs[2]); hnt.links.new(mx.outputs[0], hout.inputs[0])
        hb = bmesh.new(); bmesh.ops.create_uvsphere(hb, u_segments=24, v_segments=12, radius=r*2.5)
        ho = obj_from_bm(hb, 'kami_alone_%d' % i, hm); ho.visible_shadow = False; ho.parent = o
        y = rnd.uniform(1.5, 21); spread = 1.6 + .32*abs(y - TORII_Y) + 1.2*rnd.random()
        x = rnd.gauss(0, spread*.75)
        base = ground_h(x, min(y, 16)) + .35
        ld = None
        if i % 8 == 0:
            L = D.lights.new('kami_l_%d' % i, 'POINT'); L.color = (1.0, .66, .32); L.shadow_soft_size = .2
            ld = D.objects.new('kami_l_%d' % i, L); S.collection.objects.link(ld)
        ORBS.append(dict(o=o, em=em.inputs['Strength'], x=x, y=y, base=base, span=rnd.uniform(5.5, 10.5), off=rnd.random(),
                         amp=(rnd.uniform(.15, .6), rnd.uniform(.15, .5)), ph=(rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)),
                         k=rnd.choice((1, 1, 2)), st=rnd.uniform(.45, .9), ld=ld, r=r))

# ---------- costruzione ----------
build_ground()
if SCENA == 'kami':
    for o in build_torii(): o.scale = (1.3, 1.3, 1.3)
    rnd = random.Random(8); spots = []
    y = -4
    while y < 15:
        for side in (-1, 1):
            for row in range(3):
                spots.append((side*(6.2 + row*3.6 + rnd.uniform(-.6, 1.4)), y + rnd.uniform(-1.3, 1.3) + row, rnd.randrange(3), rnd.uniform(11, 16), rnd.uniform(0, 6.28)))
        y += 3.8
    firs_at(spots); place_stones(); far_hills(); mist_planes(); world(); build_orbs()
    terreno_pbr(); sottobosco(130, 520, 26, xr=(-14, 14), yr=(-10, 16))
    LENS = 50; CAM0 = Vector((0, -15.5, 2.5)); TGT = Vector((0, 12, 4.9)); SWAY = .55; FULL = True
else:
    TY = 4.0
    _ty = TORII_Y; TORII_Y = TY
    for o in build_torii(): o.scale = (1.6, 1.6, 1.6)
    TORII_Y = _ty
    build_shrine(22.0)
    li = 0
    for sx in (-1, 1):
        stone_lantern(sx*3.9, 1.2, 1.15, li); li += 1
        for yy in (8.5, 12.5, 16.5):
            stone_lantern(sx*2.6, yy, 1.0, li); li += 1
    rnd = random.Random(8); spots = []
    y = -3
    while y < 46:
        for side in (-1, 1):
            for row in range(3):
                gap = (9.5 if y < 31 else 2.0) + row*3.8 + rnd.uniform(-.5, 1.5)
                spots.append((side*gap, y + rnd.uniform(-1.3, 1.3) + row, rnd.randrange(3), rnd.uniform(12, 16) if y > 30 else rnd.uniform(13, 18), rnd.uniform(0, 6.28)))
        y += 3.8
    spots = [s for s in spots if not (s[1] > 29.5 and s[1] < 37)]
    firs_at(spots); far_hills(); mist_planes(); world(); fireflies()
    terreno_pbr(); sottobosco(120, 520, 22, xr=(-15, 15), yr=(-10, 30), escl=lambda x, y: (abs(x) < 5.2 and 17 < y < 27.5) or (abs(x) < 4.6 and y < 18))
    LENS = 50; CAM0 = Vector((0, -16.5, 1.5)); TGT = Vector((0, 14, 5.3)); SWAY = .5; FULL = False

cam_d = D.cameras.new('cam'); cam = D.objects.new('cam', cam_d); S.collection.objects.link(cam); S.camera = cam
cam_d.lens = LENS; cam_d.sensor_width = 36; cam_d.clip_start = .5; cam_d.clip_end = 2000
tgt = D.objects.new('mira', None); S.collection.objects.link(tgt); tgt.location = TGT
tc_ = cam.constraints.new('TRACK_TO'); tc_.target = tgt; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
moon(CAM0)
exec(compile(_rend, 'storia_render', 'exec'), globals())
if SCENA == 'templi': D.lights['chiaro_di_luna'].energy = 1.0
S.render.use_persistent_data = True

NTOT = 144
def set_frame(f):
    ph = f/NTOT                                  # ciclo completo: 144 fotogrammi (a ping-pong se ne rendono 0..72)
    a = ph*2*math.pi; s = math.cos(a)
    cam.location = CAM0 + Vector((SWAY*s, 0, .08*(1 - s*s))); tgt.location = TGT + Vector((.08*s, 0, 0))
    for sock, ld, e0, w0, i in LIGHTS:
        kf = 1 + .10*math.sin(3*a + i*1.7) + .07*math.sin(7*a + i*2.9) + .05*math.sin(13*a + i*.6)
        sock.default_value = e0*kf; ld.energy = w0*kf
    for o, p, amp, phs, mult in FLIES:
        b = a*mult
        o.location = p + Vector((amp[0]*math.sin(b + phs[0]), amp[1]*math.sin(b + phs[1]), .5*amp[2]*math.sin(b + phs[2])))
        o.scale = (1, 1, 1) if math.sin(b*2 + phs[0]) > -.3 else (.01, .01, .01)
    for q in ORBS:
        u = (ph*q['k'] + q['off']) % 1.0                      # salita continua, rientra dal basso
        fade = math.sin(math.pi*u)**.6
        pos = Vector((q['x'] + q['amp'][0]*math.sin(a + q['ph'][0]), q['y'] + q['amp'][1]*math.sin(a + q['ph'][1]), q['base'] + q['span']*u))
        q['o'].location = pos
        pul = 1 + .25*math.sin(2*a + q['ph'][0]*3)
        q['em'].default_value = q['st']*fade*pul
        sc = .35 + .65*fade; q['o'].scale = (sc, sc, sc)
        if q['ld']: q['ld'].location = pos; q['ld'].data.energy = 34*fade*pul*(q['r']/.07)

os.makedirs(OUT, exist_ok=True)
for f in range(F0, F1+1, int(os.environ.get('STEP', 1))):
    fp = os.path.join(OUT, 'f%04d.png' % f)
    if os.path.exists(fp): continue
    set_frame(f)
    S.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    print('FATTO', f, flush=True)
