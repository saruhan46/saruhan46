"""Silahlar, başlıklar, giysiler, hayvanlar. Yerel eksenler (ileri, sağ, yukarı), metre."""
from insan import *

wd = lambda c='#6b4a2f': mat('wood', c)
ST = lambda: mat('metal', '#c3c9ce', polish=1)
IR = lambda: mat('metal', '#8f969b')
DK = lambda: mat('metal', '#33373a')
BZ = lambda: mat('metal', '#b9782f')
GD = lambda: mat('metal', '#d9a441', polish=1)
LE = lambda c='#5a3a22': mat('hide', c)


def yon(o, d, up=(0, 0, 1)):
    x = Vector(d).normalized(); z = Vector(up); z = (z - x * z.dot(x)).normalized(); y = z.cross(x); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(o); return cerceve(M)


# ------------------------------------------------------------ silahlar (namlu/uç +x, tutma yeri 0)
def kilic(L=.62, tip='duz', m=None):
    b = m or ST(); w = .028 if tip != 'egri' else .022; n = 12; v, f = [], []
    for i in range(n + 1):
        t = i / n; x = .07 + L * t; c = .11 * L * t * t * 1.6 if tip == 'egri' else 0; h = w * (1 - .25 * t) * (1 if t < .85 else max(.02, (1 - t) / .15)); v += [(x, 0, c + h), (x, .0045, c), (x, 0, c - h), (x, -.0045, c)]
    for i in range(n):
        for j in range(4): f.append((4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j))
    put(b, v, f, 0, False); tube(LE('#3a2417'), (-.07, 0, 0), (.055, 0, 0), .014); ball(GD(), -.085, 0, 0, .021)
    if tip == 'uzun': tube(GD(), (.06, 0, -.11), (.06, 0, .11), .011)
    elif tip == 'egri': path(GD(), [(.06, 0, .02), (.05, 0, -.05), (-.02, 0, -.065), (-.08, 0, -.02)], .008)
    else: obox(GD(), (.06, 0, 0), (.025, .04, .11), (0, 0, 0), .006)


def mizrak(L=2.2, geri=.9, uc=None, h=.24, w=.035):
    tube(wd('#7a5636'), (-geri, 0, 0), (L - geri, 0, 0), .014, seg=10); m = uc or BZ(); x = L - geri; put(m, [(x - .04, 0, 0), (x + h * .3, 0, w), (x + h, 0, 0), (x + h * .3, 0, -w), (x + h * .3, .01, 0), (x + h * .3, -.01, 0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]); tube(m, (x - .1, 0, 0), (x + .02, 0, 0), .019, .014)


def sopa(): tube(wd('#6a4a2e'), (-.12, 0, 0), (.6, 0, 0), .018, .042, 12); ball(wd('#6a4a2e'), .62, 0, 0, .07, 3, (1.2, 1, 1), .35); [tube(mat('rock', '#77736c', moss=0.0), (.62, 0, 0), (.62 + .02, math.cos(a) * .115, math.sin(a) * .115), .02, .003) for a in (0, 1.3, 2.6, 3.9, 5.2)]; [torus(LE(), (.5 - i * .02, 0, 0), .04, .006, (0, math.pi / 2), 16, 6) for i in range(3)]


def tufek(k='musket'):
    w, d = wd('#5b3820'), DK()
    if k in ('musket', 'yivli', 'karabina'):
        L = {'musket': 1.0, 'yivli': 1.05, 'karabina': .62}[k]; put(w, [(-.38, y, z) for y in (-.018, .018) for z in (-.13, .0)] + [(-.02, y, z) for y in (-.02, .02) for z in (-.045, .012)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], .008); obox(w, (L * .32, 0, -.012), (L * .72, .034, .036), (0, 0, 0), .01); tube(IR(), (-.02, 0, .018), (L, 0, .018), .013, .0105, 14); [torus(BZ(), (L * q, 0, .004), .021, .005, (0, math.pi / 2), 18, 6) for q in (.3, .55, .8)]; obox(IR(), (.02, .022, .02), (.09, .01, .03), (0, 0, 0), .003); tube(IR(), (.0, .026, .03), (-.025, .026, .06), .006); torus(BZ(), (.0, 0, -.05), .025, .004, (math.pi / 2, 0), 16, 6)
        if k == 'musket': tube(IR(), (0, .026, .04), (.05, .026, .065), .006); ball(mat('glow', '#ff7a1a', p=3), .055, .026, .066, .006, 1)
        if k == 'yivli': tube(BZ(), (-.06, 0, .06), (.3, 0, .06), .014, seg=16); tube(BZ(), (.26, 0, .06), (.31, 0, .06), .019, seg=16); [tube(BZ(), (q, 0, .02), (q, 0, .06), .006) for q in (0, .22)]
        return L
    if k == 'piyade':
        obox(d, (.08, 0, .01), (.3, .04, .065), (0, 0, 0), .008); obox(d, (-.2, 0, -.01), (.2, .035, .09), (0, 6, 0), .012); tube(d, (-.1, 0, .0), (.0, 0, .0), .018); obox(mat('paint', '#4a4a3a'), (.32, 0, .012), (.22, .046, .05), (0, 0, 0), .01); tube(d, (.42, 0, .015), (.62, 0, .015), .0095, seg=12); tube(d, (.6, 0, .015), (.66, 0, .015), .014, seg=12); obox(d, (.12, 0, -.09), (.055, .022, .16), (0, 14, 0), .006); obox(d, (-.0, 0, -.06), (.035, .028, .1), (0, -18, 0), .008); obox(d, (.08, 0, .055), (.2, .02, .015), (0, 0, 0), .002); tube(d, (.03, 0, .085), (.13, 0, .085), .017, seg=16); tube(mat('glass', '#101820', sky='#6fa0c0'), (.13, 0, .085), (.132, 0, .085), .015, seg=16); obox(d, (.3, 0, -.05), (.03, .025, .07), (0, 0, 0), .006); return .66
    if k == 'keskin': return tufek('yivli')
    if k in ('akilli', 'lazer', 'darbe'):
        a = mat('paint', '#2a3640' if k != 'lazer' else '#c9d0d6', coat=.5); g = mat('glow', {'akilli': '#35e0d0', 'lazer': '#ff4a5a', 'darbe': '#35e0d0'}[k], p=7); L = .7 if k != 'darbe' else .45; put(a, [(-.28, y, z) for y in (-.022, .022) for z in (-.08, .03)] + [(L * .7, y, z) for y in (-.03, .03) for z in (-.035, .05)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], .012); obox(d, (.08, 0, -.07), (.09, .03, .1), (0, 10, 0), .008); obox(d, (-.05, 0, -.075), (.035, .028, .1), (0, -18, 0), .008); [obox(d, (L * .85, 0, q), (L * .4, .02, .016), (0, 0, 0), .004) for q in (-.012, .03)]; tube(g, (L * .6, 0, .009), (L * 1.02, 0, .009), .008); [obox(g, (.12, q * .0285, .012), (.3, .004, .012), (0, 0, 0), 0) for q in (-1, 1)]; obox(d, (.06, 0, .07), (.16, .03, .035), (0, 0, 0), .008); return L


def kalkan(k, renk):
    """Kalkan yüzü +x yönüne bakar."""
    c, g = mat('paint', renk, wear=.5), GD()
    if k == 'scutum':
        n = 12; v = []
        for r, z in ((0, -.5), (0, .5)):
            for i in range(n + 1): a = (i / n - .5) * 1.7; v.append((math.cos(a) * .32 - .32 + .0, math.sin(a) * .42, z))
        F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; v2 = [(x - .02, y, z) for x, y, z in v]; k_ = len(v); put(c, v + v2, F + [tuple(q + k_ for q in f[::-1]) for f in F]); path(g, v[:n + 1], .011); path(g, v[n + 1:], .011); tube(g, v[0], v[n + 1], .011); tube(g, v[n], v[2 * n + 1], .011); ball(BZ(), .0, 0, 0, .075, 3, (.7, 1, 1)); [tube(g, (.004 - abs(math.sin(a)) * .04, math.sin(a) * .06, math.cos(a) * .1), (-.02 - abs(math.sin(a)) * .07, math.sin(a) * .26, math.cos(a) * .4), .012, .004) for a in (.35, .7, -.35, -.7, math.pi - .35, math.pi - .7, math.pi + .35, math.pi + .7)]
    elif k == 'yuvarlak':
        n = 36; lay = [(.0, .05), (.12, .043), (.26, .015), (.3, 0)]; v = [(x, math.cos(a) * r, math.sin(a) * r) for r, x in lay for a in [2 * math.pi * i / n for i in range(n)]]; put(c, v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)], 0, 'auto'); torus(BZ(), (0, 0, 0), .3, .014, (0, math.pi / 2), 40, 8); ball(BZ(), .05, 0, 0, .06, 3, (.6, 1, 1)); torus(BZ(), (.035, 0, 0), .17, .007, (0, math.pi / 2), 40, 6)
    else:
        P = [(-.24, .3), (.24, .3), (.24, .02), (.2, -.14), (.12, -.28), (0, -.4), (-.12, -.28), (-.2, -.14), (-.24, .02)]; bx = lambda y: -.25 * y * y * 3; put(c, [(bx(y), y, z) for y, z in P] + [(.03, 0, 0)] + [(bx(y) - .025, y, z) for y, z in P], [(i, (i + 1) % 9, 9) for i in range(9)] + [tuple(range(18, 9, -1))]); [tube(IR(), (bx(a[0]), *a), (bx(b[0]), *b), .012) for a, b in zip(P, P[1:] + P[:1])]; w = mat('paint', '#e6dfcc'); obox(w, (.012, 0, -.01), (.02, .07, .6), (0, 0, 0), .003); obox(w, (.006, 0, .08), (.02, .4, .07), (0, 0, 0), .003)


