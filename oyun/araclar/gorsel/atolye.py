"""Blender ile gerçekçi görsel üretiminin ortak parçaları: malzemeler, şekiller, ışık ve kamera.

Koordinatlar oyundaki gibidir: x ekranda sağ-aşağı, y sol-aşağı, z yukarı; 1 birim = 1 kare.
"""
import bpy, math, random
from mathutils import Vector, Matrix

PX = 64 / math.sqrt(2)  # 1x ölçekte bir birimin piksel karşılığı
MATS = {}
R = random.Random(1)


def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(); G.clear(); R.seed(seed)


# ---------------------------------------------------------------- malzemeler
def rgb(h, k=1.0):
    h = h.lstrip('#')
    f = lambda c: (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(min(1, f(int(h[i:i + 2], 16) / 255) * k) for i in (0, 2, 4)) + (1,)


class N:
    """Düğüm ağacını kısa yazmak için küçük sarmalayıcı."""
    def __init__(s, m): s.t = m.node_tree; s.n = s.t.nodes; s.l = s.t.links
    def add(s, kind, _in=None, **kw):
        n = s.n.new('ShaderNode' + kind)
        for k, v in kw.items(): setattr(n, k, v)
        for k, v in (_in or {}).items():
            if isinstance(v, bpy.types.NodeSocket): s.l.new(v, n.inputs[k])
            else: n.inputs[k].default_value = v
        return n
    def mix(s, f, a, b, mode='MIX'):
        n = s.n.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.l.new(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[2]
    def math(s, op, a, b=0.0, clamp=False):
        return s.add('Math', {0: a, 1: b}, operation=op, use_clamp=clamp).outputs[0]
    def ramp(s, f, lo, hi):
        return s.add('MapRange', {'Value': f, 'From Min': lo, 'From Max': hi}).outputs[0]


def canli(h):
    """Yaprak rengi: üst üste binen yapraklar kararttığı için açılır."""
    return '#' + ''.join('%02x' % min(255, int(int(h[i:i + 2], 16) * 1.14 + 8)) for i in (1, 3, 5))


def mat(kind, col='#888888', **o):
    key = kind + col + repr(sorted(o.items()))
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(key[:60]); col = canli(col) if kind == 'leaf' else col; m.use_nodes = True; MATS[key] = m
    n = N(m); p = n.n['Principled BSDF']; c = rgb(col)
    pos = n.add('NewGeometry').outputs['Position']
    def noise(scale, detail=6, rough=0.6, vec=pos, dist=0.0):
        return n.add('TexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}).outputs[0]
    def bump(h, strength, dist=0.02, prev=None):
        i = {'Height': h, 'Strength': strength, 'Distance': dist}
        if prev: i['Normal'] = prev
        return n.add('Bump', i).outputs[0]
    def out(color, rough=0.8, normal=None, metal=0.0, spec=0.3):
        for k, v in (('Base Color', color), ('Roughness', rough), ('Metallic', metal), ('Specular IOR Level', spec), ('Normal', normal)):
            if v is None: continue
            if isinstance(v, bpy.types.NodeSocket): n.l.new(v, p.inputs[k])
            else: p.inputs[k].default_value = v
    # Duvar koordinatı: (x + y, z). Eksenlere paralel bütün duvarlarda düzgün döşenir.
    sx = n.add('SeparateXYZ', {0: pos})
    wall = n.add('CombineXYZ', {0: n.math('SUBTRACT', sx.outputs[0], sx.outputs[1]), 1: sx.outputs[2]}).outputs[0]
    flat = n.add('CombineXYZ', {0: sx.outputs[0], 1: sx.outputs[1]}).outputs[0]
    dark = lambda k: rgb(col, k)
    ao = n.add('AmbientOcclusion', {'Distance': o.get('ao', 0.18)}, samples=6).outputs[1]
    def grime(color, amount=0.55):
        """Köşelerde kir, yere yakın kısımda koyulaşma."""
        k = n.math('MULTIPLY', n.ramp(ao, 0.95, 0.35), amount, True)
        low = n.math('MULTIPLY', n.ramp(n.math('ADD', sx.outputs[2], n.math('MULTIPLY', noise(5), 0.15)), 0.22, 0.05), amount * 0.6, True)
        color = n.mix(k, color, n.mix(1, color, (0.32, 0.27, 0.22, 1), 'MULTIPLY'))
        return n.mix(low, color, n.mix(1, color, (0.45, 0.38, 0.3, 1), 'MULTIPLY'))

    if kind in ('brick', 'block', 'ashlar', 'tilewall'):
        bw, bh, mo = {'brick': (0.085, 0.032, 0.0035), 'block': (0.24, 0.115, 0.008), 'ashlar': (0.34, 0.17, 0.004), 'tilewall': (0.3, 0.2, 0.004)}[kind]
        s = o.get('s', 1); warp = n.add('VectorMath', {0: wall, 1: n.add('VectorMath', {0: n.add('TexNoise', {'Vector': pos, 'Scale': 14}).outputs[1], 3: 0.012 if kind == 'block' else 0.002}, operation='SCALE').outputs[0]}, operation='ADD').outputs[0]
        t = n.add('TexBrick', {'Vector': warp, 'Color1': dark(1.18), 'Color2': dark(0.72), 'Mortar': rgb(o.get('mortar', '#9b9184')), 'Scale': 1.0, 'Mortar Size': mo * s, 'Mortar Smooth': 0.25, 'Bias': -0.1, 'Brick Width': bw * s, 'Row Height': bh * s})
        color = n.mix(n.math('MULTIPLY', noise(4), 0.5), t.outputs[0], n.mix(1, t.outputs[0], (0.55, 0.5, 0.45, 1), 'MULTIPLY'))
        h = n.math('SUBTRACT', n.math('MULTIPLY', noise(45), 0.35), t.outputs[1])
        out(grime(color), 0.85, bump(h, 0.9, 0.012 if kind == 'brick' else 0.02))
    elif kind in ('plaster', 'mud', 'concrete'):
        big, fine = noise(2.2, 8, 0.65), noise(38, 5)
        amt = {'plaster': 0.35, 'mud': 0.55, 'concrete': 0.3}[kind]
        streak = noise(1, 6, 0.6, n.add('Mapping', {0: pos, 3: (9, 9, 0.7)}).outputs[0])
        color = n.mix(n.math('MULTIPLY', n.ramp(big, 0.35, 0.7), amt), dark(1.05), dark(0.62))
        color = n.mix(n.math('MULTIPLY', n.ramp(streak, 0.55, 0.8), 0.35), color, dark(0.5))
        h = n.math('ADD', n.math('MULTIPLY', big, 1.5 if kind == 'mud' else 0.5), n.math('MULTIPLY', fine, 0.5))
        out(grime(color, 0.6), 0.9, bump(h, 0.7 if kind == 'mud' else 0.3, 0.03))
    elif kind in ('wood', 'planks', 'vplanks'):
        horiz = kind != 'vplanks'
        g = n.add('Mapping', {0: pos, 3: (3, 3, 45) if horiz else (45, 45, 2)}).outputs[0]
        grain = noise(1.0, 8, 0.7, g, 0.6); color = n.mix(n.ramp(grain, 0.3, 0.72), dark(0.45), dark(1.25)); h = grain
        if kind != 'wood':
            v = wall if horiz else n.add('CombineXYZ', {0: sx.outputs[2], 1: n.math('SUBTRACT', sx.outputs[0], sx.outputs[1])}).outputs[0]
            t = n.add('TexBrick', {'Vector': v, 'Color1': (1, 1, 1, 1), 'Color2': (0.55, 0.55, 0.55, 1), 'Mortar': (0.05, 0.04, 0.03, 1), 'Scale': 1, 'Mortar Size': 0.003, 'Brick Width': 0.6, 'Row Height': o.get('row', 0.06)})
            color = n.mix(1, color, t.outputs[0], 'MULTIPLY'); h = n.math('SUBTRACT', n.math('MULTIPLY', grain, 0.4), t.outputs[1])
        out(grime(color, 0.5), 0.75, bump(h, 0.6, 0.012))
    elif kind in ('tile', 'leaf', 'straw', 'thatch', 'slate', 'cloth', 'hide', 'soil', 'rock', 'bone'):
        rnd = n.add('NewGeometry').outputs['Random Per Island']
        var = {'tile': 0.6, 'slate': 0.5, 'leaf': 0.75, 'straw': 0.55, 'thatch': 0.6}.get(kind, 0)
        color = n.mix(n.math('MULTIPLY', rnd, var), dark(1.15), dark(0.45)) if var else dark(1)
        nz = noise({'rock': 6, 'soil': 9, 'hide': 5, 'cloth': 60}.get(kind, 25), 9, 0.65)
        color = n.mix(n.math('MULTIPLY', n.ramp(nz, 0.35, 0.72), {'rock': 0.75, 'soil': 0.7, 'hide': 0.6}.get(kind, 0.35)), color, n.mix(1, color, (0.45, 0.4, 0.36, 1), 'MULTIPLY'))
        if kind == 'rock': color = n.mix(n.math('MULTIPLY', n.ramp(noise(2.5), 0.55, 0.75), o.get('moss', 0.25)), color, (0.09, 0.12, 0.03, 1))
        st = {'rock': (1.0, 0.06), 'soil': (1.0, 0.04), 'hide': (0.6, 0.03), 'cloth': (0.25, 0.004), 'bone': (0.4, 0.01)}.get(kind, (0.35, 0.01))
        if kind == 'leaf':
            p.inputs['Subsurface Weight'].default_value = 0.0
            tr = n.add('BsdfTranslucent', {'Color': color}); mixs = n.add('MixShader', {0: 0.45, 1: p.outputs[0], 2: tr.outputs[0]})
            n.l.new(mixs.outputs[0], n.n['Material Output'].inputs[0])
        out(color if kind in ('leaf', 'straw') else grime(color, 0.45), {'leaf': 0.6, 'slate': 0.55, 'cloth': 0.95}.get(kind, 0.88), bump(nz, *st), spec=0.2)
        if kind == 'cloth': p.inputs['Sheen Weight'].default_value = 0.25
    elif kind == 'coat':  # kısa tüylü hayvan derisi
        nz = noise(o.get('n', 9), 7, .6); hair = noise(70, 3, .6, n.add('Mapping', {0: pos, 3: (.35, 1, 1)}).outputs[0])
        out(grime(n.mix(n.math('MULTIPLY', n.ramp(nz, .38, .7), .5), dark(1.1), dark(.6)), .4), .62, bump(hair, .12, .006), spec=.3); p.inputs['Sheen Weight'].default_value = .2
    elif kind == 'camo':
        a, b = n.ramp(noise(7, 3, .5), .49, .51), n.ramp(noise(8.3, 3, .5, n.add('Mapping', {0: pos, 1: (4, 7, 2)}).outputs[0]), .54, .56)
        color = n.mix(b, n.mix(a, dark(1.15), dark(.5)), rgb('#6e6547')); out(grime(color, .4), .92, bump(noise(120), .2, .002))
    elif kind == 'mail':  # örme zırh
        w = n.add('TexVoronoi', {'Vector': pos, 'Scale': 95.0}, feature='F1').outputs[0]
        out(n.mix(n.ramp(w, .2, .75), dark(1.1), dark(.18)), .38, bump(w, .9, .004), .9, .5)
    elif kind == 'thread':
        out(c, 0.8)
    elif kind == 'metal':
        nz = noise(7, 8, 0.7); wear = n.ramp(nz, 0.45, 0.72)
        rust = o.get('rust', 0.0)
        color = n.mix(n.math('MULTIPLY', wear, 0.35), c, dark(0.45))
        if rust: color = n.mix(n.math('MULTIPLY', n.ramp(noise(5, 9, 0.75), 0.5, 0.62), rust), color, (0.17, 0.055, 0.018, 1))
        out(grime(color, 0.35), n.ramp(nz, -0.6, 1.6) if not o.get('polish') else 0.16, bump(noise(60), 0.08, 0.005), o.get('metal', 1.0) * (1 - 0.4 * rust), 0.5)
    elif kind == 'paint':
        nz = noise(6, 8, 0.7); color = n.mix(n.math('MULTIPLY', n.ramp(nz, 0.52, 0.75), o.get('wear', 0.35)), c, dark(0.4))
        out(grime(color, 0.45), o.get('rough', 0.45), bump(noise(80), 0.05, 0.004), 0.0, 0.5)
        p.inputs['Coat Weight'].default_value = o.get('coat', 0.15)
    elif kind == 'panel':  # uzay modülleri: birleşim çizgili levha
        t = n.add('TexBrick', {'Vector': wall, 'Color1': (1, 1, 1, 1), 'Color2': (0.86, 0.87, 0.9, 1), 'Mortar': (0.2, 0.21, 0.24, 1), 'Scale': 1, 'Mortar Size': 0.0035, 'Brick Width': o.get('w', 0.26), 'Row Height': o.get('h', 0.15), 'Mortar Smooth': 0.1})
        out(grime(n.mix(1, c, t.outputs[0], 'MULTIPLY'), 0.35), 0.38, bump(n.math('SUBTRACT', 1.0, t.outputs[1]), 0.5, 0.008), o.get('metal', 0.15), 0.5)
    elif kind == 'glass':
        # Pencere camı: koyu, yansıtıcı; bazıları içeriden aydınlık
        cell = n.add('TexWhiteNoise', {0: n.add('VectorMath', {0: pos, 1: (o.get('cell', .11),) * 3}, operation='SNAP').outputs[0]}, noise_dimensions='3D').outputs[0]
        refl = noise(1.6, 3)
        out(n.mix(n.ramp(refl, 0.35, 0.65), c, rgb(o.get('sky', '#9fc3d8'), 0.75)), 0.07, None, 0.55, 0.8)
        lit = o.get('lit', 0.0)
        if lit:
            p.inputs['Emission Color'].default_value = rgb(o.get('glow', '#ffc36b')); n.l.new(n.math('MULTIPLY', n.math('LESS_THAN', cell, lit), o.get('power', 1.6)), p.inputs['Emission Strength'])
    elif kind == 'clear':
        out(c, 0.04, None, 0.0, 0.6); p.inputs['Transmission Weight'].default_value = 0.0; p.inputs['Alpha'].default_value = o.get('a', 0.28)
        fr = n.add('Fresnel', {0: 1.45}).outputs[0]; n.l.new(n.math('ADD', n.math('MULTIPLY', fr, 1.4), o.get('a', 0.22), True), p.inputs['Alpha'])
    elif kind == 'glow':
        p.inputs['Base Color'].default_value = c; p.inputs['Emission Color'].default_value = c; p.inputs['Emission Strength'].default_value = o.get('p', 4)
    elif kind == 'water':
        out(rgb(col), 0.05, bump(noise(12), 0.3, 0.02), 0.0, 0.7)
    elif kind == 'gem':  # ışıklı kristal
        lw = n.add('LayerWeight', {0: 0.35}).outputs[1]
        out(n.mix(lw, dark(0.5), dark(1.3)), 0.08, None, 0.35, 0.9); p.inputs['Emission Color'].default_value = c; p.inputs['Emission Strength'].default_value = o.get('p', 0.5); p.inputs['Coat Weight'].default_value = 1
    return m


# ---------------------------------------------------------------- şekiller
G = {}
FR = [None]  # etkin yerel çerçeve (4x4); şekiller buna göre taşınır


class cerceve:
    """with cerceve(M): içeride çizilen şekiller M ile dönüştürülür."""
    def __init__(s, M): s.M = M
    def __enter__(s): s.o = FR[0]; FR[0] = s.M if s.o is None else s.o @ s.M
    def __exit__(s, *a): FR[0] = s.o


def put(m, verts, faces, bevel=0.0, smooth=False):
    if FR[0] is not None: verts = [tuple(FR[0] @ Vector(v)) for v in verts]
    g = G.setdefault((m.name, bevel, smooth), (m, [], []))
    k = len(g[1]); g[1].extend(verts); g[2].extend([tuple(i + k for i in f) for f in faces])


def flush():
    """Biriken şekilleri Blender nesnelerine çevirir."""
    import bmesh
    objs = []
    for (name, bevel, smooth), (m, v, f) in G.items():
        me = bpy.data.meshes.new(name); me.from_pydata([(a, -b, c) for a, b, c in v], [], f)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); me.materials.append(m)
        if smooth:
            me.shade_smooth()
            if smooth == 'auto': me.set_sharp_from_angle(angle=0.7)
        if bevel:
            b = ob.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = 0.7; b.use_clamp_overlap = True
        objs.append(ob)
    G.clear(); return objs


BOX = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def box(m, x, y, z, w, d, h, bev=0.006):
    put(m, [(x + i * w, y + j * d, z + k * h) for i in (0, 1) for j in (0, 1) for k in (0, 1)], BOX, bev)


def obox(m, c, size, rot, bev=0.004):
    """Döndürülmüş kutu; rot Euler (derece)."""
    M = Matrix.Rotation(math.radians(rot[2]), 3, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 3, 'Y') @ Matrix.Rotation(math.radians(rot[0]), 3, 'X')
    put(m, [tuple(Vector(c) + M @ Vector(((i - .5) * size[0], (j - .5) * size[1], (k - .5) * size[2]))) for i in (0, 1) for j in (0, 1) for k in (0, 1)], BOX, bev)


def prism(m, pts, z, h, bev=0.004):
    n = len(pts)
    put(m, [(x, y, z) for x, y in pts] + [(x, y, z + h) for x, y in pts], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], bev)


def lathe(m, x, y, prof, seg=32, smooth=True, squash=1.0, wob=0.0):
    """prof: [(yarıçap, z), ...] aşağıdan yukarı."""
    v, f = [], []
    for r, z in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg; q = r * (1 + wob * math.sin(i * 2.3 + z * 9) * 0.5 + wob * math.sin(i * 5.1) * 0.5)
            v.append((x + math.cos(a) * q, y + math.sin(a) * q * squash, z))
    for j in range(len(prof) - 1):
        for i in range(seg):
            f.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
    f.append(tuple(range(seg))[::-1]); f.append(tuple(range((len(prof) - 1) * seg, len(prof) * seg)))
    put(m, v, f, 0.0, False if not smooth else 'auto')


def cyl(m, x, y, z, r, h, r2=None, seg=28, smooth=True): lathe(m, x, y, [(r, z), (r if r2 is None else r2, z + h)], seg, smooth)


def tube(m, a, b, r, r2=None, seg=10):
    a, b = Vector(a), Vector(b); d = b - a
    if d.length < 1e-6: return
    q = d.to_track_quat('Z', 'Y'); r2 = r if r2 is None else r2
    v = [tuple(a + q @ Vector((math.cos(t) * r, math.sin(t) * r, 0))) for t in [2 * math.pi * i / seg for i in range(seg)]] + [tuple(b + q @ Vector((math.cos(t) * r2, math.sin(t) * r2, 0))) for t in [2 * math.pi * i / seg for i in range(seg)]]
    put(m, v, [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))], 0.0, 'auto')


