"""Ağaçlar, kayalar, köylüler, şantiye, kaynak simgeleri ve savaş alanı manzaraları."""
from askerler import *
import atolye as A

YAP = ['#6f8232', '#8a9440', '#5f8a38', '#3f6f35', '#5a9440', '#5d7a3a', '#4c8f3c', '#2fa588', '#7f6a4a', '#b05ad0']


def cekiz(w, h, ox, oy, yol, olcek=2, ornek=28): flush(); light(); setup(w, h, ornek, olcek); iso_camera(w, h, ox, oy); shoot(yol)


def kristal(x, y, s, col, n=7, p=.35):
    for i in range(n):
        a = i * 2.4; q = .05 * s + .12 * s * R.random() * (i > 0); L = (.75 if i == 0 else .28 + .3 * R.random()) * s; d = Vector((math.cos(a) * .5 * (i > 0), math.sin(a) * .5 * (i > 0), 1)).normalized(); o = Vector((x + math.cos(a) * q * (i > 0), y + math.sin(a) * q * (i > 0), -.03)); u = d.orthogonal().normalized(); w = d.cross(u); r = (.075 if i == 0 else .045) * s; v = [o + (u * math.cos(k * math.pi / 3) + w * math.sin(k * math.pi / 3)) * r * f + d * L * t for t, f in ((0, .7), (.72, 1)) for k in range(6)] + [o + d * L]
        put(mat('gem', col, p=p), [tuple(c) for c in v], [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)] + [(6 + k, 6 + (k + 1) % 6, 12) for k in range(6)])


def agac(c, v):
    k = YAP[c]
    if c == 9:
        if v == 0: kristal(0, 0, 1.25, '#9a4aee')
        elif v == 1: kristal(0, 0, .95, '#e8953a', 5)
        else:
            bark = mat('wood', '#4a3a6a'); tube(bark, (0, 0, 0), (.02, 0, .55), .035, .02); [(tube(bark, (.01, 0, .45), (math.cos(a) * .2, math.sin(a) * .2, .72), .015, .006), ball(mat('glow', '#ffb0f0', p=2.2), math.cos(a) * .2, math.sin(a) * .2, .74, .035, 2)) for a in (0, 1.6, 3.1, 4.7)]; dome(mat('paint', '#8a2fb8', coat=.8), 0, 0, .55, .3, .26); [ball(mat('glow', '#ffd98a', p=2.5), math.cos(a) * .23, math.sin(a) * .23, .66 + .1 * (i % 2), .02, 2) for i, a in enumerate((-2.2, -1.4, -.7, .1, .8))]
        return
    if c == 8:
        if v < 2:
            m = mat('paint', '#dfe4e9', coat=.6); lathe(m, 0, 0, [(.2, 0), (.2, .1), (.17, .13)], 30, 'auto'); dome(mat('clear', '#bfe6ee', a=.22), 0, 0, .13, .2, .42); tree(0, 0, .1, .5 if v else .56, '#4f9a45'); return
        [rock(mat('rock', '#a8694c', moss=0.0), x, y, 0, r, flat=1.2) for x, y, r in ((0, 0, .25), (.22, .1, .13), (-.12, .22, .1))]; return
    kind = [('oak', 'conifer', 'oak'), ('palm', 'oak', 'palm'), ('conifer', 'oak', 'conifer'), ('conifer', 'conifer', 'oak'), ('oak', 'oak', 'conifer'), ('oak', 'conifer', 'oak'), ('oak', 'conifer', 'oak'), ('oak', 'oak', 'conifer')][c][v]; fr = {(4, 1): '#c9302a', (2, 1): '#d88a2a'}.get((c, v)); n = R.uniform(-.06, .06); tree(0, 0, 0, {'conifer': 1.25, 'palm': 1.05, 'oak': 1.12}[kind] * (1 if v < 2 else .8), k if kind != 'conifer' else {0: '#4f6a2c', 7: '#1f8a78'}.get(c, '#35602c'), kind, fr); blades(mat('leaf', k), -.13, -.13, .26, .26, 70, .07)


