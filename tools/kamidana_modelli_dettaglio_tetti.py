# TETTI «dettaglio» (livello del prototipo 2) per il gioco «Costruisci il tuo kamidana»: 8 stili x 5 larghezze.
#
# COME SI LANCIA (serve il modulo Python «bpy», Blender come libreria, come per kamidana_modelli.py):
#   python3 tools/kamidana_modelli_dettaglio_tetti.py <cartella_uscita> [filtro,filtro...]
#   es. ... /tmp/tetti                    -> tutti i 40 tetto_<stile>_<larghezza>.glb, poi il controllo automatico di gen.py
#       ... /tmp/tetti kayabuki,piano     -> solo i file il cui nome contiene uno dei filtri
#   Per il sito: python3 tools/kamidana_comprimi.py --ingresso /tmp/tetti --uscita /tmp/tetti_c
#
# DA DOVE PRENDE LE PRIMITIVE (non le copia): esegue le sole definizioni del generatore «dettaglio» delle facciate, fino alla riga
# «t0 = time.time()» esclusa. Ordine di ricerca: variabile d'ambiente KAMI_PRIMITIVE; kamidana_modelli_dettaglio.py nella stessa
# cartella di questo file; /home/claude/kgen/proto2/gen_d.py. Quel file a sua volta esegue il generatore di base (kamidana_modelli.py
# accanto, oppure /home/claude/kgen/gen.py), senza modificarlo.
# Aggancio inverso: se il generatore delle facciate esegue questo file (modo «tetti»), trova PieceD gia' definito, non ricarica
# nulla e chiama main_tetti().
# Da gen_d.py: PieceD (contabilita' per sezione, ENDGRAIN automatico sulle scatole, tavole non complanari), plate, nail,
# rosetta, peg, capbeam, F, rect, lplate, tint_d, i parametri del livello «medio»; da gen.py: Piece, mkpt, lin, intradosso,
# spike, vnoise, FR, D, ZC, ZF, KASUGA_TOP, KASUGA_Z, wear_mask, controlla.
#
# Origine, ingombro, nomi di file, nodi e slot come i tetti attuali di gen.py; slot nuovi dove servono:
#   ENDGRAIN  facce di testa del legno (tutti gli stili)
#   BRASSP    fondo punzonato delle piastre d'ottone (katsuogi, copritestata, piolo dell'hafu)
#   KAYATESTA labbri di testa dei corsi della paglia (solo kayabuki). Il taglio di gronda e' in ROOF (vedi TAGLIO_SLOT)
#   STRAW     carte con alfa dei ciuffi (solo kayabuki, poche: rinforzo degli steli geometrici in ROOF)
import sys, os, math, time
_STANDALONE = 'PieceD' not in globals()   # False se questo file e' eseguito dentro il generatore delle facciate (aggancio main_tetti)
if _STANDALONE:
    OUT = sys.argv[1]; FILTRO_T = [q for q in (sys.argv[2].split(',') if len(sys.argv) > 2 else []) if q]
    _qui = os.path.dirname(os.path.abspath(__file__))
    PRIM = os.environ.get('KAMI_PRIMITIVE') or next(f for f in (os.path.join(_qui, 'kamidana_modelli_dettaglio.py'), '/home/claude/kgen/proto2/gen_d.py') if os.path.exists(f))
    _src = open(PRIM, encoding='utf-8').read().split('\n')
    _cut = next(i for i, l in enumerate(_src) if l.startswith('t0 = time.time()') or l.startswith('exec(open('))   # solo definizioni, niente avvio
    sys.argv = [PRIM, OUT]
    exec(compile('\n'.join(_src[:_cut]), PRIM, 'exec'))
else:
    FILTRO_T = []
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

# ======================= esportazione: AO per slot, normali piegate, tinta calda del taglio =======================
# Taglio di gronda della paglia (facce marcate «taglio» in loftT): era la fascia oliva scura e piatta del prototipo.
TAGLIO_SLOT = os.environ.get('TAGLIO_SLOT', 'ROOF')   # materiale del taglio: ROOF (paglia del tetto, si legge come paglia) o KAYATESTA
TAGLIO_UV = os.environ.get('TAGLIO_UV', 'x')          # 'x': UV del loft (fibra di traverso alla gronda: steli tagliati); 'swap': lungo la gronda
BEND_T = .55              # normali del taglio piegate verso l'alto: il taglio guarda in basso e restava in ombra
AO_T = .3                 # AO cotta sul taglio (le altre facce: AO_K di gen_d.py); STRAW non riceve e non proietta
WARM_T = (1., .95, .83)   # tinta calda nel RGB di COLOR_0 sul taglio (toglie verde e blu: niente oliva in ombra)
BEND = {'KAYATESTA': .55}; AO_SLOT = {'KAYATESTA': .3}; WARM = {'KAYATESTA': (1., .95, .83)}   # stesse regole sulle teste dei corsi
def bake_ao_t(bm, C, slots):
    t0 = time.time(); bm.normal_update(); bm.verts.index_update(); bm.faces.ensure_lookup_table()
    carte = {i for i, n in enumerate(slots) if n == 'STRAW'}; tl_ = bm.faces.layers.int.get('taglio')
    bvh = BVHTree.FromPolygons([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces if f.material_index not in carte])
    Dh = _hemi(AO_N); cache = {}
    for f in bm.faces:
        sl = slots[f.material_index]; fn = f.normal
        if f.material_index in carte: continue
        kk = AO_SLOT.get(sl, AO_K); w = WARM.get(sl, (1., 1., 1.))
        if tl_ is not None and f[tl_]: kk = AO_T; w = WARM_T
        for l in f.loops:
            v = l.vert; n = v.normal if (f.smooth and v.normal.dot(fn) > .7) else fn
            key = (v.index, round(n.x, 2), round(n.y, 2), round(n.z, 2)); ao = cache.get(key)
            if ao is None:
                t1 = n.orthogonal().normalized(); t2 = n.cross(t1); o = v.co + n * .0007 + fn * .0003; occ = 0.
                for d0 in Dh:
                    d = t1 * d0.x + t2 * d0.y + n * d0.z; h = bvh.ray_cast(o, d, AO_DIST)
                    if h[0] is not None and h[1].dot(d) < 0: occ += (1 - h[3] / AO_DIST) ** .6
                ao = 1 - occ / len(Dh); cache[key] = ao
            k = 1 - kk * (1 - ao); q = l[C]; l[C] = (q[0] * k * w[0], q[1] * k * w[1], q[2] * k * w[2], q[3])
    print('  AO: %d punti, %.0f s' % (len(cache), time.time() - t0), flush=True)