def path(m, pts, r):
    for a, b in zip(pts, pts[1:]): tube(m, a, b, r)


def torus(m, c, r, t, tilt=(0, 0), seg=64, sides=10, arc=1.0, flat=1.0):
    M = Matrix.Rotation(tilt[0], 3, 'X') @ Matrix.Rotation(tilt[1], 3, 'Y'); v, f = [], []; k = int(seg * arc)
    for i in range(k + (arc < 1)):
        a = 2 * math.pi * i / seg
        for j in range(sides):
            b = 2 * math.pi * j / sides; q = r + math.cos(b) * t
            v.append(tuple(Vector(c) + M @ Vector((math.cos(a) * q, math.sin(a) * q, math.sin(b) * t * flat))))
    n = len(v) // sides
    for i in range(k):
        for j in range(sides): f.append((i * sides + j, i * sides + (j + 1) % sides, ((i + 1) % n) * sides + (j + 1) % sides, ((i + 1) % n) * sides + j))
    put(m, v, f, 0.0, True)


_ico = {}


def ico(sub):
    if sub not in _ico:
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); bm.verts.index_update()
        _ico[sub] = ([v.co.copy() for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]); bm.free()
    return _ico[sub]


def ball(m, x, y, z, r, sub=3, scale=(1, 1, 1), rough=0.0, smooth=True, seed=0):
    from mathutils import noise
    vs, f = ico(sub); o = Vector((seed * 7.3, seed * 3.1, seed * 1.7))
    put(m, [(x + v.x * r * scale[0] * k, y + v.y * r * scale[1] * k, z + v.z * r * scale[2] * k) for v in vs for k in [1 + rough * (noise.noise(v * 1.7 + o) + 0.5 * noise.noise(v * 4 + o))]], f, 0.0, smooth)