def kaya(c, v):
    col = ['#8d8478', '#a8927a', '#a39a8a', '#7d7a76', '#9a8876', '#6f6660', '#8a8c8c', '#4d6068', '#a5664a', '#6a5a9c'][c]; m = mat('rock', col, moss=.55 if c < 7 else 0.0); [rock(m, x, y, 0, r) for x, y, r in (((0, 0, .22), (.2, .12, .12), (-.1, .22, .08)) if v == 0 else ((0, 0, .15), (.16, -.05, .09)))]; (blades(mat('leaf', YAP[c]), -.25, -.2, .5, .5, 90, .08) if c < 8 else 0)


def santiye(n, tam, g=1):
    """tam: temelden yükselen inşaat; değilse var olan binanın önüne kurulan iskele."""
    w = wd('#9a7446') if g < 2 else mat('metal', '#8e979d'); w2 = mat('planks', '#a5804e', row=.05); H = .62 * n + .12; a, b = .1, n - .1
    if tam:
        box(mat('soil', '#8a6a48'), .06, .06, 0, n - .12, n - .12, .03, .01); box(mat('ashlar', '#a39a8a', row=.07), .2, .2, .02, n - .4, n - .4, .14, .01); br = [mat('mud', '#a8835a'), mat('brick', '#a5684a'), mat('concrete', '#a7aaa8')][g]; t = .08; [box(br, x, y, .16, W, D, h, .004) for x, y, W, D, h in ((.24, .24, n - .48, t, .5 * n), (.24, .24, t, n - .48, .44 * n), (n - .24 - t, .24, t, (n - .48) * .6, .3 * n), (.24, n - .24 - t, (n - .48) * .42, t, .24 * n))]; [box(w, x, y, .16, .05, .05, .56 * n, .004) for x in ((.34, n - .4) if g < 2 else (.34, n / 2, n - .4)) for y in (.34, n - .4)]; [obox(w, (n / 2, y, .16 + .55 * n), (n - .6, .05, .05), (0, 0, 0)) for y in (.36, n - .38)]
        for i in range(5): obox(w2, (n * .55, n - .02 - .0 * i, .05 + .035 * i), (.5, .13, .03), (0, 0, R.uniform(-3, 3)))
        ball(mat('soil', '#b5966a'), n - .16, n * .55, .0, .13, 3, (1, 1, .7), .2)
    P = [(a, b), (n / 2, b), (b, b), (b, n / 2), (b, a)]; [tube(w, (x, y, 0), (x, y, H), .018, seg=8) for x, y in P]
    for z in ([.33, .33 + .3 * 1, H - .06] if n > 1 else [.3, H - .06]):
        tube(w, (a - .05, b + .02, z), (b + .05, b + .02, z), .012, seg=8); tube(w, (b + .02, a - .05, z), (b + .02, b + .05, z), .012, seg=8)
    zz = .4 * n; box(w2, a, b - .09, zz, b - a, .12, .02, .002); box(w2, b - .09, a, zz, .12, b - a, .02, .002); tube(w, (a, b + .03, .03), (n / 2, b + .03, H - .1), .01, seg=8); tube(w, (b + .03, b, .03), (b + .03, n / 2, H - .1), .01, seg=8); [tube(w, (n * .3 + q, b + .1, 0), (n * .3 + q, b, zz + .1), .009, seg=8) for q in (-.045, .045)]; [tube(w, (n * .3 - .045, b + .1 - .1 * k / (zz + .1), k), (n * .3 + .045, b + .1 - .1 * k / (zz + .1), k), .007, seg=6) for k in [i * .06 for i in range(1, int(zz / .06) + 1)]]


KOYLU = [('#8a5f3a', '#6d4a2c', '#2a1a10'), ('#e0d6be', '#a8622c', '#1a120c'), ('#e6dfcf', '#8c3a30', '#3a281a'), ('#7a5a3a', '#3f5f7a', '#5a3a22'), ('#7a3a4a', '#3a3a44', '#4a3020'), ('#4a4238', '#5a4a3a', '#2a2018'), ('#4a6a8c', '#3a3f48', '#3a2a1c'), ('#1f3a46', '#cfdadf', '#14181b'), ('#dfe2e4', '#c9732a', '#2a1c14'), ('#5a4a9a', '#e0b050', '#efe6c8')]