def yay(L=1.1, gergi=.25, m=None):
    """Kiriş -x tarafında gerili; ok +x yönüne."""
    n = 14; P = [(-.02 - .30 * (abs(i / n * 2 - 1)) ** 1.7 + .05 * (abs(i / n * 2 - 1)) ** 6, 0, (i / n - .5) * L) for i in range(n + 1)]; [tube(m or wd('#7d5530'), a, b, .016 - .009 * abs(i / n * 2 - 1), seg=8) for i, (a, b) in enumerate(zip(P, P[1:]))]; tube(LE(), (-.02, 0, -.06), (-.02, 0, .06), .02); st = mat('thread', '#e8dfc8'); q = (P[0][0] - gergi, 0, 0); tube(st, P[0], q, .003, seg=5); tube(st, P[-1], q, .003, seg=5); ok_(q[0], .75)


def ok_(x, L=.75): tube(wd('#b08d5a'), (x, 0, 0), (x + L, 0, 0), .005, seg=6); tube(ST(), (x + L, 0, 0), (x + L + .05, 0, 0), .013, .001, 6); [obox(mat('cloth', '#d8d0c0'), (x + .06, 0, 0), (.11, .002, .045), (a, 0, 0), 0) for a in (0, 90)]


def arbalet(): w = wd('#5b3820'); obox(w, (.12, 0, 0), (.75, .045, .06), (0, 0, 0), .012); P = [(.42 - .22 * (abs(i / 6 - 1)) ** 2, (i / 6 - 1) * .38, .015) for i in range(13)]; path(ST(), P, .014); st = mat('thread', '#e8dfc8'); tube(st, P[0], (.05, 0, .035), .004); tube(st, P[-1], (.05, 0, .035), .004); tube(wd('#b08d5a'), (.05, 0, .042), (.5, 0, .042), .007); tube(ST(), (.5, 0, .042), (.56, 0, .042), .015, .002); torus(IR(), (.52, 0, 0), .05, .008, (0, math.pi / 2), 20, 6); obox(IR(), (-.0, 0, -.06), (.02, .015, .09), (0, 30, 0), .003)


def roketatar(): g = mat('paint', '#4b5638', wear=.5); tube(g, (-.5, 0, 0), (.5, 0, 0), .055, seg=24); tube(DK(), (-.62, 0, 0), (-.5, 0, 0), .08, .056, 24); tube(DK(), (.48, 0, 0), (.53, 0, 0), .064, seg=24); tube(mat('paint', '#8a8f4a'), (.5, 0, 0), (.64, 0, 0), .05, .06, 24); tube(mat('paint', '#b8392f'), (.64, 0, 0), (.84, 0, 0), .06, .008, 24); obox(DK(), (.1, 0, -.09), (.04, .03, .12), (0, -12, 0), .006); obox(DK(), (.26, 0, -.09), (.04, .03, .12), (0, 0, 0), .006); obox(DK(), (.12, -.08, .05), (.16, .05, .07), (0, 0, 0), .01); [torus(DK(), (q, 0, 0), .058, .006, (0, math.pi / 2), 24, 6) for q in (-.3, 0, .35)]


def ion(): a, g = mat('paint', '#cfd6dc', coat=.6), mat('glow', '#5fc0ff', p=7); tube(a, (-.4, 0, 0), (.25, 0, 0), .075, .085, 24); tube(DK(), (.25, 0, 0), (.32, 0, 0), .06, seg=24); [torus(a, (.34 + i * .11, 0, 0), .075 - i * .008, .017, (0, math.pi / 2), 28, 8) for i in range(4)]; tube(g, (.3, 0, 0), (.78, 0, 0), .024, .018, 12); [obox(DK(), (.5, math.cos(q) * .075, math.sin(q) * .075), (.5, .014, .014), (0, 0, 0), .003) for q in (.5, 2.6, 4.7)]; ball(g, .8, 0, 0, .045); obox(DK(), (.05, 0, -.11), (.04, .03, .13), (0, -12, 0), .006); [torus(g, (-.3 + i * .15, 0, 0), .08, .006, (0, math.pi / 2), 24, 6) for i in range(3)]


