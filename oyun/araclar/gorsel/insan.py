"""MakeHuman'ın CC0 insan modelinden poz verilebilen, giydirilebilen karakterler.

Ölçü metre; eksenler (ileri, sağ, yukarı). MakeHuman'da x=sol, y=yukarı, z=ileri, birim desimetre.
"""
import os, json, math
import numpy as np
from atolye import *
from mathutils import noise as mn

VERI = os.environ.get('MAKEHUMAN', '/home/user/makehumancommunity/makehuman/makehuman/data')
_B = {}


def base():
    if _B: return _B
    v, faces, g = [], {}, ''
    for l in open(f'{VERI}/3dobjs/base.obj'):
        p = l.split()
        if not p: continue
        if p[0] == 'v': v.append([float(x) for x in p[1:4]])
        elif p[0] == 'g': g = p[1]
        elif p[0] == 'f': faces.setdefault(g, []).append([int(x.split('/')[0]) - 1 for x in p[1:]])
    sk = json.load(open(f'{VERI}/rigs/default.mhskel')); w = json.load(open(f'{VERI}/rigs/default_weights.mhw'))['weights']
    order, done = [], set()
    while len(order) < len(sk['bones']):
        for b, d in sk['bones'].items():
            if b not in done and (d['parent'] is None or d['parent'] in done): order.append(b); done.add(b)
    _B.update(v=np.array(v), f=faces, bones=sk['bones'], joints=sk['joints'], order=order, w={b: (np.array([i for i, _ in x], int), np.array([k for _, k in x])) for b, x in w.items()}); return _B


def target(v, name, k):
    if not k: return
    a = np.loadtxt(f'{VERI}/targets/{name}.target', comments='#', ndmin=2)
    if len(a): v[a[:, 0].astype(int)] += a[:, 1:4] * k


C = np.array([[0, 0, .1], [-.1, 0, 0], [0, .1, 0]])  # MakeHuman -> (ileri, sağ, yukarı)
CI = np.linalg.inv(C)
unit = lambda a: a / (np.linalg.norm(a) + 1e-9)


def frame(d, n):
    d = unit(d); n = unit(n - d * np.dot(n, d)); return np.stack([d, n, np.cross(d, n)], 1)


def rot(axis, deg):
    a, t = unit(np.array(axis, float)), math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


