"""On çağın on binası. Her işlev binayı 0..n kareye kurar."""
from atolye import *

GLASS = dict(lit=.35, glow='#ffc36b', power=1.4)
g_old = lambda: mat('glass', '#1c1a18', sky='#5f6a70', **GLASS)
wood = lambda c='#6b4a2f': mat('wood', c)


# ------------------------------------------------------------ gövdeler (çağın mimarisi)
def tent(x, y, r, h, col='#a98560', deco='#7c3b26'):
    """Deri kaplı çadır: direk sırtları, dikişler, açık kapı."""
    n = 72; poles = 9; rows = 14; v, f = [], []; da = 0.9
    for j in range(rows + 1):
        t = j / rows
        for i in range(n):
            a = 2 * math.pi * i / n; rib = abs(math.sin(a * poles / 2)); q = r * (1 - t * .93) * (1 - .075 * rib * math.sin(math.pi * min(1, t * 1.25 + .1))) + .006 * math.sin(a * 23 + t * 17); v.append((x + math.cos(a) * q, y + math.sin(a) * q, h * t))
    for j in range(rows):
        for i in range(n):
            a = 2 * math.pi * (i + .5) / n; opening = abs((a - da + math.pi) % (2 * math.pi) - math.pi) < .27 * (1 - j / 8)
            if j < 8 and opening: continue
            f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    put(mat('hide', col), v, f, 0, True); cyl(mat('cloth', '#1a120c'), x, y, 0, r * .8, h * .62, r * .2)
    for i in range(poles):
        a = 2 * math.pi * (i + .5) / poles; tube(wood('#5a4029'), (x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, 0), (x - math.cos(a) * r * .2, y - math.sin(a) * r * .2, h * 1.24), .012, .008)
    for t, c in ((.3, deco), (.36, '#d8c49a'), (.7, deco)):
        q = r * (1 - t * .93) * .985; torus(mat('cloth', c), (x, y, h * t), q, .008, seg=60, sides=6)
    for i in range(16):
        a = 2 * math.pi * i / 16
        if abs((a - da + math.pi) % (2 * math.pi) - math.pi) > .35: rock(mat('rock', '#8d867a'), x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05, 0, .035)
    for s in (-1, 1):
        a = da + s * .3; a2 = da + s * .52; put(mat('hide', col), [(x + math.cos(a) * r, y + math.sin(a) * r, 0), (x + math.cos(a2) * r * 1.12, y + math.sin(a2) * r * 1.12, .02), (x + math.cos(da) * r * .52, y + math.sin(da) * r * .52, h * .5)], [(0, 1, 2)])


def mud(x, y, w, d, h, z=0, dr=True, col='#b98d5c'):
    m, bw = mat('mud', col), wood('#4f3520'); box(m, x, y, z, w, d, h, .022)
    t = .05
    for a in ((x, y, w, t), (x, y + d - t, w, t), (x, y, t, d), (x + w - t, y, t, d)): box(m, a[0], a[1], z + h - .01, a[2], a[3], .075, .018)
    box(mat('soil', '#a8835a'), x + t, y + t, z + h, w - 2 * t, d - 2 * t, .012, 0)
    for i in range(max(3, int(w / .16))): q = x + w * (i + .5) / max(3, int(w / .16)); tube(bw, (q, y + d - .02, z + h - .06), (q, y + d + .06 + R.random() * .02, z + h - .06), .014)
    for i in range(max(3, int(d / .16))): q = y + d * (i + .5) / max(3, int(d / .16)); tube(bw, (x + w - .02, q, z + h - .06), (x + w + .06 + R.random() * .02, q, z + h - .06), .014)
    dk = mat('soil', '#2a1c12')
    if dr: fbox(dk, 'y', x, y, w, d, w * .42, z, .16, min(.32, h * .62), .003, .02, .01); fbox(bw, 'y', x, y, w, d, w * .42 - .04, z + min(.32, h * .62), .24, .03, .02, .05); fbox(mat('cloth', '#9c3f2a'), 'y', x, y, w, d, w * .42, z + min(.32, h * .62) * .3, .075, min(.32, h * .62) * .7, .012, .01, 0)
    for side, L in (('y', w), ('x', d)):
        for u in ((.16, .8) if side == 'y' else (.25, .72)):
            if L > .5: fbox(dk, side, x, y, w, d, L * u - .035, z + h * .55, .075, .085, .003, .02, .008); fbox(bw, side, x, y, w, d, L * u - .06, z + h * .55 + .085, .125, .018, .012, .03)


def column(x, y, z, h, r=.034, m=None):
    m = m or mat('plaster', '#ddd5c4'); seg = 32; v, f = [], []; rows = 6
    for j in range(rows + 1):
        t = j / rows; q = r * (1 - .16 * t + .03 * math.sin(math.pi * t))
        for i in range(seg): a = 2 * math.pi * i / seg; k = q * (1 - .1 * (i % 2)); v.append((x + math.cos(a) * k, y + math.sin(a) * k, z + .025 + (h - .06) * t))
    f = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(rows) for i in range(seg)]; put(m, v, f)
    cyl(m, x, y, z, r * 1.35, .025); lathe(m, x, y, [(r * .9, z + h - .04), (r * 1.4, z + h - .018)], 20); box(m, x - r * 1.45, y - r * 1.45, z + h - .02, r * 2.9, r * 2.9, .02, .002)


def temple(x, y, w, d, h, roof='#985c45', z=0, wall='#d9cfba'):
    s = mat('ashlar', '#cfc6b3', mortar='#8f8778'); p = mat('plaster', '#e0d8c7')
    for i in range(3): box(s, x + i * .035, y + i * .035, z + i * .035, w - i * .07, d - i * .07, .036, .004)
    z0 = z + .105; b = .15; box(mat('plaster', wall), x + b, y + b, z0, w - 2 * b, d - 2 * b, h - .08, .004); box(mat('paint', '#8f3528', wear=.6), x + b - .003, y + b - .003, z0, w - 2 * b + .006, d - 2 * b + .006, h * .22, .002)
    e = .085; nx, ny = max(4, round(w / .24)), max(3, round(d / .24)); H = h - .1
    for i in range(nx): column(x + e + (w - 2 * e) * i / (nx - 1), y + d - e, z0, H); column(x + e + (w - 2 * e) * i / (nx - 1), y + e, z0, H)
    for i in range(1, ny - 1): column(x + w - e, y + e + (d - 2 * e) * i / (ny - 1), z0, H); column(x + e, y + e + (d - 2 * e) * i / (ny - 1), z0, H)
    door(x + b, y + b, w - 2 * b, d - 2 * b, (w - 2 * b) / 2 - .08, .16, h * .55, wood('#4a2c1a'), p, z0)
    door(x + b, y + b, w - 2 * b, d - 2 * b, (d - 2 * b) / 2 - .07, .14, h * .5, wood('#4a2c1a'), p, z0, 'x')
    zt = z0 + H; box(p, x + .03, y + .03, zt, w - .06, d - .06, .05, .004); box(mat('paint', '#7d8f9c', wear=.5), x + .028, y + .028, zt + .05, w - .056, d - .056, .035, .002); box(p, x, y, zt + .085, w, d, .028, .004)
    for i in range(int(w / .1)): box(p, x + .05 + i * .1, y + d - .03, zt + .05, .03, .012, .035, .001)
    for i in range(int(d / .1)): box(p, x + w - .03, y + .05 + i * .1, zt + .05, .012, .03, .035, .001)
    gable(mat('tile', roof), x, y, zt + .113, w, d, d * .24, p, p, .03, .055, .07, 'round'); return zt + .113 + d * .24


def timber(x, y, w, d, h, roof='#4b5766', z=0, stone=.38, slope=.62, chim=True):
    st, pl, tb = mat('block', '#8f897d', mortar='#6f685c'), mat('plaster', '#d9c7a1'), wood('#3b281a'); hs = h * stone; ov = .04
    box(st, x, y, z, w, d, hs, .01); box(pl, x - ov, y - ov, z + hs, w + 2 * ov, d + 2 * ov, h - hs, .006); X, Y, W, D, Z, H = x - ov, y - ov, w + 2 * ov, d + 2 * ov, z + hs, h - hs
    for side, L in (('y', W), ('x', D)):
        for u in (0, H - .04): fbox(tb, side, X, Y, W, D, 0, Z + u, L, .04, .014, .03)
        n = max(2, round(L / .3))
        for i in range(n + 1): fbox(tb, side, X, Y, W, D, min(L - .035, max(0, L * i / n - .0175)), Z, .035, H, .013, .03)
        P = (lambda u, q: (X + u, Y + D + .008, Z + q)) if side == 'y' else (lambda u, q: (X + W + .008, Y + u, Z + q))
        for i in range(n):
            u0, u1 = L * i / n, L * (i + 1) / n
            if i % 2 == 0 and n > 1: tube(tb, P(u0 + .02, .03), P(u1 - .02, H - .04), .014, seg=4)
            else: window(side, X, Y, W, D, (u0 + u1) / 2 - .05, Z + H * .3, .1, H * .42, tb, g_old(), None, 1)
        for i in range(int(L / .13)): q = P(.05 + i * .13, -.015); tube(tb, (q[0] - (.05 if side == 'x' else 0), q[1] - (.05 if side == 'y' else 0), q[2]), q, .016, seg=4)
    door(x, y, w, d, w * .4, .17, hs * .92 if hs > .25 else .27, mat('vplanks', '#5a3a22'), tb, z)
    gable(mat('slate', roof), X, Y, z + h, W, D, D * slope, pl, tb, .08, .06, .06, 'flat')
    if chim: cz = z + h; box(st, x + w * .18, y + d * .2, cz, .13, .13, D * slope + .14, .008); box(st, x + w * .18 - .015, y + d * .2 - .015, cz + D * slope + .12, .16, .16, .03, .005)
    return z + h + D * slope


def palazzo(x, y, w, d, h, roof='#9c5a42', z=0, wall='#d9ae72', dr=True, floors=None):
    p, t = mat('plaster', wall), mat('plaster', '#e6dcc6'); f = floors or max(1, round(h / .42)); box(p, x, y, z, w, d, h, .004); box(mat('ashlar', '#b9a88a'), x - .012, y - .012, z, w + .024, d + .024, .1, .005)
    for a, b in ((x, y + d), (x + w, y + d), (x + w, y)):
        for i in range(int(h / .075)): s = .055 if i % 2 else .038; box(t, a - s, b - s, z + i * .075 + .005, 2 * s if a == x + w or a == x else s, 2 * s, .064, .003) if False else box(t, a - (s if a == x + w else .01), b - (s if b == y + d else .01), z + i * .075 + .005, s + .01, s + .01, .064, .003)
    for i in range(1, f): box(t, x - .015, y - .015, z + h * i / f - .012, w + .03, d + .03, .024, .004)
    box(t, x - .035, y - .035, z + h - .03, w + .07, d + .07, .04, .006)
    for i in range(int((w + .06) / .07)): box(t, x - .02 + i * .07, y + d, z + h - .055, .025, .03, .028, .001)
    for i in range(int((d + .06) / .07)): box(t, x + w, y - .02 + i * .07, z + h - .055, .03, .025, .028, .001)
    n0 = max(1, round(3 * w)); mid = n0 // 2
    windows(x, y, z, w, d, h, 3, f, .1, .17, t, g_old(), (lambda s, i, j, n: dr and s == 'y' and j == 0 and i == mid), sill=t, arch=True, shutters=wood('#3f5a4c'))
    if dr: door(x, y, w, d, w * (mid + .5) / n0 - .08, .16, .28, mat('vplanks', '#53301d'), t, z)
    if roof: hip(mat('tile', roof), x, y, z + h + .01, w, d, min(w, d) * .3)
    return z + h + min(w, d) * .3


def factory(x, y, w, d, h, z=0, roof='flat', floors=None, brick='#8c4630', dr=True):
    b, s = mat('brick', brick, mortar='#8d8274'), mat('concrete', '#a59d90'); box(b, x, y, z, w, d, h, .004); box(s, x - .012, y - .012, z, w + .024, d + .024, .05, .004); f = floors or max(1, round(h / .38)); fr = mat('paint', '#2f3b38')
    windows(x, y, z + .05, w, d, h - .1, 4, f, .13, (h - .1) / f * .56, fr, mat('glass', '#20282a', sky='#8fa3a8', lit=.4, glow='#ffbf62', power=1.6), None, sill=s, bars=2)
    for side, L in (('y', w), ('x', d)):
        n = max(1, round(4 * L))
        for i in range(n + 1): fbox(b, side, x, y, w, d, min(L - .05, max(0, L * i / n - .025)), z, .05, h, .022, .03, .003)
    box(b, x - .02, y - .02, z + h, w + .04, d + .04, .05, .004); box(s, x - .035, y - .035, z + h + .05, w + .07, d + .07, .025, .004)
    if roof == 'saw':
        n = max(2, round(w / .38)); mt = mat('metal', '#6d7275', rust=.35)
        for i in range(n):
            a, c_ = x + w * i / n, x + w * (i + 1) / n; Z = z + h + .06; put(mt, [(a, y, Z), (c_, y, Z), (c_, y, Z + .24), (a, y + d, Z), (c_, y + d, Z), (c_, y + d, Z + .24)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (0, 3, 4, 1)], .004); put(mat('glass', '#26343a', sky='#a9c4cc'), [(c_ + .003, y + .03, Z + .03), (c_ + .003, y + d - .03, Z + .03), (c_ + .003, y + d - .03, Z + .21), (c_ + .003, y + .03, Z + .21)], [(0, 1, 2, 3)])
    else:
        box(mat('concrete', '#5f5c59'), x + .02, y + .02, z + h + .045, w - .04, d - .04, .02, 0); box(b, x + w * .2, y + d * .2, z + h + .06, .14, .14, .3, .004); cyl(mat('metal', '#7c7f80', rust=.5), x + w * .65, y + d * .4, z + h + .06, .09, .16)
    return z + h + .08


def stack(x, y, h, r=.09, col='#8a4833'):
    lathe(mat('brick', col), x, y, [(r * 1.45, 0), (r * 1.45, .12), (r * 1.15, .14), (r * .82, h - .06), (r * 1.05, h - .05), (r * 1.05, h)], 26); cyl(mat('soil', '#0d0c0b'), x, y, h - .003, r * .78, .006)


def office(x, y, w, d, h, z=0, style=0, floors=None):
    c, g = mat('concrete', ('#c9c8c2', '#b3aea4', '#dcdad4')[style % 3]), mat('glass', '#27495c', sky='#a8cde2', lit=.12, glow='#ffd48a', power=.7, cell=.05); f = floors or max(2, round(h / .16)); al = mat('metal', '#aeb6bb')
    box(g, x + .02, y + .02, z, w - .04, d - .04, h, .002)
    for i in range(f + 1): box(c, x, y, z + h * i / f - .014, w, d, .028, .003)
    for side, L in (('y', w), ('x', d)):
        n = max(3, round(L / .11))
        for i in range(n + 1):
            heavy = style != 1 or i % 3 == 0; fbox(c if heavy and i % (3 if style == 0 else 2) == 0 else al, side, x, y, w, d, min(L - .012, max(0, L * i / n - .006)), z, .016 if heavy else .008, h, .004, .024, 0)
    box(c, x, y, z + h, w, d, .055, .004); box(mat('concrete', '#7c7b78'), x + .03, y + .03, z + h + .05, w - .06, d - .06, .008, 0)
    ac = mat('paint', '#c7cbcc'); Z = z + h + .055
    box(ac, x + w * .16, y + d * .18, Z, w * .28, d * .26, .13, .005); cyl(mat('metal', '#565c5f'), x + w * .3, y + d * .31, Z + .13, .055, .012)
    for i in range(2): box(ac, x + w * .6, y + d * (.2 + .3 * i), Z, .13, .11, .08, .004); cyl(mat('metal', '#3d4244'), x + w * .6 + .065, y + d * (.2 + .3 * i) + .055, Z + .08, .04, .006)
    tube(al, (x + w * .5, y + d * .7, Z), (x + w * .5, y + d * .7, Z + .34), .006); fbox(mat('glass', '#16252d', sky='#7fb0c8', lit=.9, glow='#ffe2ab', power=1.4), 'y', x, y, w, d, w * .3, z + .01, w * .4, .13, .012, .02); fbox(al, 'y', x, y, w, d, w * .26, z + .145, w * .48, .014, .09, .1); return Z