def rock(m, x, y, z, r, seed=None, flat=0.75):
    from mathutils import noise
    vs, f = ico(4); seed = R.random() * 99 if seed is None else seed; o = Vector((seed, seed * 2, -seed)); out = []
    for v in vs:
        c = noise.cell_vector(v * 1.3 + o); k = 0.82 + 0.35 * noise.noise(v * 1.2 + o) + 0.14 * noise.noise(v * 3.5 + o) + 0.06 * noise.noise(v * 9 + o) + 0.1 * abs(c.x)
        out.append((x + v.x * r * k, y + v.y * r * k, max(z - r * 0.1, z + v.z * r * k * flat)))
    put(m, out, f, 0.0, False)


def dome(m, x, y, z, r, h=None, seg=40, rows=12, smooth=True):
    h = r if h is None else h
    lathe(m, x, y, [(r * math.cos(a), z + h * math.sin(a)) for a in [i / rows * math.pi / 2 * 0.995 for i in range(rows + 1)]], seg, smooth)


# ---- Duvar yüzeyi yardımcıları. side 'y': sol yüz, 'x': sağ yüz
def fbox(m, side, x, y, w, d, u, z, uw, h, out, dep=0.02, bev=0.003):
    if side == 'y': box(m, x + u, y + d + out - dep, z, uw, dep, h, bev)
    else: box(m, x + w + out - dep, y + u, z, dep, uw, h, bev)