def plazma(renk='#6dffc0'): tube(GD(), (-.12, 0, 0), (.09, 0, 0), .02, seg=16); [torus(DK(), (-.1 + i * .03, 0, 0), .021, .004, (0, math.pi / 2), 16, 6) for i in range(5)]; obox(GD(), (.1, 0, 0), (.03, .03, .13), (0, 0, 0), .01); g = mat('glow', renk, p=2.6); w = mat('glow', '#eafff6', p=5); put(g, [(.11, y, z) for y, z in ((0, .035), (.012, 0), (0, -.035), (-.012, 0))] + [(.85, y * .7, z * .7) for y, z in ((0, .035), (.012, 0), (0, -.035), (-.012, 0))] + [(1.0, 0, 0)], [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)]); tube(w, (.11, 0, 0), (.9, 0, 0), .013, .006)


def foton(): tube(GD(), (-.8, 0, 0), (.6, 0, 0), .016, seg=14); [torus(mat('glow', '#ffd76a', p=5), (q, 0, 0), .02, .005, (0, math.pi / 2), 16, 6) for q in (-.6, -.2, .2, .5)]; [path(GD(), [(.55, 0, 0), (.68, s * .07, 0), (.86, s * .075, 0), (.98, s * .03, 0)], .011) for s in (-1, 1)]; [path(GD(), [(.55, 0, 0), (.68, 0, s * .07), (.86, 0, s * .075), (.98, 0, s * .03)], .011) for s in (-1, 1)]; ball(mat('glow', '#ffd76a', p=8), .8, 0, 0, .05)


# ------------------------------------------------------------ başlıklar (baş çerçevesinde)
def kask_sac(h, renk, cizgi, boy=.09, n=3500, kalin=.0012):
    """Sorguç: çizgi boyunca dizilmiş kıllar. cizgi: [(konum, yön)], baş çerçevesinde."""
    M = h; g = np.random.default_rng(5); P = []
    for _ in range(n):
        t = g.random() * (len(cizgi) - 1); i = int(t); f = t - i; a, da = cizgi[i]; b, db = cizgi[min(i + 1, len(cizgi) - 1)]; p = Vector(a).lerp(Vector(b), f) + Vector((g.normal(0, .003), g.normal(0, .007), 0)); d = (Vector(da).lerp(Vector(db), f) + Vector(g.normal(0, .1, 3))).normalized(); L = boy * (.85 + .25 * g.random()); P.append([tuple(M @ (p + d * L * k / 3 + Vector((-.012, 0, -.004)) * (k / 3) ** 2)) for k in range(4)])
    teller(np.array(P), renk, None, kalin)