def smart(x, y, w, d, h, z=0, glow='#35e0d0', green=True, floors=None):
    g = mat('glass', '#0d2430', sky='#3f7f96', lit=.3, glow='#ffd48a', power=.55, cell=.055); fr = mat('metal', '#3a4650'); wh = mat('paint', '#d6dde0', coat=.6); gl = mat('glow', glow, p=5); f = floors or max(2, round(h / .24)); ch = .09
    P = lambda k: [(x + k, y + k), (x + w - ch, y + k), (x + w - k, y + ch), (x + w - k, y + d - ch), (x + w - ch, y + d - k), (x + ch, y + d - k), (x + k, y + d - ch)]
    prism(g, P(.03), z, h)
    for i in range(f + 1): prism(wh, P(0), z + h * i / f - .018, .034, .004); prism(gl, P(-.002), z + h * i / f - .024, .006, 0)
    for i in range(1, 9): fbox(fr, 'y', x, y, w, d, ch + (w - 2 * ch) * i / 9, z, .008, h, -.022, .012, 0); fbox(fr, 'x', x, y, w, d, ch + (d - 2 * ch) * i / 9, z, .008, h, -.022, .012, 0)
    Z = z + h + .016
    if green:
        lf = mat('leaf', '#4f9a3c')
        for i in range(1, f): scatter(lf, [(x + ch + R.random() * (w - 2 * ch), y + d + R.random() * .02, z + h * i / f + .02 - R.random() * .05) for _ in range(int(220 * w))], .018); scatter(lf, [(x + w + R.random() * .02, y + ch + R.random() * (d - 2 * ch), z + h * i / f + .02 - R.random() * .05) for _ in range(int(220 * d))], .018)
        tree(x + w * .28, y + d * .3, Z, .4, '#4f9a3c'); tree(x + w * .3, y + d * .7, Z, .32, '#62aa46')
    solar(x + w * .5, y + d * .16, Z, w * .36, d * .3, .07); solar(x + w * .5, y + d * .54, Z, w * .36, d * .3, .07); return Z


def pod(x, y, r, h, z=0, glass='#6fa6d6', stripe='#d9702a', lit=True):
    p = mat('panel', '#d8dbdf'); dk = mat('metal', '#4b525a')
    for i in range(6): a = i * 1.047 + .3; tube(dk, (x + math.cos(a) * r * 1.02, y + math.sin(a) * r * 1.02, z), (x + math.cos(a) * r * .8, y + math.sin(a) * r * .8, z + h * .5), .02); cyl(dk, x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05, z, .04, .02)
    lathe(p, x, y, [(r * .86, z + .05), (r, z + .1), (r, z + h), (r * .93, z + h + .04)], 48); lathe(mat('paint', stripe, coat=.4), x, y, [(r * 1.004, z + h * .8), (r * 1.004, z + h * .8 + .035)], 48)
    n = max(8, int(r * 26)); g = mat('glass', '#122736', sky='#6fa9c9', lit=.6, glow='#ffd9a0', power=2)
    for i in range(n):
        a = 2 * math.pi * i / n
        if math.cos(a) + math.sin(a) > -.7: obox(g, (x + math.cos(a) * r, y - 0 + math.sin(a) * r, z + h * .5), (.016, 2 * r * math.pi / n * .5, h * .26), (0, 0, math.degrees(a)), .003)
    R0 = r * .93; dome(mat('panel', '#e3e5e8', w=.2, h=.12), x, y, z + h + .04, R0, r * .5); dome(mat('glass', glass, sky='#cfe6f7'), x, y, z + h + .04 + r * .5 * .55, R0 * .8, r * .42)
    for i in range(12):
        a = 2 * math.pi * i / 12; q = None
        for t in range(8): b = t / 7 * 1.5; s = (x + math.cos(a) * R0 * .805 * math.cos(b), y + math.sin(a) * R0 * .805 * math.cos(b), z + h + .04 + r * .275 + r * .424 * math.sin(b)); q and tube(p, q, s, .007, seg=5); q = s
    a = .9; ax, ay = x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05; obox(p, (ax, ay, z + .13), (.18, .2, .26), (0, 0, math.degrees(a)), .02); obox(mat('paint', stripe), (ax + math.cos(a) * .092, ay + math.sin(a) * .092, z + .12), (.01, .11, .19), (0, 0, math.degrees(a)), .01)
    return z + h + .04 + r * .7


IV = lambda: mat('paint', '#d9d3e6', coat=1, wear=.08, rough=.25)
GOLD = lambda: mat('metal', '#d9a441', polish=1)


def spire(x, y, r, h, glow='#7fd8ff', z=0, ring=True):
    """Galaksi çağı: koyu cam çekirdek, sedef kanat kaburgalar, altın kuşaklar."""
    iv, go, gl, gm = IV(), GOLD(), mat('glow', glow, p=3.5), mat('gem', glow, p=.9); dk = mat('metal', '#3b3560'); core = mat('glass', '#141034', sky='#6a62b8', lit=.3, glow='#ffc870', power=1.3, cell=.035)
    lathe(dk, x, y, [(r * 1.1, z), (r * 1.1, z + .05), (r * .92, z + .09)], 48); torus(gl, (x, y, z + .075), r * 1.0, .007); lathe(iv, x, y, [(r * .88, z + .09), (r * .8, z + .16), (r * .6, z + .2)], 48)
    b0, H = z + .18, h; fn = lambda t: r * (.56 - .3 * t + .1 * math.sin(math.pi * min(1, t * 1.6)))
    lathe(core, x, y, [(fn(i / 12), b0 + H * .72 * i / 12) for i in range(13)], 40)
    for i in range(1, 12): torus(dk, (x, y, b0 + H * .72 * i / 12), fn(i / 12) * 1.005, .006, seg=40, sides=5)
    for k in range(5):
        a = k * 2 * math.pi / 5 + .16; q = None; n = 22
        for i in range(n + 1):
            t = i / n; tt = t * 1.0; rr = (r * (.98 - .1 * t) if t < .08 else r * (.62 + .33 * (1 - t) ** 3.2 - .16 * t + .1 * math.sin(math.pi * t))) * (1 if t < .8 else 1 - (t - .8) * 1.2); b = a + t * .9; s = Vector((x + math.cos(b) * rr, y + math.sin(b) * rr, b0 - .06 + H * .86 * tt)); w = r * .13 * (1 - .75 * t) + .012
            if q:
                o0, o1 = Vector((math.cos(q[1]), math.sin(q[1]), 0)), Vector((math.cos(b), math.sin(b), 0)); s0, s1 = Vector((-o0.y, o0.x, 0)), Vector((-o1.y, o1.x, 0)); p0, w0 = q[0], q[2]
                put(iv, [tuple(p) for p in (p0 - s0 * w0 * .4, p0 + o0 * w0 * .5, p0 + s0 * w0 * .4, p0 - o0 * w0 * .4, s - s1 * w * .4, s + o1 * w * .5, s + s1 * w * .4, s - o1 * w * .4)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 0, 'auto'); tube(go, tuple(p0 + o0 * w0 * .52), tuple(s + o1 * w * .52), .006, seg=5)
            q = (s, b, w)
    c = b0 + H * .72; lathe(iv, x, y, [(fn(1) * .9, c - .02), (r * .5, c + .03), (r * .52, c + .06), (r * .3, c + .09)], 40); torus(gl, (x, y, c + .045), r * .52, .006); ball(gm, x, y, c + .1 + r * .2, r * .24, 4); lathe(go, x, y, [(.03 * r / .5, c + .1 + r * .4), (.012, c + H * .2 + r * .4), (.002, c + H * .34 + r * .4)], 12)
    if ring: torus(go, (x, y, b0 + H * .52), r * .98, .014, (.14, .1)); torus(gl, (x, y, b0 + H * .52), r * .98 + .016, .0045, (.14, .1))


def hall(e, x, y, w, d, h, **k):
    if e == 0: tent(x + w / 2, y + d / 2, min(w, d) * .5, max(.7, h))
    elif e == 1: mud(x, y, w, d, h)
    elif e == 2: temple(x, y, w, d, h, **k)
    elif e == 3: timber(x, y, w, d, h, **k)
    elif e == 4: palazzo(x, y, w, d, h, **k)
    elif e == 5: factory(x, y, w, d, h, **k)
    elif e == 6: office(x, y, w, d, h, **k)
    elif e == 7: smart(x, y, w, d, h, **k)
    elif e == 8: pod(x + w / 2, y + d / 2, min(w, d) * .5, h, **k)
    else: spire(x + w / 2, y + d / 2, min(w, d) * .5, h, **k)


# ------------------------------------------------------------ küçük eşyalar
def yard(e, n, m=.05):
    c = [('soil', '#8a6a48'), ('soil', '#a98458'), ('ashlar', '#b8ad98'), ('block', '#8b857a'), ('ashlar', '#c4b08e'), ('block', '#6e6a66'), ('concrete', '#a3a39f'), ('concrete', '#53646c'), ('panel', '#8d8f95'), ('panel', '#5a5488')][e]
    box(mat(*c), m, m, 0, n - 2 * m, n - 2 * m, .03, .01)


def lamp(x, y, e):
    if e < 3: tube(wood(), (x, y, 0), (x, y, .34), .012); lathe(mat('glow', '#ff7a1a', p=3), x, y, [(.02, .34), (.03, .37), (.004, .45)], 10)
    elif e < 6: tube(mat('metal', '#2b2d2c'), (x, y, 0), (x, y, .42), .009); ball(mat('glow', '#ffcf7a', p=8), x, y, .45, .026, 2); cyl(mat('metal', '#2b2d2c'), x, y, .475, .03, .02, .004)
    else: tube(mat('metal', '#8d969b'), (x, y, 0), (x, y, .5), .008); tube(mat('metal', '#8d969b'), (x, y, .5), (x + .05, y + .05, .52), .006); ball(mat('glow', '#fff2d2' if e < 7 else '#7ff5ea', p=9), x + .05, y + .05, .51, .016, 2)


def rack(x, y):
    for a in (0, .4): tube(wood(), (x + a, y, 0), (x + a, y, .34), .014)
    tube(wood(), (x, y, .3), (x + .4, y, .3), .012)
    for i in range(5): tube(wood('#8a6a42'), (x + .05 + i * .075, y + .06, 0), (x + .05 + i * .075, y - .01, .48), .007); lathe(mat('metal', '#a9adb0'), x + .05 + i * .075, y - .012, [(.012, .47), (.018, .5), (.002, .56)], 8)


def target(x, y, s=1.0):
    for a in (-.1, .1): tube(wood(), (x + a, y - .06, 0), (x + a * .4, y, .4 * s), .012)
    for i, (r, c) in enumerate(((.13, '#d9c79a'), (.1, '#a8362a'), (.065, '#e0d2ab'), (.03, '#a8362a'))):
        v = [(x, y + .03 + i * .004, .27 * s)] + [(x + math.cos(a) * r * s, y + .03 + i * .004, .27 * s + math.sin(a) * r * s) for a in [2 * math.pi * j / 28 for j in range(28)]]; put(mat('straw' if i == 0 else 'cloth', c), v, [(0, j + 1, (j + 1) % 28 + 1) for j in range(28)])
    torus(mat('straw', '#b9985a'), (x, y + .015, .27 * s), .13 * s, .022, (math.pi / 2, 0), 28)


def stall(x, y, w, d, col, goods=0):
    for a, b in ((0, 0), (w, 0), (0, d), (w, d)): tube(wood(), (x + a, y + b, 0), (x + a, y + b, .4 if b else .5), .012)
    n = 8; seg = 5
    for i in range(n):
        v, m = [], mat('cloth', col if i % 2 else '#e2d8c2')
        for j in range(seg + 1): t = j / seg; zz = .52 - .12 * t - .03 * math.sin(math.pi * t); v += [(x - .03 + (w + .06) * i / n, y - .03 + (d + .1) * t, zz), (x - .03 + (w + .06) * (i + 1) / n, y - .03 + (d + .1) * t, zz)]
        v += [(v[-2][0], v[-2][1] + .004, v[-2][2] - .055), (v[-1][0], v[-1][1] + .004, v[-1][2] - .055)]; put(m, v, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(seg + 1)], 0, False)
    box(mat('planks', '#7a5836'), x + .02, y + d * .35, 0, w - .04, d * .5, .19, .004)
    for i in range(max(3, int(w / .11))):
        q = x + .07 + i * .11
        if q > x + w - .05: break
        box(wood('#8d6a44'), q - .045, y + d * .42, .19, .09, d * .36, .02, .002); c = ('#c8402c', '#d99a2b', '#7a9a35', '#7a3f63', '#d8c48a')[(i + goods) % 5]
        for _ in range(16): ball(mat('paint', c), q + R.uniform(-.032, .032), y + d * .6 + R.uniform(-.055, .055), .222 + R.random() * .018, .015, 2)


def coin_sign(x, y, z, r=.13):
    g = GOLD() if True else None; tube(mat('metal', '#3a3530'), (x, y, z - r * 1.8), (x, y, z - r), .012)
    n = 40; c = Vector((x, y, z)); u, v_ = Vector((.707, -.707, 0)), Vector((0, 0, 1)); nn = Vector((.707, .707, 0))
    for rr, a, b in ((r, -.018, .018), (r * .8, .018, .024)):
        V = [tuple(c + u * math.cos(t) * rr + v_ * math.sin(t) * rr + nn * q) for q in (a, b) for t in [2 * math.pi * i / n for i in range(n)]]; put(g, V, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], .004)


def logs(x, y, n, L=.7, r=.06, col='#6b4b30'):
    end = mat('straw', '#c79f6b')
    for j in range(n):
        for i in range(n - j):
            b, z = y + i * r * 2 + j * r, r + j * r * 1.75; e = R.uniform(-.03, .03); tube(mat('wood', col), (x + e, b, z), (x + L + e, b, z), r, r * .95, 14); v = [(x + L + e + .002, b, z)] + [(x + L + e + .002, b + math.cos(t) * r * .86, z + math.sin(t) * r * .86) for t in [2 * math.pi * k / 14 for k in range(14)]]; put(end, v, [(0, k + 1, (k + 1) % 14 + 1) for k in range(14)])


def heap(x, y, s, col, ore=None, n=16):
    for i in range(n): a, q = R.random() * 6.3, R.random() ** .6 * s; rock(mat('rock', col, moss=0.0), x + math.cos(a) * q, y + math.sin(a) * q, max(0, (s - q) * .55), s * R.uniform(.16, .34))
    if ore:
        for i in range(n): a, q = R.uniform(-.3, 1.9), R.random() ** .5 * s; rock(mat('metal', ore, rust=.2), x + math.cos(a) * q, y + math.sin(a) * q, max(.02, (s - q) * .75 + .05), s * .11)


def cliff(x, y, w, d, h, col):
    m = mat('rock', col, moss=.35); n = int(9 * w * d) + 6
    for i in range(n): a, b = R.random(), R.random(); rock(m, x + a * w, y + b * d, 0, h * (.55 + .5 * R.random()) * (1.15 - .55 * max(a, b)), flat=1.0)


def cart(x, y, fill='#8a8178'):
    p = mat('planks', '#6d4c30'); box(p, x, y, .09, .32, .2, .02, .002)
    for a in ((0, 0, .32, .015), (0, .185, .32, .015), (0, 0, .015, .2), (.305, 0, .015, .2)): box(p, x + a[0], y + a[1], .1, a[2], a[3], .09, .002)
    for a in (.07, .25):
        for b in (-.01, .21): torus(mat('metal', '#4a4440', rust=.6), (x + a, y + b, .065), .055, .01, (math.pi / 2, 0), 20); tube(mat('metal', '#4a4440'), (x + a, y + b - .01, .065), (x + a, y + b + .01, .065), .02)
    for _ in range(9): rock(mat('rock', fill, moss=0.0), x + R.uniform(.05, .27), y + R.uniform(.04, .16), .13, .055)