def window(side, x, y, w, d, u, z, uw, h, frame, glass, sill=None, bars=1, arch=False, shutters=None):
    fbox(glass, side, x, y, w, d, u, z, uw, h, 0.004, 0.01, 0)
    t = min(0.022, uw * 0.13)
    for (a, b, c_, e) in ((u - t, z - t, t, h + 2 * t), (u + uw, z - t, t, h + 2 * t), (u, z + h, uw, t), (u, z - t, uw, t)): fbox(frame, side, x, y, w, d, a, b, c_, e, 0.02, 0.03)
    for i in range(bars): fbox(frame, side, x, y, w, d, u + uw * (i + 1) / (bars + 1) - 0.004, z, 0.008, h, 0.012, 0.012, 0)
    if bars: fbox(frame, side, x, y, w, d, u, z + h * 0.55, uw, 0.008, 0.012, 0.012, 0)
    if sill: fbox(sill, side, x, y, w, d, u - 0.03, z - t - 0.02, uw + 0.06, 0.022, 0.045, 0.06)
    if arch:
        n = 8; cx = u + uw / 2
        for i in range(n):
            a, b = math.pi * i / n, math.pi * (i + 1) / n; rr = uw / 2
            p0 = (cx + math.cos(a) * (rr + t), z + h + math.sin(a) * (rr + t)); p1 = (cx + math.cos(b) * (rr + t), z + h + math.sin(b) * (rr + t))
            pt = (lambda q, o: (x + q[0], y + d + o, q[1])) if side == 'y' else (lambda q, o: (x + w + o, y + q[0], q[1]))
            tube(frame, pt(p0, 0.008), pt(p1, 0.008), t * 0.8, seg=6)
            put(glass, [pt((cx, z + h), 0.005), pt((cx + math.cos(a) * rr, z + h + math.sin(a) * rr), 0.005), pt((cx + math.cos(b) * rr, z + h + math.sin(b) * rr), 0.005)], [(0, 1, 2)])
    if shutters:
        for s in (-1, 1): fbox(shutters, side, x, y, w, d, u - uw * 0.52 - t if s < 0 else u + uw + t, z, uw * 0.5, h, 0.022, 0.02)