def koylu(c, kd, k):
    s = Insan(kadin=bool(kd), kas=.55, kilo=.5, irk=((.6, .2, .2), (.4, 0, .6), (1, 0, 0), (1, 0, 0), (1, 0, 0), (.8, 0, .2), (.4, .3, .3), (.2, .6, .2), (.4, .2, .4), (.6, .4, 0))[c]); q = 1 if k == 1 else -1; s.poz(**dict(ADIM[k], el_r=(.10 - .2 * q, .29, .84), el_l=(.10 + .2 * q, -.29, .84))); a, b, h = (mat('cloth' if c else 'hide', x) for x in KOYLU[c]); B = s.bas()
    if c < 5: s.kabuk(a, lambda q: govde(q, alt=.3, kolu=2.2 if c < 3 else 4), .16, kiris=.1); s.kabuk(a if not kd else b, lambda q: q[1] > (-6.6 if kd and c else -2.8) and not kol(q), .18, 'helper-skirt', kiris=.25); s.kabuk(LE(), lambda q: govde(q, alt=.7, kolu=1.8) and q[1] < 1.1, .24); (s.kabuk(b, lambda q: pantolon(q, alt=-6.6), .1, kiris=.08) if c > 2 and not kd else 0); s.kabuk(LE('#4a3020'), lambda q: q[1] < -6.6, .12, 'body')
    elif c < 8:
        s.kabuk(a, lambda q: govde(q, alt=.3, kolu=4.05), .15, kiris=.08); s.kabuk(b, lambda q: pantolon(q), .13, kiris=.1) if not (kd and c == 5) else s.kabuk(b, lambda q: q[1] > -6.4 and not kol(q), .2, 'helper-skirt', kiris=.25); s.kabuk(LE('#1c1814'), lambda q: q[1] < -7.0, .12, 'body')
        if c == 5: s.kabuk(mat('cloth', '#d8d0bc'), lambda q: govde(q, alt=1.6, kolu=.6) and q[2] > 0, .2); baslik('silindir' if not kd else 'bant', B, KOYLU[c][0])
        if c == 7: g = mat('glow', '#35e0d0', p=4); s.kabuk(g, lambda q: 2.4 < abs(q[0]) < 2.52 and q[1] > 1.6, .2, kalin=.003)
    elif c == 8: s.kabuk(a, lambda q: govde(q, alt=.2, kolu=4.2, boyun=6), .34, kiris=.16, frek=1.6); s.kabuk(a, lambda q: pantolon(q, alt=-6.6), .32, kiris=.16, frek=1.6); s.kabuk(b, lambda q: (2.3 < abs(q[0]) < 2.7 and q[1] > 1.6) or (-2.4 < q[1] < -2 and not kol(q)), .46, kalin=.004); s.kabuk(mat('paint', '#6c757d'), lambda q: q[1] < -6.2, .2, 'body'); obox(mat('paint', '#d5dade'), tuple(Vector(s.sirt()) + Vector((-.14, 0, .03))), (.16, .32, .44), (0, 0, 0), .04); baslik('cam', B, '#ffffff')
    else: s.kabuk(a, lambda q: govde(q, alt=.3, kolu=4.05, boyun=6), .14, kiris=.06); s.kabuk(a, lambda q: q[1] > -7.2 and not kol(q), .16, 'helper-skirt', kiris=.2); s.kabuk(mat('cloth', KOYLU[c][1]), lambda q: (govde(q, alt=.3, kolu=.3) and q[2] > 0) or (3.8 < abs(q[0]) and q[1] > 1.6 and not el_(q)), .24)
    s.ten(tenmat(('#a5714e', '#8f5a3a', '#c8946c', '#cf9f7c', '#d3a585', '#c89878', '#b8825e', '#c99a78', '#a87650', '#8fc4b8')[c]))
    if c not in (5, 8): s.sac(KOYLU[c][2] if c != 9 else '#efe6c8', sacli, 5000, 1.6 if kd else .4, tara=lambda q: (q[0] * .6, -.3, -1), kalin=.0022, adim=8, agirlik=.5)
    if c == 3 and not kd: baslik('bant', B, '#6a4a2c')


