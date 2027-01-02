"""Dönemine uygun şantiyeler (temel, iskele) ve nehir köprüleri."""
from yapilar import *
import imparator as I
from mimari import asker, halk

AD = ['#9a7446', '#9a7446', '#a07a4a', '#8f6a42', '#94704a', '#8a6844', '#b9a24a', '#8e979d', '#aab2ba', '#8f86d8']
TAS_ = [('rock', '#8d8478'), ('mud', '#b98d5c'), ('ashlar', '#c4b99f'), ('block', '#8d877b'), ('ashlar', '#b59a72'), ('brick', '#9a5038'), ('concrete', '#a7aaa8'), ('paint', '#dfe4e6'), ('panel', '#d3d7da'), ('panel', '#8f86c8')]


def isci(x, y, e, z=0): halk(x, y, ['#8a5f3a', '#e0d6be', '#e6dfcf', '#7a5a3a', '#7a3a4a', '#5a4a3a', '#e87a1a', '#35b0a5', '#dfe2e4', '#5a4a9a'][e], z); e in (6, 7) and dome(mat('paint', '#f2c81a' if e == 6 else '#ffffff', coat=.6), x, y, z + .235, .032)
def direk(w, x, y, h, r=.018): tube(w, (x, y, 0), (x, y, h), r, seg=8)