class PieceT(PieceD):
    def export(s):
        s.sez('(resto)'); bm = s.bm; C = bm.loops.layers.float_color['Col']
        bake_ao_t(bm, C, s.slots)
        if WEAR: G['wear_mask'](bm, C, dist=s.wdist, slots=s.slots)   # quella di gen_d.py (orli d'ottone non a specchio)
        bend = {i: BEND[n] for i, n in enumerate(s.slots) if n in BEND}
        bmesh.ops.transform(bm, matrix=R(PI / 2, 'X'), verts=bm.verts)
        me = bpy.data.meshes.new(s.name); bm.to_mesh(me); bm.free()
        for n in s.slots: me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
        me.set_sharp_from_angle(angle=math.radians(50))
        ca = me.color_attributes['Col']; me.color_attributes.active_color = ca; me.color_attributes.render_color_index = me.color_attributes.find('Col')
        ob = bpy.data.objects.new(s.name, me); bpy.context.collection.objects.link(ob)
        wm = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); wm.keep_sharp = True; wm.weight = 50
        tg_ = me.attributes.get('taglio')
        if bend or tg_ is not None:
            # normali «piegate» (custom split normals) sulle facce di taglio: prima le normali pesate, poi la piega verso +z (alto in Blender)
            dg = bpy.context.evaluated_depsgraph_get(); dg.update()
            me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            ns = [Vector(c.vector) for c in me2.corner_normals]; ta_ = me2.attributes.get('taglio')
            for poly in me2.polygons:
                b = bend.get(poly.material_index)
                if ta_ is not None and ta_.data[poly.index].value: b = BEND_T
                if b:
                    for li in poly.loop_indices:
                        n = ns[li]; n.z += b; n.normalize()
            me2.normals_split_custom_set(ns)
            if ta_ is not None: me2.attributes.remove(ta_)
            ob.modifiers.clear(); ob.data = me2; bpy.data.meshes.remove(me); me = me2
            ca = me.color_attributes['Col']; me.color_attributes.active_color = ca; me.color_attributes.render_color_index = me.color_attributes.find('Col')
        me.calc_loop_triangles(); nf = len(me.loop_triangles)
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        fp = os.path.join(OUT, s.name + '.glb')
        bpy.ops.export_scene.gltf(filepath=fp, export_format='GLB', use_selection=True, export_yup=True, export_apply=True,
                                  export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
        bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        print('%-26s %6d tri %7.1f KB  %s' % (s.name, nf, os.path.getsize(fp) / 1024, ','.join(s.slots)), flush=True)
        print('   triangoli per sezione: ' + ', '.join('%s %d' % q for q in s.conti if q[1]), flush=True)

# ======================= primitive nuove (solo tetti) =======================
def loftS(p, secs, eslots, xs, M=None, capslot='ROOF', gdir=None):
    # (dal prototipo 2) come Piece.loft, con uno slot per ogni lato del profilo (lato i = punti i, i+1)
    tb = newbm(); L = tb.loops.layers.uv.verify(); sc = uvs('ROOF'); n = len(secs[0]); fs = []
    vs = [[tb.verts.new((x, q[1], q[0])) for q in sec] for sec, x in zip(secs, xs)]
    cl = [0]; p0 = secs[len(secs) // 2]
    for i in range(1, n + 1): cl.append(cl[-1] + math.hypot(p0[i % n][0] - p0[i - 1][0], p0[i % n][1] - p0[i - 1][1]))
    ou, ov = rnd(), rnd()
    for k in range(len(secs) - 1):
        a, b = vs[k], vs[k + 1]; x0, x1 = xs[k], xs[k + 1]
        for i in range(n):
            j = (i + 1) % n; f = tb.faces.new((a[i], a[j], b[j], b[i])); fs.append(eslots[i])
            for l, (xx, c) in zip(f.loops, ((x0, cl[i]), (x0, cl[i + 1]), (x1, cl[i + 1]), (x1, cl[i]))): l[L].uv = (xx * sc + ou, c * sc + ov)
    gz, gy = gdir if gdir else (0, 1)
    for cap in (vs[0], vs[-1][::-1]):
        f = tb.faces.new(cap); fs.append(capslot)
        for l in f.loops:
            z, y = l.vert.co.z, l.vert.co.y; l[L].uv = ((z * gy - y * gz) * sc + ou, (z * gz + y * gy) * sc + ov)
    bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
    tb.faces.ensure_lookup_table(); fl = list(tb.faces); sl = dict(zip(fl, fs))
    big = [f for f in fl if len(f.verts) > 4]; res = bmesh.ops.triangulate(tb, faces=big)
    for f in res['faces']: sl[f] = capslot
    tb.faces.ensure_lookup_table(); p.mergeS(tb, [sl.get(f, capslot) for f in tb.faces], M)

def loftT(p, secs, eslots, etones, xs, M=None, capslot='ROOF', gdir=None):
    # come loftS, con un tono (moltiplicatore del RGB di COLOR_0) per ogni punto e stazione: etones[k][i] (stazione k, punto i);
    # tono per vertice (non per faccia): i vertici restano condivisi e il file non cresce
    tb = newbm(); L = tb.loops.layers.uv.verify(); sc = uvs('ROOF'); n = len(secs[0]); fs = []; ft = []; vt = {}
    C = tb.loops.layers.float_color.new('Col'); TG = tb.faces.layers.int.new('taglio')   # strati creati prima: aggiungerli dopo invalida i riferimenti
    vs = [[tb.verts.new((x, q[1], q[0])) for q in sec] for sec, x in zip(secs, xs)]
    for k in range(len(vs)):
        for i in range(n): vt[vs[k][i]] = etones[k][i]
    cl = [0]; p0 = secs[len(secs) // 2]
    for i in range(1, n + 1): cl.append(cl[-1] + math.hypot(p0[i % n][0] - p0[i - 1][0], p0[i % n][1] - p0[i - 1][1]))
    ou, ov = rnd(), rnd()
    for k in range(len(secs) - 1):
        a, b = vs[k], vs[k + 1]; x0, x1 = xs[k], xs[k + 1]
        for i in range(n):
            j = (i + 1) % n; f = tb.faces.new((a[i], a[j], b[j], b[i])); fs.append(eslots[i]); ft.append(None)
            for l, (xx, c) in zip(f.loops, ((x0, cl[i]), (x0, cl[i + 1]), (x1, cl[i + 1]), (x1, cl[i]))): l[L].uv = (xx * sc + ou, c * sc + ov)
    gz, gy = gdir if gdir else (0, 1)
    for cap in (vs[0], vs[-1][::-1]):
        f = tb.faces.new(cap); fs.append(capslot); ft.append(None)
        for l in f.loops:
            z, y = l.vert.co.z, l.vert.co.y; l[L].uv = ((z * gy - y * gz) * sc + ou, (z * gz + y * gy) * sc + ov)
    bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
    tb.faces.ensure_lookup_table(); fl = list(tb.faces); sl = dict(zip(fl, zip(fs, ft)))
    big = [f for f in fl if len(f.verts) > 4]; res = bmesh.ops.triangulate(tb, faces=big)
    for f in res['faces']: sl[f] = (capslot, None)
    tb.faces.ensure_lookup_table()
    q = [sl.get(f, (capslot, None)) for f in tb.faces]
    for f, (sl_, tn) in zip(tb.faces, q):
        if sl_ == 'TAGLIO':
            sl_ = TAGLIO_SLOT; f[TG] = 1
            if TAGLIO_UV == 'swap':
                for l in f.loops: u, v = l[L].uv; l[L].uv = (v, u)
        f.material_index = p.si(sl_); f.smooth = True
        for l in f.loops: tv = vt.get(l.vert, 1.); l[C] = (tv, tv, tv, 1.)
    if M is not None:
        if M.to_3x3().determinant() < 0: bmesh.ops.reverse_faces(tb, faces=tb.faces[:])
        bmesh.ops.transform(tb, matrix=M, verts=tb.verts)
    me = bpy.data.meshes.new('tmp'); tb.to_mesh(me); tb.free(); p.bm.from_mesh(me); bpy.data.meshes.remove(me)

def card(tb, Lu, base, d, side, w, ln, var):
    # (dal prototipo 2) carta con alfa: quadrilatero dalla radice verso la punta, largo w lungo «side»
    base, d, side = Vector(base), Vector(d).normalized(), Vector(side).normalized()
    v = [tb.verts.new(base - side * w / 2), tb.verts.new(base + side * w / 2), tb.verts.new(base + d * ln + side * w * .6), tb.verts.new(base + d * ln - side * w * .6)]
    f = tb.faces.new(v); u0 = var / 4 + .004 + .05 * rnd(); u1 = u0 + .19
    for l, uv in zip(f.loops, ((u0, 0), (u1, 0), (u1, 1), (u0, 1))): l[Lu].uv = uv

def sfr(Mk, pt, x, s, off, a, c, Lk, tg=True):
    # riferimento sulla falda: origine nel punto (s, off), z lungo la falda (tangente vera se curva), y verso l'esterno
    z, y = pt(s, off); ae = a
    if tg and c: ae = math.atan2(math.sin(a) + c * PI / Lk * math.cos(PI * min(max(s, 0), Lk) / Lk), math.cos(a))
    return Mk @ T(x, y, z) @ R(ae, 'X')
def shear_z(dy):
    # asse z locale inclinato (z -> z + dy*y): per copritestata su tagli a piombo di travetti inclinati
    M = Matrix.Identity(4); M[1][2] = dy; return M
def manica(p, M, w, h, ln=.0045, r=.0011):
    # copritestata a manica (ottone) sulla testa di un travetto, con chiodo; M: z fuori dalla testa, origine sulla testa
    p.box(w + .0012, h + .0012, ln, 0, 0, -ln / 2 + .0011, 'BRASS', M=M, bev=.0004, eg=False)
    nail(p, M @ T(0, 0, .0011), r, seg=5)

def eave_lay(pt, x, le0, t, sd, nl=4, fr=.55, j=.0028):
    # gronda a lamine sovrapposte: nl lamine con una piccola fuga, ognuna rientra di poco e in modo irregolare
    q = []
    for i in range(nl):
        y0 = t * fr * i / nl; y1 = t * fr * (i + 1) / nl
        le = le0 - (0 if i == 0 else .0016 * i + j * vnoise(x * 19 + i * 5.3, i * 1.7, 0, sd))
        if i: q.append(pt(le, y0 + .0003))
        q += [pt(le, y1 - .0007), pt(le - .0014, y1)]
    return q

def falda_d(p, pt, a, cc, Lk, t, RW, Mk, sd, st=.018, CL=.029, dx=.05):
    # falda con corsi (scandole/lamine sovrapposte) in superficie e gronda a quattro lamine (come il prototipo 2)
    xs = lin(-RW / 2, RW / 2, max(6, int(RW / dx) + 1)); ta = math.sin(a) / math.cos(a)
    f1, f2, f3 = 5 + 4 * rnd(), 9 + 6 * rnd(), 8 + 6 * rnd(); q1, q2, q3 = rnd() * 6, rnd() * 6, rnd() * 6
    nc = int((Lk - .02) / CL); nb = 12 if cc else 10
    def sec(x):
        wn = 1 - (2 * x / RW) ** 6; e = .0008 * wn * (math.sin(x * f3 + q3) + .5 * math.sin(x * f3 * 2.7 + q1)) / 1.5
        P = [pt(0, 0)]
        for c in range(nc):
            s0 = .012 + c * CL + .004 * (vnoise(x * 13 + c * 2.1, c, 0, sd) - .5)
            jit = .0005 * wn * math.sin(x * f1 + q1 + c * 1.3) * math.sin(x * f2 + q2 - c)
            P.append(pt(s0 + .0024, .0012 + jit))   # testa del corso (labbro), poi rampa fino al corso dopo
            if c < nc - 1: P.append(pt(s0 + CL, jit * .5))
        return P + eave_lay(pt, x, Lk + e, t, sd) + [pt(Lk + e - st, t * .55)] + [pt(s, t) for s in lin(Lk + e - st, t * ta, nb)]
    p.loft([sec(x) for x in xs], xs, 'ROOF', M=Mk)

def hafu_d(p, pt, a, cc, Lk, RW, Mk, hb=.052, big=False, lati=(-1, 1), dens=.12):
    # tavole di bordo (hafu): testa a vista in gronda (venatura di testa), borchie a rosetta, pioli passanti (muchikake)
    ca, sa = math.cos(a), math.sin(a); n = 18 if cc else 7
    band = [pt(s, -.006) for s in lin(-.006 * sa / ca, Lk + .004, n + 1)] + [pt(s, hb - .016 * s / Lk) for s in lin(Lk + .004, .05 * sa / ca, n + 1)]
    ae = math.atan2(sa - cc * PI / Lk, ca) if cc else a
    for sx in (-1, 1):
        n0 = len(p.bm.faces); p.prism(band, sx * (RW / 2 + .003) - .007, sx * (RW / 2 + .003) + .007, 'MAIN', M=Mk, gdir=(ca, -sa))
        p.endgrain(n0, Mk, (0, -math.sin(ae), math.cos(ae)), (1, 0, 0), dims=(.014, hb), cos=.8)
        if sx not in lati: continue   # tavola contro la parete di fondo (tetti girati): niente ferramenta, non si vede
        nr = max(2, int(round(Lk / dens)))
        for s in lin(.07, Lk - .03, nr):
            z, y = pt(s, hb * .4); rosetta(p, Mk @ F(sx * (RW / 2 + .0102), y, z, 'x', sx), 1. if big else .85)
        for s in lin(.1, Lk - .1, 2):
            z, y = pt(s, hb * .6)
            p.cyl(.0045, .0045, .024, sx * (RW / 2 + .002), y, z, M=Mk, rot=R(PI / 2, 'Z'))
            plate(p, [(.0058 * math.cos(2 * PI * i / 10), .0058 * math.sin(2 * PI * i / 10)) for i in range(10)], Mk @ F(sx * (RW / 2 + .014), y, z, 'x', sx), rw=.0014)
            nail(p, Mk @ F(sx * (RW / 2 + .014 + .0013), y, z, 'x', sx), .0014, seg=6)

GG = [(0, -.05), (.012, -.036), (.03, -.022), (.034, -.004), (.02, .012), (0, .02), (-.02, .012), (-.034, -.004), (-.03, -.022), (-.012, -.036)]

def katsuogi(p, Mr, RW, top_y, n, kq, big, fine=False):
    # tronchi con cappucci a manica (orlo, fondo punzonato sulla testa, borchia, chiodi) e fascia
    Sg = Matrix.Diagonal((1.25, 1.12, 1.25, 1)) if big else I4
    log = [(.0166, -.076), (.0192, -.04), (.0204, 0), (.0192, .04), (.0166, .076)]
    for i in range(n):
        Mg = Mr @ T((i / (n - 1) - .5) * RW * kq, top_y + (.046 if big else .041), 0) @ R(PI / 2, 'X') @ Sg
        sg = 20 if fine else 16   # fine: come il prototipo 2 (shinmei); altrimenti alleggerito per stare nel peso (kasuga, taisha)
        p.lathe(log, 0, 0, 0, 'MAIN', seg=sg, M=Mg, raw=True)
        for e in (-1, 1):
            Me = Mg if e > 0 else Mg @ R(PI, 'X')
            p.lathe([(.0172, .0745), (.0185, .0765), (.0185, .087), (.019, .089), (.018, .0915), (.0146, .0905)], 0, 0, 0, 'BRASS', seg=sg, M=Me, raw=True)
            plate(p, [(.0147 * math.cos(2 * PI * q / sg), .0147 * math.sin(2 * PI * q / sg)) for q in range(sg)], Me @ T(0, .0903, 0) @ R(-PI / 2, 'X'), th=.0002, rw=.0016, rh=.0004)
            p.lathe([(.0001, .0928), (.003, .0922), (.0042, .0905)], 0, 0, 0, 'BRASS', seg=8 if fine else 6, M=Me, raw=True)
            for an in ((PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4) if fine else (PI / 2 - .7, PI / 2 + .7)):   # alleggerito: due chiodi sulla meta' in vista
                nail(p, Me @ T(.0187 * math.cos(an), .081, -.0187 * math.sin(an)) @ R(-an, 'Y') @ R(PI / 2, 'Y'), .0009, seg=6 if fine else 5)
            p.lathe([(.0166 * 1.035, .052), (.0172, .0525), (.0173, .0575), (.0167 * 1.035, .058)], 0, 0, 0, 'BRASS', seg=14 if fine else 12, M=Me, raw=True)

def chigi(p, Mr, RW, top_y, a, turn, big, fine=False):
    # punte in legno nudo (venatura di testa al taglio), fascia d'ottone con chiodi sotto la punta, rosette
    cl, cc2 = (.34, -.04) if turn else (.44, -.07); h = .034; th = .01
    if big: h = .046; th = .013; cl = .112 / math.sin(a) + .15; cc2 = .15 - cl / 2
    z0 = cc2 - cl / 2; z1 = cc2 + cl / 2; ct = h / math.tan(a)
    for sx in (-1, 1):
        for k in (0, 1):
            Mc = Mr @ T(sx * (RW / 2 - (.115 if big else .05)) + (th + .003 if k else -th - .003), top_y + .008, 0) @ (R(PI, 'Y') if k else I4) @ R(a, 'X')
            n0 = len(p.bm.faces)
            p.prism([(z1, -h / 2), (z1, h / 2), (z0 + ct, h / 2), (z0, -h / 2)], -th, th, 'MAIN', M=Mc, gdir=(1, 0))
            p.endgrain(n0, Mc, (0, 0, 1), (1, 0, 0), pith=(.035 * (1 if k else -1), -.01), cos=.55)
            zb = z0 + ct + (.04 if big else .032)
            p.box(2 * th + .004, h + .004, .02 if not big else .026, 0, 0, zb, 'BRASS', M=Mc, bev=.0008, eg=False)
            for e in (-1, 1):
                for yy in ((-h * .3, 0, h * .3) if fine else (-h * .27, h * .27)): nail(p, Mc @ F(e * (th + .002), yy, zb, 'x', e), .0013, seg=6 if fine else 5)
                for zz in ((z0 + ct + .075, cc2 + .07) if fine else (z0 + ct + (.09 if big else .075),)): rosetta(p, Mc @ F(e * (th + .0002), 0, zz, 'x', e), .9 if big else .75)

# ======================= tetti a due falde: shinmei, nagare, kirizuma, kasuga, taisha =======================
PARAM = {'shinmei': dict(a=.7, t=.032, ov=.12, ff=1, c=0, orn=1), 'nagare': dict(a=.49, t=.036, ov=.1, ff=1.5, c=.022),
         'kirizuma': dict(a=.66, t=.06, ov=.1, ff=1, c=0), 'kayabuki': dict(a=.82, t=.1, ov=.07, ff=1, c=-.012)}
def param(shape, Wd):
    P = dict(PARAM[shape]) if shape in PARAM else None
    if shape == 'kasuga': P = dict(a=.45 if Wd > .9 else .62, t=.032, ov=.1, ff=1, c=.014, orn=1, turn=1)
    if shape == 'taisha': P = dict(a=math.atan(min(.93, .31 / (Wd / 2))), t=.055, ov=.13, ff=1, c=.02, orn=1, turn=1, big=1)
    return P

def roof_d(shape, fshape):
    name = 'tetto_%s_%s' % (shape, fshape); Wd = FR[fshape][0]; p = PieceT(name); P = param(shape, Wd)
    turn = P.get('turn'); ln = D if turn else Wd; span = Wd if turn else D; big = P.get('big')
    RW = ln + (.2 if big else .14 if turn else .26); zr = (-.378 + RW / 2) if big else (-.39 + RW / 2) if turn else ZC; off = zr - ZC
    Mr = T(0, 0, zr) @ (R(PI / 2, 'Y') if turn else I4)
    a = P['a']; t = P['t']; rise = span / 2 * math.tan(a); ry = rise + t / math.cos(a); L = (span / 2 + P['ov']) / math.cos(a)
    ca, sa = math.cos(a), math.sin(a); st = .018
    for k, Lk in ((0, L * P['ff']), (1, L)):
        Mk = Mr @ (R(PI, 'Y') if k else I4) @ T(0, ry, 0); cc = P['c'] * (1 if not k else .6); pt = mkpt(a, Lk, cc)
        falda_d(p, pt, a, cc, Lk, t, RW, Mk, p.nb + k * 13.7, CL=.034 if big else .029, dx=.06 if turn else .05)
        p.sez('copertura')
        p.box(RW - .03, .01, .014, 0, -t * .5 - .005, -st * .5 + .001, 'MAIN', M=sfr(Mk, pt, 0, Lk, 0, a, cc, Lk), grain=0, bev=.0015)
        # tetti girati: la tavola di bordo +x locale (con R(PI,Y) della falda k=1 diventa -x) sta contro la parete di fondo
        hafu_d(p, pt, a, cc, Lk, RW, Mk, .078 if big else .052, big, lati=((-1,) if not k else (1,)) if turn else (-1, 1), dens=.2 if turn else .12 if shape == 'nagare' else .1)
        p.sez('hafu')
        # travetti a vista con copritestata a manica e chiodo; correntino sotto la gronda
        s0 = (span / 2 - .02) / ca; s1 = Lk - st - .006; nr = max(3, int(RW / (.06 if big else .05)))
        for i in range(nr + 1):
            x = (i / nr - .5) * (RW - .05)
            if cc:
                rb = [pt(s, t + .0005) for s in lin(s0, s1, 6)] + [pt(s, t + .0145) for s in lin(s1, s0, 6)]
                p.prism(rb, x - .006, x + .006, 'MAIN', M=Mk, gdir=(ca, -sa))
                manica(p, sfr(Mk, pt, x, s1, t + .0075, a, cc, Lk, tg=False), .012, .014)
            else:
                Ma = Mk @ R(a, 'X')
                p.box(.0105, .0125, s1 - s0, x, -t - .0065, (s0 + s1) / 2, 'MAIN', M=Ma, bev=.0015)
                manica(p, Ma @ T(x, -t - .0065, s1), .0105, .0125)
        p.box(RW - .04, .009, .012, 0, 0, 0, 'MAIN', M=sfr(Mk, pt, 0, s1 - .03, t + (.019 if cc else .0172), a, cc, Lk), grain=0, bev=.002)
        p.sez('travetti')
    tri = [(-span / 2, 0), (span / 2, 0), (0, rise)]
    for sx in (-1, 1):
        x0 = off + (ln / 2 - .02 if sx > 0 else -ln / 2); p.prism(tri, x0, x0 + .02, 'MAIN', M=Mr, gdir=(1, 0))
        # telaio del timpano: catena orizzontale e monaco con perni, borchia all'incrocio
        xo = off + sx * (ln / 2 + .004)
        if turn and sx > 0: continue   # timpano posteriore dei tetti girati: contro la parete di fondo
        p.box(.008, .018, span + .02, xo, .009, 0, 'MAIN', M=Mr, grain=2, bev=.002, cuts=False)
        p.box(.008, rise - .03, .018, xo, (rise - .03) / 2 + .01, 0, 'MAIN', M=Mr, grain=1, bev=.002, cuts=False)
        for zz in (-span / 2 + .03, span / 2 - .03): peg(p, Mr @ F(xo + sx * .004, .009, zz, 'x', sx), r=.0018, out=.0012)
        rosetta(p, Mr @ F(xo + sx * .004, .009, 0, 'x', sx), .8)
        p.prism([(z, y + ry - .058) for (z, y) in GG], sx * (RW / 2 + .012) - .005, sx * (RW / 2 + .012) + .005, 'MAIN', M=Mr)
        rosetta(p, Mr @ F(sx * (RW / 2 + .017), ry - .062, 0, 'x', sx), 1.1)
    p.sez('timpani')
    top_y = ry
    if P.get('orn'):
        p.box(RW + .03, .02, .075, 0, top_y + .005, 0, 'MAIN', M=Mr, grain=0, bev=.004)
        p.box(RW + .03, .012, .05, 0, top_y + .021, 0, 'MAIN', M=Mr, grain=0, bev=.004)
        for sx in (-1, 1): capbeam(p, Mr @ T(sx * (RW + .03) / 2, top_y + .021, 0) @ R(sx * PI / 2, 'Y'), .05, .012, sl=.008, nails=False)
    else:
        p.box(RW + .03, .022, .075, 0, top_y + .006, 0, 'MAIN', M=Mr, grain=0, bev=.004)
        p.box(RW + .0, .02, .045, 0, top_y + .026, 0, 'MAIN', M=Mr, grain=0, bev=.004)
        for sx in (-1, 1): capbeam(p, Mr @ T(sx * RW / 2, top_y + .026, 0) @ R(sx * PI / 2, 'Y'), .045, .02, sl=.008, nails=False)
    p.sez('colmo')
    if P.get('orn'):
        n = 3 if big else 9 if RW > 1.6 else 7 if RW > 1.2 else 5 if RW > .7 else 3
        katsuogi(p, Mr, RW, top_y, n, .3 if big else .74, big, fine=not turn); p.sez('katsuogi')
        chigi(p, Mr, RW, top_y, a, turn, big, fine=not turn); p.sez('chigi')
    if shape == 'kasuga': kohai_d(p, Wd)
    p.export()

def kohai_d(p, Wd):
    # tettoia kasuga (kohai): falda a lamine in gronda, hafu con borchie, travetti con copritestata; pilastrini (v4) con
    # testate a vista, traversa (kashiranuki) con copritestata, borchie
    Lc = .22; a2 = .35; pt = mkpt(a2, Lc, .008); tc = .022; Mc = T(0, -.02, ZF - .005); sd = p.nb + 5.1
    poly = [pt(s) for s in lin(0, Lc, 13)] + eave_lay(pt, 0., Lc, tc, sd, nl=3, fr=.5) + [pt(Lc - .014, tc * .5)] + [pt(s, tc) for s in lin(Lc - .014, 0, 13)]
    p.prism(poly, -Wd * .36, Wd * .36, 'ROOF', M=Mc)
    band = [pt(s, -.004) for s in lin(0, Lc + .003, 13)] + [pt(s, .03) for s in lin(Lc + .003, 0, 13)]
    for sx in (-1, 1):
        n0 = len(p.bm.faces); p.prism(band, sx * (Wd * .36 + .003) - .006, sx * (Wd * .36 + .003) + .006, 'MAIN', M=Mc, gdir=(.94, -.34))
        p.endgrain(n0, Mc, (0, -math.sin(a2), math.cos(a2)), (1, 0, 0), dims=(.012, .03), cos=.8)
        for s in (.06, .15): z, y = pt(s, .013); rosetta(p, Mc @ F(sx * (Wd * .36 + .009), y, z, 'x', sx), .7)
        rb = [pt(s, tc + .0005) for s in lin(.0, Lc - .02, 6)] + [pt(s, tc + .0145) for s in lin(Lc - .02, .0, 6)]
        for xr, hw in ((Wd * .33, .007), (Wd * .11, .006)):
            p.prism(rb, sx * xr - hw, sx * xr + hw, 'MAIN', M=Mc, gdir=(.94, -.34))
            manica(p, sfr(Mc, pt, sx * xr, Lc - .02, tc + .0075, a2, .008, Lc, tg=False), 2 * hw, .014)
    p.sez('tettoia')
    bvh = BVHTree.FromBMesh(p.bm); xp = Wd * .33; zp = KASUGA_Z; ps = .022
    def basso(x, z):
        h = bvh.ray_cast(Vector((x, -.4, z)), Vector((0, 1, 0)), 1.); return h[0].y
    yr = min(basso(sx * xp + dx, zp + dz) for sx in (-1, 1) for dx in (-.005, .005) for dz in (-.008, .008))
    yb = -KASUGA_TOP; Lp = yr - yb
    for sx in (-1, 1):
        p.box(ps, Lp, ps, sx * xp, yb + Lp / 2, zp, 'MAIN', grain=1, bev=.003)
        p.box(.03, .008, .03, sx * xp, yr - .004, zp, 'MAIN', grain=0, bev=.002, cuts=False)
        rosetta(p, F(sx * xp, yr - .017, zp + .009, 'z', 1), .75)
    p.box(2 * xp + .06, .018, .018, 0, yr - .008 - .009, zp, 'MAIN', grain=0, bev=.003)
    for sx in (-1, 1): capbeam(p, T(sx * (xp + .03), yr - .017, zp) @ R(sx * PI / 2, 'Y'), .018, .018, sl=.007, nails=False)
    p.sez('pilastrini')

# ======================= kayabuki: paglia MISTA (spessore a strati + steli geometrici + poche carte) =======================
def thatch_m(p, a, L, t, c, RW, Mk, sd, carte=1.):
    pt = mkpt(a, L, c); ca, sa = math.cos(a), math.sin(a); e = .022; nc = 5; r = .032; sb = .078 / ca + .012; ta = sa / ca
    def sec(dl, js, x):
        te = t - dl; P = [pt(dl * ta, dl), pt(sb + js[0] + .003, dl), pt(sb + js[0] + .004, dl + e * .5)]; S = ['ROOF', 'KAYATESTA', 'KAYATESTA']
        bd = [sb + js[0]] + [sb + (L - sb) * k / nc + js[k] for k in range(1, nc)] + [L]
        for k in range(nc):
            b0, b1 = bd[k], bd[k + 1]; bump = .0016 * (vnoise(x * 31 + k * 4.1, k, 0, sd) - .5)
            P += [pt(b0, dl + e), pt(b0 * .6 + b1 * .4, dl + e * .5 + bump), pt(b1 + (.003 if k < nc - 1 else 0), dl)]; S += ['ROOF', 'ROOF', 'KAYATESTA' if k < nc - 1 else 'TAGLIO']
            if k < nc - 1: P.append(pt(b1 + .004, dl + e * .5)); S.append('KAYATESTA')
        # taglio di gronda: tre fasci (legati) tagliati, ognuno un po' bombato e rientrato rispetto a quello sopra, con una gola
        # in ombra fra l'uno e l'altro; tono diverso per fascio (COLOR_0), gole scure
        Tn = [1.] * len(P)
        ob = .025 * (vnoise(x * 17 + 1.3, 0, 2, sd) - .5); o = [(0., .30 + ob), (.335 + ob, .62 - ob), (.655 - ob, .87)]; dd = 0.
        for q in range(3):
            # ogni fascio sporge o rientra lungo la gronda (fasci larghi pochi cm, rifilati a mano), bombatura variabile
            jq = .0045 * vnoise(x * 23 + q * 3.7, q, 0, sd) + .0035 * vnoise(x * 61 + q * 1.9, q, 3, sd); dq = dd + jq; o0, o1 = o[q]
            bq = .0012 + .003 * vnoise(x * 37 + q * 5.1, q, 4, sd)
            if q: P.append(pt(L - dq - .0025, dl + te * o0))           # gola: dal fondo del fascio sopra all'attacco di questo
            P += [pt(L - dq - (.0015 if q else 0), dl + te * (o0 + .02 if q else o0 + .3 * (o1 - o0))), pt(L - dq, dl + te * (o0 + o1) / 2 + bq), pt(L - dq - .003, dl + te * o1)]
            if not q: P.pop(-3)
            tq = (1., .9, .97)[q] * (.8 + .2 * vnoise(x * 29 + q * 2.3, q, 1, sd)); nn = 3 if q else 2
            Tn += ([.62] if q else []) + [tq] * nn
            dd += .0075
        P += [pt(L - dd - .006, t - .006), pt(L - .036 - dd * .3, t)]; Tn += [.8, .72]
        S += ['TAGLIO'] * (len(P) - len(S))
        P += [pt(L * .66, t), pt(L * .33, t), pt(t * ta, t)]; S += ['ROOF'] * 3; Tn += [1., 1., 1.]
        return P, S, bd, Tn
    xs = []; secs = []; bds = []; tns = []; hw = RW / 2 - r; ni = max(8, int(round(2 * hw / .036))); js = [0.0] * nc; dw = [.003]
    def step():
        for k in range(nc): js[k] = max(-.006, min(.006, js[k] + (rnd() - .5) * .006))
    def add(dl_, x):
        P, S, b_, Tn = sec(dl_, js, x); xs.append(x); secs.append(P); bds.append(b_); tns.append(Tn); return S
    for q in (90, 60, 30):
        an = math.radians(q); step(); S = add(r * (1 - math.cos(an)), -hw - r * math.sin(an))
    for i in range(ni + 1):
        step(); dw[0] = max(0, min(.007, dw[0] + (rnd() - .5) * .005)); S = add(dw[0], -hw + 2 * hw * i / ni)
    for q in (30, 60, 90):
        an = math.radians(q); step(); S = add(r * (1 - math.cos(an)), hw + r * math.sin(an))
    loftT(p, secs, S, tns, xs, M=Mk, gdir=(ca, -sa))
    p.sez('paglia: corsi e taglio')
    bvh = BVHTree.FromBMesh(p.bm); R3 = Mk.to_3x3(); Mi = Mk.inverted(); R3i = Mi.to_3x3()
    nin = (R3 @ Vector((0, -ca, -sa))).normalized(); tdn = (R3 @ Vector((0, -sa, ca))).normalized()
    def P3(x, s, off): z, y = pt(s, off); return Vector((x, y, z))
    def hit(o, d):
        h = bvh.ray_cast(Mk @ o, R3 @ d, .2); return (Mi @ h[0]) if h[0] is not None else None
    # --- steli geometrici (come il tetto attuale): lame a V in ROOF dalla faccia di taglio, dalle teste dei corsi, dai fianchi
    tb = newbm(); Lu = tb.loops.layers.uv.verify(); sc = uvs('ROOF')
    def dr(b, jx=0.): return (jx, -math.sin(a + b), math.cos(a + b))
    nrm = (0, ca, sa); tl = Vector((0, -sa, ca))
    fd = min(1., 1.2 / RW)
    for i in range(int(fd * RW / .0048)):            # dal taglio di gronda: radice appena dentro la superficie vera
        x = (rnd() - .5) * (RW - .05); off = .004 + rnd() * (t - .012)
        h = hit(P3(x, L + .06, off), -tl)
        if h is None: continue
        spike(tb, Lu, h - tl * .002, dr(rnd() * .45 - .05, (rnd() - .5) * .4), .012 + rnd() * .02, .0028 + rnd() * .0022, sc, (0, ca - .6, sa + .5))
    for k in range(nc):                               # dal bordo di ogni corso
        for i in range(int(fd * RW / .012)):
            x = (rnd() - .5) * (RW - .07); j = min(range(len(xs)), key=lambda q: abs(xs[q] - x))
            spike(tb, Lu, P3(x, bds[j][k] - .008, .005 + rnd() * .012), dr(-.04 + rnd() * .16, (rnd() - .5) * .35), .014 + rnd() * .016, .0028 + rnd() * .0022, sc, nrm)
    for sx in (-1, 1):                                # dai fianchi
        for i in range(int(L / .008)):
            s = .13 + rnd() * (L - .15); off = r + .004 + rnd() * (t - r) * .7
            spike(tb, Lu, P3(sx * (RW / 2 - .008), s, off), (sx, -.5 - rnd() * .5, (rnd() - .5) * .5), .014 + rnd() * .014, .003 + rnd() * .002, sc, (sx * .3, ca, sa))
    tb.normal_update(); p.merge(tb, 'ROOF', Mk)
    p.sez('paglia: steli')
    # --- poche carte con alfa (rinforzo): alle teste dei corsi, qualche ciuffo dal taglio e dai fianchi
    tb = newbm(); Lu = tb.loops.layers.uv.verify(); ex = Vector((1, 0, 0)); ninl = Vector((0, -ca, -sa))
    def put(base, d, side, w, ln_):
        card(tb, Lu, base, d, side, w, ln_, int(rnd() * 4))
    for k in range(1, nc):   # (niente carte sul labbro di gronda: pendevano sotto il taglio come macchie scure)
        n = int(RW / .05 * carte)
        for i in range(n):
            x = -RW / 2 + .045 + (RW - .09) * (i + rnd()) / n; j = min(range(len(xs)), key=lambda q: abs(xs[q] - x)); b1 = bds[j][k]
            h = hit(P3(x, b1 - .012 - .008 * rnd(), -.05), ninl)
            if h is None: continue
            d = (tl - ninl * (.12 + .2 * rnd()) + ex * (rnd() - .5) * .3).normalized()
            put(h + ninl * .0025, d, ex, .02 + .012 * rnd(), .02 + .012 * rnd())
    for sx in (-1, 1):
        for i in range(int(L / .045 * carte)):
            s = sb * .5 + rnd() * (L - sb * .5 - .015); off = r * (.2 + .7 * rnd())
            h = hit(P3(sx * (RW / 2 + .06), s, off), -ex * sx)
            if h is None: continue
            d = (ex * sx * .45 + tl * .9 - ninl * .1).normalized()
            put(h - ex * sx * .004, d, tl, .02 + .01 * rnd(), .018 + .01 * rnd())
    tb.normal_update(); p.merge(tb, 'STRAW', Mk, smooth=False, col=WHITE)
    p.sez('paglia: carte')
    return pt, bds, xs

def lash(p, M, rc, w=.0016, turns=2, k=6):
    # legatura di corda: spirale di «turns» giri attorno a un elemento di raggio rc (asse x di M); percorso a k lati per giro
    nq = k * turns; pts = [(w * 1.9 * turns * (q / nq - .5), (rc + w * .7) * math.sin(2 * PI * q / k), (rc + w * .7) * math.cos(2 * PI * q / k)) for q in range(nq + 1)]
    p.tube(pts, w, 'ROPE', seg=4, M=M)

def roof_kaya_d(fshape):
    Wd = FR[fshape][0]; p = PieceT('tetto_kayabuki_%s' % fshape)
    a, t, ov, cc0 = .82, .1, .07, -.012; ln = Wd; span = D; RW = ln + .26; zr = ZC; Mr = T(0, 0, zr)
    rise = span / 2 * math.tan(a); ry = rise + t / math.cos(a); L = (span / 2 + ov) / math.cos(a); ca, sa = math.cos(a), math.sin(a)
    sides = []
    for k in (0, 1):
        Mk = Mr @ (R(PI, 'Y') if k else I4) @ T(0, ry, 0); cc = cc0 * (1 if not k else .6)
        pt, bds, xs = thatch_m(p, a, L, t, cc, RW, Mk, p.nb + k * 7.7); sides.append((Mk, pt, bds))
    bvh = BVHTree.FromBMesh(p.bm); zs = lin(-span / 2, span / 2, 41)
    def tim(x0):
        q = [min(intradosso(bvh, x0 + dx, zr + z) for dx in (.001, .01, .019)) + .004 for z in zs]
        return [(-span / 2, 0), (span / 2, 0)] + [(z, y) for z, y in zip(zs[::-1], q[::-1])]
    for sx in (-1, 1):
        x0 = (ln / 2 - .02 if sx > 0 else -ln / 2); p.prism(tim(x0), x0, x0 + .02, 'MAIN', M=Mr, gdir=(1, 0))
    p.sez('timpani')
    # bacchette di bambu' sulle falde (osae-dake) legate con corda
    bvh = BVHTree.FromBMesh(p.bm)
    for (Mk, pt, bds) in sides:
        s0 = bds[len(bds) // 2][2] - .028; rb = .0055; xsb = lin(-RW / 2 + .05, RW / 2 - .05, 15); top = None
        nin = (Mk.to_3x3() @ Vector((0, -ca, -sa))).normalized()
        for x in xsb:
            zz, yy = pt(s0, -.06); o = Mk @ Vector((x, yy, zz)); h = bvh.ray_cast(o, nin, .2)
            if h[0] is not None: top = h[3] if top is None else min(top, h[3])
        off = -.06 + top - rb * .55
        zz, yy = pt(s0, off); bl = RW - .08; nn = max(4, int(round(bl / .22))); prof = [(.0001, -bl / 2), (rb, -bl / 2 + .0005)]
        for i in range(1, nn): y_ = -bl / 2 + bl * i / nn + (rnd() - .5) * .02; prof += [(rb, y_ - .003), (rb * 1.12, y_), (rb, y_ + .003)]
        prof += [(rb, bl / 2 - .0005), (.0001, bl / 2)]
        Mb = Mk @ T(0, yy, zz) @ R(-PI / 2, 'Z'); p.lathe(prof, 0, 0, 0, 'BAMBOO', seg=8, M=Mb, raw=True)
        for x in lin(-bl / 2 + .04, bl / 2 - .04, max(4, int(round(bl / .19)) + 1)): lash(p, Mk @ T(x, yy, zz) @ R(a, 'X'), rb)
    p.sez('bambu e legature falde')
    top_y = ry; wz = .078; ta = sa / ca; Mt = Mr @ T(0, top_y, 0)
    def ark(w, up, th):
        zs_ = lin(-w, w, 11); inn = [(z, -math.sqrt(z * z * ta * ta + .004 ** 2) + .004 + up) for z in zs_]
        return [(z, y + th) for (z, y) in inn] + inn[::-1]
    p.prism(ark(wz, .003, .011), -RW * .5 - .004, RW * .5 + .004, 'BARK', M=Mt)
    p.prism(ark(wz * .62, .014, .008), -RW * .5 - .001, RW * .5 + .001, 'BARK', M=Mt)
    bl = RW * 1.02; nn = max(5, int(bl / .11)); prof = [(.0001, -bl / 2), (.0098, -bl / 2 + .0005)]
    for i in range(1, nn):
        y = -bl / 2 + bl * i / nn + (rnd() - .5) * .02; prof += [(.0098, y - .004), (.0112, y), (.0098, y + .004)]
    prof += [(.0098, bl / 2 - .0005), (.0001, bl / 2)]
    for e in (-1, 1):
        z = e * (wz - .014); y = -abs(z) * ta + .003 + .011 + .0098
        p.lathe(prof, 0, 0, 0, 'BAMBOO', seg=12, M=Mt @ T(0, y, z) @ R(PI / 2, 'Z') @ R(rnd() * 6, 'Y'), raw=True)
        for x in lin(-bl / 2 + .05, bl / 2 - .05, max(5, int(round(bl / .15)) + 1)): lash(p, Mt @ T(x, y, z) @ R(-e * a, 'X'), .0098)
        z = e * .026; y = -abs(z) * ta + .014 + .008 + .0105
        p.lathe(prof, 0, 0, 0, 'BAMBOO', seg=12, M=Mt @ T(0, y, z) @ R(-PI / 2, 'Z') @ R(rnd() * 6, 'Y'), raw=True)
    p.sez('colmo: corteccia e bambu')
    nk = max(4, int(round(RW / .2)) + 1)
    for j in range(nk):
        xj = (j / (nk - 1) - .5) * RW * .84
        for k in (0, 1):
            Mc = Mt @ T(xj + (.0125 if k else -.0125), 0, 0) @ (R(PI, 'Y') if k else I4) @ R(a, 'X')
            p.box(.024, .02, .135, 0, .0445, .045, 'MAIN', M=Mc, bev=.003)
            peg(p, Mc @ T(.012, .0445, .1) @ R(PI / 2, 'Y'), r=.0024, out=.0015, L=.03)
    p.sez('cavalletti')
    bvh = BVHTree.FromBMesh(p.bm)
    for e in (-1, 1):
        zi = ZC + e * (D / 2 - .005); zo = ZC + e * (D / 2 + .021)
        yt = max(intradosso(bvh, x, z) for x in lin(-ln / 2, ln / 2, 25) for z in (zi, (zi + zo) / 2)) + .004
        # trave di banchina: scende 2 mm dentro il cappello delle pareti (smussi e sbrecciature non lasciano luce sotto)
        p.box(ln + .012, yt + .002, abs(zo - zi), 0, (yt - .002) / 2, (zi + zo) / 2, 'MAIN', grain=0, bev=.003)
    p.sez('banchina')
    p.export()

# ======================= irimoya =======================
def irimoya_d(fshape):
    Wd = FR[fshape][0]; p = PieceT('tetto_irimoya_%s' % fshape)
    a = .7; ca, sa = math.cos(a), math.sin(a); ta = sa / ca; ov = .075; t = .026; tv = t / ca; m1 = .115; cq = .01; og = .035
    ex = Wd / 2 + ov; ez = D / 2 + ov; gx = ex - m1; zg = ez - m1; sc = uvs('ROOF'); Mz = T(0, 0, ZC)
    def g(d): return ta * d - cq * math.sin(PI * min(max(d, 0), ez) / ez)
    ye = tv - g(ov) - .001; w1, w2, w3 = 6 + 4 * rnd(), 10 + 5 * rnd(), rnd() * 6
    def top(x, zl):
        dx = ex - abs(x); dz = ez - abs(zl); m = min(dx, dz, m1)
        return ye + g(m) + .022 * max(0, 1 - max(dx, dz) / .2) ** 2 * max(0, 1 - max(m, 0) / m1) + .0006 * math.sin(x * w1 + zl * 9 + w3) * math.sin(x * w2 - zl * 6) * min(1, dx / .05)
    nx = max(18, int(round(2 * ex / .036))); nz = 14; nm = 10
    def ring(m):
        hx = ex - m; hz = ez - m; o = []
        o += [(-hx + 2 * hx * i / nx, hz, 0) for i in range(nx)]; o += [(hx, hz - 2 * hz * i / nz, 1) for i in range(nz)]
        o += [(hx - 2 * hx * i / nx, -hz, 2) for i in range(nx)]; o += [(-hx, -hz + 2 * hz * i / nz, 3) for i in range(nz)]
        return o
    # gonna a quattro falde con la gronda a tre lamine (fronte a gradini irregolari al posto del frontalino unico)
    tb = newbm(); L = tb.loops.layers.uv.verify(); ou, ovv = rnd(), rnd(); info = {}; N = 2 * (nx + nz); sd = p.nb
    nl = 3; md = [0.] + [.0012 + .0016 * i for i in range(1, nl)]
    def col_pts(x, zl, i_):
        # colonna della gronda nella posizione i_ dell'anello: (rientranza m, quota relativa alla superficie)
        c = []
        for i in range(nl):
            d = md[i] + (.0018 * vnoise(x * 19 + zl * 7 + i * 5.3, i * 1.7, 0, sd) if i else 0)
            y0 = -tv * i / nl; y1 = -tv * (i + 1) / nl
            if i: c.append((d, y0 - .0003))
            c += [(d, y1 + .0006), (d + .0014, y1)]
        return c
    r0 = ring(0); cols = []; prof = []
    for (x, zl, sec) in r0:
        c = col_pts(x, zl, 0); col = []; prof.append(c)
        for (d, dy) in c:
            # punto rientrato di d verso l'interno dalla posizione (x, zl) sul bordo
            xx = x - math.copysign(d, x) if abs(abs(x) - ex) < 1e-6 else x
            zz = zl - math.copysign(d, zl) if abs(abs(zl) - ez) < 1e-6 else zl
            v = tb.verts.new((xx, top(x, zl) + dy, zz)); info[v] = (xx, zz, d); col.append(v)
        cols.append(col)
    dl = md[-1] + .0018 + .0014
    TT = []; BB = []
    for j in range(nm + 1):
        m = m1 * j / nm; rt = []; rb = []
        for (x, zl, sec) in ring(m):
            y = top(x, zl); v1 = tb.verts.new((x, y, zl)); info[v1] = (x, zl, m); rt.append(v1)
        for (x, zl, sec) in ring(max(m, dl)):
            y = top(x, zl); v2 = tb.verts.new((x, y - tv, zl)); info[v2] = (x, zl, max(m, dl)); rb.append(v2)
        TT.append(rt); BB.append(rb)
    secs = [q[2] for q in r0]
    def face(vs, sec, want_n, fascia=False):
        f = tb.faces.new(vs); f.normal_update()
        if f.normal.dot(Vector(want_n)) < 0: f.normal_flip()
        for l in f.loops:
            x, zl, m = info[l.vert]; u = x if sec in (0, 2) else zl
            l[L].uv = (u * sc + ou, ((l.vert.co.y if fascia else m / ca)) * sc + ovv)
    outn = {0: (0, 0, 1), 1: (1, 0, 0), 2: (0, 0, -1), 3: (-1, 0, 0)}
    nc_ = len(cols[0])
    for k in range(N):
        k2 = (k + 1) % N; sec = secs[k]; on = (Vector(outn[sec]) + Vector(outn[secs[k2]])).normalized()
        face((TT[0][k], TT[0][k2], cols[k2][0], cols[k][0]), sec, on, True)
        for q in range(nc_ - 1):
            (d0, y0), (d1, y1) = prof[k][q], prof[k][q + 1]; wn_ = on * (y0 - y1) + Vector((0, -(d1 - d0), 0))   # normale del profilo verso fuori
            face((cols[k][q], cols[k2][q], cols[k2][q + 1], cols[k][q + 1]), sec, wn_, True)
        face((cols[k][-1], cols[k2][-1], BB[0][k2], BB[0][k]), sec, (0, -1, 0))
        for j in range(nm):
            face((TT[j][k], TT[j][k2], TT[j + 1][k2], TT[j + 1][k]), sec, (0, 1, 0)); face((BB[j][k], BB[j][k2], BB[j + 1][k2], BB[j + 1][k]), sec, (0, -1, 0))
    p.merge(tb, 'ROOF', Mz)
    p.sez('gonna')
    n = 11; zs = lin(zg, 0, n) + lin(0, -zg, n)[1:]
    xr = gx + og; xs = lin(-xr, xr, max(6, int(2 * xr / .07) + 1))
    def secb(x):
        def o(z): return .0006 * (1 - (x / xr) ** 6) * math.sin(x * w1 + z * 9 + w3) * math.sin(x * w2 - z * 6)
        return [(z, ye + g(ez - abs(z)) + o(z)) for z in zs] + [(z, ye + g(ez - abs(z)) - tv) for z in zs[::-1]]
    p.loft([secb(x) for x in xs], xs, 'ROOF', M=Mz)
    ytop = ye + g(ez); ybase = ye + g(m1)
    p.sez('falde alte')
    for sx in (-1, 1):
        p.prism([(-zg, ybase - .012), (zg, ybase - .012), (0, ytop - tv + .004)], sx * gx - .008, sx * gx + .004, 'MAIN', M=Mz, gdir=(0, 1))
        for i in range(-4, 5):
            z = i * .03; hb = ye + g(ez - abs(z) - .005) - tv - .003 - ybase
            if hb > .018: p.box(.006, hb, .008, sx * (gx + .0055), ybase + hb / 2, z, 'MAIN', M=Mz, bev=.001, grain=1)
        p.box(.008, .014, 2 * zg - .03, sx * (gx + .006), ybase + .007, 0, 'MAIN', M=Mz, bev=.0015, grain=2)
        for zz in (-zg + .03, zg - .03): peg(p, Mz @ F(sx * (gx + .01), ybase + .007, zz, 'x', sx), r=.0016, out=.001)
        for e in (-1, 1):
            zz = lin(0, e * (zg + .012), n)
            band = [(z, ye + g(ez - abs(z)) + .006) for z in zz] + [(z, ye + g(ez - abs(z)) - .05 + .014 * abs(z) / zg) for z in zz[::-1]]
            n0 = len(p.bm.faces); p.prism(band, sx * (xr + .003) - .007, sx * (xr + .003) + .007, 'MAIN', M=Mz, gdir=(e * ca, -sa))
            p.endgrain(n0, Mz, (0, -sa, e * ca), (1, 0, 0), dims=(.014, .05), cos=.8)
            for z in (e * zg * .35, e * zg * .78):
                rosetta(p, Mz @ F(sx * (xr + .0102), ye + g(ez - abs(z)) - .016, z, 'x', sx), .8)
        p.prism([(z, y + ytop - .05) for (z, y) in GG], sx * (xr + .012) - .005, sx * (xr + .012) + .005, 'MAIN', M=Mz)
        rosetta(p, Mz @ F(sx * (xr + .017), ytop - .054, 0, 'x', sx), 1.05)
        for e in (-1, 1):
            p.rail([(sx * (ex - m), top(sx * (ex - m), e * (ez - m)) + .006, e * (ez - m)) for m in lin(-.004, m1 - .004, 10)], .02, .016, 'MAIN', M=Mz)
            # puntale d'ottone in testa al displuvio
            q0 = Vector((sx * (ex + .004), top(sx * (ex + .004), e * (ez + .004)) + .006, e * (ez + .004)))
            q1 = Vector((sx * (ex - .009), top(sx * (ex - .009), e * (ez - .009)) + .006, e * (ez - .009)))
            tg = (q0 - q1).normalized(); sd_ = (-tg).cross(Vector((0, 1, 0))).normalized(); u2 = sd_.cross(-tg).normalized()
            manica(p, Mz @ frame(q0, u2, tg), .02, .016, r=.0016)
        p.rail([(sx * (ex - .013), top(sx * (ex - .013), z) - tv - .006, z) for z in lin(ez - .006, -ez + .006, 15)], .016, .014, 'MAIN', M=Mz)
        nr = max(3, int((2 * (ez - ov)) / .045)); Ms = Mz @ R(PI / 2, 'Y')
        for i in range(nr + 1):
            zl = (i / nr - .5) * 2 * (ez - ov - .012); ms = lin(.012, ov + .004, 5)
            rb = [(sx * (ex - m), top(sx * (ex - m), zl) - tv + .0005) for m in ms] + [(sx * (ex - m), top(sx * (ex - m), zl) - tv - .014) for m in ms[::-1]]
            p.prism(rb, -zl - .006, -zl + .006, 'MAIN', M=Ms, gdir=(sx * ca, -sa))
            yc = top(sx * (ex - .012), zl) - tv - .0068
            manica(p, Mz @ T(sx * (ex - .012), yc, zl) @ R(sx * PI / 2, 'Y') @ shear_z(-ta), .012, .0145)
    p.sez('timpani, hafu, displuvi, travetti dei fianchi')
    p.rail([(x, top(x, ez - .013) - tv - .006, ez - .013) for x in lin(-ex + .006, ex - .006, max(15, nx))], .016, .014, 'MAIN', M=Mz)
    nr = max(4, int((2 * (ex - ov)) / .045))
    for i in range(nr + 1):
        x = (i / nr - .5) * 2 * (ex - ov - .012); ms = lin(.012, ov + .004, 5)
        rb = [(ez - m, top(x, ez - m) - tv + .0005) for m in ms] + [(ez - m, top(x, ez - m) - tv - .014) for m in ms[::-1]]
        p.prism(rb, x - .006, x + .006, 'MAIN', M=Mz, gdir=(ca, -sa))
        manica(p, Mz @ T(x, top(x, ez - .012) - tv - .0068, ez - .012) @ shear_z(-ta), .012, .0145)
    p.sez('travetti davanti')
    kw, kh = .02, .02; kx = Wd / 2 + .008; kz = D / 2 + .008; ky = -.024 - kh / 2
    p.box(2 * kx + kw, kh, kw, 0, ky, kz, 'MAIN', M=Mz, grain=0, bev=.003)
    for sx in (-1, 1):
        p.box(kw, kh, (kz + kw / 2) - (-.398 - ZC), sx * kx, ky, ((kz + kw / 2) + (-.398 - ZC)) / 2, 'MAIN', M=Mz, grain=2, bev=.003)
        # piastra d'angolo a L sullo spigolo della trave perimetrale (davanti e fianco), con chiodi
        xe = sx * (kx + kw / 2); ze = kz + kw / 2
        Mf = Mz @ T(xe, ky - kh / 2 + .002, ze) @ Matrix.Diagonal((-sx, 1, 1, 1))
        plate(p, lplate(.03, .016, .007, .0012), Mf, rw=.0012)
        Ms2 = Mz @ T(xe, ky - kh / 2 + .002, ze) @ R(sx * PI / 2, 'Y') @ Matrix.Diagonal((sx, 1, 1, 1))
        plate(p, lplate(.03, .016, .007, .0012), Ms2, rw=.0012)
        for (q, r_) in ((.0035, .0035), (.015, .0035), (.026, .0035), (.0035, .012)):
            nail(p, Mf @ T(q, r_, .0013), .0009); nail(p, Ms2 @ T(q, r_, .0013), .0009)
    p.sez('trave perimetrale')
    Lr = 2 * xr + .05
    p.box(Lr, .03, .07, 0, ytop + .006, 0, 'MAIN', M=Mz, grain=0, bev=.004); p.box(Lr + .02, .014, .05, 0, ytop + .028, 0, 'MAIN', M=Mz, grain=0, bev=.003)
    med = [(.0001, .0045), (.006, .0045), (.009, .003), (.013, .003), (.016, .0052), (.021, .0052), (.023, .003), (.023, 0)]
    for sx in (-1, 1):
        p.prism([(-.045, -.016), (.045, -.016), (.05, .0), (.03, .034), (.012, .05), (0, .062), (-.012, .05), (-.03, .034), (-.05, .0)], sx * (Lr / 2 + .004) - .007, sx * (Lr / 2 + .004) + .007,
                'MAIN', M=Mz @ T(0, ytop + .004, 0), gdir=(0, 1))
        p.lathe(med, 0, 0, 0, 'BRASS', seg=24, M=Mz @ T(sx * (Lr / 2 + .011), ytop + .018, 0) @ R(-sx * PI / 2, 'Z'))
    p.sez('colmo')
    geom = p.bm.verts[:] + p.bm.edges[:] + p.bm.faces[:]
    bmesh.ops.bisect_plane(p.bm, geom=geom, dist=1e-5, plane_co=(0, 0, -.398), plane_no=(0, 0, -1), clear_outer=True)
    p.export()

# ======================= piano (sobrio) =======================
def piano_d(fshape):
    Wd = FR[fshape][0]; p = PieceT('tetto_piano_%s' % fshape)
    M = T(0, .04, ZC + .03) @ R(.07, 'X')
    p.box(Wd + .28, .03, D + .26, 0, 0, 0, 'ROOF', M=M, bev=.004, grain=2)
    # gronda a strati: due lamine sottili sotto il bordo davanti, appena rientrate
    for i, (rz, hh) in enumerate(((.003, .006), (.0065, .005))):
        yy = -.015 - hh / 2 - i * .0055 + .0004
        p.box(Wd + .28 - 2 * rz, hh, .02, 0, yy, (D + .26) / 2 - rz - .01, 'ROOF', M=M, bev=.0012, grain=0)
    p.box(Wd + .3, .012, .02, 0, -.005, (D + .26) / 2 + .008, 'MAIN', M=M, grain=0, bev=.002)
    for sx in (-1, 1): p.box(.014, .034, D + .27, sx * (Wd + .28 + .014) / 2, 0, .002, 'MAIN', M=M, grain=2, bev=.002)
    p.sez('copertura e bordi')
    p.planks(Wd + .14, .03, D + .04, 0, .012, ZC, 'MAIN', L=0, A=2, n=3)
    for i in range(7):
        x = (i / 6 - .5) * (Wd + .1)
        p.box(.014, .02, D + .2, x, -.024, 0, 'MAIN', M=M, bev=.002)
        manica(p, M @ T(x, -.024, (D + .2) / 2), .014, .02, r=.001)
    p.sez('tavolato e travetti')
    # chiodi discreti sul bordo davanti in corrispondenza dei travetti; piastre a L sugli angoli davanti
    for i in range(7):
        nail(p, M @ F((i / 6 - .5) * (Wd + .1), -.005, (D + .26) / 2 + .018, 'z', 1), .001)
    for sx in (-1, 1):
        xe = sx * (Wd + .3) / 2; ze = (D + .26) / 2 + .018
        Mf = M @ T(xe, -.011, ze) @ Matrix.Diagonal((-sx, 1, 1, 1)); plate(p, lplate(.026, .012, .0065, .001), Mf, rw=.001)
        for (q, r_) in ((.0032, .0032), (.02, .0032)): nail(p, Mf @ T(q, r_, .0012), .0008)
    p.sez('ferramenta discreta')
    bvh = BVHTree.FromBMesh(p.bm); zs = lin(ZC - (D + .04) / 2 + .004, ZC + (D + .04) / 2 - .004, 13)
    for sx in (-1, 1):
        xc = sx * ((Wd + .14) / 2 - .008)
        topz = [min(intradosso(bvh, xc + dx, z, ymin=.028) or 9 for dx in (-.006, .006)) + .003 for z in zs]
        # fianco chiuso: la tavola scende dentro il tavolato (le fughe di 1,3 mm fra le tavole, viste di taglio, lasciavano un filo di luce)
        p.prism([(zs[0] - ZC, .001), (zs[-1] - ZC, .001)] + [(z - ZC, y) for z, y in zip(zs[::-1], topz[::-1])], xc - .006, xc + .006, 'MAIN', M=T(0, 0, ZC), gdir=(1, 0))
    p.export()

# ======================= tutto =======================
STILI = ('shinmei', 'nagare', 'kirizuma', 'kayabuki', 'kasuga', 'piano', 'irimoya', 'taisha')
def fa(rs, sh):
    nome = 'tetto_%s_%s' % (rs, sh)
    if FILTRO_T and not any(f in nome for f in FILTRO_T): return
    t1 = time.time()
    if rs == 'kayabuki': roof_kaya_d(sh)
    elif rs == 'irimoya': irimoya_d(sh)
    elif rs == 'piano': piano_d(sh)
    else: roof_d(rs, sh)
    print('   (%.0f s)' % (time.time() - t1), flush=True)
def main_tetti():
    # tutti i tetti (o quelli del filtro); chiamata anche dal generatore delle facciate (modo «tetti») se esegue questo file
    os.makedirs(OUT, exist_ok=True); t0 = time.time()
    for rs in STILI:
        for sh in FR: fa(rs, sh)
    print('tetti: %.0f s' % (time.time() - t0))
if _STANDALONE:
    main_tetti()
    fl = [f for f in os.listdir(OUT) if f.endswith('.glb')]
    G['fl'] = fl; G['ONLY'] = 'tetto_'; G['controlla'](OUT)