PK = 11.5  # 1x'te köylünün metre başına pikseli
def cek_koylu(c, kd, yon_, k, yol, ornek=16):
    """yon_ 0: ekranda sağ-aşağı, 1: sağ-yukarı yürüyüş (solu oyun aynalar)."""
    reset(5); koylu(c, kd, k); flush(); light(amb=.95, sun=4.4); w, h = 30, 30; setup(w, h, ornek, 5); cam = bpy.data.cameras.new('k'); cam.type = 'ORTHO'; cam.ortho_scale = w / PK; o = bpy.data.objects.new('k', cam); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; a, b = math.radians(-45 if yon_ == 0 else -135), math.radians(24); d = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))); q = d.to_track_quat('Z', 'Y'); o.rotation_euler = q.to_euler(); o.location = d * 20 + q @ Vector((0, 1, 0)) * ((h - 5 - h / 2) / PK); shoot(yol)


def simge(ad):
    if ad == 'altin':
        g = mat('metal', '#e0a83a', polish=1); 
        for i, (x, y, n) in enumerate(((-.3, .12, 5), (.28, .2, 3), (0, -.3, 7), (.02, .5, 2), (.55, -.2, 2))):
            for k in range(n): c = (x + R.uniform(-.02, .02), y + R.uniform(-.02, .02)); lathe(g, *c, [(.02, k * .075), (.25, k * .075), (.265, k * .075 + .012), (.265, k * .075 + .058), (.25, k * .075 + .07), (.215, k * .075 + .07), (.205, k * .075 + .058), (.01, k * .075 + .058)], 44, 'auto')
    elif ad == 'malzeme': w = mat('planks', '#a87a48', row=.5); [obox(w, (.12, -.28 + .2 * i + (.1 if k % 2 else 0), .06 + .115 * k), (1.15, .18, .1), (0, 0, R.uniform(-2, 2)), .01) for k in range(3) for i in range(4 - k)]; s_ = mat('ashlar', '#a8a196', row=9); [obox(s_, c, (.36, .3, .24), (0, 0, r), .02) for c, r in (((-.15, .68, .12), 8), ((.3, .68, .12), -5), ((.07, .67, .37), 14))]
    elif ad == 'gida':
        b = mat('straw', '#b98a4a'); [torus(b, (0, 0, .06 + i * .055), .36 + .025 * i, .04, seg=48) for i in range(7)]; lathe(mat('wood', '#6d4a2c'), 0, 0, [(.38, .02), (.44, .3)], 30); [ball(mat('paint', c, coat=.8, wear=0), x, y, z, .15, 4, (1, 1, .93)) for x, y, z, c in ((-.2, .14, .46, '#c2281f'), (.14, .22, .47, '#cf3a22'), (.0, -.14, .54, '#8fae2e'), (.27, -.1, .47, '#c2281f'), (-.25, -.2, .47, '#d8892a'))]; [tube(mat('wood', '#4a3420'), (x, y, z + .12), (x + .02, y, z + .2), .01) for x, y, z in ((-.2, .14, .46), (.14, .22, .47), (0, -.14, .54))]; obox(mat('bone', '#c98d4a'), (-.05, -.38, .6), (.62, .17, .17), (0, -28, 25), .08); [tube(mat('straw', '#d8b04a'), (.1 + i * .02, -.34, .4), (.3 + i * .06, -.45 - i * .02, 1.02 - i * .03), .008) for i in range(6)]; [ball(mat('straw', '#e0b64e'), .3 + i * .06 - k * .012, -.45 - i * .02 + k * .006 + (.018 if k % 2 else -.018), 1.02 - i * .03 - k * .035, .026, 2, (.8, .8, 1.5)) for i in range(6) for k in range(6)]
    elif ad == 'bilgi':
        [(obox(mat('leaf' if 0 else 'hide', c), (0, 0, z + .09), (.95, .72, .18), (0, 0, r), .02), obox(mat('cloth', '#efe6d0'), (.03, .02, z + .09), (.93, .72, .13), (0, 0, r), .004)) for z, r, c in ((0, 6, '#8c2f2a'), (.18, -8, '#2f5a7a'), (.36, 4, '#3f6a3a'))]; ball(mat('gem', '#7fc8ff', p=1.5), 0, 0, .86, .24, 4); lathe(mat('metal', '#c9962e'), 0, 0, [(.2, .54), (.17, .58), (.08, .62), (.1, .66)], 30, 'auto'); [torus(mat('metal', '#d8a53a'), (0, 0, .86), .33, .016, t, 60, 8) for t in ((.5, .3), (-.6, .5), (1.4, 0))]
    else:
        with cerceve(Matrix.Translation((0, 0, -4.1)) @ Matrix.Rotation(math.radians(0), 4, 'Z') @ Matrix.Scale(3.0, 4)):
            pass
        for x, y, c, s in ((-.34, -.16, '#3f6f9a', .92), (.36, -.12, '#8c3f34', .92), (0, .3, '#4f8a4a', 1.08)): sk = mat('paint', '#d29a72', coat=.2, wear=0); lathe(mat('cloth', c), x, y, [(.3 * s, 0), (.32 * s, .22 * s), (.27 * s, .42 * s), (.13 * s, .53 * s), (.09 * s, .56 * s)], 40, True, .8); tube(sk, (x, y, .5 * s), (x, y, .66 * s), .085 * s); ball(sk, x, y, .8 * s, .19 * s, 4, (.92, .95, 1.12)); ball(mat('wood', '#4a2f1c'), x - .02, y - .025, .87 * s, .2 * s, 4, (.98, 1.0, .92), .06)