def baslik(tur, h, renk, m=None):
    """h: baş çerçevesi matrisi."""
    with cerceve(h):
        sq = .80
        if tur == 'tunc': z = BZ(); lathe(z, 0, 0, [(.118, -.05), (.12, -.01), (.112, .05), (.085, .1), (.045, .16), (.012, .22), (.006, .25)], 40, 'auto', .82); torus_e(z, 0, 0, -.045, .119, .82, .008); [obox(z, (.045, q * .092, -.1), (.075, .008, .12), (0, 0, q * 12), .003) for q in (-1, 1)]
        elif tur == 'galea':
            z = m or IR(); g = BZ(); dome_e(z, -.004, 0, -.012, .134, .108, .142); torus_e(g, -.004, 0, -.010, .135, .81, .007); obox(z, (.128, 0, .012), (.045, .18, .010), (0, 10, 0), .004); obox(z, (-.14, 0, -.075), (.09, .19, .012), (0, 22, 0), .005); [obox(z, (.055, q * .098, -.095), (.085, .009, .13), (0, 0, q * 14), .012) for q in (-1, 1)]; L = [((math.cos(a) * .137 - .004, 0, math.sin(a) * .144 - .010), (math.cos(a), 0, math.sin(a))) for a in [.45 + i * .25 for i in range(10)]]; path(g, [p for p, _ in L], .009)
        elif tur == 'sovalye':
            z = m or ST(); lathe(z, 0, 0, [(.112, -.19), (.122, -.12), (.128, -.03), (.122, .05), (.09, .115), (.04, .15), (.008, .165)], 40, 'auto', .86); obox(mat('soil', '#050505'), (.118, 0, -.022), (.03, .15, .011), (0, 0, 0), 0); obox(GD(), (.126, 0, -.05), (.014, .016, .2), (0, 0, 0), .003); obox(GD(), (.124, 0, -.005), (.014, .15, .014), (0, 0, 0), .003); [tube(mat('soil', '#050505'), (.11, q * (.02 + i * .016), -.09 - j * .02), (.128, q * (.02 + i * .016), -.09 - j * .02), .0045, seg=6) for q in (-1, 1) for i in range(3) for j in range(3)]
        elif tur == 'tuylu': c = mat('cloth', m or '#33251c'); ring_disc(c, .02, .21, .19, .045); lathe(c, 0, 0, [(.115, .03), (.12, .08), (.105, .13), (.06, .15), (.005, .152)], 36, 'auto', .86); torus_e(mat('cloth', renk), 0, 0, .05, .118, .87, .014)
        elif tur == 'sako': c = mat('cloth', '#1c2230'); lathe(c, 0, 0, [(.112, .0), (.112, .16), (.108, .172), (.005, .172)], 36, 'auto', .86); torus_e(GD(), 0, 0, .165, .112, .86, .006); torus_e(mat('cloth', renk), 0, 0, .02, .114, .86, .012); visor(mat('paint', '#0c0c0e', coat=1), .0); lathe(GD(), .112, 0, [(.002, .06), (.02, .065), (.02, .12), (.002, .125)], 16); lathe(mat('cloth', renk), .1, 0, [(.012, .17), (.02, .2), (.014, .24), (.003, .26)], 16)
        elif tur == 'modern': c = m or mat('camo', '#5c6640'); lathe(c, -.008, 0, [(.135, -.055), (.142, -.03), (.136, .03), (.11, .085), (.06, .118), (.004, .13)], 40, True, .86); torus_e(c, -.008, 0, -.05, .137, .86, .007); torus_e(mat('cloth', '#3a3f2b'), -.008, 0, .0, .142, .86, .007); obox(DK(), (.13, 0, .025), (.02, .04, .04), (0, -20, 0), .004); [path(mat('cloth', '#2c2f22'), [(.03, q * .108, -.05), (.05, q * .085, -.12), (.06, q * .03, -.17)], .006) for q in (-1, 1)]
        elif tur == 'siber': a = mat('paint', m or '#25323c', coat=.8, rough=.25); lathe(a, -.005, 0, [(.1, -.17), (.126, -.11), (.138, -.03), (.13, .04), (.1, .1), (.05, .125), (.004, .13)], 40, True, .86); vis(mat('glass', '#04161a', sky='#1f9a90'), .03, -.085); g = mat('glow', '#35e0d0', p=6); path(g, [(math.cos(a_) * .146 - .005, math.sin(a_) * .125, .032) for a_ in [-1.05 + i * .15 for i in range(15)]], .004); obox(a, (-.06, 0, .115), (.16, .02, .03), (0, 12, 0), .008); [(cyl_y(DK(), -.01, q * .118, -.03, .035, .018 * q)) for q in (-1, 1)]
        elif tur == 'uzay': a = mat('paint', '#e4e7ea', coat=.6); ball(a, -.012, 0, -.01, .158, 4, (1, .94, 1)); ball(mat('metal', '#d98a32', polish=1), .028, 0, -.012, .138, 4, (1, .93, .84)); torus(mat('metal', '#7d868e'), (0, 0, -.15), .105, .018); [cyl_y(mat('paint', renk), -.01, q * .142, -.01, .04, .02 * q) for q in (-1, 1)]
        elif tur == 'galaksi': a = mat('paint', '#5a4a9a', coat=1, rough=.2, wear=.1); lathe(a, -.005, 0, [(.095, -.17), (.12, -.11), (.132, -.03), (.124, .05), (.09, .11), (.04, .15), (.004, .175)], 40, True, .84); g = mat('glow', '#ffd76a', p=6); path(g, [(math.cos(a_) * .137 - .004, math.sin(a_) * .112, -.02 - .02 * math.cos(a_ * 2)) for a_ in [-.75 + i * .15 for i in range(11)]], .007); obox(g, (.132, 0, -.075), (.008, .008, .1), (0, 0, 0), 0); [put(GD(), [(.02, q * .11, .0), (-.05, q * .112, -.06), (-.17, q * .15, .13), (-.02, q * .118, .05)], [(0, 1, 2, 3)]) for q in (-1, 1)]; path(GD(), [(.12, 0, .05), (.07, 0, .13), (-.02, 0, .185), (-.12, 0, .19)], .012)
        # imparatorluk başlıkları
        elif tur == 'sivri':
            z = m or ST(); lathe(z, 0, 0, [(.124, -.04), (.122, .04), (.1, .1), (.055, .17), (.018, .23), (.006, .28)], 40, True, .84); torus_e(GD(), 0, 0, -.03, .124, .84, .008); torus_e(mat('cloth', renk), 0, 0, .012, .124, .84, .012); obox(z, (.128, 0, -.06), (.01, .014, .1), (0, 0, 0), .003); [obox(mat('mail', '#a9b0b6'), (-.02, q * .104, -.11), (.13, .012, .13), (0, 0, q * 5), .004) for q in (-1, 1)]; obox(mat('mail', '#a9b0b6'), (-.115, 0, -.11), (.014, .18, .15), (0, 0, 0), .004); tuy((-.01, 0, .25), (-.5, 0, .8), .12, renk)
        elif tur == 'kurk': lathe(mat('cloth', renk), 0, 0, [(.115, .04), (.1, .12), (.055, .19), (.01, .25)], 32, True, .84); torus_e(mat('hide', '#4a3322'), 0, 0, .03, .122, .84, .034); ball(GD(), 0, 0, .255, .014, 2); [obox(mat('hide', '#4a3322'), (-.01, q * .108, -.06), (.07, .02, .12), (0, 0, 0), .01) for q in (-1, 1)]; tuy((-.02, 0, .22), (-1, 0, .1), .14, renk)
        elif tur == 'kecebork':
            # Yeniçeri börkü: dik keçe başlık, sırma alınlık, tüylük ve enseye düşen yatırtma
            c = mat('cloth', '#f0eadc'); lathe(c, 0, 0, [(.12, .01), (.124, .12), (.12, .24), (.108, .275), (.005, .285)], 36, True, .84); n = 5
            P = [(.03, .285, .085), (-.07, .315, .1), (-.165, .27, .105), (-.215, .13, .11), (-.225, -.04, .115), (-.215, -.2, .11)]; mesh(c, [(x, (i / n - .5) * 2 * w, z - .02 * abs(i / n - .5)) for x, z, w in P for i in range(n + 1)], [(k * (n + 1) + i, k * (n + 1) + i + 1, (k + 1) * (n + 1) + i + 1, (k + 1) * (n + 1) + i) for k in range(len(P) - 1) for i in range(n)], 1, .016)
            torus_e(GD(), 0, 0, .035, .124, .84, .02); obox(GD(), (.13, 0, .125), (.014, .03, .17), (0, 0, 0), .005); tuy((.125, 0, .19), (-.1, 0, 1), .2, '#f4f0e6'); tuy((.125, .02, .19), (-.25, .1, 1), .15, renk)
        elif tur == 'tudor': c = mat('cloth', '#15161a'); ring_disc(c, .02, .185, .165, .02); lathe(c, 0, 0, [(.115, .03), (.126, .09), (.118, .14), (.06, .155), (.005, .157)], 36, 'auto', .86); torus_e(mat('cloth', renk), 0, 0, .05, .119, .87, .013); [ball(mat('cloth', '#b3202a' if i % 2 else '#e9e4d6'), math.cos(i * .785) * .126, math.sin(i * .785) * .108, .06, .018, 2) for i in range(8)]
        elif tur == 'bordo': c = mat('cloth', '#6b1f2a'); mesh(c, *bere_mesh(), 2, 0); torus_e(LE('#17130f'), 0, 0, .026, .113, .81, .008); star(GD(), (.108, -.045, .055), .02)
        elif tur == 'fes': lathe(mat('cloth', '#a3231c'), 0, 0, [(.114, .02), (.106, .08), (.097, .155), (.005, .157)], 36, 'auto', .86); path(mat('thread', '#15110f'), [(0, 0, .16), (-.06, 0, .17), (-.11, 0, .13), (-.12, 0, .05)], .007)
        elif tur == 'ayi': ball(mat('hide', '#14110f'), -.005, 0, .13, .135, 4, (1, .9, 1.3), .06); obox(mat('cloth', renk), (.0, .125, .13), (.02, .02, .14), (0, 0, 0), .006); path(GD(), [(.08, q * .1, -.02 - .05 * (1 - abs(q))) for q in (-1, -.5, 0, .5, 1)], .005)
        elif tur == 'brodie': c = mat('paint', '#5c6450', wear=.3); ring_disc(c, .0, .19, .175, -.02); dome_e(c, 0, 0, 0, .125, .11, .1); path(LE(), [(.05, q * .1, -.02 - .15 * (1 - abs(q))) for q in (-1, -.5, 0, .5, 1)], .006)
        elif tur == 'hasir': c = mat('straw', '#c9a868'); lathe(c, 0, 0, [(.25, .0), (.13, .085), (.02, .175), (.003, .18)], 40, True, .95); [torus(mat('straw', '#9c7c46'), (0, 0, z), r, .004) for z, r in ((.035, .2), (.085, .13), (.13, .075))]; ball(mat('cloth', renk), 0, 0, .18, .018, 2)
        elif tur == 'sancak': lathe(mat('cloth', '#17171a'), 0, 0, [(.116, .03), (.155, .045), (.165, .1), (.155, .1), (.12, .06)], 40, True, .88); lathe(mat('cloth', '#a8281e'), 0, 0, [(.118, .06), (.1, .12), (.05, .16), (.005, .172)], 32, True, .86); ball(GD(), 0, 0, .185, .018, 3); tuy((-.02, 0, .16), (-1, 0, -.25), .2, '#3f6f6a')
        elif tur == 'kalpak': lathe(mat('cloth', renk), 0, 0, [(.116, .05), (.11, .13), (.075, .2), (.02, .235), (.004, .24)], 32, True, .84); torus_e(mat('hide', '#3a281c'), 0, 0, .035, .121, .84, .032); obox(GD(), (.15, 0, .06), (.008, .03, .03), (0, 0, 45), .004)
        elif tur == 'sisak': z = m or ST(); lathe(z, 0, 0, [(.124, -.04), (.128, .03), (.118, .09), (.08, .15), (.035, .2), (.014, .26), (.005, .33)], 40, True, .84); torus_e(GD(), 0, 0, -.03, .125, .84, .009); obox(GD(), (.13, 0, -.06), (.01, .014, .11), (0, 0, 0), .003); obox(mat('mail', '#a9b0b6'), (-.1, 0, -.12), (.05, .21, .17), (0, 0, 0), .01); put(mat('cloth', renk), [(0, 0, .33), (0, 0, .28), (-.11, .01, .3)], [(0, 1, 2)], 0)
        elif tur == 'morion':
            z = m or ST(); lathe(z, 0, 0, [(.122, .0), (.12, .06), (.095, .115), (.03, .145), (.004, .15)], 40, True, .84); ring_disc(z, .0, .2, .135, .05); n = 14; v = [(math.cos(a) * (.125 + o) , s, .0 + math.sin(a) * (.14 + o * 1.1)) for s in (-.006, .006) for o in (0, .05) for a in [math.pi * i / n for i in range(n + 1)]]; k = n + 1; put(z, v, [(i, i + 1, k + i + 1, k + i) for i in range(n)] + [(2 * k + i, 3 * k + i, 3 * k + i + 1, 2 * k + i + 1) for i in range(n)] + [(k + i, k + i + 1, 3 * k + i + 1, 3 * k + i) for i in range(n)]); tuy((-.1, .06, .05), (-.6, .3, .7), .2, renk)
        elif tur == 'usanka': f = mat('hide', '#4a3a2c'); lathe(mat('cloth', '#4f5a3c'), 0, 0, [(.118, .03), (.122, .12), (.1, .15), (.004, .155)], 32, True, .86); torus_e(f, 0, 0, .05, .122, .86, .03); obox(f, (.12, 0, .07), (.05, .15, .07), (0, 0, 0), .02); [obox(f, (-.01, q * .112, -.04), (.09, .03, .13), (0, 0, 0), .014) for q in (-1, 1)]; star(GD(), (.15, 0, .075), .022)
        # portrelerin başlıkları
        elif tur == 'kemik':
            for i in range(26): a = 2 * math.pi * i / 26; tube(mat('bone', '#e6dcc0'), (math.cos(a) * .121, math.sin(a) * .097, .032 + .008 * math.cos(a)), (math.cos(a + .19) * .121, math.sin(a + .19) * .097, .032 + .008 * math.cos(a)), .0075, seg=8)
            torus_e(LE(), 0, 0, .045, .113, .8, .011); [lathe_t(mat('bone', '#e6dcc0'), (.121 * math.cos(a), .098 * math.sin(a), .04), (.142 * math.cos(a), .115 * math.sin(a), .085 if abs(a) > .1 else .1), .011) for a in (-.9, -.6, -.3, 0, .3, .6, .9)]
            for q, a in ((1, .35), (1, .1)): tuy((-.05, q * .1, .05), (-.35 - a * .3, q * .35, 1), .2, '#7a4a2a' if a > .2 else '#d9d0bc')
        elif tur == 'tac': torus_e(GD(), 0, 0, .035, .117, .81, .011); lathe_open(GD(), .118, .81, .03, .075); [(lathe_t(GD(), (.118 * math.cos(a), .096 * math.sin(a), .07), (.126 * math.cos(a), .102 * math.sin(a), .12 + .03 * math.cos(a)), .012), ball(mat('gem', '#2fa0a0' if i % 2 else '#c23a2a', p=.2), .121 * math.cos(a), .099 * math.sin(a), .053, .011, 3)) for i, a in enumerate([k * 2 * math.pi / 13 for k in range(13)])]
        elif tur == 'bork': c = mat('cloth', '#ddd5c4'); lathe(c, 0, 0, [(.118, .02), (.121, .06), (.112, .13), (.09, .2), (.05, .245), (.004, .255)], 36, True, .84); torus_e(mat('paint', '#d8b25a'), 0, 0, .03, .12, .84, .02); [ball(mat('gem', '#b3242c', p=.2), .137 * math.cos(a), .113 * math.sin(a), .03, .009, 2) for a in (-.8, -.4, 0, .4, .8)]; tuy((.06, .085, .08), (-.3, .3, 1), .22, '#e8e2d4')
        elif tur == 'kasket': c = mat('cloth', m or '#2c343b'); lathe(c, -.008, 0, [(.116, .012), (.118, .055), (.158, .1), (.16, .112), (.13, .122), (.004, .126)], 44, 'auto', .87); torus_e(mat('cloth', '#8c2c2c' if m is None else '#3f4c2a'), -.006, 0, .035, .1185, .87, .014); visor(mat('paint', '#0a0a0c', coat=1, rough=.12), .012); path(GD(), [(math.cos(a) * .122, math.sin(a) * .105, .022) for a in [-1.0 + i * .2 for i in range(11)]], .0055); star(GD(), (.133, 0, .075), .024)
        elif tur == 'bere': c = mat('cloth', '#3c4a28'); mesh(c, *bere_mesh(), 2, 0); torus_e(LE('#17130f'), 0, 0, .026, .113, .81, .008); star(GD(), (.108, -.045, .055), .02)
        elif tur == 'vizor': g = mat('clear', '#29d8cc', a=.35); n = 16; A = [-1.35 + 2.7 * i / n for i in range(n + 1)]; put(g, [(math.cos(a) * .142 - .008, math.sin(a) * .1, z) for z in (-.055, .0) for a in A], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], 0, True); [path(mat('paint', '#dfe6ea', coat=1), [(math.cos(a) * .143 - .008, math.sin(a) * .101, z) for a in A], .0045) for z in (-.055, .0)]; path(mat('glow', '#35e0d0', p=6), [(math.cos(a) * .1445 - .008, math.sin(a) * .1025, .0) for a in A], .002); [obox(mat('paint', '#dfe6ea', coat=1), (.0, q * .102, -.028), (.06, .02, .075), (0, 0, 0), .012) for q in (-1, 1)]; [obox(mat('glow', '#35e0d0', p=6), (.0, q * .1125, -.028), (.03, .002, .008), (0, 0, 0), 0) for q in (-1, 1)]
        elif tur == 'cam': ball(mat('clear', '#d8ecf8', a=.05), 0, 0, -.03, .205, 5, (1, .95, 1)); torus(mat('metal', '#b9c2ca', polish=1), (-.01, 0, -.185), .14, .022); torus(mat('paint', renk), (-.01, 0, -.21), .15, .012)
        elif tur == 'hale': torus(mat('glow', '#ffd76a', p=5), (-.12, 0, .06), .19, .006, (0, 1.35), 90); torus(GD(), (-.125, 0, .06), .205, .009, (0, 1.35), 90); [lathe_t(GD(), (-.12 + .044 * -math.sin(a), math.cos(a) * .21, .06 + math.sin(a) * .205), (-.12 + .055 * -math.sin(a), math.cos(a) * .262, .06 + math.sin(a) * .258), .009) for a in [i * math.pi / 8 for i in range(-1, 10)]]; torus_e(GD(), 0, 0, .04, .114, .81, .006); ball(mat('gem', '#ffd76a', p=1.5), .115, 0, .045, .014, 3)
        elif tur == 'bant': torus_e(mat('cloth', '#a8452a'), 0, 0, .03, .115, .81, .015); torus_e(mat('cloth', '#a8452a'), 0, 0, .046, .11, .81, .013); [put(mat('cloth', '#a8452a'), [(-.11, .02 * q, .04), (-.115, .05 * q, .03), (-.15, .07 * q, -.09), (-.14, .03 * q, -.1)], [(0, 1, 2, 3)]) for q in (-1, 1)]
        elif tur == 'defne':
            for q in (-1, 1):
                for i in range(15):
                    a = q * (3.0 - i * .185); p = Vector((.117 * math.cos(a), .095 * math.sin(a), .03)); t = Vector((math.sin(a) * q * 1, -math.cos(a) * q * .8, 0)); 
                    for k in (-1, 1): d = (t + Vector((0, 0, .65 * k)) + p.normalized() * .3).normalized(); s_ = d.cross(p.normalized()).normalized() * .009; e = p + d * .042; o = p.normalized() * .006; put(mat('metal', '#c79a3a' if (i + k) % 3 else '#a9862f'), [tuple(p), tuple(p + d * .02 + s_ + o), tuple(e), tuple(p + d * .02 - s_ + o)], [(0, 1, 2, 3)], 0, True)
            torus_e(GD(), 0, 0, .03, .115, .81, .004)
        elif tur == 'sarik':
            lathe(mat('cloth', '#1f6f5c'), 0, 0, [(.1, .03), (.1, .1), (.07, .15), (.004, .165)], 32, True, .84); c = mat('cloth', '#ece5d4')
            for i in range(9): t = i / 8; M = Matrix.Translation((0, 0, .028 + .075 * t)) @ Matrix.Rotation((-1) ** i * .16, 4, 'Y') @ Matrix.Rotation((-1) ** (i // 2) * .12, 4, 'X'); 
            for i in range(9):
                t = i / 8
                with cerceve(Matrix.Translation((0, 0, .026 + .08 * t)) @ Matrix.Rotation((-1) ** i * .15, 4, 'X') @ Matrix.Rotation(math.sin(i * 2.1) * .1, 4, 'Y')): torus_e(c, 0, 0, 0, .118 + .012 * math.sin(math.pi * min(1, t * 1.1)), .84, .0215)
            ball(mat('gem', '#2fa06a', p=.3), .147, 0, .06, .014, 3, (.6, 1, 1.3)); torus(GD(), (.145, 0, .06), .017, .004, (0, math.pi / 2), 24, 8)
        elif tur == 'silindir': c = mat('cloth', '#16181b'); ring_disc(c, .03, .165, .145, .02, 1.12); lathe(c, 0, 0, [(.112, .03), (.108, .1), (.113, .215), (.108, .222), (.004, .222)], 44, 'auto', .85); torus_e(mat('cloth', '#5a2a2a'), 0, 0, .055, .1115, .85, .014)


def torus_e(m, x, y, z, r, sq, t):
    with cerceve(Matrix.Translation((x, y, z)) @ Matrix.Diagonal((1, sq, 1, 1))): torus(m, (0, 0, 0), r, t, (0, 0), 56, 10)
def dome_e(m, x, y, z, rx, ry, h):
    with cerceve(Matrix.Translation((x, y, z)) @ Matrix.Diagonal((1, ry / rx, 1, 1))): dome(m, 0, 0, 0, rx, h)
def lathe_open(m, r, sq, z0, z1):
    n = 48; put(m, [(math.cos(a) * r, math.sin(a) * r * sq, z) for z in (z0, z1) for a in [2 * math.pi * i / n for i in range(n)]], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 0, True)
def lathe_t(m, a, b, r): tube(m, a, b, r, r * .1, 10)
def cyl_y(m, x, y, z, r, d): tube(m, (x, y, z), (x, y + d, z), r, r * .85, 24)
def ring_disc(m, z, rx, ry, kivrim=.03, kalin=1.0):
    n, k = 48, 6; v = []
    for j in range(k + 1):
        t = j / k; q = .1 + t * (rx - .1); w = .085 + t * (ry - .085)
        for i in range(n): a = 2 * math.pi * i / n; v.append((math.cos(a) * q, math.sin(a) * w, z + kivrim * t * t * (abs(math.sin(a)) ** 2 * 1.4 - .25)))
    o = [(x, y, q - .007 * kalin) for x, y, q in v]; K = len(v); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]; put(m, v + o, F + [tuple(q + K for q in f[::-1]) for f in F] + [(k * n + i, k * n + (i + 1) % n, K + k * n + (i + 1) % n, K + k * n + i) for i in range(n)], 0, True)
def visor(m, z):
    n = 16; A = [-1.05 + 2.1 * i / n for i in range(n + 1)]; v = [(math.cos(a) * .112, math.sin(a) * .098, z) for a in A] + [(math.cos(a) * (.12 + .055 * math.cos(a) ** .7), math.sin(a) * .104, z - .02 - .014 * math.cos(a)) for a in A]; o = [(x, y, q - .004) for x, y, q in v]; K = len(v); F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; put(m, v + o, F + [tuple(q + K for q in f[::-1]) for f in F] + [(n + 1 + i, n + 2 + i, K + n + 2 + i, K + n + 1 + i) for i in range(n)], 0, True)
def vis(m, z1, z0):
    n = 14; A = [-1.0 + 2.0 * i / n for i in range(n + 1)]; put(m, [(math.cos(a) * r - .003, math.sin(a) * r * .87, z) for z, r in ((z0, .138), ((z0 + z1) / 2, .1475), (z1, .1445)) for a in A], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(2) for i in range(n)], 0, True)