def tank(x, y, r, h, col='#cfd3d3', stripe=None):
    m = mat('metal', col, rust=.25, metal=.6); lathe(m, x, y, [(r, 0), (r, h), (r * .7, h + r * .16), (.01, h + r * .22)], 36)
    for i in range(1, 4): torus(m, (x, y, h * i / 4), r, .006, seg=40, sides=6)
    torus(mat('metal', '#8b9296'), (x, y, h + .06), r * .98, .005, seg=40, sides=5)
    for i in range(10): a = i * .628; tube(mat('metal', '#8b9296'), (x + math.cos(a) * r * .98, y + math.sin(a) * r * .98, h), (x + math.cos(a) * r * .98, y + math.sin(a) * r * .98, h + .06), .004, seg=5)
    for i in range(int(h / .035)): tube(mat('metal', '#8b9296'), (x + r * .55, y + r * .86, .02 + i * .035), (x + r * .69, y + r * .75, .02 + i * .035), .004, seg=5)
    if stripe: lathe(mat('paint', stripe), x, y, [(r * 1.004, h * .55), (r * 1.004, h * .67)], 36)


def silo(x, y, r, h, col='#dde2e4', gl=None):
    lathe(mat('panel', col), x, y, [(r, 0), (r, h)], 36); dome(mat('paint', col), x, y, h, r, r * .6); torus(mat('metal', '#6d757b'), (x, y, h), r, .01, seg=40)
    if gl: torus(mat('glow', gl, p=5), (x, y, h * .6), r, .008, seg=40)


# ------------------------------------------------------------ binalar
def merkez(e):
    n = 3; k = [None, 0, 1, 2, 3, 4, 5, 6, 7, 8]
    if e == 0:
        tent(.85, .85, .66, 1.45, '#a67f58'); tent(2.3, .75, .46, 1.0, '#b08d64'); tent(.7, 2.3, .46, .95, '#997250'); fire(1.75, 1.85, 0, 1.15)
        tube(wood('#6b4a30'), (2.6, 1.7, 0), (2.6, 1.7, 1.15), .075, .06); [torus(mat('paint', c, wear=.6), (2.6, 1.7, z), .075, .02, seg=24) for z, c in ((.25, '#b5432a'), (.5, '#e0d3b0'), (.8, '#b5432a'))]; ball(mat('bone', '#e8dfc8'), 2.6, 1.7, 1.24, .1, 3, (1, 1.1, .9), .12)
        for s in (-1, 1): path(mat('bone', '#e0d5ba'), [(2.6 + s * .07, 1.7 - s * .07, 1.26), (2.6 + s * .2, 1.7 - s * .2, 1.36), (2.6 + s * .22, 1.7 - s * .22, 1.52)], .02)
        for a, b in ((1.3, 2.2), (2.2, 2.35), (1.25, 1.55)): tube(wood('#5b402a'), (a, b, .05), (a + .32, b - .05, .05), .05)
        for i in range(3): tube(wood(), (1.6 + i * .2, .35, 0), (1.6 + i * .2, .35, .45), .012)
        tube(wood(), (1.55, .35, .44), (2.05, .35, .44), .01); [put(mat('hide', '#8f6845'), [(1.62 + i * .2, .36, .43), (1.76 + i * .2, .36, .43), (1.78 + i * .2, .37, .14), (1.68 + i * .2, .37, .08), (1.6 + i * .2, .37, .16)], [(0, 1, 2, 3, 4)]) for i in range(2)]
        sack(1.3, .4, 0); pot(2.75, 1.3, 0); pot(2.85, 1.42, 0, .8); return
    yard(e, n)
    if e == 1:
        mud(.35, .35, 2.1, 2.1, .62); mud(.65, .6, 1.4, 1.35, .5, .62); mud(.95, .8, .8, .75, .42, 1.12); [mud(a, b, .42, .42, 1.0, 0, False) for a, b in ((.15, .15), (2.35, .15), (.15, 2.35), (2.3, 2.3))]
        for i in range(9): box(mat('mud', '#b08657'), 1.15, 2.45 + i * .045, 0, .5, .05, .56 - i * .06, .008)
        flag(2.5, 2.5, 1.05, .6, '#b8602a'); flag(.36, 2.56, 1.05, .5, '#b8602a'); [pot(2.62 + .1 * (i % 2), 1.3 + i * .16, .03) for i in range(4)]
    elif e == 2:
        box(mat('ashlar', '#c7bca6'), .2, .2, .03, 2.6, 2.6, .2, .01); temple(.5, .45, 2.0, 1.7, .95, z=.23)
        for i in range(5): box(mat('ashlar', '#d2c8b4'), 1.0, 2.75 + i * .035, .03, 1.0, .05, .18 - i * .036, .004)
        for a, b in ((.45, 2.5), (2.5, 2.5)): box(mat('ashlar', '#d2c8b4'), a - .1, b - .1, .23, .2, .2, .16, .005); lathe(mat('metal', '#a9793a'), a, b, [(.03, .39), (.05, .45), (.1, .52), (.1, .54)], 18); lathe(mat('glow', '#ff7a1a', p=3), a, b, [(.07, .53), (.05, .62), (.005, .75)], 10)
        tree(.35, 1.0, .2, .45, '#39592c', 'conifer'); tree(2.72, 1.3, .2, .45, '#39592c', 'conifer')
    elif e == 3:
        st, top = mat('block', '#8d877b', mortar='#6b6559'), mat('slate', '#46546a')
        def tw(x, y, r, h):
            lathe(st, x, y, [(r * 1.1, 0), (r, .16), (r, h), (r * 1.18, h + .07), (r * 1.18, h + .16)], 36)
            for i in range(12): a = i * .5236; obox(st, (x + math.cos(a) * r * 1.12, y + math.sin(a) * r * 1.12, h + .2), (.05, r * .32, .1), (0, 0, math.degrees(a)), .005)
            conical(top, x, y, h + .16, r * 1.02, r * 2.6); tube(wood(), (x, y, h + .16 + r * 2.5), (x, y, h + r * 2.6 + .4), .006)
            for a in (.785, 1.9, -.3): obox(mat('soil', '#14100d'), (x + math.cos(a) * r, y + math.sin(a) * r, h * .62), (.02, .035, .16), (0, 0, math.degrees(a)), 0)
        def wall(x, y, w, d, h):
            box(st, x, y, 0, w, d, h, .01); L = max(w, d); m = int(L / .13)
            for i in range(m): (box(st, x + i * .13 + .02, y, h, .075, d, .075, .005) if w > d else box(st, x, y + i * .13 + .02, h, w, .075, .075, .005))
        tw(.4, .4, .27, 1.3); wall(.4, .33, 2.2, .14, .75); wall(.33, .4, .14, 2.2, .75); timber(.75, .7, 1.45, 1.15, 1.05, stone=.6, slope=.55); box(st, 1.0, .75, 1.0, .55, .55, .95, .01); hip(top, 1.0, .75, 1.95, .55, .55, .6, .05, .06, .06, 'flat'); window('y', 1.0, .75, .55, .55, .2, 1.45, .13, .26, st, g_old(), arch=True); window('x', 1.0, .75, .55, .55, .2, 1.45, .13, .26, st, g_old(), arch=True)
        tw(2.6, .4, .27, 1.05); tw(.4, 2.6, .27, 1.05); wall(2.53, .4, .14, 2.2, .62); wall(.4, 2.53, .8, .14, .62); wall(1.85, 2.53, .75, .14, .62); [box(st, a, 2.42, 0, .3, .36, .95, .012) for a in (1.02, 1.72)]; box(st, 1.3, 2.46, .5, .45, .28, .45, .01); fbox(mat('vplanks', '#4a2f1c'), 'y', 1.3, 2.4, .45, .3, 0, 0, .45, .5, .0, .03); tw(2.6, 2.6, .29, .95)
        for i in range(8): box(st, 1.03 + i * .13, 2.44, .95, .08, .32, .08, .005)
        flag(1.17, 2.6, .98, .6, '#2f5fa0'); flag(1.87, 2.6, .98, .6, '#2f5fa0')
    elif e == 4:
        palazzo(.4, .4, 2.2, 2.0, .95); t = mat('plaster', '#e6dcc6'); cu = mat('metal', '#5d8f80', rust=.1, metal=.35); lathe(mat('plaster', '#d9ae72'), 1.5, 1.35, [(.46, 1.2), (.46, 1.68)], 40); [column(1.5 + math.cos(a) * .47, 1.35 + math.sin(a) * .47, 1.32, .36, .025) for a in [i * .449 for i in range(14)]]; lathe(t, 1.5, 1.35, [(.52, 1.67), (.52, 1.73), (.47, 1.75)], 40); dome(cu, 1.5, 1.35, 1.74, .46, .56)
        for i in range(12): a = i * .5236; q = None; [((q and tube(t, q, s, .013, seg=6)), (q := s)) for s in [(1.5 + math.cos(a) * .465 * math.cos(b), 1.35 + math.sin(a) * .465 * math.cos(b), 1.74 + .565 * math.sin(b)) for b in [j * .16 for j in range(10)]]] if False else ribs(t, 1.5, 1.35, 1.74, .465, .565, a)
        cyl(t, 1.5, 1.35, 2.28, .1, .16); dome(cu, 1.5, 1.35, 2.44, .11, .13); ball(GOLD(), 1.5, 1.35, 2.62, .035, 2)
        for i in range(5): box(t, 1.0, 2.4 + i * .05, 0, 1.0, .06, .2 - i * .04, .004)
        [column(1.08 + i * .28, 2.55, .2, .5, .032) for i in range(4)]; box(t, 1.0, 2.38, .7, 1.0, .26, .07, .005); put(t, [(1.0, 2.64, .77), (2.0, 2.64, .77), (1.5, 2.64, .98), (1.0, 2.38, .77), (2.0, 2.38, .77), (1.5, 2.38, .98)], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2)], .004)
        [tree(a, b, .03, .38, '#3f6b30', 'conifer') for a, b in ((.3, 2.65), (.65, 2.72), (2.4, 2.72), (2.75, 2.55), (2.8, 1.5), (2.8, .8))]; flag(1.5, 1.35, 2.62, .4, '#a8344a', .7)
    elif e == 5:
        factory(.35, .45, 2.3, 1.5, .95); factory(.95, .85, 1.1, 1.35, 1.25, brick='#96503a'); b, s = mat('brick', '#96503a'), mat('concrete', '#b3a996'); box(b, 1.2, 1.3, 1.25, .6, .6, 1.05, .006)
        for z in (1.6, 2.27): box(s, 1.17, 1.27, z, .66, .66, .05, .006)
        for sd in 'yx':
            c = Vector((1.5, 1.905, 1.98)) if sd == 'y' else Vector((1.805, 1.6, 1.98)); u = Vector((1, 0, 0)) if sd == 'y' else Vector((0, 1, 0)); o = Vector((0, 1, 0)) if sd == 'y' else Vector((1, 0, 0))
            for r, m, q in ((.21, mat('metal', '#3d3a36'), 0), (.18, mat('glow', '#f4e6c0', p=1.1), .008)): put(m, [tuple(c + o * q)] + [tuple(c + o * q + u * math.cos(a) * r + Vector((0, 0, math.sin(a) * r))) for a in [2 * math.pi * i / 36 for i in range(36)]], [(0, i + 1, (i + 1) % 36 + 1) for i in range(36)])
            for a, L in ((1.1, .15), (2.6, .1)): tube(mat('metal', '#1a1817'), tuple(c + o * .014), tuple(c + o * .014 + u * math.cos(a) * L + Vector((0, 0, math.sin(a) * L))), .008, seg=5)
        hip(mat('slate', '#4b5558'), 1.2, 1.3, 2.32, .6, .6, .62, .04, .06, .05, 'flat'); tube(mat('metal', '#3a3530'), (1.5, 1.6, 2.9), (1.5, 1.6, 3.2), .008); stack(.55, .3, 1.75); [lamp(a, 2.65, 5) for a in (.5, 1.0, 2.0, 2.5)]; [tree(a, b, .03, .5, '#4e6b30') for a, b in ((.35, 2.35), (2.72, 2.3))]; flag(2.3, 2.6, .03, .9, '#8a5a2a')
        for i in range(4): box(s, 1.2, 2.2 + i * .05, 0, .6, .06, .16 - i * .04, .004)
    elif e == 6:
        office(.3, .3, 2.4, 1.0, 1.15); office(.3, .3, .85, 2.3, .85, style=2); office(1.15, .55, 1.0, 1.0, 2.25, style=1); c = mat('concrete', '#d2cfc7'); box(c, 1.25, 1.85, 0, 1.35, .8, .1, .006); lathe(mat('glass', '#3a5f73', sky='#b9d6e4', lit=.4, glow='#ffe2ab'), 1.9, 2.15, [(.4, .1), (.4, .45)], 40); lathe(c, 1.9, 2.15, [(.46, .45), (.46, .5)], 40); dome(mat('metal', '#b9c2c6'), 1.9, 2.15, .5, .42, .26); [column(1.9 + math.cos(a) * .44, 2.15 + math.sin(a) * .44, .1, .36, .02, c) for a in [i * .3927 for i in range(16)]]; dish(1.35, .8, 2.3, .8); [flag(1.35 + i * .2, 2.78, 0, .7, q, .6, '#c9ced0') for i, q in enumerate(('#b8392f', '#e2ddd0', '#2f6db0'))]; [tree(a, b, 0, .5, '#4c7c34') for a, b in ((2.75, 1.6), (2.78, .7), (.5, 2.78), (.95, 2.78))]
    elif e == 7:
        smart(.3, .3, 1.0, 1.0, 1.5); smart(1.65, .3, 1.0, 1.0, 1.15); smart(.3, 1.65, 1.0, 1.0, .95); smart(1.0, .95, 1.1, 1.1, 2.45, green=False); gl = mat('glow', '#35e0d0', p=6); torus(mat('metal', '#cfd8dc'), (1.55, 1.5, 2.85), .42, .025); torus(gl, (1.55, 1.5, 2.85), .45, .008); [tube(mat('metal', '#cfd8dc'), (1.55, 1.5, 2.48), (1.55 + math.cos(a) * .42, 1.5 + math.sin(a) * .42, 2.85), .01) for a in (.5, 2.6, 4.7)]; box(mat('water', '#0e3f49'), 1.75, 1.95, .03, .85, .75, .012, 0); [box(mat('paint', '#d6dde0'), *q, .05, .005) for q in ((1.7, 1.9, .03, .95, .05), (1.7, 2.7, .03, .95, .05), (1.7, 1.9, .03, .05, .85), (2.6, 1.9, .03, .05, .85))]; [tree(a, b, .03, .5, '#3f8f4c') for a, b in ((1.4, 2.6), (.4, 2.8), (2.8, 1.5))]
    elif e == 8:
        p = mat('panel', '#cfd3d8'); [tube(p, a, b, .11, seg=20) for a, b in (((.65, .65, .2), (1.6, 1.6, .22)), ((2.4, .6, .18), (1.6, 1.6, .22)), ((.6, 2.4, .18), (1.6, 1.6, .22)))]; pod(.65, .65, .5, .5); pod(2.4, .6, .42, .4); pod(.6, 2.4, .42, .4); z = pod(1.65, 1.65, .85, .8, glass='#d79a5a'); tube(mat('metal', '#aab2ba'), (1.65, 1.65, z - .05), (1.65, 1.65, z + .7), .015, .005); [torus(mat('metal', '#aab2ba'), (1.65, 1.65, z + .2 + i * .15), .07 - i * .015, .006, seg=24) for i in range(3)]; ball(mat('glow', '#ff4a30', p=12), 1.65, 1.65, z + .72, .022, 2); dish(.65, .65, 1.02, .9); solar(2.05, 2.45, .15, .75, .4); flag(2.85, 1.4, 0, .8, '#d9702a', .8, '#c9ced0')
    else:
        [spire(a, b, .36, h) for a, b, h in ((.45, .45, 1.35), (2.55, .5, 1.1), (.5, 2.55, 1.1))]; lathe(mat('metal', '#3b3560'), 1.55, 1.55, [(1.12, 0), (1.12, .06), (1.0, .12), (.8, .14)], 60); torus(mat('glow', '#7fd8ff', p=6), (1.55, 1.55, .12), 1.02, .01); spire(1.55, 1.55, .72, 2.75, z=.12); torus(GOLD(), (1.55, 1.55, 1.05), 1.08, .03, (.1, -.12)); torus(mat('glow', '#ffd98a', p=5), (1.55, 1.55, 1.05), 1.115, .008, (.1, -.12)); [spire(1.55 + math.cos(a) * .95, 1.55 + math.sin(a) * .95, .13, .6, '#ffb3f0', .06, False) for a in (.1, .785, 1.47)]


def ribs(m, x, y, z, r, h, a):
    q = None
    for j in range(10): b = j * .165; s = (x + math.cos(a) * r * math.cos(b), y + math.sin(a) * r * math.cos(b), z + h * math.sin(b)); q and tube(m, q, s, .013, seg=6); q = s