def cek_simge(ad, yol): reset(4); simge(ad); flush(); light(shadow=False, amb=1.1, sun=4.6); setup(112, 112, 64, 1); cam = bpy.data.cameras.new('k'); cam.type = 'ORTHO'; cam.ortho_scale = {'altin': 1.8, 'malzeme': 1.75, 'gida': 1.5, 'bilgi': 1.5, 'nufus': 1.4}[ad]; o = bpy.data.objects.new('k', cam); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; d = Vector((.55, -1, .62)).normalized(); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.location = Vector((.14 if ad == 'altin' else .05, -.12 if ad == 'malzeme' else 0, {'altin': .2, 'malzeme': .22, 'gida': .5, 'bilgi': .56, 'nufus': .48}[ad])) + d * 12; shoot(yol)


# ------------------------------------------------------------ savaş alanı
GOK = [('#e9b97c', '#c98a5a'), ('#f0d59a', '#c99a5c'), ('#cfe4ee', '#6fa6cc'), ('#b9cfdd', '#5a82a6'), ('#f6d3b0', '#a8849c'), ('#c5bdb2', '#7d7c82'), ('#cfe6f5', '#4f94cc'), ('#2f6478', '#0b1c30'), ('#7a4a3c', '#0c0a14'), ('#5a2f8c', '#0a0620')]
OT = [('#8a8a40', '#8a6f47'), ('#b0a052', '#b08f5c'), ('#6f9440', '#7d7048'), ('#567d38', '#665a3e'), ('#6a9440', '#7a6a48'), ('#6f7a44', '#665a48'), ('#5a9040', '#6d6448'), ('#2f8070', '#34504a'), None, ('#6a50b0', '#46367a')]