class Insan:
    def __init__(s, kadin=False, irk=(1, 0, 0), yas=0.0, kas=.5, kilo=.5, hedef=(), boy=1.0):
        b = base(); v = b['v'].copy(); c = 'female' if kadin else 'male'
        for k, e in zip(irk, ('caucasian', 'asian', 'african')):
            target(v, f'macrodetails/{e}-{c}-young', k * (1 - yas)); target(v, f'macrodetails/{e}-{c}-old', k * yas)
        for a, ka in (('young', 1 - yas), ('old', yas)):
            m, f = ('max', kas * 2 - 1) if kas > .5 else ('min', 1 - kas * 2); w, g = ('max', kilo * 2 - 1) if kilo > .5 else ('min', 1 - kilo * 2)
            target(v, f'macrodetails/universal-{c}-{a}-{m}muscle-averageweight', ka * f * (1 - g)); target(v, f'macrodetails/universal-{c}-{a}-averagemuscle-{w}weight', ka * g * (1 - f)); target(v, f'macrodetails/universal-{c}-{a}-{m}muscle-{w}weight', ka * f * g)
        for n, k in hedef: target(v, n, k)
        s.rest = v; s.b = b; s.kan = b['v']; k = s.kan[:13380]; ust = v[:13380][(k[:, 1] > 7.5) & (np.abs(k[:, 0]) < .8)]; s.kafa = (ust.min(0) + ust.max(0)) / 2; s.kafa_r = (ust.max(0) - ust.min(0)) / 2; s.kadin = kadin; s.J = {k: v[i].mean(0) for k, i in b['joints'].items()}; s.yer = v[b['f']['joint-ground'] and [i for f in b['f']['joint-ground'] for i in f]][:, 1].mean() if 'joint-ground' in b['f'] else v[:13380, 1].min(); s.yer = min(s.yer, v[:13380, 1].min()); s.olcek = boy
        s.poz()

    def jh(s, b): return s.J[s.b['bones'][b]['head']]
    def jt(s, b): return s.J[s.b['bones'][b]['tail']]
    def mh(s, p): p = np.array(p, float) / s.olcek; return CI @ p + np.array([0, s.yer, 0])
    def dunya(s, q): return (C @ (np.asarray(q) - np.array([0, s.yer, 0])).T).T * s.olcek

    def poz(s, el_r=None, el_l=None, ayak_r=(0, .11, 0), ayak_l=(0, -.11, 0), kok=(0, 0, 0), egim=0, don=0, bas=(0, 0), dirsek_r=None, dirsek_l=None, diz=(1, 0, .1), ayakr_e=0, ayakl_e=0, yum_r=70, yum_l=70, hr=None, hl=None, diz_ac=0.12):
        """el/ayak: bilek hedefleri (ileri, sağ, yukarı) metre. egim öne eğilme, don gövde dönüşü (derece)."""
        B = s.b['bones']; R, P = {}, {}; off = CI @ (np.array(kok, float) / s.olcek); sp = {'spine05': .15, 'spine04': .35, 'spine03': .6, 'spine02': .85, 'spine01': 1.0}
        spec = {}
        def fk():
            for b in s.b['order']:
                pr = B[b]['parent']
                if pr is None: R[b] = np.eye(3); P[b] = s.jh(b) + off; continue
                P[b] = P[pr] + R[pr] @ (s.jh(b) - s.jh(pr)); R[b] = spec.get(b, R[pr])
        for b, k in sp.items(): spec[b] = rot((0, 1, 0), don * k) @ rot((1, 0, 0), egim * k)
        spec['head'] = rot((0, 1, 0), bas[0]) @ rot((1, 0, 0), bas[1]); spec['neck02'] = rot((0, 1, 0), (bas[0] + don) / 2) @ rot((1, 0, 0), (bas[1] + egim) / 2)
        fk()
        def limb(u, l, e, T, pole):
            a = P[u]; r0, r1, r2 = s.jh(u), s.jh(l), s.jh(e); L1, L2 = np.linalg.norm(r1 - r0), np.linalg.norm(r2 - r1); d = T - a; D = min(np.linalg.norm(d), (L1 + L2) * .995); d = unit(d); T = a + d * D; x = (L1 * L1 - L2 * L2 + D * D) / (2 * D); h = math.sqrt(max(0, L1 * L1 - x * x)); q = unit(pole - d * np.dot(pole, d)); el = a + d * x + q * h
            n0 = np.cross(r1 - r0, r2 - r1); n1 = np.cross(el - a, T - el)
            return frame(el - a, n1) @ frame(r1 - r0, n0).T, frame(T - el, n1) @ frame(r2 - r1, n0).T
        for sd, el, dr, h in (('R', el_r, dirsek_r, hr), ('L', el_l, dirsek_l, hl)):
            q = 1 if sd == 'R' else -1
            if el is None: el = (.04, q * .27, .84)
            T = s.mh(el); pole = CI @ np.array(dr or (-.5, q * .6, -.6), float)
            lift = max(0, min(1, (T[1] - P['upperarm01.' + sd][1]) / 4)); spec['shoulder01.' + sd] = R['clavicle.' + sd] @ rot((0, 0, 1), -q * 22 * lift); fk()
            U, W = limb('upperarm01.' + sd, 'lowerarm01.' + sd, 'wrist.' + sd, T, pole); spec['upperarm01.' + sd] = U; spec['lowerarm01.' + sd] = W; H = W
            if h is not None:
                f0 = s.jh('finger3-1.' + sd) - s.jh('wrist.' + sd); k0 = s.jh('finger2-1.' + sd) - s.jh('finger5-1.' + sd); H = frame(CI @ np.array(h[0], float), CI @ np.array(h[1], float)) @ frame(f0, k0).T
            spec['wrist.' + sd] = H; ax = s.jh('finger2-1.' + sd) - s.jh('finger5-1.' + sd); y = (yum_r if sd == 'R' else yum_l) * (1 if sd == 'L' else -1)
            for f in range(2, 6):
                for j in range(1, 4): spec[f'finger{f}-{j}.{sd}'] = H @ rot(ax, y * j)
            for j in range(1, 4): spec[f'finger1-{j}.{sd}'] = H @ rot(ax, y * .22 * j)
        for sd, ft, e in (('R', ayak_r, ayakr_e), ('L', ayak_l, ayakl_e)):
            q = 1 if sd == 'R' else -1; T = s.mh((ft[0], ft[1], ft[2])) + (s.jh('foot.' + sd) - np.array([s.jh('foot.' + sd)[0], s.yer, 0])) * np.array([0, 1, 0]); pole = CI @ np.array((diz[0], diz[1] + q * diz_ac, diz[2]), float); fk()
            U, W = limb('upperleg01.' + sd, 'lowerleg01.' + sd, 'foot.' + sd, T, pole); spec['upperleg01.' + sd] = U; spec['lowerleg01.' + sd] = W; spec['foot.' + sd] = rot((0, 1, 0), -q * 12) @ rot((1, 0, 0), e)
        fk(); v = s.rest; out = np.zeros_like(v); tot = np.zeros(len(v))
        for b, (i, w) in s.b['w'].items():
            out[i] += ((v[i] - s.jh(b)) @ R[b].T + P[b]) * w[:, None]; tot[i] += w
        z = tot < 1e-6; out[~z] /= tot[~z][:, None]; out[z] = v[z] + off; s.v = out; s.R, s.P = R, P
        return s

    def kemik(s, b, yerel=(0, 0, 0)):
        """Kemik ucundaki yerel çerçeve (4x4, ileri-sağ-yukarı, metre)."""
        r = C @ s.R[b] @ CI; p = s.dunya(s.P[b] + s.R[b] @ (CI @ np.array(yerel, float))); M = Matrix(r.tolist()).to_4x4() @ Matrix.Scale(s.olcek, 4); M.translation = Vector(p); return M

    def bas(s):
        """Kafatası tepesinin 9 cm altındaki baş merkezi çerçevesi."""
        d = np.array([0, s.kafa[1] + s.kafa_r[1] - .92, s.kafa[2] - .12]) - s.jh('head'); return s.kemik('head', (C @ d).tolist())
    def el(s, sd, ek=0.0):
        """Avuç ortası (dünya)."""
        p = (s.P['wrist.' + sd] + s.R['wrist.' + sd] @ ((s.jh('finger3-1.' + sd) - s.jh('wrist.' + sd)) * .8)); return Vector(s.dunya(p))

    def yuz(s, grup, sec, genis=False):
        F = [f for f in s.b['f'][grup] if sec(s.kan[f].mean(0)) or (genis and any(sec(p) for p in s.kan[f]))]; ids = sorted({i for f in F for i in f}); m = {i: k for k, i in enumerate(ids)}; return np.array(ids, int), [tuple(m[i] for i in f) for f in F]

    def normaller(s):
        if getattr(s, '_n', None) is not None and s._nv is s.v: return s._n
        n = np.zeros_like(s.v)
        for g in ('body', 'helper-tights', 'helper-skirt', 'helper-hair'):
            q = np.array([f if len(f) == 4 else f + [f[2]] for f in s.b['f'][g]]); a = np.cross(s.v[q[:, 2]] - s.v[q[:, 0]], s.v[q[:, 3]] - s.v[q[:, 1]])
            for k in range(4): np.add.at(n, q[:, k], a)
        s._n = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-9); s._nv = s.v; return s._n

    def kabuk(s, m, sec, ofs=.08, grup='helper-tights', kalin=.004, sub=1, kiris=.0, frek=2.2, fonk=None, uv=None):
        """Giysi: seçilen bölgeyi yüzey dışına kaldırılmış ayrı bir katman yapar. ofs desimetre."""
        ids, F = s.yuz(grup, sec)
        if not F: return
        n = s.normaller()[ids]; o = np.full(len(ids), float(ofs))
        if fonk: o += np.array([fonk(p) for p in s.kan[ids]])
        if kiris:
            o += np.array([(1 - abs(mn.noise(Vector((p[0] * frek, p[1] * frek * .55, p[2] * frek)))) * 2.2) * kiris for p in s.rest[ids]])
        mesh(m, s.dunya(s.v[ids] + n * o[:, None]), F, sub, kalin)

    def ten(s, m, gizle=lambda c: False):
        ids, F = s.yuz('body', lambda c: not gizle(c)); lip = np.zeros(len(s.rest)); red = np.zeros(len(s.rest)); r = s.kan
        for b, (i, w) in s.b['w'].items():
            if b.startswith('oris'): lip[i] += w
        e = s.kan[s.b['joints'][s.b['bones']['eye.L']['head']]].mean(0); mo = s.J_ortala('oris'); d = r - mo; lipm = np.clip(1.25 - np.sqrt((d[:, 0] / .43) ** 2 + ((d[:, 1]) / .17) ** 2), 0, 1) * (r[:, 2] > mo[2] - .45); s.dudak = mo
        ch = lambda x, y, z, q: np.exp(-(((np.abs(r[:, 0]) - x) ** 2 + (r[:, 1] - y) ** 2 + (r[:, 2] - z) ** 2) / q)); red = .8 * ch(.5, e[1] - .42, e[2] - .05, .06) + 1.0 * ch(0, e[1] - .42, e[2] + .45, .035) + .6 * ch(.85, e[1] - .1, .2, .05)
        o = mesh(m, s.dunya(s.v[ids]), F, 1, 0); a = o.data.color_attributes.new('yuz', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.stack([lipm[ids], np.clip(red[ids], 0, 1), np.zeros(len(ids)), np.ones(len(ids))], 1).ravel()); return o

    def J_ortala(s, on):
        i = np.concatenate([s.b['w'][b][0] for b in s.b['w'] if b.startswith(on)]); w = np.concatenate([s.b['w'][b][1] for b in s.b['w'] if b.startswith(on)]); return (s.kan[i] * w[:, None]).sum(0) / w.sum()

    def goz(s, iris='#5a3a1e', ek=None):
        """Yüksek ayrıntılı göz küresi; irisi renklendirilir."""
        v = s.b.get('goz')
        if not v:
            V, F, UV, FU = [], [], [], []
            for l in open(f'{VERI}/eyes/high-poly/high-poly.obj'):
                p = l.split()
                if not p: continue
                if p[0] == 'v': V.append([float(x) for x in p[1:4]])
                elif p[0] == 'vt': UV.append([float(x) for x in p[1:3]])
                elif p[0] == 'f': F.append([int(x.split('/')[0]) - 1 for x in p[1:]]); FU.append([int(x.split('/')[1]) - 1 for x in p[1:]])
            fit, on = [], False
            for l in open(f'{VERI}/eyes/high-poly/high-poly.mhclo'):
                p = l.split()
                if p[:1] == ['verts']: on = True; continue
                if on and len(p) == 9: fit.append([float(x) for x in p])
                elif on and len(p) == 1: fit.append([float(p[0])] * 3 + [1, 0, 0, 0, 0, 0])
                elif on and p: on = False
            v = s.b['goz'] = (np.array(fit), F, UV, FU)
        fit, F, UV, FU = v; t = fit[:, :3].astype(int); P = (s.v[t] * fit[:, 3:6, None]).sum(1) + fit[:, 6:9] @ s.R['head'].T; m = bpy.data.materials.new('goz'); m.use_nodes = True; n = N(m); p = n.n['Principled BSDF']; im = n.add('TexImage'); im.image = bpy.data.images.load(f'{VERI}/eyes/materials/brown_eye.png', check_existing=True)
        hsv = n.add('SeparateColor', {0: im.outputs[0]}, mode='HSV'); bw = n.add('RGBToBW', {0: im.outputs[0]}); mask = n.ramp(hsv.outputs[1], .25, .5); col = n.mix(1, rgb(iris, 3.2), bw.outputs[0], 'MULTIPLY'); n.l.new(n.mix(mask, im.outputs[0], col), p.inputs['Base Color']); p.inputs['Roughness'].default_value = .06; p.inputs['Coat Weight'].default_value = 1; p.inputs['Subsurface Weight'].default_value = .0
        n.l.new(im.outputs[1], p.inputs['Alpha'])
        if ek: p.inputs['Emission Color'].default_value = rgb(ek); n.l.new(n.math('MULTIPLY', mask, 2.5), p.inputs['Emission Strength'])
        o = mesh(m, s.dunya(P), [tuple(f) for f in F], 1, 0); u = o.data.uv_layers.new(name='u'); u.data.foreach_set('uv', [c for f in FU for i in f for c in UV[i]])

    # ------------------------------------------------ saç
    def kokler(s, sec, n, grup='body', tohum=1):
        ids, F = s.yuz(grup, sec, True); g = np.random.default_rng(tohum); hedef_n = n; n = int(n * 1.6)
        if not F: return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3))
        q = np.array([[f[0], f[1], f[2]] for f in F] + [[f[0], f[2], f[3]] for f in F if len(f) == 4]); V, Nn, Rr = s.v[ids], s.normaller()[ids], s.kan[ids]; a = np.linalg.norm(np.cross(V[q[:, 1]] - V[q[:, 0]], V[q[:, 2]] - V[q[:, 0]]), axis=1); i = g.choice(len(q), n, p=a / a.sum()); u = g.random((n, 2)); u[u.sum(1) > 1] = 1 - u[u.sum(1) > 1]; b = np.stack([1 - u.sum(1), u[:, 0], u[:, 1]], 1)[:, :, None]
        p, nr, r0 = (V[q[i]] * b).sum(1), unit_r((Nn[q[i]] * b).sum(1)), (Rr[q[i]] * b).sum(1); k = np.array([bool(sec(x)) for x in r0]); return p[k][:hedef_n], nr[k][:hedef_n], r0[k][:hedef_n]

    def sac(s, renk, sec, n=14000, boy=1.0, tara=(0, -.3, -1), kabar=.5, dalga=.25, agirlik=.6, kalin=.0009, adim=9, carp=True, tohum=1, orme=None, kisalt=None, kume=.0):
        """boy ve yönler MakeHuman ekseninde (sol, yukarı, ileri), desimetre."""
        p, nr, r0 = s.kokler(sec, n, tohum=tohum); g = np.random.default_rng(tohum)
        if not len(p): return
        H = s.R['head']; c = s.P['head'] + H @ (np.array([0, s.kafa[1] + s.kafa_r[1] - .92, s.kafa[2] - .12]) - s.jh('head')); rad = np.array([s.kafa_r[0], .92, s.kafa_r[2] * .93]); L = boy * (.75 + .35 * g.random(len(p)))
        if kisalt: L *= np.array([kisalt(q) for q in r0])
        t0 = np.array([tara(q) for q in r0]) if callable(tara) else np.tile(np.array(tara, float), (len(p), 1)); t0 = unit_r(t0) @ H.T
        loc = np.array([mn.noise_vector(Vector(q * 2.6)) for q in r0]); fine = g.normal(size=(len(p), 3)); pts = [p.copy()]; q = p.copy()
        for k in range(1, adim):
            t = k / (adim - 1); d = nr * kabar * (1 - t) ** 2 + t0 * (.35 + .65 * min(1, t * 2)) + np.array([0, -1, 0]) * agirlik * t + loc * dalga * (.4 + t) + fine * .05
            if dalga: d += np.stack([np.sin(t * 9 + loc[:, 0] * 8), np.cos(t * 8 + loc[:, 1] * 9) * .3, np.cos(t * 9 + loc[:, 2] * 8)], 1) * dalga * .5
            q = q + unit_r(d) * (L / (adim - 1))[:, None]
            if carp:
                e = ((q - c) @ H) / rad; ln = np.linalg.norm(e, axis=1); k_ = ln < 1.02; e[k_] = e[k_] / ln[k_][:, None] * 1.02; q[k_] = (e[k_] * rad) @ H.T + c
            pts.append(q.copy())
        teller(np.stack(pts, 1), renk, s, kalin)