def ev(e):
    if e == 0: tent(1.28, .6, .55, 1.12, '#b08d64'); tent(.55, 1.32, .48, .95, '#9d7753', '#3f5a63'); fire(1.45, 1.55, 0, .6); [tube(wood('#5b402a'), (.15 + i * .06, .35, .04), (.2 + i * .06, .7, .04), .03) for i in range(5)]; pot(1.8, 1.25, 0); return
    if e == 1: mud(.75, .15, 1.05, .9, .55); mud(.95, .22, .6, .55, .42, .55, False); mud(.12, .85, .85, .8, .48); tube(wood(), (1.5, 1.24, 0), (1.5, 1.07, .66), .012); tube(wood(), (1.62, 1.24, 0), (1.62, 1.07, .66), .012); [tube(wood(), (1.5, 1.23 - i * .032, .06 + i * .11), (1.62, 1.23 - i * .032, .06 + i * .11), .008) for i in range(6)]; [pot(1.15 + i * .13, 1.55 + (i % 2) * .1, 0) for i in range(4)]; tree(1.7, 1.65, 0, .7, '#7f9a3f', 'palm')
    elif e == 2:
        def dom(x, y, w, d, h): box(mat('plaster', '#ded3bb'), x, y, 0, w, d, h, .005); box(mat('paint', '#96412c', wear=.6), x - .003, y - .003, 0, w + .006, d + .006, h * .28, .002); windows(x, y, h * .3, w, d, h * .6, 2.6, 1, .1, .13, wood('#6b4a2f'), mat('soil', '#1c1510'), (lambda s, i, j, n: s == 'y' and i == n // 2)); door(x, y, w, d, w * .5 - .07, .15, .3, wood('#4a2c1a'), mat('plaster', '#efe7d5')); gable(mat('tile', '#9c6048'), x, y, h, w, d, d * .27, mat('plaster', '#ded3bb'), wood(), .07, .055, .07, 'round')
        dom(.2, .2, 1.2, .8, .62); dom(.8, 1.0, .95, .72, .5); box(mat('plaster', '#d8ccb2'), .15, 1.05, 0, .06, .75, .22, .006); box(mat('plaster', '#d8ccb2'), .15, 1.76, 0, .65, .06, .22, .006); tree(.48, 1.42, 0, .6, '#3b5c2d', 'conifer'); [pot(.75, 1.2 + i * .14, 0) for i in range(3)]; tree(1.75, .5, 0, .6, '#7f8f55')
    elif e == 3: timber(.6, .18, 1.2, .8, .72); timber(.14, 1.0, .8, .62, .5, '#54606e', chim=False); logs(1.15, 1.12, 3, .5, .04); barrel(1.08, 1.6, 0); tree(1.75, 1.65, 0, .75, '#5c8034'); crop(1.2, 1.55, .4, .3, '#6d8a3a', 2, .08)
    elif e == 4: palazzo(.85, .2, .95, .95, 1.1); palazzo(.18, .75, .7, .95, .68, wall='#cf8f63'); tree(1.25, 1.55, 0, .6, '#5c8034', fruit='#d9822a'); tree(1.72, 1.6, 0, .6, '#3f6f33', 'conifer'); [pot(1.0 + i * .12, 1.35, 0, .9) for i in range(2)]
    elif e == 5: factory(.85, .18, .95, .95, 1.25, floors=4); factory(.15, .85, .8, .9, .92, floors=3, brick='#7b4334'); [box(mat('metal', '#2c2f2f'), 1.8, .3, .32 * i + .3, .12, .6, .012, 0) for i in range(3)]; [tube(mat('metal', '#2c2f2f'), (1.91, .3 + j * .1, .32 * i + .31), (1.91, .3 + j * .1, .32 * i + .41), .004, seg=4) for i in range(3) for j in range(7)]; lamp(1.15, 1.6, 5); tree(1.65, 1.6, 0, .6, '#688a3a'); tree(1.3, 1.35, 0, .5, '#688a3a')
    elif e == 6: office(1.0, .15, .82, .85, 1.75, floors=11, style=2); office(.15, .95, .82, .82, 1.2, floors=8); [tree(a, b, 0, .5, '#5c8f3c') for a, b in ((1.75, 1.2), (1.15, 1.75), (1.72, 1.72))]; box(mat('concrete', '#8f8f8c'), 1.05, 1.12, 0, .55, .5, .02, .003); car(1.1, 1.17, '#a83228'); car(1.36, 1.2, '#2f4f78')
    elif e == 7: smart(.98, .15, .85, .85, 1.7); smart(.15, .98, .85, .85, 1.15); tree(1.35, 1.4, 0, .6, '#4fa552'); tree(1.72, 1.65, 0, .5, '#5fb55a'); lamp(1.2, 1.75, 7)
    elif e == 8: pod(1.35, .6, .48, .45); pod(.56, 1.35, .42, .38, stripe='#3b78b0'); tube(mat('panel', '#cfd3d8'), (1.3, .65, .18), (.6, 1.3, .18), .09, seg=18); solar(1.2, 1.4, .1, .55, .4); [rock(mat('rock', '#9a6a52', moss=0.0), .25 + i * .1, .45 + .1 * (i % 2), 0, .06) for i in range(5)]
    else: spire(1.4, .55, .44, 1.6, '#8fe3ff'); spire(.55, 1.4, .4, 1.15, '#c9a2ff')


def car(x, y, col):
    p = mat('paint', col, coat=1, rough=.2, wear=.05); box(p, x, y, .035, .2, .36, .06, .02); box(mat('glass', '#0f171b', sky='#7d97a5'), x + .015, y + .08, .09, .17, .2, .055, .022); box(p, x + .02, y + .1, .138, .16, .15, .012, .005)
    for a in (.0, .2):
        for b in (.07, .29): torus(mat('soil', '#151515'), (x + a, y + b, .037), .026, .013, (0, math.pi / 2), 18)
    box(mat('glow', '#fff1cc', p=5), x + .02, y + .357, .06, .035, .006, .018, 0); box(mat('glow', '#fff1cc', p=5), x + .145, y + .357, .06, .035, .006, .018, 0)


def gida(e):
    if e == 0:
        tent(.55, .55, .42, .85, '#a88259'); m = mat('leaf', '#5d7d2c')
        for a, b in ((1.4, .4), (1.75, .75), (1.1, 1.0), (1.6, 1.25), (.45, 1.35), (.95, 1.6), (1.45, 1.75)):
            pts = [(a + R.gauss(0, .11), b + R.gauss(0, .11), abs(R.gauss(.12, .09))) for _ in range(520)]; ball(mat('leaf', '#1c2b10'), a, b, .1, .12, 2); scatter(m, pts, .02); [ball(mat('paint', '#b3202a'), a + R.gauss(.03, .11), b + R.gauss(.03, .11), .1 + R.random() * .16, .016, 2) for _ in range(16)]
        for a, b in ((.85, 1.1), (1.0, 1.25)): lathe(mat('straw', '#a98146'), a, b, [(.06, 0), (.085, .08), (.09, .1)], 18); [ball(mat('paint', '#b3202a'), a + R.gauss(0, .035), b + R.gauss(0, .035), .105, .017, 2) for _ in range(20)]
    elif e == 1: mud(.12, .12, .8, .7, .5); crop(1.05, .1, .85, .82, '#d9b04a', 5, .2); crop(.1, 1.02, 1.8, .88, '#dfba55', 6, .22); [lathe(mat('straw', '#c9a24a'), .28 + i * .22, .92, [(.05, 0), (.07, .1), (.035, .15), (.075, .22)], 14) for i in range(3)]
    elif e == 2:
        temple_s = lambda: (box(mat('plaster', '#ded3bb'), .15, .15, 0, .85, .65, .5, .005), door(.15, .15, .85, .65, .35, .15, .3, wood('#4a2c1a'), mat('plaster', '#efe7d5')), gable(mat('tile', '#9c6048'), .15, .15, .5, .85, .65, .19, mat('plaster', '#ded3bb'), wood(), .06, .055, .07, 'round')); temple_s()
        box(mat('soil', '#93714c'), .05, .95, 0, 1.9, .95, .012, .004); [tree(a, b, 0, .6, '#7d8c58', fruit='#3a2b3f') for a, b in ((1.35, .4), (1.78, .72), (.35, 1.2), (.85, 1.3), (1.35, 1.15), (1.78, 1.4), (.6, 1.72), (1.15, 1.75))]; [pot(1.1 + i * .1, .85, 0) for i in range(2)]
    elif e == 3:
        crop(1.08, .1, .82, .85, '#d6ac48', 5); crop(.1, 1.08, .85, .82, '#7d9a3d', 6, .12); crop(1.05, 1.08, .85, .82, '#d9b04a', 5, .21); s = mat('block', '#a39b8c'); lathe(s, .55, .55, [(.36, 0), (.33, .3), (.26, .95), (.25, 1.0)], 32); conical(mat('slate', '#5b3e2c'), .55, .55, 1.0, .33, .36); door(.35, .35, .4, .5, .13, .14, .28, mat('vplanks', '#5a3a22'), wood()); c = Vector((.55, .9, 1.0)); tube(wood(), (.55, .55, 1.0), tuple(c + Vector((0, .06, 0))), .03)
        for i in range(4):
            a = i * math.pi / 2 + .5; u = Vector((math.cos(a), 0, math.sin(a))); q = Vector((-math.sin(a), 0, math.cos(a))); tube(wood(), tuple(c), tuple(c + u * .78), .012); put(mat('cloth', '#d8cba9'), [tuple(c + u * r + q * s_ + Vector((0, .008, 0))) for r, s_ in ((.18, .01), (.76, .01), (.76, .17), (.18, .17))], [(0, 1, 2, 3)]); [tube(wood(), tuple(c + u * r + Vector((0, .012, 0))), tuple(c + u * r + q * .17 + Vector((0, .012, 0))), .005, seg=4) for r in [.18 + j * .083 for j in range(8)]]; tube(wood(), tuple(c + u * .18 + q * .17), tuple(c + u * .76 + q * .17), .006, seg=4)
    elif e == 4: palazzo(.15, .15, .85, .7, .6); box(mat('soil', '#7f6040'), .05, .98, 0, 1.9, .95, .012, .004); [tree(a, b, 0, .62, '#3f6d2a', fruit=f) for a, b, f in ((1.35, .38, '#d9641f'), (1.78, .7, '#c42f26'), (.35, 1.2, '#d9641f'), (.88, 1.22, '#c42f26'), (1.42, 1.15, '#d9641f'), (1.8, 1.5, '#c42f26'), (.62, 1.72, '#d9641f'), (1.2, 1.72, '#d9641f'))]; crate(1.1, .75, 0, .16); [ball(mat('paint', '#d9641f'), 1.18 + R.gauss(0, .03), .83 + R.gauss(0, .03), .16, .02, 2) for _ in range(14)]
    elif e == 5: factory(.15, .15, 1.3, .8, .72, roof='saw'); stack(1.68, .35, 1.55, .08); crop(.1, 1.12, .95, .78, '#c9a344', 5, .17); [crate(1.2 + (i % 2) * .24, 1.2, i // 2 * .21, .22) for i in range(4)]; [cyl(mat('metal', '#c3c8c9', polish=1), 1.22 + (i % 4) * .13, 1.62 + i // 4 * .13, 0, .045, .11) for i in range(8)]; [lathe(mat('paint', '#b8392f'), 1.22 + (i % 4) * .13, 1.62 + i // 4 * .13, [(.0465, .025), (.0465, .085)], 20) for i in range(8)]
    elif e == 6:
        fr = mat('metal', '#c9d0d3'); gl = mat('clear', '#cfe6ea', a=.2)
        for y in (.1, .73, 1.36):
            crop(.15, y + .04, 1.7, .46, '#4f8f35', 4, .13); r, h = .26, .2; pts = [(-r, 0), (-r, h)] + [(math.cos(math.pi - a) * r, h + math.sin(a) * r * .8) for a in [i * math.pi / 8 for i in range(1, 8)]] + [(r, h), (r, 0)]; cy = y + .27
            put(gl, [(x, cy + a, b) for x in (.12, 1.88) for a, b in pts], [(i, i + 1, len(pts) + i + 1, len(pts) + i) for i in range(len(pts) - 1)]); [path(fr, [(x, cy + a, b) for a, b in pts], .008) for x in [.12 + j * .22 for j in range(9)]]; [tube(fr, (.12, cy + a, b), (1.88, cy + a, b), .006, seg=5) for a, b in pts[1::2]]
    elif e == 7:
        for x, y, w, h in ((.2, .2, .8, 2.0), (1.0, .95, .78, 1.4)):
            f = round(h / .28); wh = mat('paint', '#d6dde0', coat=.6)
            for i in range(f): z = i * .28; box(wh, x, y, z, w, w, .05, .006); box(mat('glass', '#123038', sky='#4f96a4', lit=.8, glow='#ff7fd0', power=1.1), x + .16, y + .16, z, w - .32, w - .32, .28, 0); [scatter(mat('leaf', c), [(x + (R.random() * w if s else w - .08 + R.random() * .09), y + (w - .08 + R.random() * .09 if s else R.random() * w), z + .05 + abs(R.gauss(.03, .04))) for _ in range(int(560 * w))], .021) for s, c in ((1, '#58a83a'), (0, '#6db843'))]; box(mat('glow', '#ff8ad6', p=3), x + .06, y + .06, z + .268, w - .12, w - .12, .006, 0)
            box(wh, x, y, f * .28, w, w, .05, .006); solar(x + .1, y + .1, f * .28 + .06, w - .2, w - .2, .1)
        tank(.45, 1.5, .16, .4, stripe='#2f9ab0'); tree(1.65, .5, 0, .5, '#3f8f4c')
    elif e == 8:
        for x, y, r in ((.6, .6, .5), (1.5, .62, .36), (.62, 1.5, .36), (1.45, 1.45, .4)):
            lathe(mat('panel', '#d3d6da'), x, y, [(r * 1.06, 0), (r * 1.06, .11), (r, .13)], 48); cyl(mat('soil', '#4a3424'), x, y, .12, r * .97, .01); [blades(mat('leaf', c), x - r * .65 + i * r * .26, y - r * .6, r * .16, r * 1.2, 150, .16, .008, .12, .5) for i, c in enumerate(('#4f9a34', '#77b043', '#4f9a34', '#8fbf4a', '#4f9a34'))]; [tree(x + math.cos(a) * r * .4, y + math.sin(a) * r * .4, .12, .32, '#4f9a34') for a in (.5, 2.6, 4.6)]; dome(mat('clear', '#cfe8f5', a=.1), x, y, .13, r, r * .85); [ribs(mat('metal', '#dfe3e6'), x, y, .13, r * 1.005, r * .855, i * .5236) for i in range(12)]; torus(mat('metal', '#dfe3e6'), (x, y, .13 + r * .42), r * .87, .008)
        tube(mat('panel', '#cfd3d8'), (.6, .6, .07), (1.45, 1.45, .07), .07, seg=16)
    else:
        lathe(mat('metal', '#3b3560'), 1, 1, [(.85, 0), (.85, .06), (.75, .1)], 60); torus(mat('glow', '#6dffa8', p=6), (1, 1, .1), .78, .01); lathe(IV(), 1, 1, [(.34, .1), (.2, .2), (.13, .35), (.24, .48)], 40); cyl(mat('soil', '#4a3424'), 1, 1, .62, .42, .02); tree(1, 1, .6, .95, '#39b57a', fruit='#ffd76a'); dome(mat('clear', '#bfffe0', a=.07), 1, 1, .5, .6, .85); lathe(IV(), 1, 1, [(.24, .48), (.62, .55), (.62, .62), (.58, .63)], 48); torus(GOLD(), (1, 1, .59), .63, .02); torus(GOLD(), (1, 1, .85), .85, .018, (.16, .1)); [ball(mat('gem', '#6dffa8', p=2), 1 + math.cos(a) * .72, 1 + math.sin(a) * .72, .22, .055, 3) for a in [i * .7854 for i in range(8)]]


def malzeme(e):
    if e == 0: [tree(a, b, 0, s, '#4f6f2a') for a, b, s in ((.35, .35, 1.25), (.95, .3, 1.1), (.32, .95, 1.1))]; logs(.85, 1.0, 4, .8); [(cyl(wood('#5b402a'), a, b, 0, .09, .12), cyl(mat('straw', '#c79f6b'), a, b, .12, .078, .004)) for a, b in ((1.6, .4), (1.35, .68), (.45, 1.55))]; tube(wood('#8a6a42'), (.45, 1.55, .14), (.68, 1.45, .32), .012); obox(mat('rock', '#6d6a66'), (.46, 1.545, .15), (.05, .13, .07), (0, -40, 60), .01); [scatter(mat('straw', '#b98f5a'), [(R.uniform(.5, 1.8), R.uniform(.9, 1.85), .008) for _ in range(240)], .012)]
    elif e in (1, 2): cliff(.15, .15, 1.1, .95, .62, '#9a7350' if e == 1 else '#77706a'); fbox(mat('soil', '#0f0a07'), 'y', .3, .3, .9, .95, .3, 0, .3, .36, .09, .3, .02); [tube(wood('#4f3520'), (.6 + a, 1.36, 0), (.6 + a, 1.36, .38), .025) for a in (-.03, .33)]; tube(wood('#4f3520'), (.52, 1.36, .39), (.98, 1.36, .39), .03); heap(1.55, .6, .3, '#a07a56' if e == 1 else '#6f6a66', '#d07a3c' if e == 1 else '#8f8a88'); cart(1.15, 1.45, '#b06a3a' if e == 1 else '#5f5a58'); heap(.4, 1.65, .2, '#a07a56' if e == 1 else '#6f6a66', '#c4702f' if e == 1 else '#7a3a28', 8); (lathe(mat('mud', '#8a5a3a'), 1.65, 1.25, [(.17, 0), (.15, .25), (.08, .42)], 20), ball(mat('glow', '#ff7a1f', p=8), 1.68, 1.4, .1, .05, 2))
    elif e == 3:
        cliff(.12, .12, 1.25, .8, .75, '#a8a294'); s = mat('rock', '#b9b3a4', moss=.05); [box(s, *q, .012) for q in ((.2, 1.2, 0, .34, .26, .22), (.6, 1.22, 0, .34, .26, .22), (.38, 1.2, .22, .34, .26, .22), (1.0, 1.55, 0, .3, .24, .2), (.25, 1.62, 0, .3, .22, .2))]; w = wood('#6a4a2e'); tube(w, (1.6, .85, 0), (1.6, .85, 1.35), .045); [tube(w, (1.6 + a, .85 + b, 0), (1.6, .85, .5), .02) for a, b in ((-.28, 0), (.28, 0), (0, -.28), (0, .28))]; tube(w, (1.75, .55, 1.3), (1.1, 1.65, 1.5), .032); tube(w, (1.6, .85, .85), (1.3, 1.3, 1.4), .02); tube(mat('straw', '#b9a06a'), (1.12, 1.62, 1.5), (1.12, 1.62, .62), .007); box(s, .98, 1.5, .42, .28, .24, .2, .01); [tube(mat('straw', '#b9a06a'), (.98 + a, 1.5 + b, .62), (1.12, 1.62, .78), .005) for a in (0, .28) for b in (0, .24)]; torus(w, (1.6, .72, .5), .2, .018, (math.pi / 2, 0), 32); heap(1.7, 1.55, .16, '#a8a294', None, 8)
    elif e == 4: timber(.15, .15, 1.35, .75, .62, '#7a4a30', stone=.2, slope=.4, chim=False); logs(.15, 1.1, 4, .75); p = mat('wood', '#c49a62'); [box(p, 1.1 + .01 * (i % 2), 1.08 + j * .125, i * .035, .8, .11, .026, .002) for i in range(7) for j in range(4)]; w = wood(); [tube(w, (a, b, 0), (a, b, .22), .015) for a in (1.15, 1.75) for b in (1.72, 1.86)]; box(p, 1.1, 1.7, .22, .75, .18, .025, .002); torus(mat('metal', '#a9adb0', polish=1), (1.45, 1.79, .24), .09, .006, (math.pi / 2, 0), 40)
    elif e == 5: stack(.35, .3, 1.9, .1); stack(.75, .3, 1.7, .1); factory(.12, .5, 1.7, .8, .72, roof='saw'); lathe(mat('metal', '#54504c', rust=.7), 1.55, .32, [(.2, 0), (.2, .3), (.14, .7), (.16, 1.0), (.09, 1.15)], 28); path(mat('metal', '#6a615a', rust=.6), [(1.55, .32, 1.1), (1.2, .32, 1.25), (.75, .3, 1.2)], .04); box(mat('concrete', '#57524d'), .2, 1.45, 0, 1.6, .4, .05, .005); [box(mat('glow', '#ff6a1a', p=5), .25 + i * .3, 1.52, .05, .24, .07, .04, .004) for i in range(5)]; [box(mat('metal', '#5b5f62', rust=.5), .25, 1.68 + (i % 2) * .06, .05 + i // 2 * .045, 1.2, .05, .04, .004) for i in range(6)]
    elif e == 6:
        tank(.45, .45, .33, .5); tank(1.2, .42, .3, .5, stripe='#b8392f'); m = mat('metal', '#b9c0c3', rust=.15); [(lathe(m, a, b, [(r, 0), (r, h), (r * .5, h + .08)], 24), [torus(mat('metal', '#d9a23b'), (a, b, .3 + i * .3), r * 1.35, .008, seg=28) for i in range(int(h / .3))]) for a, b, r, h in ((1.0, 1.1, .11, 1.5), (1.35, 1.1, .09, 1.9), (1.65, 1.1, .1, 1.25))]; tube(mat('metal', '#a8432f'), (1.75, .45, 0), (1.75, .45, 1.95), .025); lathe(mat('glow', '#ff8a2a', p=11), 1.75, .45, [(.03, 1.95), (.06, 2.05), (.04, 2.18), (.004, 2.32)], 12); y = mat('paint', '#d3a02f'); [path(y, p, .018) for p in ([(.45, .8, .15), (.45, 1.1, .15), (1.0, 1.1, .15)], [(1.0, 1.1, 1.1), (1.35, 1.1, 1.2), (1.65, 1.1, .9)], [(1.35, 1.1, .35), (1.35, 1.5, .35), (1.35, 1.5, .02)], [(1.2, .7, .1), (1.2, .95, .1), (1.65, .95, .1)])]; [path(m, [(.2, 1.35 + i * .07, .1), (1.85, 1.35 + i * .07, .1)], .015) for i in range(3)]; office(.2, 1.55, .6, .32, .28, floors=2); [barrel_m(1.1 + (i % 4) * .13, 1.7 + i // 4 * .13) for i in range(7)]
    elif e == 7: smart(.15, .15, 1.65, .85, .75, floors=3); [silo(.42 + i * .5, 1.42, .2, .65, gl='#35e0d0') for i in range(3)]; [path(mat('metal', '#aeb8bd'), [(.42 + i * .5, 1.42, .78), (.42 + i * .5, 1.42, .95), (.42 + i * .5, .95, .95)], .025) for i in range(3)]; arm(1.75, 1.75, '#e08a2a'); [box(mat('metal', '#565f66'), .9 + i * .17, 1.72, 0, .14, .16, .08, .008) for i in range(4)]
    elif e == 8:
        for a in (0, 2.1, 4.2): tube(mat('metal', '#7a828a'), (.85 + math.cos(a) * .6, .85 + math.sin(a) * .6, 0), (.85 + math.cos(a) * .32, .85 + math.sin(a) * .32, .55), .035); cyl(mat('metal', '#4b525a'), .85 + math.cos(a) * .6, .85 + math.sin(a) * .6, 0, .08, .03)
        rock(mat('rock', '#6b5a50', moss=0.0), .85, .85, .78, .62, 4, 1.0); [rock(mat('metal', '#d7b36a', polish=1), .85 + math.cos(a) * .5, .85 + math.sin(a) * .5, .6 + .25 * (i % 3), .06) for i, a in enumerate((.1, .6, 1.1, 1.6, 2.0))]; arm(1.55, 1.3, '#d9702a', 1.5); pod(1.5, .45, .26, .25); [box(mat('panel', '#cfd3d8'), .3 + i * .32, 1.62, 0, .28, .22, .2, .015) for i in range(3)]; [box(mat('paint', '#d9702a'), .3 + i * .32, 1.841, .08, .28, .005, .04, 0) for i in range(3)]
    else:
        lathe(mat('metal', '#2d2850'), 1, 1, [(.85, 0), (.85, .07), (.7, .12)], 60); torus(mat('glow', '#d05cff', p=7), (1, 1, .11), .76, .012)
        for i in range(4): a = i * math.pi / 2 + .785; path(IV(), [(1 + math.cos(a) * .72, 1 + math.sin(a) * .72, .1), (1 + math.cos(a) * .86, 1 + math.sin(a) * .86, .6), (1 + math.cos(a) * .7, 1 + math.sin(a) * .7, 1.15)], .04); ball(GOLD(), 1 + math.cos(a) * .7, 1 + math.sin(a) * .7, 1.18, .055, 3); tube(mat('glow', '#e09aff', p=6), (1 + math.cos(a) * .7, 1 + math.sin(a) * .7, 1.18), (1 + math.cos(a) * .3, 1 + math.sin(a) * .3, .95), .006)
        ball(mat('paint', '#050308', coat=1, rough=.02, wear=0.0), 1, 1, .88, .32, 5); [torus(mat('glow', c, p=p), (1, 1, .88), r, t, (.32, -.22), 90, 8, flat=.25) for r, t, c, p in ((.42, .018, '#ffd9a8', 9), (.48, .022, '#ff9a5a', 6), (.55, .02, '#ff5cae', 4), (.61, .012, '#b04cff', 3))]; torus(mat('glow', '#ffe6c4', p=10), (1, 1, .88), .335, .008, (1.2, -.6), 90)


def barrel_m(x, y, col='#2f5f8a'): lathe(mat('paint', col), x, y, [(.05, 0), (.05, .15)], 20); [torus(mat('paint', col), (x, y, z), .05, .005, seg=20, sides=6) for z in (.05, .1, .148)]


def arm(x, y, col, s=1.0):
    m, d = mat('paint', col), mat('metal', '#3f464c'); cyl(d, x, y, 0, .1 * s, .08 * s); cyl(m, x, y, .08 * s, .07 * s, .08 * s); a, b, c = (x, y, .16 * s), (x - .1 * s, y - .08 * s, .5 * s), (x - .4 * s, y - .28 * s, .58 * s); tube(m, a, b, .035 * s); tube(m, b, c, .028 * s); [ball(d, *q, .042 * s, 3) for q in (a, b, c)]; tube(d, c, (c[0] - .06 * s, c[1] - .04 * s, .42 * s), .015 * s)


def altin(e):
    if e == 0: tent(.6, .6, .5, 1.0, '#b6945f', '#c08a2a'); box(mat('cloth', '#8a2f26'), .7, 1.05, 0, 1.1, .75, .012, .003); [box(mat('cloth', '#d8b25a'), .7, y, .012, 1.1, .03, .002, 0) for y in (1.1, 1.72)]; [pot(.85 + i * .13, 1.25, .012, .9) for i in range(3)]; [ball(mat('bone', '#e6dcc4'), 1.4 + R.gauss(0, .06), 1.3 + R.gauss(0, .05), .035, .025, 2, (1.4, 1, .8)) for _ in range(14)]; [ball(mat('gem', c), .95 + i * .14, 1.58, .04, .035, 2, (1, 1, .8), .3) for i, c in enumerate(('#2fa08a', '#c4702f', '#4a78c0', '#d8b25a'))]; put(mat('hide', '#8f6845'), [(1.45, 1.45, .02), (1.75, 1.42, .02), (1.78, 1.7, .02), (1.6, 1.78, .02), (1.42, 1.68, .02)], [(0, 1, 2, 3, 4)]); tube(wood(), (1.55, .5, 0), (1.55, .5, .5), .014); tube(wood(), (1.55, .9, 0), (1.55, .9, .5), .014); tube(wood(), (1.55, .45, .48), (1.55, .95, .48), .012); [put(mat('hide', c), [(1.56, .52 + i * .13, .47), (1.56, .62 + i * .13, .47), (1.57, .63 + i * .13, .2), (1.57, .57 + i * .13, .12), (1.57, .5 + i * .13, .2)], [(0, 1, 2, 3, 4)]) for i, c in enumerate(('#7a5236', '#b9a27e', '#5b4636'))]; return
    if e == 8: pod(.85, .85, .66, .55, glass='#e3b04a', stripe='#d8a531'); [crate_s(1.55, .5 + i * .26, 0, '#d8a531') for i in range(3)]; [crate_s(.5 + i * .27, 1.62, 0, '#3b78b0') for i in range(4)]; crate_s(.62, 1.62, .2, '#d8a531'); coin_sign(1.6, 1.6, .75, .15); return
    if e == 9: spire(.95, .95, .72, 1.75, '#ffcf5a'); [(cyl(GOLD(), 1 + math.cos(a) * .82, 1 + math.sin(a) * .82, 0, .07, .1), ball(mat('gem', '#ffcf5a', p=1.4), 1 + math.cos(a) * .82, 1 + math.sin(a) * .82, .2, .07, 3)) for a in (.1, .55, 1.0, 1.45)]; return
    h = [0, .6, .72, .68, .8, 1.05, 1.35, 1.6][e]; W, D = 1.5, .95
    if e == 2: temple(.2, .15, W, D, h, roof='#9a6a2a')
    else: hall(e, .2, .15, W, D, h)
    if e < 5: stall(.18, 1.28, .72, .5, '#a8362a'); stall(1.08, 1.28, .72, .5, '#22705e', 2); barrel(.98, 1.5, 0)
    elif e == 5: [lamp(a, 1.3, 5) for a in (.3, 1.6)]; [column(.55 + i * .2, 1.18, .02, .42, .03) for i in range(5)]; box(mat('concrete', '#b3a996'), .45, 1.08, .44, 1.0, .18, .07, .005); stall(.5, 1.5, .8, .4, '#7a5a2a', 1)
    else: [tree(.3 + i * .32, 1.62, 0, .45, '#4c7c34' if e == 6 else '#3f8f4c') for i in range(3)]; (car(1.35, 1.3, '#c9a02a'), car(1.65, 1.35, '#e2e2de')) if e == 6 else (box(mat('glow', '#ffb93a', p=1.2), 1.25, 1.55, .15, .5, .02, .35, 0), box(mat('metal', '#3a4650'), 1.23, 1.5, 0, .54, .06, .15, .004))
    coin_sign(1.75, 1.2, .85 if e > 4 else .78, .13)


def crate_s(x, y, z, col): box(mat('panel', '#d3d7da', w=.1, h=.1), x, y, z, .24, .2, .19, .014); box(mat('paint', col), x + .02, y + .2, z + .06, .2, .004, .06, 0); box(mat('paint', col), x + .24, y + .02, z + .06, .004, .16, .06, 0)


def arastirma(e):
    if e == 0: tent(.85, .8, .68, 1.35, '#7d6a78', '#c9a24a'); tube(wood('#6b4a30'), (1.65, 1.05, 0), (1.65, 1.05, .85), .045); ball(mat('bone', '#e8dfc8'), 1.65, 1.05, .92, .09, 3, (1, 1.15, .95), .12); [path(mat('bone', '#cdbd98'), [(1.65 + s * .05, 1.05 - s * .05, .97), (1.65 + s * .16, 1.05 - s * .16, 1.1), (1.65 + s * .1, 1.05 - s * .1, 1.26), (1.65 + s * .2, 1.05 - s * .2, 1.36)], .013) for s in (-1, 1)]; fire(.5, 1.62, 0, .55); s = mat('rock', '#8b867c'); [obox(s, (1.15 + i * .22, 1.62 - i * .05, .2), (.12, .09, .42 + .1 * (i == 1)), (4, 3, 30 + i * 20), .02) for i in range(3)]; [ball(mat('gem', '#4fa8ff', p=2), 1.2 + i * .2, 1.8, .03, .028, 2, (1, 1, 1.5)) for i in range(3)]
    elif e == 1: mud(.15, .15, 1.65, 1.15, .6); mud(.3, .25, 1.0, .75, .5, .6); [column(.35 + i * .28, 1.5, 0, .5, .035, mat('paint', '#a8402c', wear=.5)) for i in range(5)]; box(mat('planks', '#6a4a2e'), .22, 1.28, .5, 1.4, .34, .04, .004); tab = mat('mud', '#c79a68'); [obox(tab, (.4 + i * .22, 1.75, .13), (.15, .035, .23), (-18, 0, 0), .012) for i in range(6)]; [box(mat('soil', '#4a3220'), .345 + i * .22, 1.76 + j * .012, .19 - j * .035, .11, .004, .008, 0) for i in range(6) for j in range(4)]; box(mat('paint', '#2f6a9a', wear=.5), .148, .148, .5, 1.654, 1.154, .05, .002)
    elif e == 2: temple(.12, .3, 1.7, 1.2, .82, roof='#4a6f86'); p = mat('ashlar', '#cfc6b3'); box(p, .4, 1.62, 0, .2, .2, .18, .005); lathe(mat('plaster', '#e6dfd0'), .5, 1.72, [(.06, .18), (.08, .3), (.05, .42), (.07, .5), (.03, .53)], 20); ball(mat('plaster', '#e6dfd0'), .5, 1.72, .58, .045, 3); torus(GOLD(), (1.45, 1.72, .32), .12, .01, (.5, .3), 40); torus(GOLD(), (1.45, 1.72, .32), .12, .008, (1.6, .6), 40); ball(mat('paint', '#2f6a9a'), 1.45, 1.72, .32, .05, 3); box(p, 1.37, 1.64, 0, .16, .16, .18, .005)
    elif e == 3:
        st, tq = mat('ashlar', '#c9b48c', mortar='#9a8763'), mat('metal', '#1f8a8a', metal=.3, rust=0.0); box(st, .15, .15, 0, 1.25, 1.25, .75, .006); box(mat('tilewall', '#1f7f94', mortar='#d8c48a', s=.4), .147, .147, .62, 1.256, 1.256, .08, .002); [window(sd, .15, .15, 1.25, 1.25, .12 + i * .37, .18, .2, .24, mat('plaster', '#e6dcc6'), g_old(), arch=True) for sd in 'yx' for i in range(3) if not (sd == 'y' and i == 1)]; box(st, .52, 1.36, 0, .5, .08, .92, .006); door(.52, 1.36, .5, .08, .15, .2, .42, mat('vplanks', '#4a2f1c'), mat('tilewall', '#1f7f94', s=.3)); lathe(st, .78, .78, [(.42, .75), (.42, .95)], 40); dome(tq, .78, .78, .95, .42, .48); tube(GOLD(), (.78, .78, 1.4), (.78, .78, 1.58), .008); [dome(tq, a, b, .75, .16, .16) for a, b in ((.35, .35), (1.2, .35), (.35, 1.2), (1.2, 1.2))]
        lathe(st, 1.68, .45, [(.13, 0), (.12, .15), (.095, .2), (.08, 1.35)], 28); lathe(st, 1.68, .45, [(.08, 1.3), (.13, 1.38), (.13, 1.42), (.07, 1.43), (.065, 1.62)], 28); lathe(mat('slate', '#3f5f6b'), 1.68, .45, [(.085, 1.62), (.004, 1.95)], 28); box(mat('water', '#1f5a66'), .5, 1.62, .06, .5, .25, .01, 0); [box(st, *q, .005) for q in ((.46, 1.58, 0, .58, .04, .1), (.46, 1.87, 0, .58, .04, .1), (.46, 1.58, 0, .04, .33, .1), (1.0, 1.58, 0, .04, .33, .1))]; tree(1.65, 1.55, 0, .5, '#335a2a', 'conifer')
    elif e == 4: palazzo(.15, .6, .75, 1.05, .6); t = mat('plaster', '#e6dcc6'); lathe(mat('ashlar', '#cdb48a'), 1.2, .9, [(.5, 0), (.48, .12), (.46, .95)], 48); [window_c(1.2, .9, .465, a, .45, t) for a in (-.35, .3, .95, 1.6, 2.2)]; lathe(t, 1.2, .9, [(.53, .95), (.53, 1.02), (.47, 1.03)], 48); dome(mat('metal', '#6f8f9a', metal=.7), 1.2, .9, 1.02, .46, .5); obox(mat('soil', '#0f0d0c'), (1.42, 1.12, 1.3), (.1, .16, .42), (0, 28, 45), 0); tube(mat('metal', '#b98a3a', polish=1), (1.3, 1.0, 1.25), (1.72, 1.42, 1.72), .055, .07, 20); torus(mat('metal', '#8a6426'), (1.72, 1.42, 1.72), .07, .008, seg=1) if False else tube(mat('metal', '#6e4d1c'), (1.68, 1.38, 1.675), (1.72, 1.42, 1.72), .078, .078, 20); torus(GOLD(), (.55, 1.82, .3), .11, .01, (.5, .3), 40); torus(GOLD(), (.55, 1.82, .3), .11, .008, (1.5, .5), 40); cyl(t, .55, 1.82, 0, .06, .17)
    elif e == 5:
        factory(.15, .15, 1.6, .85, .95, floors=3); cu = mat('metal', '#b8733f', polish=1)
        for x in (.5, 1.4): cyl(mat('concrete', '#6e6a66'), x, 1.5, 0, .17, .08); cyl(mat('paint', '#3a2c22'), x, 1.5, .08, .06, .5); [torus(cu, (x, 1.5, .12 + i * .028), .085, .011, seg=30, sides=8) for i in range(16)]; ball(mat('metal', '#cfd3d4', polish=1), x, 1.5, .68, .12, 4); torus(cu, (x, 1.5, .6), .16, .03)
        q = (.6, 1.5, .72); [((lambda s: (tube(mat('glow', '#a9d8ff', p=22), q, s, .006, seg=5), globals().__setitem__('_q', s)))((.6 + .7 * i / 9, 1.5 + R.uniform(-.05, .05), .72 + R.uniform(-.08, .1)))) for i in range(0)]; pts = [(.6 + .7 * i / 9, 1.5 + R.uniform(-.05, .05) * (0 < i < 9), .72 + R.uniform(-.08, .1) * (0 < i < 9)) for i in range(10)]; path(mat('glow', '#a9d8ff', p=22), pts, .007); [path(mat('metal', '#6a615a', rust=.4), [(.3 + i * .12, 1.0, .1), (.3 + i * .12, 1.3, .1), (.5, 1.4, .05)], .015) for i in range(2)]; lamp(.95, 1.75, 5)
    elif e == 6: office(.15, .15, 1.0, 1.0, 1.3); office(1.15, .75, .65, .95, .55, style=2); dish(.7, .65, 1.42, 1.5); [tree(a, b, 0, .5, '#4c7c34') for a, b in ((.35, 1.45), (.65, 1.6), (.95, 1.45))]; lathe(mat('paint', '#d9dcdc'), 1.48, 1.2, [(.2, .6), (.2, .7)], 30); dome(mat('paint', '#e2e5e5'), 1.48, 1.2, .7, .2, .2)
    elif e == 7:
        smart(.2, .2, 1.5, 1.5, .55, green=False, floors=2, glow='#4aa8ff'); g = mat('glass', '#0a1c33', sky='#2f6aa8', lit=.4, glow='#6cc0ff', power=1.0, cell=.06); wh = mat('paint', '#d6dde0', coat=.6)
        for i in range(3): s = .85 - i * .14; a = i * 9; [obox(g, (.95, .95, .82 + i * .36), (s, s, .28), (0, 0, a), .01), obox(wh, (.95, .95, .99 + i * .36), (s + .06, s + .06, .04), (0, 0, a), .008), obox(mat('glow', '#4aa8ff', p=6), (.95, .95, .965 + i * .36), (s + .065, s + .065, .008), (0, 0, a), 0)]
        ball(mat('gem', '#4aa8ff', p=3), .95, .95, 1.98, .15, 4); torus(mat('metal', '#cfd8dc'), (.95, .95, 1.98), .24, .012, (.4, .2)); [box(mat('metal', '#2d3a44'), 1.78, .3 + i * .22, 0, .12, .16, .32, .006) for i in range(5)]; [box(mat('glow', '#35e0d0', p=5), 1.901, .33 + i * .22, .06 + j * .06, .003, .1, .012, 0) for i in range(5) for j in range(4)]
    elif e == 8: pod(.75, .75, .6, .55, glass='#4a90e0', stripe='#3b78b0'); p = mat('panel', '#d3d7da'); cyl(p, 1.48, 1.48, 0, .2, .3); dish(1.48, 1.48, .28, 2.0); solar(.25, 1.5, .12, .7, .35); [cyl(p, 1.6, .4 + i * .2, 0, .07, .22) for i in range(3)]; [torus(mat('glow', '#4aa8ff', p=5), (1.6, .4 + i * .2, .16), .071, .006, seg=24) for i in range(3)]
    else: spire(.95, .95, .62, 2.0, '#3fb8ff'); [spire(a, b, .22, h, '#7fd8ff', 0, False) for a, b, h in ((.3, 1.6, .75), (1.62, .35, .8), (1.62, 1.62, .65))]; [torus(GOLD(), (.95, .95, 1.2), .72 + i * .06, .012, (.5 * i, .35 * (1 - i)), 80) for i in range(3)]; [ball(mat('gem', '#3fb8ff', p=3), .95 + math.cos(a) * .74, .95 + math.sin(a) * .74, 1.2, .045, 3) for a in (.4, 2.5, 4.6)]


def window_c(x, y, r, a, z, t):
    g = g_old(); c, s = math.cos(a), math.sin(a); obox(t, (x + c * r, y + s * r, z), (.03, .17, .34), (0, 0, math.degrees(a)), .006); obox(g, (x + c * (r + .01), y + s * (r + .01), z), (.025, .11, .27), (0, 0, math.degrees(a)), 0); obox(t, (x + c * (r + .02), y + s * (r + .02), z), (.012, .012, .27), (0, 0, math.degrees(a)), 0)


def kisla(e):
    red = '#96271f'; h = [1, .55, .6, .6, .62, .62, .55, .65, .5, .9][e]
    if e == 0: tent(.62, .6, .55, 1.12, '#94674a', '#a3301f'); tent(1.45, .5, .4, .85, '#a3785a', '#a3301f')
    elif e == 8: pod(.62, .58, .48, .4, stripe='#b8372f'); box(mat('panel', '#c3c7cb'), 1.05, .15, 0, .8, .75, .42, .03); fbox(mat('metal', '#565e66'), 'y', 1.05, .15, .8, .75, .1, 0, .6, .33, .006, .02)
    elif e == 9: spire(.5, .5, .42, 1.25, '#ff6a5a'); spire(1.5, .42, .32, .95, '#ff6a5a', 0, False)
    elif e == 2: temple(.12, .1, 1.7, .9, .6, roof='#83403a')
    elif e == 3: timber(.15, .15, 1.6, .75, .6, '#7d2f26')
    else: hall(e, .15, .12, 1.65, .85, h)
    box(mat('soil' if e < 5 else 'concrete' if e < 8 else 'panel', '#a08058' if e < 5 else '#77787a' if e < 8 else '#6c6f86'), .1, 1.08, 0, 1.8, .82, .015, .004)
    if e < 5: rack(.25, 1.25); target(1.0, 1.35); target(1.4, 1.35, 1.1); [tube(wood('#5a4029'), (.12 + i * .1, 1.9, 0), (.12 + i * .1, 1.9, .2 + .03 * (i % 2)), .02, .006) for i in range(18)]; tube(wood('#5a4029'), (.1, 1.9, .12), (1.85, 1.9, .12), .01)
    elif e == 5: field_gun(.65, 1.5); field_gun(1.35, 1.5); [box(mat('planks', '#5d5a3a'), 1.6 + (i % 2) * .02, 1.15 + (i // 2) * .16, 0, .24, .13, .1, .003) for i in range(4)]
    elif e == 6: tank_veh(.95, 1.5, .62)
    elif e == 7: mech(1.0, 1.45, .72)
    elif e == 8: fighter(1.0, 1.48, .16, .62)
    else: starship(1.0, 1.5, .42, .5); torus(mat('glow', '#ff6a5a', p=6), (1.0, 1.5, .02), .38, .01)
    if e < 8: flag(1.85, 1.0, 0, 1.35, red); flag(.1, 1.05, 0, 1.15, red, .85)
    else: flag(1.85, 1.0, 0, 1.3, red, 1, '#c9ced0')


# ---- Araçlar: kışlada ve orduda aynı modeller. +y yönüne bakarlar.
def wheel(x, y, z, r, axis='x', col='#5d4029', t=.02, spokes=8):
    tl = (0, math.pi / 2) if axis == 'x' else (math.pi / 2, 0); torus(mat('wood', col), (x, y, z), r - t, t, tl, 32, 8, flat=1.2); torus(mat('metal', '#4b4744', rust=.5), (x, y, z), r - t * .2, t * .42, tl, 32, 6); u = Vector((0, 1, 0)) if axis == 'x' else Vector((1, 0, 0)); ax = Vector((1, 0, 0)) if axis == 'x' else Vector((0, 1, 0)); c = Vector((x, y, z))
    for i in range(spokes): a = 2 * math.pi * i / spokes; tube(mat('wood', col), tuple(c), tuple(c + (u * math.cos(a) + Vector((0, 0, math.sin(a)))) * (r - t)), t * .5, seg=6)
    tube(mat('wood', col), tuple(c - ax * t * 1.6), tuple(c + ax * t * 1.6), t * 1.5)


def field_gun(x, y, s=1.0, bronze=False):
    m = mat('metal', '#9a6b2c' if bronze else '#4b5150', rust=.1); g = 'wood' if bronze else 'paint'; [wheel(x + a * s, y, .16 * s, .16 * s) for a in (-.15, .15)]; tube(mat('metal', '#4b4744'), (x - .15 * s, y, .16 * s), (x + .15 * s, y, .16 * s), .012 * s); a, b = Vector((x, y - .14 * s, .19 * s)), Vector((x, y + .38 * s, .27 * s)); tube(m, tuple(a), tuple(b), .05 * s, .034 * s, 20); d = (b - a).normalized(); tube(m, tuple(b - d * .02), tuple(b + d * .03 * s), .045 * s, .048 * s, 20); ball(m, *tuple(a - d * .03 * s), .045 * s, 3); tube(mat('soil', '#080808'), tuple(b + d * .025 * s), tuple(b + d * .032 * s), .028 * s, .028 * s, 16)
    for q in (-1, 1): tube(mat(g, '#6b4a2f' if bronze else '#4f5a3a'), (x + q * .05 * s, y, .15 * s), (x + q * (.05 if bronze else .1) * s, y - .5 * s, .02 * s), .02 * s)
    if not bronze: obox(mat('paint', '#4f5a3a'), (x, y + .04 * s, .23 * s), (.36 * s, .012 * s, .26 * s), (10, 0, 0), .004)


def tank_veh(x, y, s=1.0, col='#5a6340', team=None):
    p, d, tr = mat('paint', col, wear=.6), mat('metal', '#3a3d3a', rust=.3), mat('metal', '#2b2b29', rust=.4)
    P = lambda a, b, c: (x + a * s, y + b * s, c * s)
    for q in (-1, 1):
        pts = [(b, c) for b, c in ((-.62, .1), (-.5, .03), (.45, .03), (.62, .14), (.6, .22), (.45, .25), (-.5, .25), (-.64, .2))]; L = []
        for (a0, a1), (b0, b1) in zip(pts, pts[1:] + pts[:1]):
            k = max(1, int(math.hypot(b0 - a0, b1 - a1) / .045)); L += [(a0 + (b0 - a0) * i / k, a1 + (b1 - a1) * i / k, math.degrees(math.atan2(b1 - a1, b0 - a0))) for i in range(k)]
        for b, c, r in L: obox(tr, P(q * .32, b, c), (.15 * s, .038 * s, .02 * s), (r, 0, 0), .002)
        for i in range(6): b = -.44 + i * .175; tube(p, P(q * .26, b, .12), P(q * .39, b, .12), .078 * s, seg=20); tube(d, P(q * .385, b, .12), P(q * .4, b, .12), .035 * s, seg=12)
        obox(p, P(q * .33, -.02, .275), (.19 * s, 1.2 * s, .02 * s), (0, 0, 0), .004); obox(p, P(q * .41, -.05, .23), (.012 * s, 1.0 * s, .09 * s), (0, 0, 0), .003)
    put(p, [P(*q) for q in ((-.24, -.6, .12), (.24, -.6, .12), (.24, .5, .08), (-.24, .5, .08), (-.24, -.62, .32), (.24, -.62, .32), (.24, .3, .33), (-.24, .3, .33), (.24, .64, .2), (-.24, .64, .2))], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 8, 2), (0, 3, 9, 7, 4), (3, 2, 8, 9), (9, 8, 6, 7)], .008 * s)
    put(p, [P(*q) for q in ((-.24, -.4, .34), (.24, -.4, .34), (.27, .0, .34), (.14, .26, .34), (-.14, .26, .34), (-.27, .0, .34), (-.19, -.36, .53), (.19, -.36, .53), (.2, .0, .53), (.1, .16, .51), (-.1, .16, .51), (-.2, .0, .53))], [(0, 1, 2, 3, 4, 5)[::-1], (6, 7, 8, 9, 10, 11)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], .012 * s)
    tube(p, P(0, .15, .43), P(0, .32, .435), .055 * s, .04 * s, 16); tube(d, P(0, .3, .435), P(0, 1.12, .46), .026 * s, .022 * s, 16); tube(d, P(0, .68, .447), P(0, .8, .45), .036 * s, seg=16); cyl(p, *P(.08, -.12, .53), .08 * s, .03 * s); tube(d, P(.08, -.08, .59), P(.08, .22, .61), .01 * s); obox(d, P(.08, -.1, .59), (.03 * s, .14 * s, .035 * s), (0, 0, 0), .002); tube(d, P(-.16, -.34, .53), P(-.17, -.4, 1.0), .004 * s); obox(mat('cloth', '#4a4a35'), P(0, -.43, .42), (.42 * s, .09 * s, .12 * s), (0, 0, 0), .02)
    if team: [obox(mat('paint', team), P(q * .418, -.05, .235), (.006 * s, .9 * s, .05 * s), (0, 0, 0), 0) for q in (-1, 1)]; [obox(mat('paint', team), P(q * .235, -.18, .44), (.03 * s, .22 * s, .1 * s), (0, q * 14, 0), .002) for q in (-1, 1)]


def mech(x, y, s=1.0, team='#96271f', t=0.0):
    a, d, g = mat('paint', '#6d7a84', coat=.4, wear=.5), mat('metal', '#33393e'), mat('glow', '#35e0d0', p=7); tm = mat('paint', team, coat=.4); P = lambda u, v, w: (x + u * s, y + v * s, w * s); st = math.sin(t) * .16
    for q in (-1, 1):
        f = st * q; hip_, kn, an = (q * .17, 0, .62), (q * .22, .1 + f * .5, .36), (q * .22, -.04 + f, .1); tube(d, P(*hip_), P(*kn), .05 * s); tube(d, P(*kn), P(*an), .045 * s); ball(d, *P(*kn), .07 * s, 3); ball(d, *P(*hip_), .08 * s, 3); c = [(hip_[i] + kn[i]) / 2 for i in range(3)]; obox(a, P(c[0] + q * .02, c[1] + .03, c[2]), (.13 * s, .13 * s, .22 * s), (-18, 0, 0), .02); c = [(an[i] + kn[i]) / 2 for i in range(3)]; obox(a, P(c[0], c[1] + .04, c[2]), (.13 * s, .12 * s, .22 * s), (30, 0, 0), .02); obox(a, P(q * .22, f + .02, .045), (.16 * s, .3 * s, .08 * s), (0, 0, 0), .02); [obox(d, P(q * .22 + o, f + .19, .03), (.045 * s, .1 * s, .05 * s), (0, 0, 0), .008) for o in (-.05, .05)]
    obox(d, P(0, 0, .66), (.3 * s, .2 * s, .12 * s), (0, 0, 0), .02); obox(a, P(0, .02, .9), (.44 * s, .34 * s, .36 * s), (6, 0, 0), .05); obox(tm, P(0, .185, .82), (.3 * s, .04 * s, .1 * s), (6, 0, 0), .01); obox(mat('glass', '#0c1a20', sky='#35e0d0', lit=.0), P(0, .17, .98), (.26 * s, .08 * s, .12 * s), (18, 0, 0), .02); obox(g, P(0, .215, .95), (.2 * s, .012 * s, .016 * s), (18, 0, 0), 0); obox(d, P(0, -.2, .95), (.3 * s, .14 * s, .3 * s), (0, 0, 0), .02); [tube(d, P(q * .09, -.27, 1.0), P(q * .09, -.3, 1.24), .03 * s) for q in (-1, 1)]
    for q in (-1, 1):
        ball(d, *P(q * .28, 0, 1.0), .08 * s, 3); obox(a, P(q * .33, 0, 1.05), (.16 * s, .26 * s, .18 * s), (0, q * 10, 0), .035); obox(tm, P(q * .415, 0, 1.05), (.01 * s, .16 * s, .07 * s), (0, q * 10, 0), .003); e = (q * .35, .06, .78); tube(d, P(q * .32, 0, .97), P(*e), .045 * s); obox(a, P(q * .35, .2, .76), (.13 * s, .34 * s, .14 * s), (0, 0, 0), .025); [tube(d, P(q * .35 + o, .34, .76 + o2), P(q * .35 + o, .68, .76 + o2), .018 * s, seg=10) for o, o2 in ((-.03, .02), (.03, .02), (0, -.03))]; tube(g, P(q * .35, .36, .76), P(q * .35, .4, .76), .05 * s)
    [obox(a, P(q * .15, -.05, 1.2), (.13 * s, .26 * s, .13 * s), (0, 0, 0), .012) for q in (-1, 1)]; [tube(mat('soil', '#101010'), P(q * .15 + o, .08, 1.2 + o2), P(q * .15 + o, .086, 1.2 + o2), .018 * s) for q in (-1, 1) for o in (-.03, .03) for o2 in (-.03, .03)]


def fighter(x, y, z, s=1.0, team='#b8372f'):
    """Uzay kruvazörü: panelli gövde, kanatlar, motorlar."""
    p, d, tm = mat('panel', '#cdd2d8', w=.12, h=.09), mat('metal', '#434a52'), mat('paint', team, coat=.4); P = lambda u, v, w: (x + u * s, y + v * s, z + w * s)
    sec = [(-.75, .2, .13), (-.6, .25, .16), (-.1, .23, .17), (.35, .16, .13), (.8, .07, .07), (1.0, .015, .02)]; v, f = [], []; n = 16
    for b, w, h in sec:
        for i in range(n): a = 2 * math.pi * i / n; c, q = math.cos(a), math.sin(a); v.append(P(math.copysign(abs(c) ** .6, c) * w, b, .2 + math.copysign(abs(q) ** .7, q) * h))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(sec) - 1) for i in range(n)] + [tuple(range(n))]; put(p, v, f, 0, 'auto')
    for q in (-1, 1):
        put(p, [P(q * .2, -.5, .2), P(q * .2, .25, .2), P(q * .72, -.45, .12), P(q * .72, -.72, .12), P(q * .2, -.5, .24), P(q * .2, .25, .23), P(q * .72, -.45, .14), P(q * .72, -.72, .14)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], .004); put(tm, [P(q * .5, -.5, .182), P(q * .5, -.17, .182), P(q * .6, -.29, .168), P(q * .6, -.6, .168)], [(0, 1, 2, 3)]); tube(d, P(q * .72, -.7, .13), P(q * .72, -.05, .13), .022 * s); ball(mat('glow', '#ff7a3a', p=6), *P(q * .72, -.04, .13), .02 * s, 2)
        put(tm, [P(q * .12, -.72, .3), P(q * .12, -.35, .32), P(q * .2, -.62, .62), P(q * .2, -.76, .62), P(q * .135, -.72, .3), P(q * .135, -.35, .32), P(q * .215, -.62, .62), P(q * .215, -.76, .62)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], .003); tube(d, P(q * .12, -.6, .2), P(q * .12, -.82, .2), .085 * s, .1 * s, 24); tube(mat('glow', '#6fc4ff', p=12), P(q * .12, -.81, .2), P(q * .12, -.825, .2), .075 * s, .075 * s, 24)
    ball(mat('glass', '#10222e', sky='#7fb6d8', lit=.0), *P(0, .32, .31), .1 * s, 4, (.8, 1.9, .6)); obox(d, P(0, -.2, .38), (.16 * s, .34 * s, .06 * s), (0, 0, 0), .01); tube(d, P(0, -.1, .43), P(0, .2, .45), .018 * s); [ball(mat('glow', '#ffd9a0', p=5), *P(q * .235, -.45 + i * .1, .24), .009 * s, 1) for q in (-1, 1) for i in range(6)]


def starship(x, y, z, s=1.0, team='#96271f'):
    iv, go, gl, tm = IV(), GOLD(), mat('glow', '#8fdcff', p=8), mat('paint', team, coat=1); P = lambda u, v, w: (x + u * s, y + v * s, z + w * s); n = 24; sec = [(-.8 + i * .075, .27 * math.sin(math.pi * min(1, (i / 24) ** .7)) + .012, .15 * math.sin(math.pi * min(1, (i / 24) ** .75)) + .01) for i in range(25)]
    v = [P(math.cos(a) * w, b, .2 + math.sin(a) * h) for b, w, h in sec for a in [2 * math.pi * i / n for i in range(n)]]; put(iv, v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(24) for i in range(n)] + [tuple(range(n)), tuple(range(24 * n, 25 * n))], 0, True)
    for q in (-1, 1):
        wp = [(.2, -.45, .2), (.42, -.2, .24), (.66, -.35, .36), (.74, -.75, .44)]; k = 10
        for i in range(k):
            t0, t1 = i / k, (i + 1) / k; f_ = lambda t, e: P(q * (.2 + .62 * t), (.25 - .75 * t ** 1.3) if e else (-.55 - .45 * t), .2 + .34 * t ** 1.8); put(iv if i % 4 else tm, [f_(t0, 0), f_(t0, 1), f_(t1, 1), f_(t1, 0)] + [(a, b, c - .025 * s * (1 - t0 * .7)) for a, b, c in (f_(t0, 0), f_(t0, 1), f_(t1, 1), f_(t1, 0))], [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (3, 7, 4, 0)], 0, False); tube(go, f_(t0, 1), f_(t1, 1), .011 * s, seg=6)
        tube(go, P(q * .24, -.62, .18), P(q * .24, -.9, .18), .06 * s, .075 * s, 24); tube(mat('glow', '#ff9fe8', p=13), P(q * .24, -.89, .18), P(q * .24, -.905, .18), .062 * s, seg=24)
    torus(go, P(0, -.1, .2), .37 * s, .018 * s, (math.pi / 2, 0)); torus(gl, P(0, -.1, .2), .395 * s, .006 * s, (math.pi / 2, 0)); ball(mat('gem', '#8fdcff', p=1.5), *P(0, .22, .33), .1 * s, 4, (.7, 1.9, .6)); [ball(mat('glow', '#ffe2a8', p=5), *P(math.cos(a) * .265, b, .2 + math.sin(a) * .13), .01 * s, 1) for b in (-.35, -.2, .05) for a in (.2, .6, 2.5, 2.95)]; put(tm, [P(.0, -.75, .3), P(0, -.35, .34), P(0, -.62, .66), P(0, -.8, .66), P(.02, -.75, .3), P(.02, -.35, .34), P(.02, -.62, .66), P(.02, -.8, .66)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], .003)


def savunma(e):
    c = .5
    if e == 0: w = wood('#6b4a30'); [tube(w, (.5 + a * .3, .5 + b * .3, 0), (.5 + a * .22, .5 + b * .22, 1.1), .03) for a in (-1, 1) for b in (-1, 1)]; [tube(w, (.5 - .28, .5 + .28 * q, .15 + i * .45), (.5 + .25, .5 + .25 * q, .55 + i * .45), .014) for i in range(2) for q in (-1, 1)]; [tube(w, (.5 + .28 * 1, .5 - .28, .15 + i * .45), (.5 + .25, .5 + .25, .55 + i * .45), .014) for i in range(2)]; box(mat('planks', '#7d5a38'), .2, .2, 1.05, .6, .6, .05, .004); [tube(w, (.22 + a * .56, .22 + b * .56, 1.1), (.22 + a * .56, .22 + b * .56, 1.5), .018) for a in (0, 1) for b in (0, 1)]; [tube(w, *q, .012) for q in (((.22, .78, 1.28), (.78, .78, 1.28)), ((.78, .22, 1.28), (.78, .78, 1.28)))]; put(mat('straw', '#a78a4e'), [(.12, .12, 1.48), (.88, .12, 1.48), (.88, .88, 1.48), (.12, .88, 1.48), (.5, .5, 1.85)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)]); [blades(mat('straw', '#b99a58'), .12 + i * .038, .86, .03, .02, 5, .1, .008, 1.4, .6) for i in range(20)]; [scatter(mat('straw', '#c0a262'), [(.5 + (R.random() - .5) * .76 * (1 - t), .5 + .38 * (1 - t), 1.49 + .37 * t) if s else (.5 + .38 * (1 - t), .5 + (R.random() - .5) * .76 * (1 - t), 1.49 + .37 * t) for t in [R.random() for _ in range(260)]], .028) for s in (0, 1)]
    elif e == 1: mud(.18, .18, .64, .64, 1.05, 0, True); m = mat('mud', '#b98d5c'); [box(m, a, b, 1.1, .15, .15, .14, .015) for a, b in ((.18, .18), (.67, .18), (.18, .67), (.67, .67), (.42, .67), (.67, .42))]; flag(.5, .5, 1.05, .45, '#b8602a', .6)
    elif e == 2: s = mat('ashlar', '#c4b99f', mortar='#8b8068'); box(s, .15, .15, 0, .7, .7, 1.05, .008); box(s, .11, .11, 1.02, .78, .78, .06, .006); [window(sd, .15, .15, .7, .7, .12 + i * .28, .7, .13, .2, s, mat('soil', '#17120d'), arch=True, bars=0) for sd in 'yx' for i in range(2)]; door(.15, .15, .7, .7, .27, .16, .32, wood('#4a2c1a'), s); hip(mat('tile', '#985c45'), .15, .15, 1.08, .7, .7, .28, .06)
    elif e == 3:
        s = mat('block', '#8d877b', mortar='#6b6559'); lathe(s, c, c, [(.36, 0), (.31, .18), (.29, 1.2), (.35, 1.3), (.35, 1.42)], 36); [obox(s, (c + math.cos(a) * .325, c + math.sin(a) * .325, 1.47), (.06, .1, .12), (0, 0, math.degrees(a)), .006) for a in [i * .5236 for i in range(12)]]; conical(mat('slate', '#46546a'), c, c, 1.45, .29, .55); [obox(mat('soil', '#14100d'), (c + math.cos(a) * .3, c + math.sin(a) * .3, z), (.02, .035, .17), (0, 0, math.degrees(a)), 0) for a, z in ((.785, .8), (1.7, .55), (-.1, .55))]; door(.2, .3, .6, .52, .22, .16, .32, mat('vplanks', '#4a2f1c'), s)
    elif e == 4: s = mat('ashlar', '#b59a72', mortar='#8b7452'); prism(s, [(.05, .3), (.3, .05), (.95, .05), (.95, .7), (.7, .95), (.05, .95)], 0, .6, .01); prism(mat('ashlar', '#c9b48c'), [(.02, .28), (.28, .02), (.98, .02), (.98, .72), (.72, .98), (.02, .98)], .58, .05, .006); [box(s, *q, .14, .006) for q in ((.08, .84, .63, .2, .12), (.42, .84, .63, .2, .12), (.84, .1, .63, .12, .2), (.84, .42, .63, .12, .2))]; z = .63; b = mat('metal', '#9a6b2c'); [(tube(b, a_, b_, .055, .042, 20)) for a_, b_ in (((.45, .45, .75), (.9, .9, .86)), ((.3, .55, .75), (.34, 1.1, .82)))]; ball(b, .43, .43, .745, .055, 3); [ball(mat('metal', '#33312f'), .2 + (i % 3) * .07, .25 + i // 3 * .07, .66, .034, 2) for i in range(6)]
    elif e == 5:
        sb = mat('cloth', '#a08d64')
        for z in range(4):
            for i in range(14): a = 2 * math.pi * (i + .5 * (z % 2)) / 14; ball(sb, c + math.cos(a) * .37, c + math.sin(a) * .37, .045 + z * .075, .095, 3, (.62 + .3 * abs(math.sin(a)), .62 + .3 * abs(math.cos(a)), .46), .15, seed=i + z)
        d = mat('metal', '#3d4144'); [tube(d, (c + math.cos(a) * .17, c + math.sin(a) * .17, .02), (c, c, .4), .014) for a in (.3, 2.4, 4.5)]; tube(d, (.42, .42, .42), (.95, .95, .5), .045, .045, 20); tube(d, (.95, .95, .5), (1.02, 1.02, .51), .02); obox(d, (.38, .38, .42), (.16, .12, .13), (0, -8, 45), .01); crate(.12, .75, 0, .16, '#5d5a3a')
    elif e == 6: p, w = mat('paint', '#5a6340', wear=.5), mat('paint', '#d3d6d2'); box(mat('concrete', '#8c8c88'), .05, .05, 0, .9, .9, .05, .006); cyl(p, c, c, .05, .28, .14); obox(p, (c, c, .3), (.5, .36, .2), (0, 0, 45), .02); [(tube(w, tuple(Vector((.5, .5, .42 + j * .13)) + Vector((-.707, .707, 0)) * q - Vector((.707, .707, 0)) * .2), tuple(Vector((.5, .5, .8 + j * .13)) + Vector((-.707, .707, 0)) * q + Vector((.707, .707, 0)) * .26), .042, seg=16), tube(mat('paint', '#b8392f'), tuple(Vector((.5, .5, .8 + j * .13)) + Vector((-.707, .707, 0)) * q + Vector((.707, .707, 0)) * .26), tuple(Vector((.5, .5, .9 + j * .13)) + Vector((-.707, .707, 0)) * q + Vector((.707, .707, 0)) * .38), .042, .003, 16)) for q in (-.17, 0, .17) for j in (0, 1)]; tube(mat('metal', '#7d8588'), (.2, .2, .05), (.2, .2, .7), .014); dish(.2, .2, .55, .55, -.6)
    elif e == 7: g = mat('metal', '#39454e'); [prism(g, [(.5 + math.cos(a) * r, .5 + math.sin(a) * r) for a in [i * 1.0472 + .5 for i in range(6)]], z, h, .012) for r, z, h in ((.4, 0, .1), (.27, .1, .95), (.33, 1.03, .06))]; [torus(mat('glow', '#ff4a5a', p=7), (c, c, z), .275, .007, seg=6) for z in (.4, .7)]; ball(mat('metal', '#cfd8dc', polish=1), c, c, 1.22, .17, 4); tube(g, (.55, .55, 1.22), (.88, .88, 1.3), .05, .04, 20); tube(mat('glow', '#ff4a5a', p=14), (.875, .875, 1.298), (.9, .9, 1.304), .035, seg=20)
    elif e == 8: p = mat('panel', '#d3d7da'); lathe(p, c, c, [(.4, 0), (.4, .1), (.22, .2), (.15, .35), (.12, .9), (.2, 1.0)], 36); [tube(mat('metal', '#5b636b'), (c + math.cos(a) * .2, c + math.sin(a) * .2, .98), (c + math.cos(a) * .24, c + math.sin(a) * .24, 1.42), .02, .01) for a in (0, 1.57, 3.14, 4.71)]; ball(mat('gem', '#5fc0ff', p=4), c, c, 1.24, .15, 4); [torus(mat('metal', '#b9c2ca'), (c, c, 1.24), .22, .012, (t, .3)) for t in (.3, 1.6)]; lathe(mat('paint', '#d9702a'), c, c, [(.403, .04), (.403, .075)], 36)
    else: lathe(mat('metal', '#3b3560'), c, c, [(.46, 0), (.46, .05), (.38, .09)], 48); torus(GOLD(), (c, c, .07), .44, .014); [path(IV(), [(c + math.cos(a) * .36, c + math.sin(a) * .36, .08), (c + math.cos(a) * .3, c + math.sin(a) * .3, .35), (c + math.cos(a) * .12, c + math.sin(a) * .12, .55)], .026) for a in (0, 2.09, 4.19)]; ball(mat('gem', '#ffd76a', p=5), c, c, .62, .1, 4); lathe(mat('clear', '#b9a2ff', a=.12), c, c, [(.47 * math.cos(b), .06 + .95 * math.sin(b)) for b in [i * .13 for i in range(12)]], 48)


def depo(e):
    if e == 0: s = mat('straw', '#a78a4e'); w = wood('#6b4a30'); [tube(w, (.72 + math.cos(a) * .42, .72 + math.sin(a) * .42, 0), (.72 + math.cos(a) * .42, .72 + math.sin(a) * .42, .32), .025) for a in [i * .785 for i in range(8)]]; cyl(mat('planks', '#7d5a38'), .72, .72, .3, .5, .04); lathe(s, .72, .72, [(.4, .34), (.44, .5), (.42, .68)], 40); lathe(mat('straw', '#9c7f45'), .72, .72, [(.62, .6), (.4, .85), (.18, 1.1), (.02, 1.25)], 40); scatter(mat('straw', '#b99a58'), [(.72 + math.cos(a) * r, .72 + math.sin(a) * r, .62 + (.62 - r) * 1.03) for r, a in [(R.random() ** .6 * .62, R.random() * 6.3) for _ in range(2600)]], .032); [sack(1.35 + (i % 2) * .15, .9 + i // 2 * .16, 0, 1.1) for i in range(4)]; [pot(.45 + i * .16, 1.5, 0, 1.2) for i in range(4)]; [tube(mat('bone', '#e0d5ba'), (1.4, 1.5 + i * .06, .03), (1.75, 1.45 + i * .06, .05), .014) for i in range(4)]; return
    if e == 8: [(tube(mat('panel', '#d3d7da'), (.2, .4 + i * .55, .28), (1.35, .4 + i * .55, .28), .24, seg=32), dome_x(1.35, .4 + i * .55, .28, .24), [torus(mat('metal', '#5b636b'), (.35 + j * .3, .4 + i * .55, .28), .243, .012, (0, math.pi / 2)) for j in range(4)], torus(mat('paint', '#d9702a'), (1.2, .4 + i * .55, .28), .243, .02, (0, math.pi / 2))) for i in range(2)]; [crate_s(.25 + i * .27, 1.55, 0, c_) for i, c_ in enumerate(('#d9702a', '#3b78b0', '#d9702a', '#d8a531', '#3b78b0'))]; [crate_s(.38 + i * .27, 1.55, .2, '#3b78b0') for i in range(3)]; return
    if e == 9: spire(.6, .6, .46, .95, '#ff9fe0'); [(lathe(mat('metal', '#3b3560'), a, b, [(.24, 0), (.24, .05), (.2, .07)], 30), obox(IV(), (a, b, .3 + .05 * i), (.24, .24, .24), (0, 0, 20 * i), .02), obox(mat('glow', '#ff9fe0', p=4), (a, b, .3 + .05 * i), (.247, .247, .02), (0, 0, 20 * i), 0), obox(GOLD(), (a, b, .43 + .05 * i), (.16, .16, .02), (0, 0, 20 * i), .004)) for i, (a, b) in enumerate(((1.45, .5), (1.5, 1.05), (.45, 1.5), (1.0, 1.5), (1.5, 1.6)))]; return
    if e == 2: temple_like = mat('ashlar', '#c9bfa8'); box(temple_like, .15, .15, 0, 1.65, 1.0, .55, .006); [box(temple_like, .15 + i * .23, 1.13, 0, .08, .09, .5, .005) for i in range(8)]; [fbox(mat('soil', '#17120d'), 'y', .15, .15, 1.65, 1.0, .11 + i * .23, .25, .09, .16, .003, .01, 0) for i in range(7)]; door(.15, .15, 1.65, 1.0, .72, .22, .36, mat('vplanks', '#5a3a22'), temple_like, 0, 'y') if False else door(.15, .15, 1.65, 1.0, .35, .26, .38, mat('vplanks', '#5a3a22'), temple_like, 0, 'x'); gable(mat('tile', '#9c6048'), .15, .15, .55, 1.65, 1.0, .28, temple_like, wood(), .07, .055, .07, 'round')
    elif e == 3: b = mat('vplanks', '#6a4a30'); box(mat('block', '#8f897d'), .15, .15, 0, 1.65, 1.0, .14, .008); box(b, .18, .18, .14, 1.59, .94, .5, .005); door(.18, .18, 1.59, .94, .6, .38, .52, mat('vplanks', '#553621'), wood('#3b281a')); [tube(wood('#3b281a'), (.8 + i * .19, 1.14, .05), (.97 + i * .19, 1.14, .5), .012) for i in range(2)]; door(.18, .18, 1.59, .94, .32, .3, .45, mat('vplanks', '#553621'), wood('#3b281a'), .05, 'x'); gable(mat('slate', '#6b5138'), .18, .18, .64, 1.59, .94, .55, b, wood('#3b281a'), .08, .06, .06, 'flat')
    elif e == 4: palazzo(.15, .15, 1.65, 1.0, .62, roof='#8c5a45', wall='#c9925c', floors=1)
    elif e == 5: factory(.15, .15, 1.65, 1.0, .72, floors=2)
    elif e == 1: mud(.15, .15, 1.65, 1.0, .5); [(lathe(mat('mud', '#c79a68'), .45 + i * .5, .62, [(.2, .5), (.21, .7), (.12, .88), (.02, .92)], 28)) for i in range(3)]
    elif e == 6: m = mat('metal', '#b9c2c6', rust=.1, metal=.5); box(m, .15, .15, 0, 1.65, 1.0, .62, .006); [box(m, .15 + i * .06, 1.15, .02, .02, .008, .6, .001) for i in range(28)]; [box(m, 1.8, .15 + i * .06, .02, .008, .02, .6, .001) for i in range(17)]; [(fbox(mat('paint', '#2f5f8a'), 'y', .15, .15, 1.65, 1.0, .12 + i * .52, .02, .36, .4, .02, .02), [fbox(mat('metal', '#9aa4a9'), 'y', .15, .15, 1.65, 1.0, .12 + i * .52, .06 + j * .06, .36, .006, .024, .01, 0) for j in range(6)]) for i in range(3)]; box(mat('paint', '#d9702a'), .147, .147, .52, 1.656, 1.01, .05, 0); box(mat('concrete', '#8c8f90'), .15, .15, .62, 1.65, 1.0, .03, .004)
    elif e == 7: smart(.15, .15, 1.65, 1.0, .62, floors=2, green=False)
    if e in (1, 2): [pot(.3 + i * .19, 1.45 + .13 * (i % 2), 0, 1.4) for i in range(7)]; [sack(1.72, 1.35 + i * .16, 0, 1.1) for i in range(3)]
    elif e < 6: [crate(.25 + i * .28, 1.45, 0, .24) for i in range(3)]; crate(.38, 1.45, .22, .24); [barrel(1.25 + (i % 3) * .19, 1.45 + i // 3 * .2, 0, .08, .2) for i in range(6)]
    elif e == 6: [(box(mat('paint', c_, wear=.5), .2 + i * .02, 1.35 + (i % 2) * .26, i // 2 * .23, .7, .22, .22, .005), [box(mat('paint', c_, wear=.5), .23 + i * .02 + j * .06, 1.57 + (i % 2) * .26, i // 2 * .23 + .02, .02, .008, .18, 0) for j in range(11)]) for i, c_ in enumerate(('#b8492f', '#2f6a8a', '#c9952f', '#3f7a4a'))]; box(mat('paint', '#d9a02a'), 1.3, 1.45, .06, .26, .18, .14, .015); box(mat('metal', '#333333'), 1.56, 1.47, .02, .02, .14, .35, .002); [box(mat('metal', '#333333'), 1.58, 1.49 + i * .08, .03, .16, .03, .012, 0) for i in range(2)]
    else: [(crate_s(.25 + i * .27, 1.45, 0, '#35b0a5')) for i in range(4)]; crate_s(.38, 1.45, .2, '#35b0a5'); arm(1.62, 1.55, '#e0e4e6', .9)


def dome_x(x, y, z, r):
    v, f = [], []; seg, rows = 32, 8
    for j in range(rows + 1):
        a = j / rows * math.pi / 2 * .99
        for i in range(seg): b = 2 * math.pi * i / seg; v.append((x + math.sin(a) * r * .5, y + math.cos(b) * r * math.cos(a), z + math.sin(b) * r * math.cos(a)))
    put(mat('panel', '#d3d7da'), v, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(rows) for i in range(seg)], 0, True)


def komuta(e):
    yard(e, 2, .06); w, h = 1.25, [1.3, .62, .75, .72, .85, .9, .95, 1.0, .65, 1.6][e]
    if e == 0: tent(.85, .85, .74, 1.5, '#7d4434', '#d8b25a'); [(tube(wood('#6b4a30'), (a, b, 0), (a, b, .7), .03), ball(mat('bone', '#e8dfc8'), a, b, .76, .08, 3, (1, 1.15, .95), .12)) for a, b in ((1.68, .75), (.75, 1.68))]; rack(1.15, 1.75)
    elif e == 1: mud(.25, .25, w, w, h); mud(.45, .45, .8, .8, .42, h, False); [column(.4 + i * .3, 1.68, 0, .5, .035, mat('paint', '#a8402c', wear=.5)) for i in range(4)]; box(mat('planks', '#6a4a2e'), .3, 1.5, .5, 1.15, .26, .035, .004)
    elif e == 2: temple(.22, .22, 1.35, 1.3, h, roof='#83403a')
    elif e == 3: timber(.25, .25, 1.2, 1.1, h, '#6b2f33', slope=.5); [flag(.35 + i * .95, 1.6, 0, .75, '#7d2636', .7) for i in range(2)]
    elif e == 4: palazzo(.25, .25, w, w, h, roof='#6d3a4a', wall='#cfa67a')
    elif e == 5: factory(.25, .25, w, w, h, brick='#6f4636'); [column(.55 + i * .2, 1.62, .03, .42, .03) for i in range(4)]; box(mat('concrete', '#b3a996'), .47, 1.5, .45, .8, .2, .07, .005)
    elif e == 6: office(.25, .25, w, w, h, style=1); dish(.6, .6, h + .1, 1.0); tube(mat('metal', '#a8432f'), (1.25, .5, h + .05), (1.25, .5, h + .9), .012, .005)
    elif e == 7: smart(.25, .25, w, w, h, glow='#ff4a5a', green=False); torus(mat('glow', '#ff4a5a', p=6), (.88, .88, h + .35), .36, .012); torus(mat('metal', '#39454e'), (.88, .88, h + .35), .4, .022); tube(mat('metal', '#39454e'), (.88, .88, h), (.88, .88, h + .5), .03)
    elif e == 8: pod(.85, .85, .66, h, glass='#c9553a', stripe='#b8372f'); dish(1.6, .5, .03, 1.2)
    else: spire(.9, .9, .66, h, '#ff8a6a'); [spire(a, b, .16, .55, '#ffcf5a', 0, False) for a, b in ((1.65, .6), (.6, 1.65))]
    flag(.14, 1.86, .03, 1.7, '#c0902a', 1.15, '#4d3a28' if e < 8 else '#c9ced0')


BINA = dict(merkez=merkez, ev=ev, gida=gida, malzeme=malzeme, altin=altin, arastirma=arastirma, kisla=kisla, savunma=savunma, depo=depo, komuta=komuta)
BOY = dict(merkez=3, savunma=1)
UST = {1: 120, 2: 160, 3: 210}  # köken üstünde kalan piksel


def cek(tur, e, yol, ornek=40):
    reset(hash_s(tur) + e); BINA[tur](e); n = BOY.get(tur, 2)
    if e < 8 and tur not in ('gida',): tufts(.1, .1, n - .2, n - .2, 26 * n, ['#8a8a45', '#a39a55', '#7d8f45', '#5f7a35', '#6d8a3d', '#6f7a45', '#5f8a40', '#3f7a5a'][e])
    flush(); w, h = n * 64 + 70, n * 32 + UST[n] + 24; light(amb=.85 if e < 8 else .7, sky='#a9c6e6' if e < 7 else '#8fa0d8'); s = setup(w, h, ornek, OLCEK); iso_camera(w, h, w / 2, UST[n]); shoot(yol)


OLCEK = float(__import__('os').environ.get('OLCEK', 2))


def hash_s(s): return sum(ord(c) * (i + 3) for i, c in enumerate(s))


if __name__ == '__main__':
    import sys, os, time
    out, *isler = sys.argv[1:]
    for i in isler:
        tur, e = i.split(':'); t = time.time(); t1 = time.time(); cek(tur, int(e), os.path.join(out, f'{tur}{e}.png'), int(os.environ.get('ORNEK', 40))); print(i, round(time.time() - t, 1), flush=True)