def manzara(c, yol, ornek):
    """16:9; ufuk yukarıdan %34'te. Ön taraf birlikler için boş bırakılır."""
    from mathutils import noise
    reset(60 + c); W, H = 1600, 900; m = mat('soil', (OT[c] or ('', '#a87860'))[1]); ham = lambda x, y: 0.0 if y < 26 else (y - 26) ** 1.25 * .020 * (1 + .9 * noise.noise(Vector((x * .045, y * .03, c * 3.1)))) + 2.4 * min(1, (y - 26) / 20) * abs(noise.noise(Vector((x * .11, y * .1, c + 5))))
    YER = (('merkez', -9, 52), ('ev', -22, 47), ('kisla', 7, 56), ('ev', 17, 50), ('savunma', 27, 46))
    def hz(x, y):  # binaların altı düz
        z = ham(x, y)
        for t, a, b in YER: k = min(1, max(0, (15.5 - math.hypot(x - a, y - b + 5)) / 5)); z += (ham(a, b) - z) * k * k * (3 - 2 * k)
        return z
    nx, ny = 150, 130; v = []; ys = [-7 + 164 * (j / ny) ** 2.1 for j in range(ny + 1)]
    for y in ys:
        gen = 16 + y * 1.05
        for i in range(nx + 1): x = (i / nx - .5) * 2 * gen; v.append((x, -y, hz(x, y) + .035 * noise.noise(Vector((x * .9, y * .9, 0)))))  # ekran derinliği = +blender y
    me = bpy.data.meshes.new('yer'); me.from_pydata([(x, -y, z) for x, y, z in v], [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]); me.shade_smooth(); g = N(m); me.materials.append(m if c in (8, 9) else ot_zemin(c)); o = bpy.data.objects.new('yer', me); bpy.context.collection.objects.link(o)
    if c != 8:  # yakın çim
        n = 190000; rn = np.random.default_rng(c); y = -5.5 + 37 * rn.random(n) ** 1.7; x = (rn.random(n) - .5) * 2 * (8.5 + y * .95); den = np.array([noise.noise(Vector((a * .35, b * .35, 7))) for a, b in zip(x, y)]); k = den > rn.normal(-.18, .22, n); x, y = x[k], y[k]; h = (.07 + .13 * rn.random(len(x))) * np.clip(1 + y * .035, .8, 9); e = rn.normal(0, .05, (len(x), 2)); P = np.stack([np.stack([x + e[:, 0] * t * t, -(y + e[:, 1] * t * t), h * t], 1) for t in (0, .55, 1)], 1); u = rn.random(len(x)); [teller(P[u_], q, None, .007) for u_, q in ((u < .5, OT[c][0]), ((u >= .5) & (u < .8), A.canli(OT[c][0]) if 0 else OT[c][0]), (u >= .8, OT[c][1]))]
    # uzakta ağaçlar / kayalar
    for i in range(46 if c not in (8, 9) else 26):
        y = 27 + 45 * R.random() ** 1.4; x = R.uniform(-1, 1) * (12 + y * .85); z = hz(x, y) - .1
        with cerceve(Matrix.Translation((x, -y, z)) @ Matrix.Scale(R.uniform(3.2, 5.2), 4)):
            if c == 8: rock(mat('rock', '#a5664a', moss=0.0), 0, 0, 0, R.uniform(.15, .5), flat=R.uniform(.6, 1.8))
            elif c == 9: kristal(0, 0, R.uniform(.7, 1.5), R.choice(['#9a4aee', '#3a9aee', '#e8953a']), 5, .3)
            else: tree(0, 0, 0, R.uniform(.8, 1.1), YAP[c] if (i + c) % 3 else '#3f6030', 'palm' if c == 1 and i % 2 else 'conifer' if (i + c) % 3 == 0 or c == 3 else 'oak')
    # ufukta çağın yerleşimi
    for i, (t, x, y) in enumerate(YER):
        with cerceve(Matrix.Translation((x, -y, hz(x, y) - .15)) @ Matrix.Rotation(.5 - .25 * i, 4, 'Z') @ Matrix.Scale(3.6, 4)): Y.BINA[t](c)
    [rock(mat('rock', '#8d8478' if c < 7 else '#4d6068' if c == 7 else '#a5664a' if c == 8 else '#6a5a9c', moss=.4 if c < 7 else 0.0), x, -y, 0, r) for x, y, r in ((-9.5, 9, .5), (-8.6, 9.6, .25), (10.5, 13, .7), (11.6, 12.4, .3), (-15, 20, .9))]
    flush(); sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; n = N(w); q = n.add('SeparateXYZ', {0: n.add('NewGeometry').outputs['Incoming']}).outputs[2]; q = n.math('MULTIPLY', q, -1.0); a, b = GOK[c]; col = n.mix(n.ramp(q, 0.0, .30), rgb(a), rgb(b)); tc = n.add('NewGeometry').outputs['Incoming']
    if c < 7: mp = n.add('Mapping', {'Vector': tc}); mp.inputs['Scale'].default_value = (1.0, 1.0, 3.6); cl = n.add('TexNoise', {'Vector': mp.outputs[0], 'Scale': 3.4, 'Detail': 9, 'Roughness': .58}).outputs[0]; col = n.mix(n.math('MULTIPLY', n.ramp(cl, .50, .72), .8), col, rgb('#fbf6ee' if c != 5 else '#a8a39c'))
    else:
        mp = n.add('TexVoronoi', {'Vector': tc, 'Scale': 95}); st = n.ramp(mp.outputs[0], .09, .03); nb = n.add('TexNoise', {'Vector': tc, 'Scale': 3.0, 'Detail': 8}).outputs[0]; col = n.mix(n.math('MULTIPLY', n.ramp(nb, .48, .75), .55), col, rgb({7: '#2fa8a0', 8: '#a8604a', 9: '#c06ad8'}[c])); col = n.mix(n.math('MULTIPLY', st, .9), col, (3, 3, 3, 1))
    n.l.new(col.outputs[0] if hasattr(col, 'outputs') else col, bg.inputs[0]); bg.inputs[1].default_value = {7: 1.0, 8: .9, 9: 1.1}.get(c, .95)
    l = bpy.data.lights.new('s', 'SUN'); l.energy = {7: 1.5, 9: 1.8, 5: 2.2}.get(c, 3.8); l.color = rgb({7: '#a8dcec', 8: '#ffd0a8', 9: '#d8b8ff', 0: '#ffd2a0', 1: '#ffdca8', 4: '#ffcfa8'}.get(c, '#fff0dc'))[:3]; l.angle = .05; o = bpy.data.objects.new('s', l); bpy.context.collection.objects.link(o); o.rotation_euler = Vector((-.9, -.75, .85)).to_track_quat('Z', 'Y').to_euler()
    # hava perspektifi
    st = setup(W, H, ornek, float(os.environ.get('OLCEK', 1))); st.render.film_transparent = False; st.view_settings.exposure = .3; cam = bpy.data.cameras.new('k'); cam.lens = 32; cam.clip_end = 500; cam.shift_y = -(.5 - .30) * H / W; o = bpy.data.objects.new('k', cam); bpy.context.collection.objects.link(o); st.camera = o; o.location = (0, -7.5, 3.6); o.rotation_euler = (math.pi / 2, 0, 0); shoot(yol)