def unit_r(a): return a / (np.linalg.norm(a, axis=1)[:, None] + 1e-9)


def sacmat(renk):
    k = 'sac' + renk
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(k); m.use_nodes = True; MATS[k] = m; t = m.node_tree; t.nodes.clear(); h = t.nodes.new('ShaderNodeBsdfHairPrincipled'); o = t.nodes.new('ShaderNodeOutputMaterial'); h.parametrization = 'COLOR'; h.inputs['Color'].default_value = rgb(renk); h.inputs['Roughness'].default_value = .35; h.inputs['Radial Roughness'].default_value = .4; i = t.nodes.new('ShaderNodeHairInfo'); vr = t.nodes.new('ShaderNodeMapRange'); vr.inputs['To Min'].default_value = .65; vr.inputs['To Max'].default_value = 1.3; t.links.new(i.outputs['Random'], vr.inputs['Value']); hv = t.nodes.new('ShaderNodeHueSaturation'); hv.inputs['Color'].default_value = rgb(renk); t.links.new(vr.outputs[0], hv.inputs['Value']); t.links.new(hv.outputs[0], h.inputs['Color']); t.links.new(h.outputs[0], o.inputs[0]); return m


def teller(P, renk, s=None, kalin=.0008, m=None):
    """P: (tel, nokta, 3)."""
    n, k = P.shape[:2]; Q = P.reshape(-1, 3); Q = s.dunya(Q) if s else Q
    if s and FR[0]: M = np.array(FR[0]); Q = Q @ M[:3, :3].T + M[:3, 3]
    Q = Q * np.array([1, -1, 1]); h = bpy.data.hair_curves.new('sac'); h.add_curves([k] * n); h.points.foreach_set('position', Q.astype(np.float32).ravel()); r = np.tile(np.linspace(1, .25, k) * kalin, n).astype(np.float32)
    a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', r); o = bpy.data.objects.new('sac', h); bpy.context.collection.objects.link(o); h.materials.append(m or sacmat(renk)); return o