def iskele_(n, e):
    """Ön iki yüzde kat kat çalışma iskelesi."""
    a, b = .06, n - .06; H = .62 * n + .1
    if e >= 8:
        g = mat('glow', '#ffb04a' if e == 8 else '#c9a2ff', p=4); p = mat('panel', '#cfd3d8') if e == 8 else IV()
        for x, y in ((a, b), (b, b), (b, a)): tube(p, (x, y, 0), (x, y, H), .03, .02, 10); ball(g, x, y, H + .03, .035, 3)
        for z in (.25 * n, .48 * n): tube(g, (a, b, z), (b, b, z), .007, seg=6); tube(g, (b, a, z), (b, b, z), .007, seg=6)
        return
    w = wood(AD[e]) if e < 6 else mat('metal', AD[e]); t = mat('planks', '#a5804e', row=.05) if e < 7 else mat('metal', '#b9c2c6'); k = max(3, round(n * 2.2)); P = [a + (b - a) * i / k for i in range(k + 1)]
    for p in P:
        for q in (0, .11): direk(w, p, b - q, H + R.uniform(-.03, .05) * (e < 6), .014 if e < 6 else .009); direk(w, b - q, p, H + R.uniform(-.03, .05) * (e < 6), .014 if e < 6 else .009)
    zs = [.3 * i for i in range(1, int(H / .3) + 1)]
    for z in zs:
        for q in (0, .11): tube(w, (a - .05, b - q, z), (b + .05, b - q, z), .01, seg=6); tube(w, (b - q, a - .05, z), (b - q, b + .05, z), .01, seg=6)
        box(t, a, b - .115, z + .008, b - a, .12, .014, .002); box(t, b - .115, a, z + .008, .12, b - a, .014, .002)
    for i, z in enumerate(zs): j = i % k; tube(w, (P[j], b + .012, z - .3), (P[j + 1], b + .012, z), .008, seg=6); tube(w, (b + .012, P[j], z - .3), (b + .012, P[j + 1], z), .008, seg=6)
    if e < 6: [ball(mat('straw', '#b9a06a'), p, b + .012, z, .02, 2) for p in P[::2] for z in zs]  # ip bağları
    if e == 6: net = mat('clear', '#3a8a5a', a=.35); box(net, a + (b - a) * .5, b + .02, zs[0], (b - a) * .5, .004, H - zs[0], 0); tube(mat('paint', '#f2c81a'), (b + .05, a + .2, H * .9), (b + .05, a + .2, .15), .03)
    if e == 7: [tube(mat('glow', '#35e0d0', p=5), (a, b + .02, z + .03), (b, b + .02, z + .03), .005, seg=5) for z in zs]
    isci(P[1], b - .05, e, zs[0] + .02); len(zs) > 1 and isci(b - .05, P[1], e, zs[1] + .02); m = P[k // 2]; [tube(w, (m + q, b + .16, 0), (m + q, b + .02, zs[0] + .1), .008, seg=6) for q in (-.04, .04)]; [tube(w, (m - .04, b + .16 - .14 * z / (zs[0] + .1), z), (m + .04, b + .16 - .14 * z / (zs[0] + .1), z), .006, seg=5) for z in [.05 * i for i in range(1, 8)]]


def duvarlar(n, e, k, m):
    """Yarım örülmüş, üst kenarı basamaklı duvarlar."""
    t = .09; a, b = .22, n - .22; L = b - a; s = max(4, int(L / .16)); H = k * n
    for i in range(s):
        x = a + L * i / s; f = .75 + .25 * math.sin(i * 1.7 + e); box(m, x, a, .03, L / s + .002, t, H * f, .003); box(m, a, x, .03, t, L / s + .002, H * (1.6 - f) * .95, .003)
        if i < s * .7: box(m, b - t, x, .03, t, L / s + .002, H * .6 * f, .003)
        if i < s * .45: box(m, x, b - t, .03, L / s + .002, t, H * .4 * f, .003)


def vinc(x, y, h, e):
    """Çağın kaldırma aracı."""
    w = wood('#7a5636'); ip = mat('straw', '#b9a06a')
    if e < 3: [tube(w, (x + p, y + q, 0), (x, y, h), .022, .018) for p, q in ((-.16, .12), (.16, .12), (0, -.2))]; tube(ip, (x, y, h), (x, y, .3), .006); obox(mat(*TAS_[2]), (x, y, .24), (.18, .14, .12), (0, 0, 20), .005); tube(ip, (x, y, h), (x + .4, y + .35, .05), .005); isci(x + .42, y + .37, e)
    elif e < 5:  # ayak çarklı ahşap vinç
        direk(w, x, y, h, .035); tube(w, (x, y, h * .95), (x + .45, y + .25, h * 1.12), .026); tube(w, (x, y, h * .55), (x + .25, y + .14, h * 1.02), .018); tube(ip, (x + .43, y + .24, h * 1.1), (x + .43, y + .24, .34), .006); obox(mat(*TAS_[e]), (x + .43, y + .24, .27), (.18, .14, .13), (0, 0, 25), .005); wheel(x, y + .1, .3, .28, 'y', '#8a6440', .02, 10); wheel(x, y - .06, .3, .28, 'y', '#8a6440', .02, 10)
    elif e == 5: m = mat('metal', '#2f3436'); [tube(m, (x + p, y + q, 0), (x + p * .3, y + q * .3, h * 1.15), .014) for p in (-.1, .1) for q in (-.1, .1)]; [tube(m, (x - .09 + .01 * i, y + .1 - .01 * i, .16 * i), (x + .09 - .01 * i, y + .09 - .01 * i, .16 * i + .16), .007, seg=5) for i in range(int(h * 1.1 / .16))]; tube(m, (x, y, h * 1.12), (x + .5, y + .3, h * 1.3), .016); tube(m, (x + .48, y + .29, h * 1.28), (x + .48, y + .29, .4), .005); box(mat('metal', '#7a3a2a', rust=.6), x + .3, y + .26, .36, .36, .05, .04, .002); lathe(mat('metal', '#3a3530', rust=.3), x - .05, y + .28, [(.09, 0), (.09, .26), (.05, .32), (.04, .55)], 20)
    elif e == 6: c = mat('paint', '#f2b81a'); H = h * 1.5; [tube(c, (x + p * .05, y + q * .05, 0), (x + p * .05, y + q * .05, H), .008, seg=6) for p in (-1, 1) for q in (-1, 1)]; [tube(c, (x + .05 * (-1) ** i, y + .05, .1 * i), (x - .05 * (-1) ** i, y + .05, .1 * i + .1), .005, seg=5) for i in range(int(H / .1))]; [tube(c, (x + .05, y + .05 * (-1) ** i, .1 * i), (x + .05, y - .05 * (-1) ** i, .1 * i + .1), .005, seg=5) for i in range(int(H / .1))]; [tube(c, (x - .35, y, H + q), (x + 1.0, y, H + q * .4), .008, seg=6) for q in (0, .1)]; [tube(c, (x - .3 + .1 * i, y, H), (x - .25 + .1 * i, y, H + .08), .004, seg=5) for i in range(13)]; tube(c, (x, y, H), (x, y, H + .24), .01); [tube(c, (x, y, H + .24), (x + p, y, H + .05), .004, seg=5) for p in (-.33, .8)]; box(mat('concrete', '#7c7b78'), x - .36, y - .06, H - .1, .14, .12, .12, .004); box(mat('glass', '#16252d', sky='#8fc0d8'), x + .02, y - .06, H - .13, .1, .12, .12, .004); tube(mat('metal', '#222222'), (x + .7, y, H), (x + .7, y, .6), .004); box(mat('metal', '#8a4a30', rust=.5), x + .5, y - .02, .55, .4, .04, .04, .002)
    elif e == 7: arm(x, y, '#e0e4e6', 1.7)
    elif e == 8: arm(x, y, '#d9702a', 1.6)
    else: g = mat('glow', '#ffd98a', p=5); [(ball(IV(), x + math.cos(q) * .3, y + math.sin(q) * .3, h * .9 + .1 * math.sin(q * 2), .05, 3, (1.4, 1, .6)), tube(mat('glow', '#c9a2ff', p=3), (x + math.cos(q) * .3, y + math.sin(q) * .3, h * .9 + .1 * math.sin(q * 2)), (x + math.cos(q) * .1, y + math.sin(q) * .1, .2), .006, seg=5)) for q in (0, 1.6, 3.1, 4.7)]


def malzeme_(n, e):
    a = n - .5; y = .2 if n > 1 else .1
    if n < 2: return
    if e == 0: logs(.25, n - .55, 3, .6, .045); [sack(a, .3 + i * .14, 0) for i in range(2)]; put(mat('hide', '#8f6845'), [(a, .8, .02), (a + .35, .78, .02), (a + .38, 1.1, .02), (a + .05, 1.15, .02)], [(0, 1, 2, 3)])
    elif e == 1: [box(mat('mud', '#b98d5c'), .2 + (i % 5) * .13, n - .5 + i // 5 * .1, 0, .1, .07, .05, .003) for i in range(15)]; lathe(mat('mud', '#7a5636'), a + .1, n - .9, [(.22, 0), (.2, .05), (.001, .06)], 20); [pot(a + i * .12, n - .5, 0, .9) for i in range(2)]
    elif e < 5: [obox(mat(*TAS_[e]), (.3 + (i % 3) * .22, n - .42 + .0 * i, .06 + i // 3 * .12), (.19, .15, .11), (0, 0, R.uniform(-6, 6)), .006) for i in range(6)]; logs(a - .25, n - .85, 2, .5, .04); e > 2 and cart(a - .1, n - .5)
    elif e == 5: [box(mat('brick', '#9a5038'), .25, n - .5, 0, .5, .25, .22, .003)]; [barrel(a + .1 * (i % 2), n - .8 + .16 * i, 0, .06, .14) for i in range(3)]; [tube(mat('metal', '#7a3a2a', rust=.6), (.9, n - .3 - i * .07, .03), (1.5, n - .3 - i * .07, .03), .016, seg=6) for i in range(3)]
    elif e == 6: c = mat('paint', '#e8e4da'); box(mat('paint', '#d0702a'), a - .1, n - .62, .06, .24, .46, .08, .01); box(mat('paint', '#d0702a'), a - .1, n - .28, .12, .24, .12, .16, .01); tube(c, (a + .02, n - .6, .28), (a + .02, n - .32, .22), .11, .09, 20); [torus(mat('soil', '#151515'), (a + p, n - .5 + q, .04), .03, .014, (0, math.pi / 2), 16) for p in (-.1, .14) for q in (-.05, .25)]; [box(mat('concrete', '#b9b9b4'), .25 + i * .16, n - .45, 0, .13, .25, .1, .003) for i in range(3)]; [tube(mat('paint', '#e8502a'), (.9 + i * .2, n - .12, 0), (.9 + i * .2, n - .12, .1), .028, .004, 10) for i in range(3)]
    else: c = ['#35b0a5', '#d9702a', '#c9a2ff'][e - 7]; [crate_s(.25 + i * .27, n - .45, 0, c) for i in range(3)]; crate_s(.38, n - .45, .2, c)


def temel(n, e):
    """Baştan kurulan yapı: kazılmış alan, yarım duvarlar, iskelet, vinç, malzeme."""
    z = ('soil', '#8a6a48') if e < 6 else ('soil', '#9a8468') if e == 6 else ('concrete', '#8f9aa0') if e == 7 else ('soil', '#a8694c') if e == 8 else ('panel', '#5a5488'); box(mat(*z), .05, .05, 0, n - .1, n - .1, .025, .01); m = mat(*TAS_[e]); k = .34
    if e == 0:  # direk ve deri: çadır iskeleti
        c = n * .48; r = n * .34; w = wood('#7a5636'); [tube(w, (c + math.cos(i * .785) * r, c + math.sin(i * .785) * r, 0), (c - math.cos(i * .785) * .06, c - math.sin(i * .785) * .06, n * .62), .02, .014) for i in range(8)]; [torus(mat('straw', '#b9a06a'), (c, c, n * .62 * q), r * (1 - q) * 1.0, .012) for q in (.3, .55)]; put(mat('hide', '#a67f58'), [(c - r, c, 0), (c, c - r, 0), (c, c, n * .6), (c - r * .71, c - r * .71, 0)], [(0, 3, 2), (3, 1, 2)]); malzeme_(n, e); [isci(x, y, 0) for x, y in ((c + r * .9, c + r * .8), (c + r * 1.05, c + r * .3))]; return
    if e < 5: duvarlar(n, e, k, m)
    elif e == 5: duvarlar(n, e, k, m); w = mat('metal', '#5a3428', rust=.6); [direk(w, x, y, .62 * n, .02) for x in (.3, n / 2, n - .3) for y in (.3, n - .3)]; [tube(w, (.3, y, .6 * n), (n - .3, y, .6 * n), .018) for y in (.3, n - .3)]; [tube(w, (x, .3, .6 * n), (x, n - .3, .6 * n), .018) for x in (.3, n / 2, n - .3)]
    elif e == 6:  # betonarme karkas, filizler
        for j in range(2):
            zz = .3 * n * j + .03; [box(m, x, y, zz, .07, .07, .3 * n, .003) for x in (.22, n / 2 - .03, n - .29) for y in (.22, n / 2 - .03, n - .29)]; (box(m, .18, .18, zz + .3 * n - .02, n - .36, (n - .36) * (1 if j == 0 else .55), .05, .003))
        [tube(mat('metal', '#8a4a30', rust=.6), (x + p, y + q, .6 * n), (x + p, y + q, .6 * n + .16), .005, seg=5) for x in (.25, n / 2, n - .26) for y in (.25, n / 2) for p in (0, .03) for q in (0, .03)]; [box(wood('#c9a060'), .3 + i * .16, n - .24, .05, .015, .015, .28 * n, 0) for i in range(int((n - .6) / .16))]
    elif e == 7:  # üç boyutlu yazıcı: katman katman eğri duvar
        c = n * .48; [lathe(m, c, c, [(n * .33, .03 + i * .045), (n * .335, .05 + i * .045), (n * .33, .07 + i * .045), (n * .29, .07 + i * .045), (n * .29, .03 + i * .045)], 40) for i in range(int(.34 * n / .045))]; g = mat('metal', '#3a4650'); [direk(g, x, y, .75 * n, .022) for x in (.14, n - .14) for y in (.14, n - .14)]; [tube(g, (.14, y, .74 * n), (n - .14, y, .74 * n), .018) for y in (.14, n - .14)]; tube(g, (c, .14, .74 * n), (c, n - .14, .74 * n), .022); tube(g, (c, c + n * .3, .74 * n), (c, c + n * .3, .4 * n), .03, .012); ball(mat('glow', '#35e0d0', p=8), c, c + n * .3, .385 * n, .03, 3)
    elif e == 8: c = n * .48; p = mat('metal', '#aab2ba'); lathe(mat('panel', '#d8dbdf'), c, c, [(n * .36, .02), (n * .36, .16), (n * .33, .17)], 40, 'auto'); [ribs(p, c, c, .16, n * .34, n * .36, i * .5236) for i in range(12)]; [torus(p, (c, c, .16 + n * .36 * math.sin(q)), n * .34 * math.cos(q), .01) for q in (.5, 1.0)]; dome(mat('panel', '#d8dbdf'), c - .0, c, .16, n * .33, n * .16)
    else: c = n * .48; gl = mat('glow', '#c9a2ff', p=3); lathe(mat('metal', '#3b3560'), c, c, [(n * .4, .02), (n * .4, .07), (n * .34, .1)], 50); [torus(GOLD(), (c, c, .16 + .13 * n * i), n * (.3 - .04 * i), .014) for i in range(4)]; [path(gl, [(c + math.cos(q + t * .15) * n * (.3 - .03 * t), c + math.sin(q + t * .15) * n * (.3 - .03 * t), .1 + .13 * n * t * .7) for t in range(6)], .008) for q in [i * 1.0472 for i in range(6)]]
    if 0 < e < 7:
        w = wood(AD[e]) if e < 6 else mat('paint', '#3a6a9a'); q = mat('planks', '#a5804e', row=.05); H = (.44 if e < 5 else .6) * n; [direk(w, x, n - .12, H, .013) for x in [.15 + (n - .3) * i / 4 for i in range(5)]]; box(q, .12, n - .2, H * .6, n - .24, .1, .014, .002); isci(n * .35, n - .15, e, H * .6 + .014)
    n > 1 and vinc(.34 if e != 6 else .3, n * .45 if e > 2 else n * .62, .55 * n + .2, e); malzeme_(n, e); isci(n - .2, n * .52, e); n > 1 and isci(n * .62, n - .16, e)


def santiye(n, tam, e): temel(n, e) if tam else iskele_(n, e)


# ------------------------------------------------------------ köprü: nehir karosunun ortası köken, +x ya da +y yönünde uzanır
def kopru(eks, e):
    """Tam bir karoluk parça; yan yana gelince kesintisiz uzar. Her karoda bir ayak ve kemer."""
    P = (lambda u, v, z: (u, v, z)) if eks == 'x' else (lambda u, v, z: (v, u, z)); z = .3; g = .3  # g: yarım genişlik
    def K(m, a, b, v0, v1, z0, h, bev=.003): x0, y0 = P(a, v0, 0)[:2]; x1, y1 = P(b, v1, 0)[:2]; box(m, min(x0, x1), min(y0, y1), z0, abs(x1 - x0), abs(y1 - y0), h, bev)
    if e < 2 or e == 2 and 0:  # tomruk köprü
        w = wood('#7a5636'); [tube(w, P(-.5, v, z), P(.5, v, z), .045) for v in (-.2, .2)]; [tube(w, P(-.48 + i * .08, -g, z + .05), P(-.48 + i * .08, g, z + .05), .036, seg=9) for i in range(13)]; [tube(w, P(0, v, -.25), P(0, v, z), .045) for v in (-.24, .24)]; tube(w, P(0, -.3, z - .06), P(0, .3, z - .06), .035)
        if e == 1: [tube(w, P(u, v, z), P(u, v, z + .24), .014) for u in (-.4, 0, .4) for v in (-g, g)]; [tube(mat('straw', '#b9a06a'), P(-.5, v, z + .22), P(.5, v, z + .22), .012) for v in (-g, g)]
        return
    if e < 5:  # taş kemer köprü
        m = mat(*TAS_[e]); k = mat('ashlar', '#cfc4ac'); n = 14
        for s in (-1, 1):  # kemerli yan yüz
            v = s * g; V, F = [], []
            for i in range(n + 1): t = math.pi * i / n; u = -math.cos(t) * .36; V += [P(u, v, -.28 + .48 * math.sin(t)), P(u, v, z + .04)]
            F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]; put(m, V, F); path(k, [P(-math.cos(math.pi * i / n) * .37, v + s * .008, -.28 + .49 * math.sin(math.pi * i / n)) for i in range(n + 1)], .02)
            [K(m, a, b, v - .001, v + .001, -.28, z + .32, 0) for a, b in ((-.5, -.36), (.36, .5))]; K(k, -.5, .5, v - .035, v + .035, z + .04, .13, .006); [K(k, u, u + .07, v - .045, v + .045, z + .17, .03, .004) for u in (-.45, -.2, .05, .3)] if e > 2 else 0
        put(m, [P(-math.cos(math.pi * i / n) * .36, v, -.28 + .48 * math.sin(math.pi * i / n)) for v in (-g, g) for i in range(n + 1)], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]); K(mat('ashlar', '#b9ad95', row=.07), -.5, .5, -g, g, z, .045, .001)
        for s in (-.5, .5): K(m, s - .001 if s > 0 else s, s if s > 0 else s + .001, -g, g, -.28, z + .3, 0)
        for s in (-1, 1): prism(m, [P(-.5, s * g, 0)[:2], P(-.38, s * g, 0)[:2], P(-.5, s * (g + .12), 0)[:2]], -.28, .42, .004); prism(m, [P(.5, s * g, 0)[:2], P(.38, s * g, 0)[:2], P(.5, s * (g + .12), 0)[:2]], -.28, .42, .004)
        return
    if e < 7:  # demir kafes / betonarme
        d = mat('metal', '#3a4a44', rust=.3) if e == 5 else mat('concrete', '#b5b5b0'); K(mat('planks', '#7a5c40') if e == 5 else mat('concrete', '#6f7274'), -.5, .5, -g, g, z, .04, .001); K(mat('brick', '#8c4630') if e == 5 else d, -.09, .09, -g - .03, g + .03, -.3, z + .28, .006)
        for v in (-g, g):
            K(d, -.5, .5, v - .025, v + .025, z - .06, .1, .002)
            if e == 5: tube(d, P(-.5, v, z + .3), P(.5, v, z + .3), .018); [tube(d, P(-.5 + i * .25, v, z), P(-.25 + i * .25, v, z + .3), .01) for i in range(4)]; [tube(d, P(-.5 + i * .25, v, z + .3), P(-.25 + i * .25, v, z), .01) for i in range(4)]; [tube(d, P(-.5 + i * .25, v, z), P(-.5 + i * .25, v, z + .3), .01) for i in range(5)]
            else: [tube(mat('metal', '#c5ccd2'), P(-.5, v, z + q), P(.5, v, z + q), .007, seg=6) for q in (.1, .16)]; [tube(mat('metal', '#c5ccd2'), P(u, v, z), P(u, v, z + .17), .009, seg=6) for u in (-.4, -.13, .13, .4)]
        if e == 6: [K(mat('paint', '#f0ece0'), -.42 + i * .28, -.28 + i * .28, -.008, .008, z + .04, .002, 0) for i in range(3)]; [(tube(mat('metal', '#8d969b'), P(0, v, z), P(0, v, z + .5), .01), ball(mat('glow', '#fff2d2', p=8), *P(0, v * .8, z + .5), .018, 2)) for v in (-g,)]
        return
    c = {7: '#35e0d0', 8: '#ffb04a', 9: '#c9a2ff'}[e]; gl = mat('glow', c, p=5); d = {7: mat('paint', '#dfe4e6', coat=.6), 8: mat('panel', '#d3d7da'), 9: IV()}[e]  # ışıklı köprüler
    K(mat('metal', '#3a4650') if e < 9 else mat('clear', '#b9a2ff', a=.5), -.5, .5, -g + .02, g - .02, z, .04, .002); [K(d, -.5, .5, v - .04, v + .04, z - .04, .11, .01) for v in (-g, g)]; [K(gl, -.5, .5, v - .008, v + .008, z + .07, .012, 0) for v in (-g, g)]
    if e < 9: lathe(d, 0, 0, [(.2, -.3), (.1, -.1), (.1, z - .1), (.26, z - .02)], 24); [(tube(d, P(0, v, z), P(0, v * 1.15, z + .55), .022, .01), [tube(mat('metal', '#c5ccd2'), P(0, v * (1 + .15 * q), z + .55 * q), P(u, v, z + .06), .004, seg=4) for q, u in ((.95, -.48), (.95, .48), (.75, -.3), (.75, .3))]) for v in (-g, g)]
    else: [torus(GOLD(), (0, 0, z - .12), .2 + .07 * i, .01) for i in range(2)]; ball(mat('gem', c, p=2), 0, 0, z - .14, .08, 3); [(ball(mat('gem', c, p=2), *P(u, v, z + .2), .03, 2)) for u in (-.3, .3) for v in (-g, g)]


def cek_kopru(eks, e, yol, ornek):
    w, h, ox, oy = 150, 132, 52, 84; reset(7 + e); I.E[0] = e; kopru(eks, e); flush(); light(amb=.85 if e < 8 else .7, sky='#a9c6e6' if e < 7 else '#8fa0d8', sun=4.6, shadow=False); setup(w, h, ornek, 2); iso_camera(w, h, ox + 23, oy); shoot(yol)


def cek_santiye(ad, n, e, yol, ornek):
    reset(3 + n + e); I.A[0], I.E[0] = 'osmanli', e; santiye(n, ad == 'temel', e); flush(); light(amb=.85 if e < 8 else .7, sky='#a9c6e6' if e < 7 else '#8fa0d8', sun=4.6); w, h = n * 64 + 90, n * 32 + 34 * n + 60 + 24; setup(w, h, ornek, 2); iso_camera(w, h, w / 2, 34 * n + 60); shoot(yol)


if __name__ == '__main__':
    import sys, os, traceback
    for i in sys.argv[2:]:
        p = i.split(':')
        try: cek_kopru(p[1], int(p[2]), os.path.join(sys.argv[1], f'kop{p[1]}{p[2]}.png'), int(os.environ.get('ORNEK', 24))) if p[0] == 'kopru' else cek_santiye(p[0], int(p[1]), int(p[2]), os.path.join(sys.argv[1], f'{p[0]}{p[2]}{p[1]}.png'), int(os.environ.get('ORNEK', 18)))
        except Exception: print('HATA', i); traceback.print_exc()