def star(m, c, r):
    c = Vector(c); P = [c + Vector((0, math.sin(i * math.pi / 5) * (r if i % 2 == 0 else r * .42), math.cos(i * math.pi / 5) * (r if i % 2 == 0 else r * .42))) for i in range(10)]; put(m, [tuple(p) for p in P] + [tuple(c + Vector((.006, 0, 0)))], [(i, (i + 1) % 10, 10) for i in range(10)])
def bere_mesh():
    n = 32; v, f = [], []; prof = [(.112, .025), (.15, .045), (.155, .065), (.12, .09), (.06, .098), (.005, .1)]
    for j, (r, z) in enumerate(prof):
        t = j / 5
        for i in range(n): a = 2 * math.pi * i / n; s = math.sin(a); v.append((math.cos(a) * r * (.95 if j else 1), s * r * .82 + (.035 * t if j else 0), z - (.05 * max(0, s) if 0 < j < 5 else 0) + .008 * math.sin(a * 3 + j)))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(5) for i in range(n)]; f.append(tuple(range(5 * n, 6 * n))); return [Vector(q) for q in v], f


def tuy(p, d, L, renk, uc=None):
    """Kuş tüyü: eğri sap ve yan kıllar."""
    p = Vector(p); d = Vector(d).normalized(); s = d.cross(Vector((1, .3, 0))).normalized(); b = Vector((-1, 0, -.3)); P = []; M = FR[0] or Matrix(); q = [p + d * L * t + b * L * .35 * t * t for t in [i / 24 for i in range(25)]]; path(mat('bone', '#e8dfc8'), [tuple(x) for x in q], .0016)
    for i, c in enumerate(q[3:]):
        t = i / 21; w = L * .13 * math.sin(math.pi * min(1, .12 + t * .9)) ** .7
        for k in (-1, 1):
            for j in range(9): e = c + (s * k * w + d * w * .9) * (.85 + .2 * R.random()) + Vector((R.gauss(0, .002),) * 3); P.append([tuple(M @ c), tuple(M @ (c.lerp(e, .5) + d * w * .06)), tuple(M @ e)])
    teller(np.array(P), renk, None, .0011)