def mesh(m, verts, faces, sub=1, solid=0.0):
    v = np.asarray(verts, float)
    if FR[0] is not None: v = np.array([tuple(FR[0] @ Vector(q)) for q in v])
    me = bpy.data.meshes.new('g'); me.from_pydata((v * np.array([1, -1, 1])).tolist(), [], faces); me.shade_smooth(); me.flip_normals(); o = bpy.data.objects.new('g', me); bpy.context.collection.objects.link(o); me.materials.append(m)
    if solid: a = o.modifiers.new('k', 'SOLIDIFY'); a.thickness = solid; a.offset = 1
    if sub: a = o.modifiers.new('s', 'SUBSURF'); a.levels = a.render_levels = sub
    return o


def tenmat(renk, yas=0.0, metal=False):
    k = f'ten{renk}{yas}{metal}'
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new(k); m.use_nodes = True; MATS[k] = m; n = N(m); p = n.n['Principled BSDF']; pos = n.add('NewGeometry').outputs['Position']; at = n.add('SeparateColor', {0: n.add('Attribute', attribute_name='yuz').outputs[0]}); c = rgb(renk)
    ns = lambda sc, d=4: n.add('TexNoise', {'Vector': pos, 'Scale': sc, 'Detail': d, 'Roughness': .6}).outputs[0]
    col = n.mix(n.math('MULTIPLY', n.ramp(ns(28), .35, .7), .22), c, n.mix(1, c, (.72, .5, .42, 1), 'MULTIPLY')); col = n.mix(n.math('MULTIPLY', n.ramp(ns(160, 2), .6, .72), .16), col, n.mix(1, c, (.5, .32, .24, 1), 'MULTIPLY'))
    if not metal: col = n.mix(n.math('MULTIPLY', at.outputs[1], .42), col, n.mix(1, c, (1.0, .5, .42, 1), 'MULTIPLY'))
    col = n.mix(n.math('MULTIPLY', at.outputs[0], .75), col, n.mix(1, c, (.78, .36, .34, 1), 'MULTIPLY')); n.l.new(col, p.inputs['Base Color'])
    p.inputs['Subsurface Weight'].default_value = .0 if metal else .22; p.inputs['Subsurface Radius'].default_value = (1, .3, .15); p.inputs['Subsurface Scale'].default_value = .008
    n.l.new(n.math('ADD', n.math('MULTIPLY', ns(60), .25), .28 if metal else .33), p.inputs['Roughness']); p.inputs['Metallic'].default_value = .55 if metal else 0; p.inputs['Specular IOR Level'].default_value = .45
    b = n.add('Bump', {'Height': n.math('ADD', ns(900, 2), n.math('MULTIPLY', ns(130, 5), .8 + 1.5 * yas)), 'Strength': .16 if not metal else .03, 'Distance': .002}); n.l.new(b.outputs[0], p.inputs['Normal']); return m