def windows(x, y, z, w, d, h, nx, nz, uw, uh, frame, glass, skip=None, **k):
    for side, L in (('y', w), ('x', d)):
        n = max(1, round(nx * L))
        for i in range(n):
            for j in range(nz):
                if skip and skip(side, i, j, n): continue
                window(side, x, y, w, d, L * (i + 0.5) / n - uw / 2, z + h * (j + 0.5) / nz - uh / 2, uw, uh, frame, glass, **k)


def door(x, y, w, d, u, uw, h, wood, frame, z=0.0, side='y', arch=False):
    fbox(wood, side, x, y, w, d, u, z, uw, h, 0.012, 0.03, 0.002)
    for a, b, c_, e in ((u - 0.025, z, 0.025, h + 0.025), (u + uw, z, 0.025, h + 0.025), (u, z + h, uw, 0.03)): fbox(frame, side, x, y, w, d, a, b, c_, e, 0.03, 0.05)


# ---- Çatılar: gerçek tek tek kiremit
def slope_tiles(m, a, b, c_, d_, tw, th, kind='tile'):
    """a-b saçak, d_-c_ mahya (dörtgen). Saçaktan mahyaya sıra sıra kiremit."""
    a, b, c_, d_ = map(Vector, (a, b, c_, d_)); up = ((d_ + c_) - (a + b)) / 2; L = up.length; rows = max(2, int(L / th)); nrm = (b - a).cross(up).normalized()
    if nrm.z < 0: nrm = -nrm
    v, f = [], []
    for r in range(rows):
        p, q = r / rows, min(1.06, (r + 1.35) / rows); l0, r0, l1, r1 = a.lerp(d_, p), b.lerp(c_, p), a.lerp(d_, min(1, q)), b.lerp(c_, min(1, q)); n = max(1, round((r0 - l0).length / tw)); off = 0.5 * (r % 2) if kind != 'round' else 0
        for i in range(n + (off > 0)):
            s, e = max(0, (i - off) / n), min(1, (i + 1 - off) / n)
            if e - s < 0.2 / n: continue
            j = (R.random() - .5) * 0.006; g = 0.06 / n
            P = [l0.lerp(r0, s + g), l0.lerp(r0, e - g), l1.lerp(r1, e - g), l1.lerp(r1, s + g)]
            hi, lo = nrm * (0.022 + j), nrm * 0.004; k = len(v)
            if kind == 'round':
                seg = 4
                for A, B, o in ((P[0], P[1], hi * 1.0), (P[3], P[2], lo)):
                    for t in range(seg + 1): v.append(tuple(A.lerp(B, t / seg) + o + nrm * math.sin(math.pi * t / seg) * tw * 0.36))
                f += [(k + t, k + t + 1, k + seg + 2 + t, k + seg + 1 + t) for t in range(seg)]; f.append(tuple(range(k, k + seg + 1)))
            else:
                v += [tuple(P[0] + hi), tuple(P[1] + hi), tuple(P[2] + lo), tuple(P[3] + lo), tuple(P[0]), tuple(P[1])]
                f += [(k, k + 1, k + 2, k + 3), (k + 4, k + 5, k + 1, k)]
    put(m, v, f)
    put(m, [tuple(x - nrm * 0.004) for x in (a, b, c_, d_)] + [tuple(x - nrm * 0.03) for x in (a, b, c_, d_)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])