# ------------------------------------------------------------ hayvanlar
def organik(m, parca, vox=.02, yumus=6, ezme=None):
    """Konik parçaları tek pürüzsüz gövdede birleştirir. parca: (a, ra, b, rb)."""
    import bmesh
    bm = bmesh.new(); vs, fs = ico(2)
    for a, ra, b, rb in parca:
        a, b = Vector(a), Vector(b)
        for i in range(9):
            t = i / 8; c = a.lerp(b, t); r = ra + (rb - ra) * t; k = [bm.verts.new(c + v * r) for v in vs]; [bm.faces.new([k[i_] for i_ in f]) for f in fs]
    me = bpy.data.meshes.new('o'); M = FR[0]; 
    for v in bm.verts: v.co = (M @ v.co) if M else v.co; v.co.y = -v.co.y
    bm.to_mesh(me); bm.free(); me.flip_normals(); o = bpy.data.objects.new('o', me); bpy.context.collection.objects.link(o); s = M.to_scale()[0] if M else 1; r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox * s; r.use_smooth_shade = True; q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = yumus; me.materials.append(m); return o


def kil(o, renk, n, boy, yon_=(-.4, 0, -1), kabar=.4, kalin=.0025, sec=None, adim=5, tohum=2):
    """Nesne yüzeyine tüy eker (nesne dünya koordinatında)."""
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh(); g = np.random.default_rng(tohum); nv = len(e.vertices); co = np.zeros(nv * 3); no = np.zeros(nv * 3); e.vertices.foreach_get('co', co); e.vertices.foreach_get('normal', no); co, no = co.reshape(-1, 3), no.reshape(-1, 3); co = co * [1, -1, 1]; no = no * [1, -1, 1]
    if FR[0]:  # yerel çerçevede çalış, sonunda dünyaya çevir
        Mi = np.array(FR[0].inverted()); co = co @ Mi[:3, :3].T + Mi[:3, 3]; no = unit_r(no @ np.array(FR[0])[:3, :3])
    if sec: k = np.array([sec(p) for p in co]); co, no = co[k], no[k]
    i = g.integers(0, len(co), n); p = co[i] + g.normal(0, .008, (n, 3)); d0 = unit_r(np.tile(np.array(yon_, float), (n, 1)) + g.normal(0, .18, (n, 3))); L = (boy(p) if callable(boy) else boy) * (.6 + .6 * g.random(n)); P = [p]
    for k in range(1, adim): t = k / (adim - 1); p = p + unit_r(no[i] * kabar * (1 - t) + d0 * (.3 + t)) * (L / (adim - 1))[:, None]; P.append(p)
    P = np.stack(P, 1)
    if FR[0]: M = np.array(FR[0]); P = P @ M[:3, :3].T + M[:3, 3]
    teller(P, renk, None, kalin)