def sacli(c):
    """Doğal saç çizgisi."""
    x, y, z = abs(c[0]), c[1], c[2]
    if y > 8.05: return z < 1.27 - .22 * x
    if y > 7.72: return z < .50 + (y - 7.72) * 1.75
    if y > 7.42: return z < .38 and not (x > .66 and -.1 < z)
    return y > 6.72 and z < .02 - (7.42 - y) * .25


kas_ = lambda c: .13 < abs(c[0]) < .60 and abs(c[1] - (7.50 + .05 * math.sin((abs(c[0]) - .13) * 5))) < .038 and c[2] > .9
def sakalli(c):
    x, y, z = abs(c[0]), c[1], c[2]
    if y < 6.10 or z < .30 or x > .86: return False
    if (x / .27) ** 2 + ((y - 6.635) / .085) ** 2 < 1: return False
    if x < .30: return y < 6.83
    return y < 6.70 + (x - .3) * .62


# Bölgeler (dinlenme pozu, MakeHuman ekseni)
kol = lambda c: abs(c[0]) > 1.72 and c[1] > 1.6
govde = lambda c, alt=.4, kolu=9.9, boyun=5.75: alt < c[1] and abs(c[0]) < kolu and (c[1] < boyun - .0 * c[0] or abs(c[0]) > .95) and (kol(c) or abs(c[0]) < 2.0)
pantolon = lambda c, ust=1.3, alt=-7.4: alt < c[1] < ust and not kol(c)
bot = lambda c, ust=-5.6: c[1] < ust
el_ = lambda c: abs(c[0]) > 4.05 and c[1] > .5