def gable(m, x, y, z, w, d, h, wall, trim, ov=0.07, tw=0.05, th=0.055, kind='tile'):
    """Mahyası x boyunca uzanan beşik çatı."""
    X, Y, my, o = x + w, y + d, y + d / 2, ov * h / (d / 2)
    slope_tiles(m, (x - ov, Y + ov, z - o), (X + ov, Y + ov, z - o), (X + ov, my, z + h), (x - ov, my, z + h), tw, th, kind)
    slope_tiles(m, (x - ov, y - ov, z - o), (X + ov, y - ov, z - o), (X + ov, my, z + h), (x - ov, my, z + h), tw, th, kind)
    put(wall, [(X, y, z), (X, Y, z), (X, my, z + h - 0.02), (X - 0.05, y, z), (X - 0.05, Y, z), (X - 0.05, my, z + h - 0.02)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)])
    for s in (y - ov, Y + ov): tube(trim, (X + ov - 0.01, s, z - o - 0.012), (X + ov - 0.01, my, z + h - 0.012), 0.016, seg=6)
    tube(m, (x - ov, my, z + h + 0.008), (X + ov, my, z + h + 0.008), 0.024, seg=8)


def hip(m, x, y, z, w, d, h, ov=0.08, tw=0.05, th=0.055, kind='round'):
    x, y, w, d = x - ov, y - ov, w + 2 * ov, d + 2 * ov; X, Y = x + w, y + d; i = min(w, d) / 2 * 0.98
    A, B = ((x + i, y + d / 2, z + h), (X - i, y + d / 2, z + h)) if w >= d else ((x + w / 2, y + i, z + h), (x + w / 2, Y - i, z + h))
    c = [(x, y, z), (X, y, z), (X, Y, z), (x, Y, z)]
    if w >= d: q = [(c[0], c[1], B, A), (c[1], c[2], B, B), (c[3], c[2], B, A), (c[0], c[3], A, A)]
    else: q = [(c[0], c[1], A, A), (c[1], c[2], B, A), (c[3], c[2], B, B), (c[0], c[3], B, A)]
    for s in q: slope_tiles(m, *s, tw, th, kind)
    for p, r in ((c[0], A), (c[2], B), (c[1], B if w >= d else A), (c[3], A if w >= d else B), (A, B)): tube(m, p, r, 0.02, seg=8)


def conical(m, x, y, z, r, h, th=0.055):
    rows = max(4, int(math.hypot(r, h) / th))
    for j in range(rows):
        p, q = j / rows, min(1, (j + 1.3) / rows); r0, r1 = r * (1 - p), r * (1 - q); n = max(5, int(2 * math.pi * r0 / 0.055)); v, f = [], []
        for i in range(n):
            a, b = 2 * math.pi * (i + 0.5 * (j % 2) + .05) / n, 2 * math.pi * (i + 0.5 * (j % 2) + .95) / n; k = len(v); e = 0.014 + R.random() * 0.006
            v += [(x + math.cos(a) * (r0 + e), y + math.sin(a) * (r0 + e), z + h * p + 0.006), (x + math.cos(b) * (r0 + e), y + math.sin(b) * (r0 + e), z + h * p + 0.006), (x + math.cos(b) * r1, y + math.sin(b) * r1, z + h * q), (x + math.cos(a) * r1, y + math.sin(a) * r1, z + h * q)]; f.append((k, k + 1, k + 2, k + 3))
        put(m, v, f)
    cyl(m, x, y, z, r * 0.99, h * 0.97, 0.004)


# ---- Bitki ve küçük eşya
def scatter(m, pts, size, droop=0.0):
    v, f = [], []
    for p in pts:
        n = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0.4, 1))).normalized(); t = n.orthogonal().normalized(); t = Matrix.Rotation(R.random() * 6.3, 3, n) @ t; b = n.cross(t); s = size * (0.6 + R.random() * 0.8); k = len(v); p = Vector(p)
        v += [tuple(p - t * s), tuple(p - b * s * .5 - n * s * .15), tuple(p + t * s), tuple(p + b * s * .5 - n * s * .15)]; f.append((k, k + 1, k + 2, k + 3))
    put(m, v, f)