def bacak(p, acilar, boylar, yari):
    """Eklem zinciri: açı 0 = dik aşağı, + ileri."""
    q = Vector(p); L = []
    for a, b, (r0, r1) in zip(acilar, boylar, yari): e = q + Vector((math.sin(math.radians(a)) * b, 0, -math.cos(math.radians(a)) * b)); L.append((tuple(q), r0, tuple(e), r1)); q = e
    return L, q


YURU = {0: ((8, 0), (-6, 0), (-4, 0), (6, 0)), 1: ((38, -10), (-28, -50), (-34, -14), (24, -60)), 2: ((-26, -46), (36, -8), (26, -64), (-32, -12))}


def at(renk, yele='#1c1512', kare=0, ortu=None, eyer=True, zirh=None):
    m = mat('coat', renk); f = YURU[kare % 3]; P = [((-.42, 0, 1.13), .285, (.35, 0, 1.12), .275), ((-.56, .0, 1.2), .25, (-.4, 0, 1.2), .27), ((.42, 0, 1.12), .27, (.56, 0, 1.2), .21), ((.5, 0, 1.3), .19, (.86, 0, 1.72), .115), ((.6, 0, 1.18), .16, (.82, 0, 1.6), .11), ((.86, 0, 1.76), .105, (.98, 0, 1.68), .1), ((.98, 0, 1.68), .095, (1.24, 0, 1.42), .058), ((1.24, 0, 1.42), .06, (1.27, 0, 1.38), .055)]; H = []
    for i, (x, y) in enumerate(((.42, .13), (.42, -.13), (-.52, .14), (-.52, -.14))):
        a, b = f[i]
        if i < 2: L, q = bacak((x, y, 1.02), (a, a + b, a + b * 1.25), (.4, .34, .2), ((.125, .062), (.056, .04), (.038, .034)))
        else: L, q = bacak((x, y, 1.08), (a + 14, a - 26 + b * .5, a + 2 + b), (.42, .4, .24), ((.19, .085), (.075, .044), (.04, .036)))
        P += L; H.append(q)
    organik(m, P, .017, 5); hz = min(q.z for q in H) - .045
    for q in H: lathe(mat('paint', '#2a221c'), q.x + .015, q.y, [(.058, q.z - .05), (.045, q.z + .02)], 16)
    for s in (-1, 1): lathe_t(m, (.88, s * .055, 1.82), (.89, s * .07, 1.97), .032); ball(mat('paint', '#0c0806', coat=1, rough=.05), 1.02, s * .082, 1.7, .02); ball(mat('soil', '#120c0a'), 1.27, s * .035, 1.405, .012)
    g = np.random.default_rng(3); T = []; M = FR[0] or Matrix()
    for i in range(5200):
        if i < 2600: t = g.random(); p = Vector((.44 + .44 * t, g.normal(0, .015), 1.49 + .36 * t)); d = Vector((-.35, .55 * (1 if g.random() < .8 else -1), -.9)); L = .3 * (.6 + .5 * g.random())
        elif i < 3000: p = Vector((.92, g.normal(0, .02), 1.84)); d = Vector((.7, g.normal(0, .25), -.9)); L = .17
        else: p = Vector((-.78, g.normal(0, .025), 1.27 + g.normal(0, .025))); d = Vector((-.55 - .25 * (kare > 0), g.normal(0, .1), -.8)); L = .8 * (.6 + .5 * g.random())
        q = p; K = [tuple(M @ q)]; v = Vector((-.5, 0, .5)) if i >= 3000 else Vector((0, d.y * .8, .4))
        for k in range(1, 6): v = v * .55 + d * .6 + Vector((0, 0, -.12)); q = q + v.normalized() * L / 5; K.append(tuple(M @ q))
        T.append(K)
    teller(np.array(T), yele, None, .0022)
    if eyer:
        ortu_yap(ortu or '#7a3b2a', .1 if not zirh else .34, *((-.5, .3) if not zirh else (-.74, .44))); organik(LE('#4a2c1a'), [((-.2, 0, 1.44), .075, (.14, 0, 1.44), .07), ((-.24, 0, 1.47), .07, (-.24, 0, 1.52), .05), ((.17, 0, 1.47), .04, (.2, 0, 1.53), .03)], .015, 3); b = LE('#2e1c12'); path(b, [(1.17, 0, 1.53), (1.12, .085, 1.53), (.95, .115, 1.72), (.9, .06, 1.86)], .009); path(b, [(1.17, 0, 1.53), (1.12, -.085, 1.53), (.95, -.115, 1.72), (.9, -.06, 1.86)], .009); path(b, [(1.14, .08, 1.5), (.75, .17, 1.45), (.28, .05, 1.52)], .007); path(b, [(1.14, -.08, 1.5), (.75, -.17, 1.45), (.28, -.05, 1.52)], .007); path(b, [(.12, y, 1.12 + math.sqrt(max(0, .3 ** 2 - y * y))) for y in (.05, .15, .25, .295)] + [(.12, .3, 1.1)], .008)
    return hz