def ot_zemin(c):
    m = bpy.data.materials.new('ot'); m.use_nodes = True; n = N(m); p = n.add('NewGeometry').outputs['Position']; a, b = OT[c]; n1 = n.add('TexNoise', {'Vector': p, 'Scale': .35, 'Detail': 8, 'Roughness': .65}).outputs[0]; n2 = n.add('TexNoise', {'Vector': p, 'Scale': 7.0, 'Detail': 8, 'Roughness': .7}).outputs[0]; col = n.mix(n.ramp(n1, .42, .62), rgb(b, .8), rgb(a, .75)); col = n.mix(n.math('MULTIPLY', n.ramp(n2, .35, .7), .6), n.mix(1, col, (.5, .5, .45, 1), 'MULTIPLY'), col); d = n.add('CameraData').outputs['View Z Depth']; sis = n.math('MULTIPLY', n.ramp(d, 25, 150), .72); col = n.mix(sis, col, rgb(GOK[c][0], .8)); s = n.n['Principled BSDF']; n.l.new(col, s.inputs['Base Color']); s.inputs['Roughness'].default_value = .95; bu = n.add('Bump', {'Height': n2, 'Strength': .5, 'Distance': .06}); n.l.new(bu.outputs[0], s.inputs['Normal']); return m


if __name__ == '__main__':
    import sys, os, time, traceback
    out = sys.argv[1]
    for i in sys.argv[2:]:
        p = i.split(':'); f = os.path.join(out, i.replace(':', '') + '.png'); t = time.time()
        try:
            if p[0] == 'agac': reset(11 + int(p[1]) * 3 + int(p[2])); agac(int(p[1]), int(p[2])); cekiz(76, 92, 34, 76, f, 3)
            elif p[0] == 'kaya': reset(31 + int(p[1]) * 2 + int(p[2])); kaya(int(p[1]), int(p[2])); cekiz(64, 44, 28, 26, f, 3)
            elif p[0] in ('temel', 'iskele'): n = int(p[1]); reset(3); santiye(n, p[0] == 'temel', int(p[2]) if len(p) > 2 else 1); cekiz(n * 64 + 70, n * 32 + 24 + 34 * n, n * 32 + 35, 34 * n, f, 2)
            elif p[0] == 'koylu': cek_koylu(*map(int, p[1:]), f)
            elif p[0] == 'simge': cek_simge(p[1], f)
            elif p[0] == 'savas': manzara(int(p[1]), f, int(os.environ.get('ORNEK', 16)))
            print(i, round(time.time() - t, 1), flush=True)
        except Exception: print('HATA', i); traceback.print_exc()