def tree(x, y, z=0, s=1.0, leaf='#4f7a2c', kind='oak', fruit=None):
    bark = mat('wood', '#5b4632')
    if kind == 'conifer':
        tube(bark, (x, y, z), (x, y, z + 0.95 * s), 0.028 * s, 0.006); pts = []
        for i in range(int(2600 * s + 900)):
            t = R.random() ** 0.8; rr = 0.26 * s * (1 - t) * (0.75 + 0.25 * math.sin(t * 40)) * math.sqrt(R.random() * 0.6 + 0.4); a = R.random() * 6.3
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr, z + (0.14 + t * 0.88) * s - rr * 0.25))
        scatter(mat('leaf', leaf), pts, 0.022 * s ** .5); return
    if kind == 'palm':
        p = [(x + 0.05 * s * math.sin(i / 3), y, z + i * 0.1 * s) for i in range(8)]; path(bark, p, 0.022 * s); tx, ty, tz = p[-1]
        for k in range(13):
            a = k * 2.4; q = None
            for i in range(9):
                t = i / 8; n = (tx + math.cos(a) * 0.32 * s * t, ty + math.sin(a) * 0.32 * s * t, tz + (0.14 * math.sin(t * 2.4) - 0.17 * t * t) * s)
                if q: tube(mat('leaf', leaf), q, n, 0.004); scatter(mat('leaf', leaf), [(n[0] + R.gauss(0, .018 * s), n[1] + R.gauss(0, .018 * s), n[2]) for _ in range(10)], 0.03 * s)
                q = n
        return
    top = z + 0.36 * s; tube(bark, (x, y, z), (x + .01, y, top), 0.03 * s, 0.018 * s); blobs = []
    for i in range(7):
        a = i * 2.4 + x; q = (x + math.cos(a) * 0.13 * s * (i > 0), y + math.sin(a) * 0.13 * s * (i > 0), top + (0.12 + 0.1 * R.random() + (0.14 if i == 0 else 0)) * s); tube(bark, (x, y, top - .05 * s), q, 0.012 * s, 0.004); blobs.append((q, (0.12 + 0.05 * R.random()) * s))
    pts = []
    for q, r in blobs:
        for _ in range(int(420 * max(.6, s))):
            d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized() * r * (0.6 + 0.45 * R.random()); pts.append((q[0] + d.x, q[1] + d.y, q[2] + d.z * .85))
        ball(mat('leaf', '#1c2b10'), *q, r * 0.68, 2)
    scatter(mat('leaf', leaf), pts, 0.024 * max(.7, s))
    if fruit:
        for q, r in blobs:
            for _ in range(6):
                d = Vector((R.gauss(.4, 1), R.gauss(.4, 1), R.gauss(0, 1))).normalized() * r; ball(mat('paint', fruit), q[0] + d.x, q[1] + d.y, q[2] + d.z * .8, 0.017 * s, 2)


def blades(m, x, y, w, d, n, h, width=0.006, z=0, lean=0.25):
    v, f = [], []
    for _ in range(n):
        a, b = x + R.random() * w, y + R.random() * d; hh = h * (0.7 + 0.5 * R.random()); t = R.random() * 6.3; dx, dy = math.cos(t) * width, math.sin(t) * width; lx, ly = R.gauss(0, lean) * hh, R.gauss(0, lean) * hh; k = len(v)
        v += [(a - dx, b - dy, z), (a + dx, b + dy, z), (a + dx * .7 + lx * .5, b + dy * .7 + ly * .5, z + hh * .6), (a - dx * .7 + lx * .5, b - dy * .7 + ly * .5, z + hh * .6), (a + lx, b + ly, z + hh)]; f += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    put(m, v, f)


def tufts(x, y, w, d, n=40, col='#6d8038'):
    """Yapının dibinde otlar: zemine oturmuş görünsün."""
    m = mat('leaf', col)
    for _ in range(n):
        s = R.random(); px, py = ((x + R.random() * w, y + d + R.random() * .03) if s < .5 else (x + w + R.random() * .03, y + R.random() * d)); blades(m, px - .02, py - .02, .04, .04, 7, 0.045, 0.003)


def crop(x, y, w, d, col, rows, h=0.2, soil='#5a4029', dens=70):
    """Tarla: sürülmüş toprak ve sıra sıra ekin."""
    box(mat('soil', soil), x, y, 0, w, d, 0.02, 0.008)
    for i in range(rows):
        yy = y + d * (i + 0.5) / rows; tube(mat('soil', soil), (x + .02, yy, 0.008), (x + w - .02, yy, 0.008), d / rows * 0.36, seg=8); blades(mat('straw', col), x + .02, yy - d / rows * .22, w - .04, d / rows * .44, int(dens * w * 6), h, 0.005, 0.03)
        pts = [(x + .02 + R.random() * (w - .04), yy + R.uniform(-.2, .2) * d / rows, 0.03 + h * (.85 + R.random() * .3)) for _ in range(int(dens * w * 3))]; scatter(mat('straw', col), pts, 0.013)


def barrel(x, y, z, r=0.07, h=0.17, col='#7a5230'):
    lathe(mat('vplanks', col, row=0.03), x, y, [(r * .82, z), (r, z + h * .35), (r, z + h * .65), (r * .82, z + h)], 20)
    for t in (.12, .36, .64, .88): torus(mat('metal', '#55504a', rust=.5), (x, y, z + h * t), r * (.82 + .19 * math.sin(math.pi * t)), 0.006, seg=24, sides=6)


def crate(x, y, z, s, col='#8d6a44'):
    box(mat('planks', col, row=0.05), x, y, z, s, s, s * .9, 0.004); w = mat('wood', col); t = s * .13
    for a in (0, s - t):
        box(w, x + a, y + s, z, t, .012, s * .9, .002); box(w, x + s, y + a, z, .012, t, s * .9, .002); box(w, x, y + s, z + (a / s) * s * .9 * .98, s, .012, t, .002); box(w, x + s, y, z + (a / s) * s * .9 * .98, .012, s, t, .002)


def pot(x, y, z, s=1.0, col='#a8623a'):
    lathe(mat('plaster', col), x, y, [(a * s, z + b * s) for a, b in ((.03, 0), (.06, .04), (.075, .09), (.06, .14), (.035, .165), (.045, .185))], 20)


def sack(x, y, z, s=1.0, col='#b39a6b'): ball(mat('cloth', col), x, y, z + .05 * s, .07 * s, 3, (1, .8, .85), .25, seed=x * 9 + y)