def ortu_yap(renk, alt=.36, x0=-.72, x1=.42, m=None):
    c = m or mat('cloth', renk); n, k = 14, 16; v = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        for j in range(k + 1): a = (j / k - .5) * 2; y = math.sin(max(-1.57, min(1.57, a * 2.2))) * .335; z = 1.13 + math.cos(max(-1.57, min(1.57, a * 2.2))) * .33 + .05 * max(0, min(1, (-x - .1) / .35)) - max(0, abs(a * 2.2) - 1.57) * alt * 1.6; v.append((x, y + math.copysign(.02 * math.sin(x * 22) * max(0, abs(a) - .6), a), z))
    F = [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for i in range(n) for j in range(k)]; mesh(c, [Vector(q) for q in v], F, 1, .012); [path(GD(), [v[i * (k + 1) + j] for i in range(n + 1)], .008) for j in (0, k)]


def fil(mamut=False, kare=0, renk=None):
    c = renk or ('#5a3a24' if mamut else '#77716e'); m = mat('coat', c, n=5) if not mamut else mat('coat', '#3e2818'); f = YURU[kare]; P = [((-.75, 0, 1.75), .68, (.55, 0, 1.85), .7), ((-.95, 0, 1.75), .55, (-.8, 0, 1.8), .6), ((1.0, 0, 2.15), .5, (1.35, 0, 2.35), .44), ((1.35, 0, 2.5), .36, (1.4, 0, 2.6), .3), ((1.55, 0, 2.15), .3, (1.75, 0, 1.95), .24)]
    if mamut: P += [((.3, 0, 2.2), .5, (.75, 0, 2.35), .42), ((1.32, 0, 2.7), .28, (1.32, 0, 2.8), .22)]
    tr = [(1.72, 0, 2.0), (1.9, 0, 1.65), (1.95, 0, 1.25), (1.93, .02, .9), (2.0, .04, .6), (2.16, .05, .5)]; rr = (.2, .165, .13, .105, .085, .07); P += [(a, ra, b, rb) for a, ra, b, rb in zip(tr, rr, tr[1:], rr[1:])]
    H = []
    for i, (x, y) in enumerate(((.62, .36), (.62, -.36), (-.85, .36), (-.85, -.36))): a, b = f[i]; L, q = bacak((x, y, 1.45), (a * .6, a * .6 + b * .35), (.72, .6), ((.31, .23), (.215, .2))); P += L; H.append(q)
    o = organik(m, P, .035, 7); 
    for q in H: [ball(mat('bone', '#cfc4ae'), q.x + .17 * math.cos(a), q.y + .17 * math.sin(a), q.z - .11, .05, 2, (1, 1, .8)) for a in (-.7, 0, .7)]
    for s in (-1, 1):
        tk = [(1.62, s * .2, 1.95), (1.85, s * .28, 1.6), (2.2, s * .34, 1.42), (2.55, s * .3, 1.6), (2.7, s * .2, 1.95)] if mamut else [(1.62, s * .19, 1.95), (1.82, s * .24, 1.72), (2.1, s * .26, 1.68), (2.32, s * .24, 1.8)]; n = 24; Q = [bez(tk, i / n) for i in range(n + 1)]; [tube(mat('bone', '#efe6cf'), a, b, .075 * (1 - i / n * .85), .075 * (1 - (i + 1) / n * .85), 14) for i, (a, b) in enumerate(zip(Q, Q[1:]))]
        ball(mat('paint', '#0c0806', coat=1, rough=.05), 1.66, s * .3, 2.35, .035)
        if mamut: ball(m, 1.12, s * .5, 2.3, .2, 3, (.5, .25, .9))
        else: ball(m, 1.02, s * .58, 2.1, .52, 4, (.62, .12, 1), .12)
    if mamut: kil(o, '#6e4526', 26000, lambda p: .22 + .32 * np.clip(1.9 - p[:, 2], 0, 1) * (p[:, 2] > .7), (-.25, 0, -1), .35, .006, lambda p: p[2] > .35 and p[0] < 2.6); kil(o, '#7d5230', 5000, .3, (.2, 0, .3), .8, .006, lambda p: p[2] > 2.65 and p[0] > .9)
    tube(m, (-1.4, 0, 1.9), (-1.62, 0, 1.2), .05, .02); return o


def bez(P, t):
    P = [Vector(p) for p in P]
    while len(P) > 1: P = [a.lerp(b, t) for a, b in zip(P, P[1:])]
    return tuple(P[0])


def kurt(renk='#7d8085', kare=0):
    f = YURU[kare]; P = [((-.3, 0, .62), .15, (.28, 0, .62), .175), ((-.42, 0, .62), .13, (-.3, 0, .64), .14), ((.32, 0, .7), .14, (.52, 0, .84), .1), ((.52, 0, .86), .1, (.62, 0, .86), .09), ((.62, 0, .84), .06, (.82, 0, .79), .035), ((-.5, 0, .66), .06, (-.72, 0, .5), .07), ((-.72, 0, .5), .07, (-.86, 0, .38), .025)]; H = []
    for i, (x, y) in enumerate(((.26, .08), (.26, -.08), (-.36, .08), (-.36, -.08))): a, b = f[i]; L, q = bacak((x, y, .55), (a + (14 if i > 1 else 0), a + b * .8 - (22 if i > 1 else 0), a + b * .5), (.24, .2, .1), ((.085, .04), (.038, .026), (.026, .03))); P += L; H.append(q)
    m = mat('coat', renk); o = organik(m, P, .012, 4)
    for s in (-1, 1): lathe_t(m, (.53, s * .055, .92), (.52, s * .07, 1.05), .035); ball(mat('glow', '#e0b030', p=.5), .665, s * .055, .885, .011)
    ball(mat('soil', '#080808'), .85, 0, .795, .02); kil(o, renk, 15000, lambda p: .05 + .05 * (p[:, 2] > .6), (-1, 0, -.35), .45, .0022, lambda p: p[2] > .3); return o