def flag(x, y, z, h, col, s=1.0, pole='#4d3a28'):
    tube(mat('wood', pole), (x, y, z), (x, y, z + h), 0.013 * s, 0.009 * s); ball(mat('metal', '#c9a040', polish=1), x, y, z + h + .015, 0.02 * s, 2)
    L, H, n = 0.36 * s, 0.22 * s, 14; v, f = [], []
    for i in range(n + 1):
        t = i / n; wv = math.sin(t * 7.5) * 0.028 * t ** .5 * s; dx, dy = 0.78, -0.62
        for j in (0, 1): v.append((x + dx * L * t + dy * wv, y + dy * L * t - dx * wv + 0, z + h - .02 - j * H - 0.05 * t * t * s))
    f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; put(mat('cloth', col), v, f, 0.0, True)


def fire(x, y, z, s=1.0):
    for i in range(10):
        a = i * 0.63; rock(mat('rock', '#77716a'), x + math.cos(a) * .19 * s, y + math.sin(a) * .19 * s, z, .045 * s)
    for i in range(6):
        a = i * 1.05; tube(mat('wood', '#3b291c'), (x + math.cos(a) * .15 * s, y + math.sin(a) * .15 * s, z + .015), (x - math.cos(a) * .03 * s, y - math.sin(a) * .03 * s, z + .13 * s), .018 * s)
    for i, (r, h, c, p) in enumerate(((.095, .2, '#e23a08', 2), (.075, .3, '#ff6a10', 2.6), (.05, .38, '#ff9a20', 3))):
        lathe(mat('glow', c, p=p), x, y, [(r * s * q, z + .03 + h * s * t) for q, t in ((.6, 0), (1, .2), (.82, .42), (.42, .7), (.06, 1))], 14, True, 1, .35)


def solar(x, y, z, w, d, tilt=.12):
    put(mat('glass', '#0d2350', sky='#2c5fa8'), [(x, y, z + tilt), (x + w, y, z + tilt), (x + w, y + d, z), (x, y + d, z), (x, y, z + tilt - .015), (x + w, y, z + tilt - .015), (x + w, y + d, z - .015), (x, y + d, z - .015)], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (1, 5, 6, 2)])
    al = mat('metal', '#c5ccd2')
    for i in range(5): t = i / 4; tube(al, (x + w * t, y, z + tilt + .002), (x + w * t, y + d, z + .002), .003, seg=5)
    for i in range(4): t = i / 3; tube(al, (x, y + d * t, z + tilt * (1 - t) + .002), (x + w, y + d * t, z + tilt * (1 - t) + .002), .003, seg=5)


def dish(x, y, z, s=1.0, az=0.6):
    w, g = mat('paint', '#e4e7e8'), mat('metal', '#8b949a'); tube(g, (x, y, z), (x, y, z + .22 * s), .025 * s); M = Matrix.Rotation(az, 3, 'Z') @ Matrix.Rotation(0.75, 3, 'Y'); c = Vector((x, y, z + .3 * s)); v, f = [], []; seg = 32
    for j in range(8):
        r = .2 * s * j / 7
        for i in range(seg): a = 2 * math.pi * i / seg; v.append(tuple(c + M @ Vector((math.cos(a) * r, math.sin(a) * r, r * r * 1.7 / s))))
    f = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(7) for i in range(seg)]; put(w, v, f, 0, True)
    tip = c + M @ Vector((0, 0, .2 * s))
    for a in (0, 2.1, 4.2): tube(g, tuple(c + M @ Vector((math.cos(a) * .17 * s, math.sin(a) * .17 * s, .05 * s))), tuple(tip), .005 * s, seg=5)
    ball(g, *tip, .02 * s, 2)


# ---------------------------------------------------------------- ışık, kamera, çekim
def light(night=0.0, shadow=True, sun=4.2, amb=0.75, sky='#a9c6e6', warm='#ffe9cc', angle=5):
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']
    tc = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); rp = t.nodes.new('ShaderNodeValToRGB'); t.links.new(tc.outputs['Generated'], sp.inputs[0]); t.links.new(sp.outputs[2], rp.inputs[0])
    e = rp.color_ramp.elements; e[0].position = 0.0; e[0].color = rgb('#6b6250'); e[1].position = 1; e[1].color = rgb(sky); m = e.new(0.12); m.color = rgb('#e6e2d8'); t.links.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = amb
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun; l.color = rgb(warm)[:3]; l.angle = math.radians(angle); o = bpy.data.objects.new('sun', l); bpy.context.collection.objects.link(o)
    o.rotation_euler = Vector((-0.5, -1.0, 1.55)).to_track_quat('Z', 'Y').to_euler()  # güneş ekranın sol önünde
    if shadow:
        me = bpy.data.meshes.new('zemin'); me.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('zemin', me); bpy.context.collection.objects.link(g); g.is_shadow_catcher = True


def setup(w, h, samples, scale=1):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 4; s.render.film_transparent = True; s.render.resolution_x = int(w * scale); s.render.resolution_y = int(h * scale); s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .25; return s


def iso_camera(w, h, ox, oy):
    """Oyunun izometrik bakışı; (0,0,0) noktası görselde (ox, oy) pikseline düşer (1x)."""
    cam = bpy.data.cameras.new('k'); cam.type = 'ORTHO'; cam.ortho_scale = max(w, h) / PX; o = bpy.data.objects.new('k', cam); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o
    d = Vector((1, -1, math.sqrt(2) * math.tan(math.radians(30)))).normalized(); q = d.to_track_quat('Z', 'Y'); o.rotation_euler = q.to_euler(); right, up = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
    o.location = d * 30 + right * ((w / 2 - ox) / PX) + up * ((oy - h / 2) / PX); cam.clip_end = 100


def shoot(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
