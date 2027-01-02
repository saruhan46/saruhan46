"""Her bina türünün kendine özgü planı: saray avlulu, ev konut öbeği, çarşı alçak ve geniş, okul kampüs, kışla talim alanlı ordugâh...
Gövdeleri imparator.py'nin duvar ve çatı takımlarından alır; tür siluetten, imparatorluk malzemeden tanınır."""
import imparator as I
from imparator import *

TERS = Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))  # x ile y'yi değiştirir: aynı yapı öbür yöne bakar
def yon(f, *a, **k):
    with cerceve(TERS): return f(*a, **k)
def tasi(x, y, f, *a, **k):
    with cerceve(Matrix.Translation((x, y, 0))): return f(*a, **k)
V = lambda: i_()['vurgu']
V2 = lambda: i_()['ikinci']
TAS = lambda: mat('ashlar', '#cdc2ab')
BEY = lambda: mat('plaster', '#efe8da')


# ------------------------------------------------------------ küçük parçalar
def cim(x, y, w, d, col='#6f9a45', z=0):
    box(mat('soil', col), x, y, z, w, d, .022, .006); blades(mat('leaf', col), x + .02, y + .02, w - .04, d - .04, int(420 * w * d), .035, .003, z + .02)
def yol_(x, y, w, d, e=3, z=0): box(mat(*(('soil', '#b0905f') if e < 2 else ('ashlar', '#cfc4ac') if e < 6 else ('concrete', '#bdbbb3') if e < 8 else ('panel', '#9aa0a8') if e < 9 else ('panel', '#6c64a0'))), x, y, z, w, d, .03, .004)
def asker(x, y, z=0, s=1.0, renk=None, tufek=True, a=.785):
    """Uzaktan görünen küçük er: gövde, baş, başlık, mızrak ya da tüfek."""
    e = E[0]; r = renk or V(); m = mat('cloth', r) if e < 7 else mat('panel', '#d8dbe0'); al = mat('cloth', '#3a3330' if e < 6 else '#4f5a3a') if e < 7 else m; t = mat('plaster', '#c99670')
    if e == 6: m = mat('cloth', '#66734a')
    for q in (-.022, .022): tube(al, (x + q * s, y - q * s, z), (x + q * s * .8, y - q * s * .8, z + .11 * s), .017 * s, seg=7)
    lathe(m, x, y, [(.045 * s, z + .09 * s), (.038 * s, z + .15 * s), (.048 * s, z + .2 * s), (.018 * s, z + .225 * s)], 12); ball(t, x, y, z + .25 * s, .028 * s, 2); b = A[0]
    if e < 3: conical(mat('metal', '#a9793a'), x, y, z + .262 * s, .032 * s, .05 * s, .02)
    elif e == 3: conical(mat('metal', '#a8adb2'), x, y, z + .258 * s, .034 * s, .065 * s, .02)
    elif e < 6: lathe(mat('cloth', {'osmanli': '#f2ecdc' if e == 4 else '#b3262b', 'cing': '#8a2018', 'britanya': '#17140f'}.get(b, '#26221e')), x, y, [(.03 * s, z + .262 * s), (.033 * s, z + (.34 if e == 4 or b == 'britanya' else .31) * s), (.01, z + (.35 if e == 4 or b == 'britanya' else .315) * s)], 12)
    else: dome(mat('paint', '#55603a') if e == 6 else mat('paint', '#e8ecef'), x, y, z + .25 * s, .035 * s)
    if tufek: c, s_ = math.cos(a), math.sin(a); tube(mat('wood', '#4a3320') if e < 7 else mat('metal', '#33393e'), (x + .05 * s, y - .03 * s, z + .05 * s), (x + .05 * s, y - .03 * s, z + (.42 if e < 5 else .32) * s), .006 * s, seg=5)
def halk(x, y, c='#8a5a3a', z=0, s=.92):
    lathe(mat('cloth', c), x, y, [(.04 * s, z), (.032 * s, z + .1 * s), (.044 * s, z + .19 * s), (.016, z + .22 * s)], 10); ball(mat('plaster', '#c99670'), x, y, z + .245 * s, .027 * s, 2); ball(mat('soil', '#2c1d14'), x - .005, y - .005, z + .257 * s, .027 * s, 2)
def kalabalik(pts): [halk(x, y, ('#a8432f', '#3f6a8a', '#d0a040', '#5f7a45', '#e0d6c0', '#6a4a6e')[i % 6]) for i, (x, y) in enumerate(pts)]
def deve(x, y, c='#b98d5a'):
    m = mat('hide', c); ball(m, x, y, .2, .085, 3, (1.5, .8, .8)); ball(m, x, y, .27, .05, 3); [tube(m, (x + a, y + b, .17), (x + a, y + b, 0), .016, .012, 7) for a in (-.08, .08) for b in (-.035, .035)]; path(m, [(x + .11, y, .2), (x + .17, y, .22), (x + .2, y, .32)], .02); ball(m, x + .225, y, .33, .028, 2, (1.5, .8, .8)); box(mat('cloth', V()), x - .06, y - .075, .17, .1, .15, .07, .01)
def cadir(x, y, w, d, h, col=None):
    """Ordu çadırı: mahyalı, iki yana gergin bez, açık ağız."""
    m = mat('cloth', col or '#e4dac2'); o = .0; X, Y_ = x + w, y + d; my = y + d / 2; k = h * .3
    put(m, [(x, y, 0), (X, y, 0), (X, y, k), (x, y, k), (X, my, h), (x, my, h), (x, Y_, 0), (X, Y_, 0), (X, Y_, k), (x, Y_, k)], [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 8, 9), (9, 8, 7, 6), (0, 3, 5, 9, 6)], 0)
    put(mat('soil', '#1c1611'), [(X - .01, y + d * .2, 0), (X - .01, Y_ - d * .2, 0), (X - .01, my, h * .86)], [(0, 1, 2)]); [put(m, [(X, a, 0), (X, a, k), (X, my, h), (X + .012, a + (my - a) * .55, 0)], [(0, 1, 2, 3)]) for a in (y, Y_)]; b = mat('cloth', V()); [put(b, [(x - .002, yy, k + .004), (X + .002, yy, k + .004), (X + .002, yy, k - .035), (x - .002, yy, k - .035)], [(0, 1, 2, 3)]) for yy in (y - .004, Y_ + .004)]
    tube(wood(), (X + .006, my, 0), (X + .006, my, h + .06), .008, seg=6); [tube(mat('straw', '#8a7448'), (q, Y_, k), (q, Y_ + .09, 0), .003, seg=4) for q in (x + .03, X - .03)]
def otag(x, y, r, h, col=None):
    """Yuvarlak komutan çadırı: dik etek, sivri tepe, renkli dilimler."""
    k0 = col or V(); ton = lambda q: '#' + ''.join('%02x' % max(0, min(255, int(int(k0[j:j + 2], 16) * q))) for j in (1, 3, 5)); a, b = mat('cloth', ton(.82)), mat('cloth', ton(.97)); al = mat('cloth', '#d9b25a'); n = 16; H = h * .45
    for i in range(n):
        p, q = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; P = lambda t, rr, z: (x + math.cos(t) * rr, y + math.sin(t) * rr, z); put(a if i % 2 else b, [P(p, r, 0), P(q, r, 0), P(q, r, H), P(p, r, H)], [(0, 1, 2, 3)]); put(a if i % 2 else b, [P(p, r * 1.07, H - .02), P(q, r * 1.07, H - .02), P(q, r * .4, H + (h - H) * .5), P(p, r * .4, H + (h - H) * .5), (x, y, h)], [(0, 1, 2, 3), (3, 2, 4)]); put(al, [P(p, r * 1.075, H - .015), P(q, r * 1.075, H - .015), P((p + q) / 2, r * 1.075, H - .09)], [(0, 1, 2)]); put(al, [P(p, r * .42, H + (h - H) * .48), P(q, r * .42, H + (h - H) * .48), P(q, r * .36, H + (h - H) * .56), P(p, r * .36, H + (h - H) * .56)], [(0, 1, 2, 3)]); put(al, [P(p, r * 1.006, .0), P(q, r * 1.006, .0), P(q, r * 1.006, .035), P(p, r * 1.006, .035)], [(0, 1, 2, 3)])
    lathe(ALTIN(), x, y, [(.02, h - .01), (.028, h + .03), (.003, h + .11)], 10); c = math.pi / 4; obox(mat('soil', '#1c1611'), (x + math.cos(c) * r, y + math.sin(c) * r, H * .42), (.02, r * .5, H * .84), (0, 0, 45), 0)
def fiskiye(x, y, r, e=4):
    m = TAS() if e < 7 else mat('panel', '#dfe2e6'); w = mat('water', '#2f7f96'); lathe(m, x, y, [(r, 0), (r, .09), (r * .88, .09), (r * .88, .05)], 36, 'auto'); cyl(w, x, y, 0, r * .88, .062); lathe(m, x, y, [(.03, .05), (.022, .2), (r * .42, .25), (r * .44, .27), (.02, .265)], 24); cyl(w, x, y, .262, r * .38, .008); s = mat('clear', '#dff3ff', a=.55)
    for i in range(10): a = i * .628; path(s, [(x + math.cos(a) * r * t * .78, y + math.sin(a) * r * t * .78, .27 + .5 * t - .78 * t * t) for t in [q / 6 for q in range(7)]], .006)
    tube(s, (x, y, .26), (x, y, .4), .012, .004, 8)
def havuz(x, y, w, d, m=None): m = m or TAS(); box(mat('water', '#2f7f96'), x + .03, y + .03, .03, w - .06, d - .06, .03, 0); [box(m, *q, .005) for q in ((x, y, 0, w, .04, .08), (x, y + d - .04, 0, w, .04, .08), (x, y, 0, .04, d, .08), (x + w - .04, y, 0, .04, d, .08))]
def bank(x, y, yx=False): m = mat('planks', '#8a5c38'); box(m, x, y, .06, *((.05, .2) if yx else (.2, .05)), .015, .002); [box(mat('metal', '#33363a'), x + (0.01 if yx else q), y + (q if yx else .01), 0, .02, .02, .06, 0) for q in (.02, .16)]
def masa(x, y, c=None, semsiye=True):
    cyl(mat('planks', '#9a6a40'), x, y, .11, .07, .012); tube(wood(), (x, y, 0), (x, y, .11), .01); [cyl(mat('planks', '#7a4f30'), x + math.cos(a) * .115, y + math.sin(a) * .115, 0, .028, .065) for a in (.4, 2, 3.6, 5.2)]
    if semsiye:
        tube(wood('#e0d8c8'), (x, y, .11), (x, y, .36), .006); n = 8; a_, b_ = mat('cloth', c or V()), mat('cloth', '#efe8d8')
        for i in range(n): p, q = i * .7854, (i + 1) * .7854; put(a_ if i % 2 else b_, [(x + math.cos(p) * .16, y + math.sin(p) * .16, .29), (x + math.cos(q) * .16, y + math.sin(q) * .16, .29), (x, y, .37)], [(0, 1, 2)])
def heykel(x, y, h=.3): t = TAS(); m = mat('metal', '#5f7a68', metal=.5); box(t, x - .08, y - .08, 0, .16, .16, .15, .005); box(t, x - .095, y - .095, .15, .19, .19, .02, .004); lathe(m, x, y, [(.045, .17), (.03, .17 + h * .45), (.045, .17 + h * .7), (.015, .17 + h * .8)], 14); ball(m, x, y, .17 + h * .9, .028, 2); tube(m, (x, y, .17 + h * .68), (x + .07, y + .07, .17 + h * .85), .012)
def fener(x, y, h=.5): tube(mat('paint', '#8a2018'), (x, y, 0), (x, y, h), .012); tube(mat('paint', '#8a2018'), (x, y, h), (x + .08, y + .08, h), .008); ball(mat('glow', '#ff4a2a', p=1.6), x + .08, y + .08, h - .06, .035, 3, (1, 1, 1.15))
def levha(sd, x, y, z, w, h, c, p=2.2):
    """Dükkân levhası / ışıklı pano. sd yüzüne paralel."""
    k = mat('metal', '#23272b'); g = mat('glow', c, p=p) if E[0] > 5 else mat('paint', c)
    if sd == 'y': box(k, x, y, z, w, .02, h, .002); box(g, x + .012, y + .018, z + .012, w - .024, .006, h - .024, 0)
    else: box(k, x, y, z, .02, w, h, .002); box(g, x + .018, y + .012, z + .012, .006, w - .024, h - .024, 0)
def burc(x, y, r, h, m, kon=True, e=3):
    lathe(m, x, y, [(r * 1.08, 0), (r, .1), (r, h), (r * 1.14, h + .05), (r * 1.14, h + .1)], 28, 'auto'); [obox(m, (x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 1.05, h + .13), (.05, r * .36, .08), (0, 0, math.degrees(a)), .004) for a in [i * .7854 for i in range(8)]]; obox(mat('soil', '#1c1611'), (x + r * .72, y + r * .72, h * .6), (.02, .035, .13), (0, 0, 45), 0)
    if kon: conical(mat('metal', '#77878e', metal=.4) if A[0] == 'osmanli' else mat('slate', '#4a5566') if A[0] in ('britanya', 'ispanyol') else mat('planks', '#6b4a30'), x, y, h + .1, r * 1.02, r * 2.5, .05); ball(ALTIN(), x, y, h + .1 + r * 2.55, .016, 2)
def mazgal(x, y, z, w, d, m, s=.07):
    for i in range(int(w / (s * 2)) + 1): q = x + i * s * 2; q + s <= x + w + .02 and (box(m, q, y + d - .05, z, s, .05, s * 1.1, .004), box(m, q, y, z, s, .05, s * 1.1, .004))
    for i in range(int(d / (s * 2)) + 1): q = y + i * s * 2; q + s <= y + d + .02 and (box(m, x + w - .05, q, z, .05, s, s * 1.1, .004), box(m, x, q, z, .05, s, s * 1.1, .004))


def cati(x, y, z, w, d, h=None, renk=None, ov=.06):
    """İmparatorluğa göre çatı örtüsü; uzun yapılar için."""
    a, e = A[0], E[0]; h = h or min(w, d) * .34; c = renk or i_()['cati']; yatay = w >= d
    if a == 'cing': sacak(x, y, z, w, d, h * 1.05, renk or {1: '#8a7a62', 2: '#7d8478', 4: '#4f8f5c', 5: '#6b6f6a'}.get(e, c), .11, .11)
    elif a == 'britanya': (gable if yatay else lambda *q: yon(gable, q[0], q[2], q[1], q[3], q[5], q[4], *q[6:]))(mat('thatch', '#a5894a') if e < 3 else mat('slate', c), x, y, z, w, d, h * 1.5, duvar(e), BEY() if e > 2 else wood(), .06, .05, .055, 'flat')
    elif a == 'rus' and e <= 3: (gable if yatay else lambda *q: yon(gable, q[0], q[2], q[1], q[3], q[5], q[4], *q[6:]))(mat('planks', '#6b4a30'), x, y, z, w, d, h * 1.5, mat('vplanks', '#8a6340'), mat('paint', '#f2ece0'), .08, .07, .08, 'flat')
    elif a == 'rus': hip(mat('metal', renk or '#4f7f5c', metal=.3, rust=.1), x, y, z, w, d, h, ov, .09, .2, 'flat')
    elif a == 'mogol': box(mat('paint', '#c9682a'), x - .03, y - .03, z, w + .06, d + .06, .035, .004); hip(mat('planks', '#8a5c38') if e < 4 else mat('tile', renk or '#2f8f9a'), x, y, z + .035, w, d, h * .8, .1)
    elif a == 'osmanli' and e == 1: [tube(wood(), (x + w * i / 7, y + d - .02, z - .05), (x + w * i / 7, y + d + .07, z - .05), .014) for i in range(8)]; box(mat('mud', '#b08a5c'), x - .01, y - .01, z, w + .02, d + .02, .05, .012)
    elif a == 'ispanyol' and e == 1: box(mat('straw', '#a98b50'), x - .03, y - .03, z, w + .06, d + .06, .05, .012)
    else: hip(mat('tile', c), x, y, z, w, d, h, ov)
    return z + h


def uzun(x, y, w, d, h, kat=1, e=None, z=0, kapi=None, renk=None, duv=None, kemer=None, cat=True, cer=None, hh=None):
    """Kurum binası: düzgün pencere dizileri, silmeler, imparatorluğun çatısı. kapi: kapı yüzü."""
    e = e or E[0]; m = duv or duvar(e); t = cer or (mat('plaster' if e < 6 else 'concrete', '#efe6d4') if A[0] not in ('mogol', 'cing') else mat('wood', i_()['cerceve'])); g = cam(e); H = h / kat; arc = A[0] in ('osmanli', 'ispanyol') if kemer is None else kemer
    if A[0] == 'mogol' and e < 4 and not duv: m = mat('planks', '#9a6a42')
    box(m, x, y, z, w, d, h, .005); box(TAS(), x - .012, y - .012, z, w + .024, d + .024, .05, .004); [box(t, x - .012, y - .012, z + H * i - .012, w + .024, d + .024, .022, .002) for i in range(1, kat)]
    windows(x, y, z, w, d, h, max(2, 1 / .2), kat, .085, H * .44, t, g, (lambda sd, i, j, n: kapi and sd == kapi and i == n // 2 and j == 0), arch=arc and e < 7, bars=1)
    if kapi: L = w if kapi == 'y' else d; n = max(1, round(5 * L)); u = L * (n // 2 + .5) / n; door(x, y, w, d, u - .075, .15, min(.26, H * .7), mat('vplanks', i_()['ahsap']), t, z, kapi)
    if A[0] == 'cing' and e < 6:
        rd = mat('paint', '#a8281e', coat=.3)
        for sd, L in (('y', w), ('x', d)): n = max(2, round(L / .27)); [tube(rd, *(((x + L * i / n, y + d + .05, z), (x + L * i / n, y + d + .05, z + h)) if sd == 'y' else ((x + w + .05, y + L * i / n, z), (x + w + .05, y + L * i / n, z + h))), .016, seg=10) for i in range(n + 1)]
    box(t, x - .025, y - .025, z + h - .025, w + .05, d + .05, .035, .004)
    return cati(x, y, z + h + .01, w, d, hh, renk) if cat else z + h + .01


def alinlik(x, y, w, h, n=6, z=0, m=None, der=.16):
    """Sütunlu, üçgen alınlıklı giriş; +y yüzüne bakar, y duvarın önü."""
    m = m or TAS(); [box(m, x - .04 - i * .03, y, z, w + .08 + i * .06, der + .05 + (2 - i) * .0 + i * .04, .05 - i * .016, .003) for i in range(3)]; [column(x + .03 + (w - .06) * i / (n - 1), y + der, z + .05, h - .05, .026, m) for i in range(n)]; box(m, x - .02, y, z + h, w + .04, der + .05, .06, .004)
    k = h + .06 + z; put(m, [(x - .04, y + der + .07, k), (x + w + .04, y + der + .07, k), (x + w / 2, y + der + .07, k + w * .22), (x - .04, y, k), (x + w + .04, y, k), (x + w / 2, y, k + w * .22)], [(0, 1, 2), (3, 4, 5), (0, 2, 5, 3), (1, 2, 5, 4), (0, 1, 4, 3)], .003); return k + w * .22


def saatkule(x, y, r, h, e, m=None):
    m = m or duvar(e); t = BEY(); box(m, x - r, y - r, 0, 2 * r, 2 * r, h, .005); [box(t, x - r - .015, y - r - .015, q, 2 * r + .03, 2 * r + .03, .028, .003) for q in (h * .35, h * .68, h - .02)]; windows(x - r, y - r, 0, 2 * r, 2 * r, h * .68, 1 / (2 * r), 2, r * .5, h * .16, t, cam(e), arch=True); saat(x, y, r, h * .84, r * .72); cati(x - r, y - r, h + .01, 2 * r, 2 * r, r * 1.6)
    tube(ALTIN(), (x, y, h + r), (x, y, h + r * 2.4), .006)


# ------------------------------------------------------------ SARAY / merkez
def lale(x, y, z, r, e=7):
    """Osmanlı'nın ileri çağ tacı: cam lale."""
    c = mat('glass', '#5a1a22' if e < 9 else '#3a1246', sky='#e08a80', lit=.1, glow='#ffc88a', power=.8, cell=.03); k = mat('paint', '#ece6de', coat=.8)
    lathe(c, x, y, [(r * .5, z), (r * .86, z + r * .4), (r * .9, z + r * .85), (r * .62, z + r * 1.35), (r * .3, z + r * 1.6)], 36)
    for i in range(6): a = i * 1.0472; path(k, [(x + math.cos(a) * q * r, y + math.sin(a) * q * r, z + t * r) for q, t in ((.52, 0), (.9, .42), (.95, .88), (.72, 1.38), (.52, 1.8), (.56, 2.05))], .018 * (.6 + r))
    return z + r * 1.9
_tac = I.tac
def tac_y(x, y, z, r, e=4): return lale(x, y, z, r, e) if A[0] == 'osmanli' and e >= 7 else _tac(x, y, z, r, e)
I.tac = tac_y
TACLI = [False]
_smart, _pod, _spire = I.smart_i, I.pod_i, I.spire_i
I.smart_i = lambda x, y, w, d, h, z=0, glow=None, green=True, floors=None: _smart(x, y, w, d, h, z, glow, green, floors) if TACLI[0] else smart_0(x, y, w, d, h, z, i_()['isik'], green, floors)
I.pod_i = lambda x, y, r, h, z=0, glass=None, stripe=None, lit=True: _pod(x, y, r, h, z, glass, stripe, lit) if TACLI[0] else pod_0(x, y, r, h, z, *B8[A[0]], lit)
I.spire_i = lambda x, y, r, h, glow='', z=0, ring=True: _spire(x, y, r, h, glow, z, ring) if TACLI[0] else spire_0(x, y, r, h, i_()['isik'], z, ring)


def merkez_m(e):
    a, n = A[0], 3; TACLI[0] = True
    if e > 6: return BINA['merkez'](e)
    if a == 'osmanli' or (a == 'rus' and e > 2) or (a == 'ispanyol' and e > 2) or e == 6: yard(e, n)
    else: return merkez_i(e)
    if e == 6:  # çağdaş hükûmet sarayı: geniş sütunlu cephe, bayraklar, tören alanı
        m, t = mat('ashlar', {'osmanli': '#d8c6a4', 'britanya': '#cfc8b8', 'mogol': '#e6dcc4', 'cing': '#d9ccb4', 'rus': '#e0d3b0', 'ispanyol': '#e8dcc2'}[a]), BEY(); box(m, .25, .25, .03, 2.5, .95, .85, .006); windows(.25, .25, .1, 2.5, .95, .75, 4.4, 2, .09, .24, t, cam(6)); box(t, .2, .2, .88, 2.6, 1.05, .06, .005); box(m, .25, 1.2, .03, .8, .95, .6, .006); windows(.25, 1.2, .08, .8, .95, .52, 4, 2, .09, .17, t, cam(6)); box(t, .22, 1.2, .63, .86, .98, .05, .005)
        box(m, 1.15, .3, .9, 1.1, .7, .35, .006); [column(1.2 + i * .15, 1.38, .1, .74, .035, t) for i in range(10)]; box(t, 1.12, 1.2, .84, 1.5, .28, .09, .005); [box(TAS(), 1.1 - i * .03, 1.2, .03, 1.55 + i * .06, .3 + i * .07, .09 - i * .022, .003) for i in range(4)]; bayrak(1.72, .6, 1.25, .8, 1.3); E[0] = 6
        if a in ('cing',): sacak(1.15, .3, 1.25, 1.1, .7, .3, '#b8862a', .14, .12)
        elif a == 'rus': [box(m, 1.42 + q, .42 + q * .6, 1.25 + q * 1.7, .56 - 2 * q, .46 - q * 1.2, .24, .004) for q in (0, .08, .15)]; lathe(ALTIN(), 1.7, .65, [(.05, 1.72), (.004, 2.15)], 8)
        elif a == 'mogol': ger(1.7, .65, .33, .4, 1.25, 3, False)
        elif a == 'britanya': lathe(t, 1.7, .65, [(.3, 1.25), (.3, 1.45)], 28); dome(mat('metal', '#5f9484', metal=.4), 1.7, .65, 1.45, .29, .26)
        elif a == 'ispanyol': cati(1.15, .3, 1.25, 1.1, .7, .2)
        havuz(1.35, 1.95, 1.0, .5); cim(.3, 2.3, .8, .5); [tree(p, q, .03, .5, '#4c7c34', 'conifer') for p, q in ((.4, 2.55), (.95, 2.6))]; [bayrak(2.72, 1.5 + i * .3, .03, .8, .6) for i in range(4)]; car(1.5, 2.55, '#22262c'); car(1.85, 2.55, '#22262c'); TACLI[0] = False; return
    if a == 'osmanli': osmanli_saray(e)
    elif a == 'rus': rus_saray(e)
    else: ispanyol_saray(e)
    TACLI[0] = False


def kursunlu(x, y, z, w, d, h):
    """Topkapı köşkleri: geniş saçaklı alçak kurşun çatı."""
    hip(mat('metal', '#8d9aa2', rust=.04, metal=.35), x, y, z, w, d, h, .13, .1, .3, 'flat'); box(mat('wood', '#8a5a34'), x - .11, y - .11, z - .035, w + .22, d + .22, .022, .003); ball(ALTIN(), x + w / 2, y + d / 2, z + h + .03, .022, 2)


def osmanli_saray(e):
    n = 3; s, t = mat('ashlar', '#cdbb98' if e < 4 else '#d9cbaa'), BEY()
    if e == 1:  # beyin otağı ve ahşap konak
        otag(1.15, 1.1, .78, 1.55); otag(2.35, .6, .36, .8, V2()); otag(.55, 2.3, .36, .8, V2()); [tus(1.95, 1.45 + i * .3, .03, .95) for i in range(3)]; fire(2.3, 2.35, .03, .9); [asker(1.75 - i * .4, 2.1 + i * .02, .03) for i in range(2)]; rack(1.1, 2.6); bayrak(2.75, 1.5, .03, 1.1); return
    if e == 2:  # uç kalesi: taş surlar, kare burçlar, içeride ahşap konak
        w = mat('block', '#b0a48e'); [box(w, *q, .55, .008) for q in ((.25, .25, .03, 2.5, .16), (.25, .25, .03, .16, 2.5), (.25, 2.55, .03, .95, .16), (1.8, 2.55, .03, .95, .16), (2.55, .25, .03, .16, 2.4))]; mazgal(.25, .25, .58, 2.48, 2.46, w); govde(.75, .7, 1.3, 1.05, .85)
        for p, q in ((.33, .33), (2.63, .33), (.33, 2.63), (2.63, 2.63)): box(w, p - .2, q - .2, 0, .4, .4, .85, .008); mazgal(p - .2, q - .2, .85, .4, .4, w, .06)
        for p in (1.15, 1.85): burc(p, 2.63, .17, .75, w, True)
        box(mat('soil', '#1c1611'), 1.32, 2.6, .03, .36, .1, .4, 0); box(w, 1.28, 2.55, .45, .44, .17, .25, .005); bayrak(1.5, 2.62, .7, .7); return
    if e in (3, 4):  # avlulu saray: iki külahlı kapı, adalet kulesi, revaklı daireler, köşkler
        w = s; [box(w, *q, .42, .006) for q in ((.18, 2.58, .03, .95, .12), (1.87, 2.58, .03, .95, .12), (2.68, 1.6, .03, .12, 1.0))]; mazgal(.18, 2.58, .45, .95, .12, w, .05); mazgal(1.87, 2.58, .45, .95, .12, w, .05)
        box(w, 1.18, 2.5, .03, .64, .24, .62, .006); mazgal(1.18, 2.5, .65, .64, .24, w, .05); lathe(mat('soil', '#1c1611'), 1.5, 2.74, [(.001, .03)], 4); fbox(mat('soil', '#20160f'), 'y', 1.18, 2.5, .64, .24, .2, .03, .24, .36, .004, .01, 0); fbox(mat('paint', '#1f6f5c'), 'y', 1.18, 2.5, .64, .24, .2, .42, .24, .06, .008, .01, 0); [burc(p, 2.62, .15, .78, w, True) for p in (1.1, 1.9)]
        uz = [(.25, .25, 1.55, .6), (.25, .95, .6, 1.25), (2.05, .3, .65, 1.0)]
        for x, y, W, D in uz: box(BEY() if e == 4 else w, x, y, .03, W, D, .5, .005); windows(x, y, .06, W, D, .44, 4, 1, .09, .2, t, cam(e), arch=True); kursunlu(x, y, .56, W, D, .26)
        revak(.9, .3, .03, .9, .55, .3, t, 5, .18); box(mat('metal', '#8d9aa2', metal=.35), .88, .85, .44, .95, .22, .02, .003); cim(1.0, 1.25, 1.55, 1.15); yol_(1.42, 1.2, .18, 1.35, 3); tree(1.15, 1.5, .03, .6, '#35602c', 'conifer'); (tree(2.3, 1.55, .03, .65, '#4f7434') if e == 3 else None); tree(1.2, 2.1, .03, .5, '#35602c', 'conifer'); fiskiye(2.1, 2.05, .2)
        if e == 4: lathe(mat('plaster', '#e9f0ee'), 2.15, 1.5, [(.26, .03), (.26, .42)], 8, False); lathe(mat('tilewall', '#1f7f94', s=.4), 2.15, 1.5, [(.264, .24), (.264, .4)], 8, False); conical(mat('metal', '#8d9aa2', metal=.35), 2.15, 1.5, .42, .36, .3, .06); ball(ALTIN(), 2.15, 1.5, .75, .025, 2)
        # adalet kulesi: kare gövde, pencereli üst kat, sivri külah
        k = 1.1 if e == 3 else 1.25; box(w, .9, .28, .5, .46, .46, k - .5, .006); box(t, .87, .25, k, .52, .52, .04, .003); box(t, .93, .31, k + .04, .4, .4, .3, .003); windows(.93, .31, k + .04, .4, .4, .3, 5, 1, .09, .22, t, cam(e), arch=True); box(t, .87, .25, k + .34, .52, .52, .03, .003); hip(mat('metal', '#7c8b93', metal=.4), .9, .28, k + .37, .46, .46, .36, .07, .06, .1, 'flat'); lathe(ALTIN(), 1.13, .51, [(.016, k + .72), (.003, k + .84)], 8)
        [asker(p, 2.88, .03) for p in (1.28, 1.72)]; bayrak(.3, 2.86, .03, 1.0, .8); bayrak(2.72, 2.86, .03, 1.0, .8); return
    # 5: kıyı sarayı — beyaz mermer, uzun cephe, orta çıkma, süslü saltanat kapısı, rıhtım
    m, c = mat('plaster', '#f1ece0'), mat('ashlar', '#e6dfcf')
    for x, y, W, D, h in ((.2, .35, 2.6, .65, .72), (.95, .3, 1.1, .95, .98)): box(m, x, y, .03, W, D, h, .005); [box(c, x - .02, y - .02, .03 + h * q, W + .04, D + .04, .03, .003) for q in (.48, .96)]; windows(x, y, .05, W, D, h, 5, 2, .08, h * .28, c, cam(5), arch=True); hip(mat('metal', '#8d9aa2', metal=.3), x, y, .05 + h, W, D, .14, .0, .1, .3, 'flat'); [box(c, q, y + D, .03, .035, .02, h, .002) for q in [x + W * i / (5 * W // 1) for i in range(int(5 * W) + 1)]]
    alinlik(1.1, 1.25, .8, .62, 6, .03, c, .2); havuz(.35, 2.3, 2.3, .5, c); cim(.25, 1.25, .7, .9); cim(2.05, 1.25, .7, .9); [tree(p, q, .03, .45, '#3f6f33', 'conifer') for p, q in ((.4, 1.5), (.75, 1.95), (2.25, 1.95), (2.6, 1.5))]
    box(c, 1.22, 1.95, .03, .14, .14, .5, .004); box(c, 1.64, 1.95, .03, .14, .14, .5, .004); box(c, 1.2, 1.93, .53, .6, .18, .1, .005); [lathe(c, p, 2.02, [(.05, .63), (.07, .7), (.02, .8)], 14) for p in (1.29, 1.71)]; lathe(ALTIN(), 1.5, 2.02, [(.06, .63), (.1, .7), (.01, .8)], 14); [lamp(p, 2.22, 5) for p in (.3, 1.05, 1.95, 2.7)]; bayrak(1.5, .7, 1.05, .8, 1.1)


def rus_saray(e):
    br = mat('brick', '#a5402f'); t = BEY()
    def spas(x, y, r, h):
        box(br, x - r, y - r, 0, 2 * r, 2 * r, h, .005); [box(t, x - r - .015, y - r - .015, q, 2 * r + .03, 2 * r + .03, .03, .003) for q in (h * .5, h - .02)]; mazgal(x - r, y - r, h, 2 * r, 2 * r, t, .05); q = r * .7; box(br, x - q, y - q, h, 2 * q, 2 * q, h * .28, .004); e > 3 and saat(x, y, q, h * 1.15, q * .7); hip(mat('tile', '#2f6a4a'), x - q, y - q, h * 1.28, 2 * q, 2 * q, r * 3.2, .03, .04, .05); lathe(ALTIN(), x, y, [(.02, h * 1.28 + r * 3.1), (.003, h * 1.28 + r * 3.1 + .2)], 8); fbox(mat('soil', '#20160f'), 'y', x - r, y - r, 2 * r, 2 * r, r * .6, .03, r * .8, h * .26, .004, .01, 0)
    if e < 5:  # kremlin: kırmızı tuğla surlar, çadır külahlı kuleler, içeride boyalı ahşap-taş terem
        [box(br, *q, .5, .005) for q in ((.2, 2.6, .03, 2.6, .12), (2.68, .3, .03, .12, 2.4))]
        for i in range(17): box(br, .25 + i * .15, 2.6, .53, .08, .1, .09, .003)
        for i in range(15): box(br, 2.69, .4 + i * .15, .53, .1, .08, .09, .003)
        spas(1.5, 2.62, .24, .95 + .1 * (e - 3)); spas(2.68, .35, .17, .8); spas(.32, 2.62, .17, .8); spas(2.68, 2.62, .17, .7)
        for x, y, W, D, h, c in ((.3, .3, 1.5, .8, .95, '#e7d9b8'), (.3, 1.1, .75, .9, .65, '#c98f5a'), (1.8, .45, .6, .75, .6, '#c98f5a')): box(mat('plaster' if e > 3 else 'wood', c if e > 3 else '#8a6340'), x, y, .03, W, D, h, .005); oyma(x, y, .03, W, D, e, 3, 2 if h > .7 else 1, h, .1); hip(mat('tile', ('#3f7f5c', '#b5603c', '#c98f2a')[int(x * 3) % 3]), x, y, .04 + h, W, D, min(W, D) * .75, .07)
        box(t, 1.15, 1.1, .03, .35, .5, .35, .005); gable(mat('tile', '#3f7f5c'), 1.15, 1.1, .38, .35, .5, .2, t, t, .05); tree(1.9, 1.7, .03, .7, '#3f6340', 'conifer'); tree(2.3, 2.1, .03, .6, '#3f6340', 'conifer'); tree(.55, 2.3, .03, .6, '#3f6340', 'conifer'); bayrak(1.05, .7, 1.5, .7, 1.0); return
    m = mat('plaster', '#4f9a82')  # kışlık saray: yeşil-beyaz uzun cephe, çift sıra sütun, heykelli korkuluk
    for x, y, W, D, h in ((.2, .25, 2.6, .8, .95), (.2, 1.0, .75, 1.0, .95)): box(m, x, y, .03, W, D, h, .005); windows(x, y, .05, W, D, h, 4.4, 3, .08, .17, t, cam(5), arch=True); [box(t, x - .02, y - .02, .03 + h * q, W + .04, D + .04, .035, .003) for q in (.34, .97)]; hip(mat('metal', '#5f8f76', metal=.3), x, y, h + .05, W, D, .18, .0, .1, .3, 'flat')
    [column(1.0 + i * .2, 1.09, .36, .6, .03, t) for i in range(10)]; [column(.98, 1.15 + i * .2, .36, .6, .03, t) for i in range(5)]; [lathe(mat('metal', '#a9793a'), 1.0 + i * .2, 1.07, [(.025, 1.0), (.02, 1.1), (.012, 1.15)], 8) for i in range(10)]; alinlik(1.45, 1.05, .7, .62, 6, .03, t)
    lathe(mat('ashlar', '#a5543f'), 2.0, 2.15, [(.12, .2), (.055, .3), (.05, 1.25), (.08, 1.28)], 24); box(TAS(), 1.86, 2.01, .03, .28, .28, .2, .005); ball(ALTIN(), 2.0, 2.15, 1.36, .05, 3); cim(.3, 2.2, .9, .6); [lamp(p, 2.75, 5) for p in (1.3, 2.0, 2.7)]; tree(.5, 2.5, .03, .6, '#3f6340', 'conifer'); tree(.95, 2.5, .03, .6, '#3f6340', 'conifer'); bayrak(1.8, .65, 1.15, .8, 1.1); [asker(1.5 + i * .18, 1.62, .03, 1) for i in range(5)]


def ispanyol_saray(e):
    m, t = duvar(e), mat('plaster', '#d9a860')
    if e == 3:  # alkazar: kayalık üstünde sivri külahlı burçlar, kalın ana kule
        s = mat('ashlar', '#d0b88a'); box(s, .25, .25, .03, 1.9, 1.5, .75, .008); windows(.25, .25, .2, 1.9, 1.5, .5, 2.4, 1, .09, .2, t, cam(3), arch=True); mazgal(.25, .25, .78, 1.9, 1.5, s); box(s, .5, .4, .7, .7, .7, .95, .006); windows(.5, .4, .9, .7, .7, .6, 2.6, 2, .08, .14, t, cam(3), arch=True); mazgal(.5, .4, 1.65, .7, .7, s); [burc(.5 + p * .7, .4 + q * .7, .1, 1.7, s) for p, q in ((0, 1), (1, 0), (1, 1))]; [burc(p, q, .19, .85, s) for p, q in ((.28, 1.75), (2.15, 1.75), (2.15, .3))]; fbox(mat('soil', '#20160f'), 'y', .25, .25, 1.9, 1.5, .8, .03, .3, .4, .004, .01, 0)
        [box(s, *q, .3, .006) for q in ((.25, 2.6, .03, 2.5, .1), (2.65, .6, .03, .1, 2.0))]; yol_(1.08, 1.8, .24, .8, 3); cim(.35, 1.95, .7, .6); [tree(p, q, .03, .6, '#6f8f3c', 'palm') for p, q in ((.6, 2.3), (2.45, 2.3))]; bayrak(.85, .75, 1.7, .7, 1.0); [asker(p, 2.1, .03) for p in (1.0, 1.42)]; return
    # Rönesans ve sonrası: revaklı avlu çevresinde kiremitli uzun kanatlar, köşe kuleleri
    for x, y, W, D, h in ((.25, .25, 2.4, .6, .85), (.25, .85, .6, 1.4, .85)): uzun(x, y, W, D, h, 2, e, .03, None, None, mat('plaster', '#f0e4c8' if e == 4 else '#e8c9a0'), None, True, t, .2)
    revak(.9, .3, .03, 1.7, .55, .3, t, 7, .18); box(t, .88, .85, .43, 1.75, .22, .03, .003)
    for p, q in ((.35, .35), (2.6, .35), (.35, 2.25)): box(mat('plaster', '#f0e4c8'), p - .2, q - .2, 0, .4, .4, 1.15, .005); windows(p - .2, q - .2, .05, .4, .4, 1.05, 2.5, 3, .1, .17, t, cam(e), arch=True); box(t, p - .22, q - .22, 1.15, .44, .44, .04, .004); hip(mat('slate', '#4a5566'), p - .2, q - .2, 1.19, .4, .4, .5, .03, .05, .05, 'flat'); ball(ALTIN(), p, q, 1.72, .022, 2)
    fiskiye(1.75, 1.75, .28); [cim(*q) for q in ((1.05, 1.2, .5, .4), (1.95, 1.2, .6, .4), (1.05, 2.1, .5, .5), (1.95, 2.1, .6, .5))]; [tree(p, q, .03, .5, '#5f8a3a', 'oak', '#e08a2a') for p, q in ((1.3, 1.4), (2.25, 1.4), (1.3, 2.35), (2.25, 2.35))]; bayrak(1.5, .5, 1.1, .8, 1.0); [asker(p, 2.75, .03) for p in (1.6, 1.95)]; [lamp(p, 2.8, e) for p in (.9, 2.6)]


# ------------------------------------------------------------ EV: küçük ölçekli konut öbeği, bahçe
def cit_(x, y, w, d, c='#8a6440'):
    m = wood(c); n = int(w / .07); [tube(m, (x + w * i / n, y + d, 0), (x + w * i / n, y + d, .1), .006, seg=5) for i in range(n + 1)]; tube(m, (x, y + d, .07), (x + w, y + d, .07), .005, seg=5); n = int(d / .07); [tube(m, (x + w, y + d * i / n, 0), (x + w, y + d * i / n, .1), .006, seg=5) for i in range(n + 1)]; tube(m, (x + w, y, .07), (x + w, y + d, .07), .005, seg=5)
def camasir(x, y, L): tube(mat('straw', '#b9a06a'), (x, y, .3), (x + L, y, .3), .003); [tube(wood(), (q, y, 0), (q, y, .31), .008) for q in (x, x + L)]; [put(mat('cloth', c), [(x + .05 + i * .11, y, .3), (x + .14 + i * .11, y, .3), (x + .14 + i * .11, y + .01, .19), (x + .05 + i * .11, y + .01, .19)], [(0, 1, 2, 3)]) for i, c in enumerate(('#e2d8c2', V(), '#8aa0a8', '#e2d8c2')[:int(L / .11)])]


def daire(x, y, w, d, kat, renk, e=6, cat=True):
    """Apartman: her katta balkon, çamaşırlık, farklı perde; konut olduğu balkonlardan okunur."""
    H = .2; m = mat('plaster', renk); h = kat * H + .04; box(m, x, y, 0, w, d, h, .005); wh = mat('paint', '#f0ece4'); g = cam(6); ra = mat('metal', '#5b6266')
    for k in range(kat):
        z = .05 + k * H
        for sd, L in (('y', w), ('x', d)):
            n = max(2, round(L / .2))
            for i in range(n):
                u = L * (i + .5) / n
                if (i + k * 0) % 2 == 0 and k > 0:
                    window(sd, x, y, w, d, u - .05, z, .1, .145, wh, g, None, 1); fbox(wh, sd, x, y, w, d, u - .085, z - .012, .17, .014, .085, .09, .001); [fbox(ra, sd, x, y, w, d, u - .085 + .17 * q / 6 - .002, z, .004, .065, .083, .004, 0) for q in range(7)]; fbox(ra, sd, x, y, w, d, u - .085, z + .065, .17, .005, .086, .006, 0)
                    R.random() < .3 and fbox(mat('cloth', R.choice(('#c8553a', '#e8e0d0', '#4a7a9a', '#d8b050'))), sd, x, y, w, d, u - .06, z + .01, .06, .055, .089, .003, 0); R.random() < .3 and fbox(mat('leaf', '#4f8a3c'), sd, x, y, w, d, u + .0, z + .055, .07, .03, .09, .02, .004)
                elif not (k == 0 and sd == 'y' and i == n // 2): window(sd, x, y, w, d, u - .04, z + .04, .08, .09, wh, g, wh, 1)
    n = max(2, round(w / .2)); door(x, y, w, d, w * (n // 2 + .5) / n - .045, .09, .14, mat('paint', '#6a3a2a'), wh); box(wh, x - .015, y - .015, h, w + .03, d + .03, .03, .003)
    if cat and A[0] in ('osmanli', 'ispanyol', 'cing'): hip(mat('tile', '#b5603c'), x, y, h + .03, w, d, min(w, d) * .2, .04)
    elif cat and A[0] in ('britanya',): hip(mat('slate', '#4a5566'), x, y, h + .03, w, d, min(w, d) * .28, .03, .05, .05, 'flat')
    else: box(wh, x + w * .2, y + d * .2, h + .03, w * .3, d * .3, .12, .004); cyl(mat('metal', '#aeb6bb'), x + w * .7, y + d * .3, h + .03, .05, .12); dish(x + w * .7, y + d * .7, h + .03, .35)
    return h


def ev_m(e):
    a = A[0]
    if e == 7:  # yeşil teras evler: basamaklı, balkonu bitkili, yanında park
        wh, g, lf = mat('paint', '#e6e9e8', coat=.5), cam(7), mat('leaf', '#4f9a3c')
        for x, y, w, d, kat in ((.12, .12, 1.75, .55, 4), (.12, .67, 1.15, .5, 3), (.12, 1.17, .65, .5, 2)):
            box(wh, x, y, 0, w, d, kat * .24, .01)
            for k in range(kat): windows(x, y, k * .24 + .03, w, d, .19, 5, 1, .15, .15, mat('metal', '#3a4650'), mat('glass', '#16323e', sky='#7fb0bf', lit=.45, glow='#ffd48a', power=.8), None, bars=1); [fbox(wh, sd, x, y, w, d, 0, k * .24 - .005, L, .018, .06, .07, .004) for sd, L in (('y', w), ('x', d))]; k and (scatter(lf, [(x + R.random() * w, y + d + .05 + R.random() * .02, k * .24 + .02 - R.random() * .05) for _ in range(int(160 * w))], .016), scatter(lf, [(x + w + .05 + R.random() * .02, y + R.random() * d, k * .24 + .02 - R.random() * .05) for _ in range(int(160 * d))], .016))
            z = kat * .24; cim(x + .04, y + .04, w - .08, d - .08, '#5f9a45', z); [tree(x + w * q, y + d * .5, z, .28, '#4f9a3c') for q in (.25, .7)]; solar(x + w * .4, y + d * .2, z + .02, w * .2, d * .5, .07)
        fbox(mat('glow', i_()['isik'], p=5), 'y', .12, .12, 1.75, .55, 0, .93, 1.75, .012, .012, .01, 0); cim(.95, 1.3, .9, .55, '#5f9a45'); tree(1.6, 1.45, 0, .5, '#4fa552'); [halk(p, q, c) for p, q, c in ((1.15, 1.62, '#cfd8dc'), (1.3, 1.7, V()))]; lamp(1.8, 1.8, 7); return
    if e == 8:  # koloni mahallesi: gömülü küçük kubbeler, ortada ortak bahçe kubbesi
        [pod(*q) for q in ((.45, .5, .3, .2), (1.15, .38, .28, .2), (.38, 1.2, .28, .2), (1.65, .85, .26, .18), (.85, 1.68, .26, .18))]; p = mat('panel', '#cfd3d8'); [tube(p, (.95, .95, .09), (x, y, .09), .06, seg=14) for x, y in ((.45, .5), (1.15, .38), (.38, 1.2), (1.65, .85), (.85, 1.68))]; lathe(p, 1.0, 1.0, [(.4, 0), (.4, .1), (.37, .12)], 36, 'auto'); cim(.78, .78, .44, .44, '#5f9a45', .1); [tree(.95 + math.cos(q) * .17, .95 + math.sin(q) * .17, .1, .3, '#4f9a45') for q in (0, 1.6, 3.1, 4.7)]; dome(mat('clear', '#bfe6ee', a=.2), 1.0, 1.0, .12, .37, .36); ribs(p, 1.0, 1.0, .12, .37, .36, .8); ribs(p, 1.0, 1.0, .12, .37, .36, 2.37); ribs(p, 1.0, 1.0, .12, .37, .36, -.8); ribs(p, 1.0, 1.0, .12, .37, .36, 3.9); solar(1.35, 1.45, .06, .45, .3); bayrak(1.85, 1.35, 0, .6, .5); return
    if e == 9:  # yüzen bahçe adaları
        for x, y, z, r in ((.62, .6, .5, .5), (1.5, .75, .28, .4), (.72, 1.5, .14, .42)):
            lathe(mat('metal', '#3b3560'), x, y, [(.02, z - .34 * r / .5), (r * .5, z - .14), (r, z - .02), (r, z + .02)], 36); torus(GOLD(), (x, y, z), r * 1.01, .014); torus(mat('glow', i_()['isik'], p=5), (x, y, z - .05), r * .85, .008); cim(x - r * .62, y - r * .62, r * 1.24, r * 1.24, '#5f9a6a', z); iv = IV()
            for q, rr in ((.5, .15), (2.6, .12), (4.4, .13)): X, Y_ = x + math.cos(q) * r * .5, y + math.sin(q) * r * .5; lathe(iv, X, Y_, [(rr * .8, z + .02), (rr, z + .1), (rr * .9, z + .2), (rr * .4, z + .3), (.01, z + .36)], 24); lathe(mat('glass', '#2a1c5a', sky='#8f86d8', lit=.7, glow='#ffc870', power=1.6, cell=.04), X, Y_, [(rr * 1.01, z + .09), (rr * .95, z + .17)], 24)
            kristal_(x + .02, y + .04, z, .3)
        [tube(mat('glow', '#b9a2ff', p=3), a_, b_, .008, seg=6) for a_, b_ in (((.95, .65, .5), (1.2, .72, .3)), ((.66, .95, .45), (.7, 1.15, .18)))]; return
    if a == 'mogol' and e <= 4: ger(1.35, .55, .42, .68, 0, e); ger(.5, .6, .34, .55, 0, e); ger(.62, 1.42, .38, .6, 0, e); cart(1.25, 1.2, '#a08a5c'); cit_(1.15, 1.5, .7, .35); [(ball(mat('cloth', '#e6dfd0'), 1.3 + i * .17, 1.66 + .05 * (i % 2), .07, .05, 3, (1.3, .8, .8), .2), ball(mat('soil', '#2a2018'), 1.37 + i * .17, 1.66 + .05 * (i % 2), .085, .02, 2)) for i in range(3)]; fire(1.02, 1.02, 0, .5); halk(1.15, 1.35, V()); return
    if e < 5:  # küçük evler mahallesi
        H = [0, .36, .36, .5, .8][e]; E_ = [(.95, .14, .75, .58, H), (.14, .3, .6, .55, H * .85), (.18, 1.15, .66, .55, H * .95)]
        for x, y, w, d, h in E_:
            if a == 'osmanli' and e == 1: box(mat('mud', '#c2a078'), x, y, 0, w, d, h, .016); windows(x, y, .05, w, d, h, 2, 1, .07, .09, wood(), cam(1), lambda s_, i, j, n: s_ == 'y' and i == 0); door(x, y, w, d, .1, .13, .24, mat('vplanks', '#5b3a26'), wood()); cati(x, y, h, w, d)
            elif a == 'osmanli' and e == 2: box(mat('block', '#b8a88c'), x, y, 0, w, d, h * .55, .01); box(mat('plaster', '#d9c9a8'), x + .01, y + .01, h * .55, w - .02, d - .02, h * .45, .008); windows(x, y, .06, w, d, h, 2, 1, .07, .1, wood(), cam(2), lambda s_, i, j, n: s_ == 'y' and i == 0); door(x, y, w, d, .1, .13, .24, mat('vplanks', '#5b3a26'), wood()); gable(mat('thatch', '#a5894a'), x, y, h, w, d, d * .5, mat('plaster', '#d9c9a8'), wood(), .07, .05, .05, 'flat')
            else: govde(x, y, w, d, h)
        cit_(1.02, .95, .82, .85); crop(1.1, 1.05, .6, .3, '#6d8a3a', 2, .07); tree(1.62, 1.6, 0, .55, '#5c8034', 'palm' if a == 'ispanyol' else 'oak', '#c9302a' if e > 2 else None); camasir(1.0, 1.5, .45); halk(.98, 1.72, V()); halk(1.2, 1.78, '#d8cbb0'); [pot(.9, 1.25 + i * .12, 0, .8) for i in range(2)]; (fire(.98, .98, 0, .35) if e == 1 else barrel(.82, 1.02, 0, .05, .12)); return
    if e == 5:  # sıra evler: dar cepheler, ayrı kapılar, bacalar
        R_ = {'osmanli': ('#d9a07a', '#c9b48a', '#a9b8a0', '#d8c8a8'), 'britanya': ('#8f4330', '#a35640', '#7f3a2a', '#9c4d38'), 'mogol': ('#e6dcc4', '#c9a070', '#dcd0b6', '#b98a5a'), 'cing': ('#8a857a', '#9a9488', '#7d786e', '#8f897d'), 'rus': ('#d9b25a', '#c98a5a', '#b9c4a8', '#d8cfae'), 'ispanyol': ('#efd9a8', '#e0a878', '#f0e8d8', '#d8906a')}[a]; t = BEY()
        def ev1(x, y, c, h, k):
            w, d = .42, .72; m = mat('brick' if a in ('britanya', 'cing') else 'plaster', c); box(m, x, y, 0, w, d, h, .004); n = 3; windows(x, y, .05, w, d, h - .05, 4.6, n, .08, h / n * .5, t, cam(5), lambda s_, i, j, n_: s_ == 'y' and i == 0 and j == 0, sill=t); door(x, y, w, d, .06, .1, .2, mat('paint', ('#8a2018', '#1f5f4c', '#24427f', '#5b3a26')[k]), t); box(TAS(), x + .04, y + d, 0, .15, .07, .035, .003)
            (gable(mat('slate', '#4a5566'), x, y, h, w, d, .26, m, t, .02, .05, .05, 'flat') if a in ('britanya', 'rus', 'mogol') else sacak(x, y, h, w, d, .18, '#6b6f6a', .06, .06) if a == 'cing' else hip(mat('tile', i_()['cati']), x, y, h, w, d, .16, .04)); box(mat('brick', '#8f4330'), x + w * .7, y + .1, h, .07, .1, .3, .003); a in ('osmanli', 'ispanyol') and (fbox(wood('#4f2f1c'), 'y', x, y, w, d, .18, h * .4, .2, .2, .09, .1, .004), fbox(cam(5), 'y', x, y, w, d, .2, h * .43, .16, .13, .095, .01, 0))
        [ev1(.14 + i * .43, .16, R_[i], .72 + .06 * (i % 2), i) for i in range(4)]; yon(ev1, 1.1, .16, R_[1], .62, 3); cit_(.62, 1.02, .45, .25, '#33363a'); cim(.65, 1.05, .4, .8); [tree(p, q, 0, .45, '#5c8034') for p, q in ((.85, 1.3), (1.65, 1.35))]; lamp(1.25, 1.75, 5); yol_(1.1, 1.0, .75, .85, 5); kalabalik(((1.35, 1.4), (1.5, 1.5), (1.2, 1.15))); return
    R_ = {'osmanli': '#e0c8a0', 'britanya': '#b06a50', 'mogol': '#d8cdb4', 'cing': '#d8c0a8', 'rus': '#c8c4b4', 'ispanyol': '#f0d8b0'}[a]
    daire(.14, .14, .78, .62, 6, R_); daire(1.06, .14, .78, .62, 5, '#e4ddd0'); daire(.14, .95, .62, .78, 4, '#cfd6d0'); cim(.95, .95, .9, .5); [tree(p, q, 0, .45, '#4c7c34') for p, q in ((1.1, 1.1), (1.7, 1.15))]; tube(mat('paint', '#d0402c'), (1.35, 1.1, .2), (1.55, 1.1, .2), .008); [tube(mat('paint', '#2f6a9a'), (q, 1.1 + s_, 0), (q, 1.1, .2), .007) for q in (1.35, 1.55) for s_ in (-.06, .06)]; yol_(.95, 1.5, .9, .38, 6); car(1.05, 1.5, '#a83228'); car(1.35, 1.5, '#e8e6e0'); car(1.62, 1.5, '#2f5f8a'); kalabalik(((1.3, 1.35), (1.5, 1.3)))


def kristal_(x, y, z, s, c=None):
    for i in range(4): a = i * 1.7; q = .05 * s * (i > 0); L = (.9 - .2 * i) * s; tube(mat('gem', c or i_()['isik'], p=.8), (x + math.cos(a) * q * 2, y + math.sin(a) * q * 2, z), (x + math.cos(a) * q * 3, y + math.sin(a) * q * 3, z + L * .7), .05 * s, .06 * s, 6); tube(mat('gem', c or i_()['isik'], p=.8), (x + math.cos(a) * q * 3, y + math.sin(a) * q * 3, z + L * .7), (x + math.cos(a) * q * 3.2, y + math.sin(a) * q * 3.2, z + L), .06 * s, .002, 6)


# ------------------------------------------------------------ ÇARŞI / altın
def altin_m(e):
    a = A[0]; v, v2 = V(), V2()
    if e == 1 or (a == 'mogol' and e < 5):  # açık pazar: tezgâh sıraları, kervan
        box(mat('soil', '#b0905f'), .05, .05, 0, 1.9, 1.9, .012, .004); [stall(.15 + i * .62, .2, .52, .36, (v, v2, '#d0a040')[i], i) for i in range(3)]; [stall(.15 + i * .62, .9, .52, .36, (v2, '#d0a040', v)[i], i + 2) for i in range(2)]; (ger(1.6, 1.1, .3, .5, 0, e) if a == 'mogol' else otag(1.6, 1.05, .26, .55, v)); box(mat('cloth', v), .2, 1.5, .012, .5, .32, .01, .002); [pot(.28 + i * .11, 1.6, .02, .8) for i in range(4)]; deve(1.0, 1.65) ; deve(1.35, 1.78, '#a87c4c'); coin_sign(1.82, 1.62, .42, .1); kalabalik(((.5, .75), (.9, .72), (1.3, .75), (.75, 1.42), (1.1, 1.4))); [sack(1.75, .7 + i * .1, 0) for i in range(2)]; return
    if e < 5:  # uzun çarşı: ortada üstü örtülü yol, iki yanda dükkânlar
        if a == 'osmanli' and e > 2:  # bedesten: küçük kurşun kubbe dizisi, önünde dükkân sırası
            m = mat('block', '#c9b48a'); box(m, .12, .12, 0, 1.76, 1.05, .5, .006); g = mat('metal', '#8a9aa0', metal=.45); [dome(g, .12 + .22 + i * .33, .12 + .26 + j * .52, .5, .15, .1) for i in range(5) for j in range(2)]; [fbox(mat('soil', '#1c1611'), 'y', .12, .12, 1.76, 1.05, .1 + i * .34, .02, .22, .26, .004, .01, 0) for i in range(5) if i != 2]; box(m, .78, 1.15, 0, .44, .1, .62, .006); fbox(mat('soil', '#1c1611'), 'y', .78, 1.15, .44, .1, .11, .0, .22, .4, .004, .01, 0); fbox(mat('paint', '#1f6f5c'), 'y', .78, 1.15, .44, .1, .08, .44, .28, .08, .008, .01, 0); mazgal(.78, 1.15, .62, .44, .1, m, .04)
            for i in (0, 1, 3, 4): x = .16 + i * .36; put(mat('cloth', (v, v2)[i % 2]), [(x, 1.18, .36), (x + .3, 1.18, .36), (x + .3, 1.42, .26), (x, 1.42, .26)], [(0, 1, 2, 3)]); box(mat('planks', '#8a5c38'), x + .02, 1.22, 0, .26, .14, .1, .003); [ball(mat('paint', ('#c8402c', '#d99a2b', '#7a9a35', '#2f6a9a')[(i + j) % 4]), x + .06 + j * .05, 1.29, .12, .025, 2) for j in range(5)]
            box(mat('cloth', '#8a2a24'), .2, 1.55, .0, .4, .26, .008, .002); box(mat('cloth', '#c9952f'), .24, 1.59, .008, .32, .18, .004, .001)
        elif a == 'cing':  # dükkân sokağı: fenerler, dik levhalar
            for i, (x, h) in enumerate(((.12, .5), (.72, .62), (1.32, .5))): uzun(x, .15, .5, .85, h, 1 if h < .6 else 2, e, 0, 'y'); levha('y', x + .36, 1.1, .2, .07, .26, '#c9952f'); fener(x + .05, 1.15, .42)
            [stall(.2 + i * .62, 1.35, .5, .34, (v2, v, v2)[i], i) for i in range(3)]
        else:  # üstü çatılı pazar holü: açık zemin kat, direkler
            z = .42; m = wood('#5b3a26') if a in ('britanya', 'rus') else TAS(); [column(x, y, 0, z, .035, m if a not in ('britanya', 'rus') else None) if a not in ('britanya', 'rus') else box(m, x - .025, y - .025, 0, .05, .05, z, .004) for x in [.2 + i * .32 for i in range(6)] for y in (.2, 1.1)]; box(mat('planks', '#7a5638'), .14, .14, z, 1.72, 1.02, .04, .004)
            uzun(.16, .16, 1.68, .98, .3, 1, e, z + .04, None); [stall(.28 + i * .55, .5, .45, .32, (v, v2, '#d0a040')[i], i) for i in range(3)] if 0 else [box(mat('planks', '#8a5c38'), .3 + i * .5, .75, 0, .36, .2, .13, .003) for i in range(3)]; [ball(mat('paint', ('#c8402c', '#d99a2b', '#7a9a35')[(i + j) % 3]), .35 + i * .5 + (j % 5) * .06, .8 + j // 5 * .08, .15, .03, 2) for i in range(3) for j in range(10)]; [stall(.15 + i * .6, 1.38, .5, .34, (v, v2, v)[i], i) for i in range(2)]; cart(1.45, 1.45, '#c9a24a')
        coin_sign(1.84, 1.3, .5, .1); kalabalik(((.35, 1.85), (.75, 1.8), (1.1, 1.72), (1.35, 1.3), (1.6, 1.82))); return
    if e == 5:  # borsa / banka: sütunlu taş tapınak cephe
        t = mat('ashlar', '#d8ccb4'); box(t, .15, .15, 0, 1.7, 1.15, .8, .006); windows(.15, .15, .1, 1.7, 1.15, .65, 3.6, 2, .1, .2, BEY(), cam(5), lambda s_, i, j, n: s_ == 'y', arch=True); box(t, .11, .11, .8, 1.78, 1.23, .07, .005); alinlik(.35, 1.3, 1.3, .68, 7, 0, t, .2); hip(mat('metal', '#5f9484', metal=.3), .15, .15, .87, 1.7, 1.15, .18, 0, .1, .3, 'flat'); door(.15, .15, 1.7, 1.15, .72, .26, .42, mat('vplanks', '#4a2c1a'), BEY()); coin_sign(1.0, 1.58, .98, .1); levha('y', .62, 1.53, .7, .76, .05, '#d9a441'); [lamp(p, 1.85, 5) for p in (.3, 1.7)]; bayrak(1.0, .6, 1.05, .6, .8); kalabalik(((.6, 1.75), (.85, 1.85), (1.35, 1.8))); return
    if e == 6:  # alışveriş merkezi: alçak, geniş, cam atriyum, renkli mağaza levhaları, otopark
        m = mat('concrete', '#dcdad4'); box(m, .1, .1, 0, 1.8, 1.0, .5, .01); box(mat('paint', v), .095, .095, .4, 1.81, 1.01, .05, .002); box(mat('concrete', '#8c8f90'), .14, .14, .5, 1.72, .92, .02, 0)
        g = mat('glass', '#2f5a6e', sky='#bfe0ee', lit=.18, glow='#ffe2ab', power=.9, cell=.05); n = 14; cx, cy, r = 1.0, 1.0, .36; lathe(g, cx, cy, [(r, 0), (r, .62)], 40); al = mat('metal', '#c5ccd2'); [tube(al, (cx + math.cos(q) * r * 1.01, cy + math.sin(q) * r * 1.01, 0), (cx + math.cos(q) * r * 1.01, cy + math.sin(q) * r * 1.01, .62), .006, seg=5) for q in [i * .3 for i in range(21)]]; lathe(al, cx, cy, [(r * 1.12, .62), (r * 1.12, .66), (.02, .72)], 40); [dome(g, .4 + i * 1.2, .5, .52, .2, .12) for i in range(2)]
        [levha('y', x, 1.11, .2, w, .12, c, 2.5) for x, w, c in ((.16, .22, '#ff5a3a'), (.42, .18, '#3aa0ff'), (1.4, .2, '#ffc23a'), (1.64, .2, '#5fd06a'))]; [levha('x', 1.91, y, .2, .22, .12, c, 2.5) for y, c in ((.2, '#ff7ab0'), (.55, '#3ad0c0'))]; [fbox(cam(6), 'y', .1, .1, 1.8, 1.0, q, .02, .22, .15, .01, .01, 0) for q in (.08, .33, 1.3, 1.54)]
        tube(al, (1.72, 1.3, 0), (1.72, 1.3, .75), .018); levha('y', 1.58, 1.31, .55, .3, .2, '#ffd23a', 3); box(mat('concrete', '#6f7274'), .08, 1.42, 0, 1.84, .5, .016, .002); [box(mat('paint', '#eceae2'), .1 + i * .26, 1.43, .016, .012, .4, .002, 0) for i in range(8)]; [car(.14 + i * .26, 1.5, c) for i, c in enumerate(('#a83228', '#e8e6e0', '#2f5f8a', '#d9c06a', '#3a3f45', '#5f8a5a')) if i != 2]; kalabalik(((.8, 1.38), (1.0, 1.4), (1.25, 1.36))); return
    if e == 7:  # dalgalı cam çatılı mega AVM
        g = mat('glass', '#123844', sky='#8fd0dc', lit=.1, glow='#ffd48a', power=.6, cell=.045); wh = mat('paint', '#e6e9ea', coat=.6); n = 24; [put(g, [(.1 + 1.8 * i / n, .1, 0), (.1 + 1.8 * (i + 1) / n, .1, 0), (.1 + 1.8 * (i + 1) / n, 1.25, 0), (.1 + 1.8 * i / n, 1.25, 0), (.1 + 1.8 * i / n, .1, .42 + .1 * math.sin(i * .55)), (.1 + 1.8 * (i + 1) / n, .1, .42 + .1 * math.sin((i + 1) * .55)), (.1 + 1.8 * (i + 1) / n, 1.25, .42 + .1 * math.sin((i + 1) * .55)), (.1 + 1.8 * i / n, 1.25, .42 + .1 * math.sin(i * .55))], [(3, 2, 6, 7), (1, 2, 6, 5), (0, 1, 5, 4)]) for i in range(n)]
        [put(wh, [(.04 + 1.92 * (i + a_) / n, y, .44 + .1 * math.sin((i + a_) * .55) + k) for k in (0, .03) for a_ in (0, 1) for y in (.04, 1.38)], [(0, 1, 3, 2), (4, 5, 7, 6), (1, 3, 7, 5), (0, 2, 6, 4)], 0) for i in range(n)]; [solar(.3 + i * .55, .35, .58, .3, .45, .05) for i in range(3)]; i = mat('glow', i_()['isik'], p=5); tube(mat('metal', '#3a4650'), (1.7, 1.6, 0), (1.7, 1.6, .5), .02); levha('y', 1.42, 1.6, .5, .5, .4, i_()['isik'], 2); levha('x', 1.72, 1.35, .5, .5, .4, '#ffc23a', 2); torus(i, (1.7, 1.6, .98), .1, .01); [stall(0, 0, 0, 0, v) for _ in ()]; [levha('y', .2 + k * .3, 1.27, .1, .22, .1, c) for k, c in enumerate(('#ff5a7a', '#3aa0ff', '#ffc23a', '#5fd06a'))]; cim(.15, 1.5, 1.0, .35, '#5f9a45'); [tree(.3 + k * .32, 1.68, 0, .35, '#4f9a3c') for k in range(3)]; kalabalik(((.4, 1.45), (.9, 1.44), (1.25, 1.55), (1.3, 1.75))); return
    if e == 8:  # uzay limanı pazarı: halka çarşı, ortada iniş platformu
        p = mat('panel', '#d3d7da'); torus(p, (.95, .95, .2), .68, .17, seg=60, sides=20); torus(mat('glass', '#122736', sky='#8fc9e0', lit=.15, glow='#ffd9a0', power=1, cell=.03), (.95, .95, .24), .72, .155, seg=60, sides=20, arc=1); torus(mat('paint', B8[A[0]][1]), (.95, .95, .385), .68, .02); lathe(mat('metal', '#5b636b'), .95, .95, [(.42, 0), (.42, .1), (.38, .12)], 40, 'auto'); torus(mat('glow', '#ffd23a', p=6), (.95, .95, .125), .33, .008); fighter(.95, .9, .2, .3, v); [crate_s(1.6, .25 + i * .24, 0, c) for i, c in enumerate(('#d8a531', '#3b78b0', '#d9702a'))]; [crate_s(.3 + i * .26, 1.68, 0, c) for i, c in enumerate(('#d8a531', '#d9702a', '#3b78b0', '#d8a531'))]; crate_s(.42, 1.68, .2, '#3b78b0'); coin_sign(1.68, 1.68, .55, .13); return
    lathe(mat('metal', '#3b3560'), .98, .98, [(.9, 0), (.9, .06), (.8, .1)], 60); torus(GOLD(), (.98, .98, .1), .84, .02); iv = IV()  # yıldız çarşısı: kemerli halka geçit, yüzen mallar
    torus(iv, (.98, .6, .72), .6, .06, (math.pi / 2, 0), 60, 12); torus(mat('glow', i_()['isik'], p=5), (.98, .6, .72), .53, .015, (math.pi / 2, 0)); lathe(mat('gem', '#ffd76a', p=1.5), .98, .6, [(.001, .5), (.17, .72), (.001, .95)], 6)
    for i, (x, y) in enumerate(((.35, 1.15), (.75, 1.45), (1.25, 1.45), (1.6, 1.1))): lathe(iv, x, y, [(.13, .1), (.1, .2), (.15, .26)], 20); obox(mat('gem', ('#4fd0ff', '#ff9fe0', '#9fff8a', '#ffb04a')[i], p=1.2), (x, y, .42), (.11, .11, .11), (35, 35, i * 20), .01); torus(GOLD(), (x, y, .42), .12, .008, (.4, .3), 30)
    coin_sign(1.0, 1.75, .45, .12)


# ------------------------------------------------------------ KAMPÜS / araştırma (3x3)
def kampus_zemin(e, c='#6f9a45'):
    """Ortada çim avlu, çapraz ve çevre yollar, ağaç dizileri."""
    cim(.06, .06, 2.88, 2.88, c if e > 1 else '#8f9a55'); [yol_(*q, e, i * .0022) for i, q in enumerate(((.95, 1.02, 1.95, .13), (1.02, .95, .13, 1.95), (1.75, 1.0, .16, 1.9), (1.0, 1.75, 1.9, .16), (2.72, 1.0, .13, 1.9), (1.0, 2.72, 1.9, .13)))]
def ogrenci(pts, e):
    for i, (x, y) in enumerate(pts): halk(x, y, ('#3f5f8a', '#a8432f', '#e0d6c0', '#5f7a45')[i % 4])
def kure(x, y, s=1.0): g = ALTIN(); box(TAS(), x - .06 * s, y - .06 * s, 0, .12 * s, .12 * s, .16 * s, .004); [torus(g, (x, y, .32 * s), .14 * s, .008 * s, q, 40, 8) for q in ((0, 0), (math.pi / 2, 0), (1.0, .6), (.4, 1.2))]; ball(mat('paint', '#2c5f9c'), x, y, .32 * s, .05 * s, 3)
def amfi(x, y, r, n=4, m=None):
    m = m or TAS(); [put(m, [(x + math.cos(t) * q, y + math.sin(t) * q, z) for z in (0, .06 + .055 * k) for q in (r * (.45 + .14 * k), r * (.59 + .14 * k)) for t in [math.pi * (.95 + 1.1 * j / 20) for j in range(21)]], [(j, j + 1, 22 + j, 21 + j) for j in range(20)] + [(42 + j, 43 + j, 64 + j, 63 + j) for j in range(20)] + [(j, j + 1, 43 + j, 42 + j) for j in range(20)] + [(21 + j, 22 + j, 64 + j, 63 + j) for j in range(20)], .003) for k in range(n)]; cyl(m, x, y, 0, r * .34, .05)


def arastirma_m(e):
    if e == 0:  # şaman çadırı, mağara resimli kayalar, taş halka
        Y.arastirma(0); m = mat('rock', '#a39a8a', moss=.2); [rock(m, 2.35 + .2 * (i % 2), .35 + i * .28, 0, .22, flat=1.1) for i in range(4)]; r = mat('paint', '#a8402c', wear=.5); [path(r, [(2.2 + .0 * i, .5 + i * .3, .18), (2.18, .56 + i * .3, .26), (2.2, .64 + i * .3, .2)], .01) for i in range(3)]; [obox(m, (2.1 + math.cos(q) * .5, 2.15 + math.sin(q) * .5, .16), (.1, .14, .34 + .06 * (i % 2)), (3, 2, math.degrees(q)), .02) for i, q in enumerate([i * .785 for i in range(8)])]; fire(2.1, 2.15, 0, .6); [halk(x, y, '#8a5f3a') for x, y in ((1.85, 1.95), (2.35, 2.0), (1.9, 2.4))]; tree(.5, 2.45, 0, .8, '#6f8232'); return
    a = A[0]; kampus_zemin(e); t = BEY()
    if e == 1:  # bilgeler avlusu: dikili taş gözlem halkası, açık hava dersi, yazıcı evleri
        if a == 'mogol': ger(.55, .55, .42, .65, 0, e); ger(1.6, .45, .32, .5, 0, e); ger(.45, 1.6, .32, .5, 0, e)
        else: [uzun(*q, 1, e, 0, k) for q, k in (((.15, .15, 1.5, .5, .42), 'y'), ((.15, .8, .5, 1.3, .42), 'x'))]
        s = mat('rock', '#a39a8a', moss=.3); [obox(s, (1.95 + math.cos(q) * .55, 1.95 + math.sin(q) * .55, .2), (.1, .15, .42 + .08 * (i % 3)), (2, 3, math.degrees(q)), .025) for i, q in enumerate([i * .628 for i in range(10)])]; fire(1.95, 1.95, .03, .6); ogrenci(((1.75, 1.7), (2.15, 1.75), (1.7, 2.1), (1.1, 1.5), (1.3, 1.65), (1.15, 1.75)), e); tab = mat('mud', '#c79a68'); [obox(tab, (.85 + i * .17, .8, .1), (.11, .03, .17), (-18, 0, 0), .01) for i in range(5)]; tree(2.6, .5, 0, .8, '#7f8f45'); tree(.5, 2.55, 0, .8, '#7f8f45'); bayrak(2.75, 1.3, 0, .9, .7); return
    if e == 2:  # akademi: sütunlu revakla çevrili avlu, kitaplık
        if a in ('mogol',): ger(.65, .65, .5, .8, 0, e); ger(1.75, .5, .36, .6, 0, e); ger(.5, 1.75, .36, .6, 0, e)
        else: uzun(.15, .15, 1.1, .75, .65, 1, e, 0, 'y'); uzun(1.4, .2, 1.4, .45, .42, 1, e, 0, None); uzun(.2, 1.1, .45, 1.6, .42, 1, e, 0, None)
        m = TAS() if a not in ('cing', 'rus', 'mogol') else mat('paint', '#a8281e') if a == 'cing' else wood('#8a6340'); [column(1.35 + i * .2, .88, 0, .34, .024, m) for i in range(8)]; [column(.88, 1.3 + i * .2, 0, .34, .024, m) for i in range(7)]; box(mat('planks', '#8a5c38'), 1.3, .64, .34, 1.52, .28, .03, .003); box(mat('planks', '#8a5c38'), .64, 1.2, .34, .28, 1.5, .03, .003)
        heykel(1.83, 1.83, .32); kure(2.4, 1.4); amfi(2.35, 2.45, .5); ogrenci(((2.35, 2.35), (1.5, 1.5), (1.6, 1.4), (1.35, 2.1), (2.1, 1.55)), e); [tree(p, q, 0, .7, '#4b6a34', 'conifer' if a in ('rus', 'osmanli') else 'oak') for p, q in ((1.4, 2.5), (2.65, 1.1), (1.35, 1.35))]; bayrak(1.12, 2.85, 0, .9, .7); return
    if e in (3, 4):  # külliye / manastır koleji / sınav okulu: kapalı avlu, hücreler, derslik, rasat kulesi
        if a == 'osmanli':  # medrese: avluyu çeviren bacalı, kubbecikli hücreler
            m, g = mat('ashlar', '#d6c6a2'), mat('metal', '#8a9aa0', metal=.45)
            for x, y, W, D in ((.15, .15, 2.3, .42), (.15, .57, .42, 1.9)):
                box(m, x, y, 0, W, D, .4, .005); windows(x, y, .05, W, D, .33, 4, 1, .07, .15, t, cam(e), arch=True); N = round(max(W, D) / .38)
                for i in range(N): px, py = (x + W * (i + .5) / N, y + D / 2) if W > D else (x + W / 2, y + D * (i + .5) / N); dome(g, px, py, .4, .15, .1); box(m, px - .03, py - .2 if W > D else py - .03, .4, .06, .06, .22, .003); conical(g, px, py - .17 if W > D else py, .62, .04, .06, .02)
            revak(.62, .2, 0, 1.8, .37, .26, t, 9, .16); box(g, .6, .57, .35, 1.85, .2, .02, .003); uzun(1.9, .62, .55, .55, .5, 1, e, 0, 'x', None, m) if 0 else None
        elif a == 'cing': [uzun(.2, .15 + j * .42, 1.1, .28, .3, 1, e, 0, 'y') for j in range(2)]; uzun(1.5, .2, 1.2, .6, .55, 1, e, 0, 'y'); uzun(.2, 1.15, .55, 1.3, .42, 1, e, 0, 'x'); havuz(2.05, 2.1, .6, .55); [fener(p, q, .5) for p, q in ((1.4, 1.0), (1.0, 1.4))]
        elif a == 'mogol': ger(.7, .7, .55, .9, 0, 3); ger(1.8, .5, .36, .6, 0, 3); ger(.5, 1.8, .36, .6, 0, 3); ger(2.5, .5, .28, .48, 0, 3)
        elif a == 'rus': uzun(.15, .15, 1.7, .6, .6, 2, e, 0, 'y'); uzun(.15, .85, .6, 1.6, .5, 1, e, 0, 'x'); uzun(2.0, .2, .75, .6, .45, 1, e, 0, 'y')
        else:  # britanya, ispanyol: kapalı avlulu kolej
            uzun(.15, .15, 2.4, .55, .6, 2, e, 0, None); uzun(.15, .7, .55, 1.8, .6, 2, e, 0, None); revak(.75, .2, 0, 1.75, .5, .28, t, 8, .16); box(t, .72, .7, .37, 1.82, .2, .03, .003)
            if a == 'britanya': box(duvar(3), 1.05, .1, 0, .5, .62, .95, .005); windows(1.05, .1, .1, .5, .62, .8, 2, 1, .18, .55, t, mat('glass', '#3a2a4a', sky='#a090c0', lit=.8, glow='#ff9a5a', power=1), arch=True); gable(mat('slate', '#4a5566'), 1.05, .1, .95, .5, .62, .4, duvar(3), t, .04, .05, .05, 'flat'); [conical(mat('slate', '#4a5566'), p, .72, .95, .05, .3, .03) for p in (1.05, 1.55)]
        # rasat kulesi
        x, y, r = 2.45, 1.35, .24; w = TAS(); h = .7 + .25 * (e == 4); lathe(w, x, y, [(r * 1.1, 0), (r, .1), (r, h), (r * 1.15, h + .03), (r * 1.15, h + .07)], 30, 'auto')
        if e == 4: dome(mat('metal', '#77908f', metal=.5), x, y, h + .07, r * .98, r * .9); tube(mat('metal', '#a9793a', polish=1), (x + .05, y + .05, h + .12), (x + .3, y + .3, h + .38), .03, .04)
        else: [obox(w, (x + math.cos(q) * r, y + math.sin(q) * r, h + .1), (.05, .07, .07), (0, 0, math.degrees(q)), .003) for q in [i * .785 for i in range(8)]]; [torus(ALTIN(), (x, y, h + .25), .13, .009, q) for q in ((0, 0), (1.57, 0), (.9, .5))]
        fiskiye(1.83, 1.83, .22, e); kure(1.35, 2.35, 1.1); ogrenci(((1.5, 1.5), (1.65, 1.45), (2.2, 2.3), (2.3, 2.2), (1.35, 2.0), (1.1, 1.85)), e); [tree(p, q, 0, .65, '#4b6a34', 'conifer' if a in ('rus', 'osmanli') else 'oak') for p, q in ((1.35, 1.35), (2.35, 1.95), (2.5, 2.55), (.45, 2.72))]; bank(1.45, 1.66); bayrak(2.8, 2.85, 0, .9, .7); return
    if e == 5:  # 19. yy üniversitesi: U planlı ana bina, sütunlu giriş, saat kulesi, kitaplık kubbesi
        m = duvar(5); uzun(.15, .15, 2.6, .6, .75, 3, 5, 0, None); uzun(.15, .75, .6, 1.95, .6, 2, 5, 0, None); z = alinlik(1.25, .75, .75, .55, 6, 0, TAS(), .16); saatkule(1.62, .45, .17, 1.55, 5, m); lathe(TAS(), .45, 2.35, [(.42, 0), (.42, .55), (.45, .58)], 36, 'auto'); [window_c(.45, 2.35, .42, q, .32, t) for q in (-.3, .2, .7, 1.2, 1.7)]; dome(mat('metal', '#5f9484', metal=.4), .45, 2.35, .58, .41, .32); lathe(t, .45, 2.35, [(.08, .88), (.08, 1.0), (.01, 1.08)], 14)
        heykel(1.83, 1.83, .4); [lamp(p, q, 5) for p, q in ((1.2, 1.2), (2.65, 1.2), (1.2, 2.65), (2.65, 2.65))]; [tree(p, q, 0, .7, '#5c8034') for p, q in ((1.4, 1.42), (2.3, 1.4), (1.42, 2.3), (2.4, 2.4))]; ogrenci(((1.5, 1.12), (1.65, 1.15), (2.1, 1.85), (2.2, 1.8), (1.8, 2.3), (1.95, 2.45), (1.1, 1.8)), e); [bank(p, 1.68) for p in (1.3, 2.25)]; bayrak(2.82, 2.82, 0, 1.0, .8); return
    if e == 6:  # çağdaş kampüs: rektörlük, cam kütüphane, fakülteler, amfi, spor sahası
        office(.15, .15, .62, .62, 1.25, style=2); uzun(.95, .15, 1.1, .5, .5, 3, 6, 0, 'y', None, mat('brick', '#a8664a'), False, False); yon(uzun, .95, .15, 1.1, .5, .4, 2, 6, 0, 'y', None, mat('brick', '#b87a5a'), False, False)
        g = mat('glass', '#2f5a6e', sky='#bfe0ee', lit=.6, glow='#ffe2ab', power=1.3, cell=.07); al = mat('concrete', '#e0ddd4'); box(g, 2.2, .2, 0, .62, .62, .5, .003); [box(al, 2.14, .14, z, .74, .74, .03, .004) for z in (.24, .5)]; [column(2.17 + i * .22, .86, 0, .5, .018, al) for i in range(4)]; levha('y', 2.25, .9, .36, .5, .09, '#3aa0ff')
        box(mat('soil', '#a8482f'), .12, 2.2, .01, .78, .7, .016, .004); [box(mat('paint', '#f2ece0'), *q, .002, 0) for q in ((.15, 2.24, .027, .72, .012), (.15, 2.85, .027, .72, .012), (.15, 2.24, .027, .012, .62), (.86, 2.24, .027, .012, .62), (.5, 2.24, .027, .012, .62))]; [(tube(mat('metal', '#33363a'), (p, 2.55, 0), (p, 2.55, .26), .008), box(mat('paint', '#f2ece0'), p - .005, 2.48, .2, .01, .14, .1, 0)) for p in (.17, .86)]
        amfi(2.35, 2.45, .5, 4, mat('concrete', '#c9c6bc')); cyl(TAS(), 1.83, 1.83, 0, .2, .06); lathe(mat('metal', '#c5ccd2'), 1.83, 1.83, [(.02, .06), (.09, .2), (.03, .42), (.08, .55), (.005, .7)], 24, True, .5); [tree(p, q, 0, .6, '#4c8a34') for p, q in ((1.38, 1.38), (2.35, 1.35), (1.4, 2.35), (1.4, 2.6), (2.62, 1.55))]; ogrenci(((1.5, 1.1), (1.62, 1.12), (1.15, 1.6), (2.05, 1.82), (2.1, 1.9), (1.82, 2.3), (2.3, 2.4), (2.45, 2.35), (1.6, 2.1)), e); [bank(p, 1.66) for p in (1.25, 2.2)]; [lamp(p, q, 6) for p, q in ((1.2, 1.2), (2.66, 1.2), (1.2, 2.66))]; [flag_0(2.85, 1.95 + i * .18, 0, .8, c, .6, '#c9ced0') for i, c in enumerate((V(), '#efe8dc', V2()))]; return
    if e == 7:  # yapay zekâ kampüsü: alçak akıllı bloklar, veri küresi, güneş gölgelikleri
        smart_0(.15, .15, 1.25, .6, .55, 0, i_()['isik'], True, 2); smart_0(.15, .9, .6, 1.2, .42, 0, i_()['isik'], True, 2); smart_0(1.6, .15, 1.2, .6, .34, 0, i_()['isik'], False, 1); i = mat('glow', i_()['isik'], p=5); lathe(mat('paint', '#e6e9ea', coat=.6), 1.83, 1.83, [(.34, 0), (.34, .07), (.1, .1), (.07, .28)], 40, 'auto'); ball(mat('glass', '#0a1c33', sky='#4f9ae0', lit=.16, glow='#6cc0ff', power=1, cell=.03), 1.83, 1.83, .55, .28, 5); [torus(i, (1.83, 1.83, .55), .33 + k * .04, .007, (.5 * k, .4 - .5 * k)) for k in range(3)]
        [(tube(mat('metal', '#c5ccd2'), (p, q, 0), (p, q, .3), .012), solar(p - .15, q - .12, .3, .3, .24, .05)) for p, q in ((2.45, 1.4), (2.45, 2.35), (1.4, 2.45))]; [tree(p, q, 0, .55, '#4fa552') for p, q in ((1.35, 1.35), (.5, 2.5), (2.6, 2.65), (1.9, 2.55))]; ogrenci(((1.4, 1.1), (1.55, 1.13), (2.3, 1.85), (2.15, 1.2), (1.8, 2.35), (1.1, 1.9)), e); [lamp(p, q, 7) for p, q in ((1.2, 1.2), (2.66, 1.2), (1.2, 2.66), (2.66, 2.66))]; amfi(.55, 2.6, .4, 3, mat('concrete', '#c9d0d2')) if 0 else None; havuz(1.3, 2.05, .35, .3); bayrak(2.85, 2.0, 0, .9, .7); return
    if e == 8:  # koloni üniversitesi: cam kampüs bahçesi, laboratuvar kubbeleri, dev çanak
        p = mat('panel', '#cfd3d8'); L = ((.5, .5, .36), (1.45, .42, .3), (.42, 1.45, .3), (2.45, .55, .32), (.55, 2.4, .32)); [pod(x, y, r, .26) for x, y, r in L]; [tube(p, (1.75, 1.75, .1), (x, y, .1), .07, seg=14) for x, y, r in L]; lathe(p, 1.75, 1.75, [(.66, 0), (.66, .12), (.62, .15)], 48, 'auto'); cim(1.33, 1.33, .84, .84, '#5f9a45', .12); [tree(1.75 + math.cos(q) * .33, 1.75 + math.sin(q) * .33, .13, .4, '#4f9a45') for q in (.2, 1.5, 2.8, 4.1, 5.3)]; kure(1.75, 1.75, 1.3); dome(mat('clear', '#bfe6ee', a=.16), 1.75, 1.75, .15, .62, .58); [ribs(p, 1.75, 1.75, .15, .62, .58, q) for q in [i * .7854 for i in range(8)]]; cyl(p, 2.5, 2.3, 0, .15, .25); dish(2.5, 2.3, .22, 1.9); solar(1.15, 2.55, .1, .7, .3); [asker(x, y, 0, 1, None, False) for x, y in ((2.55, 1.35), (2.68, 1.45))]; bayrak(2.85, 1.7, 0, .8, .7); return
    lathe(mat('metal', '#3b3560'), 1.55, 1.55, [(1.3, 0), (1.3, .05), (1.2, .08)], 64); iv, g = IV(), GOLD(); i = i_()['isik']  # yıldız enstitüsü: dev gök küresi, halkalı yörüngeler, kristal derslikler
    lathe(iv, 1.55, 1.55, [(.5, .08), (.35, .16), (.12, .26), (.1, .5)], 40); ball(mat('glass', '#141034', sky='#8a82e0', lit=.14, glow='#ffc870', power=1, cell=.03), 1.55, 1.55, .95, .42, 5); [torus(g, (1.55, 1.55, .95), .58 + k * .13, .014, (.35 + .4 * k, .25 - .3 * k), 90) for k in range(3)]; [ball(mat('gem', c, p=1.6), 1.55 + math.cos(q) * r, 1.55 + math.sin(q) * r, .95 + z, .05, 3) for q, r, z, c in ((.4, .6, .1, '#4fd0ff'), (2.4, .72, -.15, '#ffb04a'), (5.0, .8, .2, '#ff9fe0'))]
    for q in (.0, .785, 1.571, 2.6, 3.4, 4.3, 5.25): x, y = 1.55 + math.cos(q) * 1.08, 1.55 + math.sin(q) * 1.08; lathe(iv, x, y, [(.2, .06), (.2, .22), (.15, .3), (.02, .42)], 26); lathe(mat('glass', '#2a1c5a', sky='#8f86d8', lit=.7, glow='#ffc870', power=1.6, cell=.04), x, y, [(.204, .1), (.204, .2)], 26); ball(mat('gem', i, p=1.5), x, y, .46, .035, 3)
    [kristal_(1.55 + math.cos(q) * .78, 1.55 + math.sin(q) * .78, .07, .3, '#7fffb0') for q in (.4, 1.2, 3.0, 5.0)]


# ------------------------------------------------------------ KIŞLA (3x3): talim alanı, erler, koğuşlar
def takim(x, y, nx, ny, a=.15): [asker(x + i * a, y + j * a) for i in range(nx) for j in range(ny)]
def gozetleme(x, y, h=.9):
    w = wood('#6b4a30'); [tube(w, (x + p * .13, y + q * .13, 0), (x + p * .09, y + q * .09, h), .016) for p in (-1, 1) for q in (-1, 1)]; [tube(w, (x - .12, y + .12, z), (x + .11, y + .11, z + .22), .008) for z in (.08, .36, .62) if z < h - .15]; [tube(w, (x + .12, y - .12, z), (x + .11, y + .11, z + .22), .008) for z in (.08, .36, .62) if z < h - .15]; box(mat('planks', '#8a5c38'), x - .14, y - .14, h, .28, .28, .03, .003); [box(mat('vplanks', '#7a5234'), *q, .1, .002) for q in ((x - .14, y + .12, h + .03, .28, .02), (x + .12, y - .14, h + .03, .02, .28))]; [tube(w, (x + p * .12, y + q * .12, h), (x + p * .12, y + q * .12, h + .26), .01) for p in (-1, 1) for q in (-1, 1)]; hip(mat('planks', '#6b4a30'), x - .13, y - .13, h + .26, .26, .26, .14, .05, .05, .06, 'flat'); asker(x, y, h + .03, .8)
def sarampol(x0, y0, x1, y1, h=.26): L = math.hypot(x1 - x0, y1 - y0); n = int(L / .055); w = wood('#7a5636'); [(lambda X, Y, H: (tube(w, (X, Y, 0), (X, Y, H), .024, .022, 7), tube(w, (X, Y, H), (X, Y, H + .05), .022, .002, 7)))(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, h + R.uniform(-.015, .015)) for i in range(n + 1)]


def kisla_m(e):
    if e == 0:  # avcı kampı: deri çadırlar, post gergileri, mızraklar, ateş
        box(mat('soil', '#9a7a52'), .05, .05, 0, 2.9, 2.9, .012, .004); [tent(x, y, r, h, c, '#a3301f') for x, y, r, h, c in ((.6, .6, .48, 1.0, '#94674a'), (1.65, .5, .42, .9, '#a3785a'), (.5, 1.65, .42, .88, '#9d7753'))]; fire(1.6, 1.6, .01, 1.1); rack(2.2, .6); target(2.3, 1.5); target(2.6, 1.5); [asker(x, y, .01, 1.05, '#8a5f3a') for x, y in ((1.25, 1.95), (1.95, 1.3), (1.95, 1.95), (1.3, 1.35), (2.35, 2.1), (2.65, 2.15), (2.1, 2.45), (1.7, 2.55))]
        [(tube(wood('#6b4a30'), (.4 + i * .5, 2.5, 0), (.4 + i * .5, 2.5, .42), .014), tube(wood('#6b4a30'), (.72 + i * .5, 2.5, 0), (.72 + i * .5, 2.5, .42), .014), tube(wood('#6b4a30'), (.38 + i * .5, 2.5, .4), (.74 + i * .5, 2.5, .4), .01), put(mat('hide', ('#8f6845', '#b9a27e')[i]), [(.44 + i * .5, 2.505, .38), (.68 + i * .5, 2.505, .38), (.66 + i * .5, 2.505, .12), (.56 + i * .5, 2.505, .07), (.46 + i * .5, 2.505, .12)], [(0, 1, 2, 3, 4)])) for i in range(2)]; [path(mat('bone', '#e0d5ba'), [(2.75, .9 + s_ * .1, 0), (2.75, .9 + s_ * .2, .3), (2.75, .9 + s_ * .05, .6)], .028) for s_ in (-1, 1)]; return
    a, v = A[0], V(); z = mat('soil', '#b0905f') if e < 5 else mat('soil', '#a8977a') if e == 5 else mat('concrete', '#8f8f8a') if e < 8 else mat('panel', '#7f858c') if e == 8 else mat('panel', '#5a5488'); box(z, .05, .05, 0, 2.9, 2.9, .014, .004)
    if e <= 3:  # sahra ordugâhı: çadır sıraları, şarampol, gözetleme kulesi, talim
        c = ('#b98d62', '#d8cbb0', '#ece2cc')[e - 1]; ta = mat('block', '#a39a88')
        if e == 1: cit_(.05, .2, 1.05, 2.72, '#7a5636'); cit_(1.8, .2, 1.1, 2.72, '#7a5636')
        elif e == 2: sarampol(.06, 2.92, 1.15, 2.92); sarampol(1.75, 2.92, 2.92, 2.92); sarampol(2.92, .2, 2.92, 2.92)
        else: [(box(ta, *q, .005), mazgal(q[0], q[1], .3, q[3], q[4], ta, .045)) for q in ((.05, 2.84, 0, 1.08, .09, .3), (1.78, 2.84, 0, 1.14, .09, .3), (2.84, .2, 0, .09, 2.7, .3))]; [burc(p, q, .13, .5, ta, True) for p, q in ((1.13, 2.88), (1.78, 2.88), (2.88, 2.88), (2.88, .2))]
        if a == 'mogol': [ger(.35 + i * .58, .35, .25, .42, 0, 2) for i in range(4)]; [ger(.35, .95 + i * .58, .25, .42, 0, 2) for i in range(2)]; ger(1.15, 1.15, .38, .62, 0, 3)
        elif e == 3: uzun(.12, .12, 2.2, .55, .46, 1, 3, 0, 'y'); [cadir(.15, .85 + i * .5, .5, .4, .36, c) for i in range(3)]; otag(1.15, 1.25, .34, .78)
        else: [cadir(.15 + i * .62, .15, .5, .42, .36, c) for i in range(3)]; [cadir(.15, .75 + i * .55, .5, .42, .36, c) for i in range(3)]; otag(1.15, 1.1, .34, .78)
        gozetleme(2.65, .4, .85); gozetleme(.35, 2.6, .85) if e > 1 else None; takim(1.7, 1.15, 5, 3, .17); rack(.95, 1.75); [target(2.0 + i * .32, 2.2) for i in range(3)]; [asker(2.05 + i * .32, 2.62) for i in range(2)]; fire(1.2, 2.25, .01, .55); [box(w_, 1.16 + i * .55, 2.86, 0, .07, .07, .5, .004) for i, w_ in enumerate((wood(), wood()))]; bayrak(1.2, 2.72, 0, 1.2); bayrak(1.72, 2.72, 0, 1.2); [crate(1.75 + i * .2, .2, 0, .16) for i in range(3)]; return
    if e in (4, 5):  # taş kışla: avluyu çeviren uzun koğuşlar, geniş talim meydanı, top dizisi
        D = {('osmanli', 4): mat('ashlar', '#d2bd94'), ('osmanli', 5): mat('plaster', '#e3c46a'), ('rus', 5): mat('plaster', '#d9b25a')}.get((a, e)); uzun(.12, .12, 2.5, .55, .42 if e == 4 else .68, 1 if e == 4 else 2, e, 0, 'y', None, D); uzun(.12, .67, .55, 2.0, .42 if e == 4 else .68, 1 if e == 4 else 2, e, 0, 'x', None, D)
        if e == 4: revak(.75, .2, .0, 1.8, .47, .26, TAS(), 9, .14) if a in ('osmanli', 'ispanyol', 'britanya') else None; otag(1.05, 2.35, .28, .62)
        else: saatkule(.39, .39, .2, 1.15, 5, D)
        (gozetleme(2.72, .42, .95) if e == 4 else None); takim(1.15, 1.15, 7, 4, .17); [field_gun(1.5 + i * .42, 2.3, .8, e == 4) for i in range(3)]; asker(2.5, 1.35); asker(2.5, 1.55); m = TAS() if e == 4 else mat('brick', '#8f4330') if a == 'britanya' else TAS(); [box(m, *q, .2, .005) for q in ((.12, 2.84, 0, 1.0, .08), (1.8, 2.84, 0, 1.1, .08), (2.84, .7, 0, .08, 2.2))]; [(box(m, p, 2.8, 0, .14, .14, .5, .005), ball(m, p + .07, 2.87, .56, .06, 3)) for p in (1.1, 1.7)]; bayrak(1.05, 2.72, 0, 1.3); bayrak(1.95, 2.72, 0, 1.3); [crate(1.15 + i * .2, .78, 0, .15) for i in range(0)]; rack(2.35, .78); return
    if e == 6:  # üs: uzun koğuşlar, hangar, tank parkı, tel örgü, helikopter pisti
        h = mat('paint', '#77805a'); [uzun(.15, .15 + j * .55, 1.25, .38, .34, 2, 6, 0, 'x', None, mat('concrete', '#c9c2a8'), False, False) for j in range(2)]
        def hangar(x, y, w, d, r):
            n = 20; P = [(y + d / 2 + math.cos(math.pi * i / n) * d / 2, math.sin(math.pi * i / n) * r) for i in range(n + 1)]; put(mat('metal', '#8f987c', rust=.2), [(X, p, q) for X in (x, x + w) for p, q in P], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], 0, True); put(mat('concrete', '#a8a590'), [(x + w - .01, p, q) for p, q in P], [tuple(range(n + 1))]); box(mat('metal', '#3d4247'), x + w - .012, y + d * .2, 0, .02, d * .6, r * .68, .002); [tube(mat('metal', '#777f66'), (x + w * i / 6, *P[j]), (x + w * i / 6, *P[j + 1]), .008, seg=5) for i in range(7) for j in range(n)]
        hangar(1.6, .15, 1.1, .8, .5); [tank_veh(.5 + i * .62, 1.72, .85, '#5a6340', v) for i in range(2)]; lathe(mat('concrete', '#6f7274'), 2.3, 2.25, [(.48, .014), (.48, .024), (.001, .026)], 40, 'auto'); torus(mat('paint', '#f0ece0'), (2.3, 2.25, .024), .4, .012); [box(mat('paint', '#f0ece0'), *q, .03, .003, 0) for q in ()]; [box(mat('paint', '#f0ece0'), 2.3 + p, 2.25 - .17, .024, .045, .34, .006, 0) for p in (-.14, .1)]; box(mat('paint', '#f0ece0'), 2.2, 2.235, .024, .2, .04, .006, 0)
        takim(.3, 2.3, 6, 3, .17); wi = mat('metal', '#9aa4a9'); [(tube(wi, (p, 2.92, 0), (p, 2.92, .3), .007), tube(wi, (2.92, p, 0), (2.92, p, .3), .007)) for p in [.06 + i * .22 for i in range(14)]]; [(tube(wi, (.06, 2.92, z_), (2.92, 2.92, z_), .003, seg=4), tube(wi, (2.92, .06, z_), (2.92, 2.92, z_), .003, seg=4)) for z_ in (.06, .12, .18, .24, .3)]; [(tube(wi, (p, q, 0), (p, q, .85), .02), box(mat('paint', '#6c7556'), p - .1, q - .1, .85, .2, .2, .14, .004), box(cam(6), p - .102, q - .102, .9, .204, .204, .06, 0), box(mat('paint', '#4d5540'), p - .12, q - .12, .99, .24, .24, .02, .003)) for p, q in ((2.8, 1.1), (.18, 1.25))]; bayrak(1.5, 1.2, 0, 1.3); dish(.35, .35, .36, .8); return
    if e == 7:  # siber üs: açılan hangarlar, robot taburu, insansız uçak pisti
        m = mat('paint', '#4f5b64', coat=.4); gl = mat('glow', i_()['isik'], p=5)
        for x in (.15, 1.1, 2.05): box(m, x, .15, 0, .8, .85, .5, .03); box(mat('metal', '#20262c'), x + .08, 1.0, .02, .64, .012, .38, .004); [box(mat('metal', '#3d4850'), x + .08, 1.008, .06 + i * .07, .64, .008, .012, 0) for i in range(5)]; box(gl, x + .02, 1.002, .44, .76, .008, .018, 0); solar(x + .1, .3, .51, .6, .45, .06)
        [mech(.45 + i * .62, 1.45, .5, v) for i in range(3)]; [(cyl(mat('metal', '#2d353c'), p, q, .014, .22, .01), torus(gl, (p, q, .026), .2, .006), [(tube(mat('metal', '#20262c'), (p, q, .12), (p + math.cos(k) * .13, q + math.sin(k) * .13, .13), .01), cyl(mat('metal', '#8d969b'), p + math.cos(k) * .13, q + math.sin(k) * .13, .135, .06, .005)) for k in (.785, 2.36, 3.93, 5.5)], ball(mat('paint', v), p, q, .12, .05, 3, (1.3, 1, .6))) for p, q in ((2.55, 1.45), (2.55, 2.0), (2.55, 2.55))]; takim(.3, 2.1, 7, 4, .18); [(box(m, p, q, 0, .1, .1, .6, .01), box(gl, p - .003, q - .003, .5, .106, .106, .04, 0)) for p, q in ((.08, 2.82), (2.82, 2.82), (1.65, 2.82))]; bayrak(2.1, 2.6, 0, 1.2); return
    if e == 8:  # koloni üssü: zırhlı sığınaklar, iniş pistleri, taret
        p = mat('panel', '#c9cdd2'); [(box(p, .15 + i * .72, .15, 0, .6, .8, .32, .05), box(mat('metal', '#3d4650'), .22 + i * .72, .94, .02, .46, .02, .24, .006), box(mat('paint', v), .15 + i * .72, .2, .322, .6, .08, .004, 0)) for i in range(3)]; pod(2.55, .5, .32, .3); [(lathe(mat('metal', '#5b636b'), x, y, [(.46, 0), (.46, .05), (.42, .07)], 40, 'auto'), torus(mat('glow', '#ffb04a', p=6), (x, y, .07), .38, .008), fighter(x, y, .14, .42, v)) for x, y in ((.7, 1.6), (1.75, 1.6))]; takim(.3, 2.35, 6, 3, .18); lathe(p, 2.5, 1.55, [(.2, 0), (.16, .22)], 24); obox(p, (2.5, 1.55, .32), (.26, .3, .18), (0, 0, 45), .03); [tube(mat('metal', '#3d4650'), (2.5 + k, 1.55 - k, .33), (2.75 + k, 1.8 - k, .45), .022) for k in (-.05, .05)]; [crate_s(1.75 + i * .27, 2.5, 0, v) for i in range(3)]; bayrak(1.55, 2.75, 0, 1.0); bayrak(2.8, 2.75, 0, 1.0); return
    iv, g = IV(), GOLD(); gl = mat('glow', i_()['isik'], p=5)  # yıldız tersanesi: gemi kızakları, enerji kapısı
    [(lathe(mat('metal', '#3b3560'), x, y, [(.55, 0), (.55, .06), (.48, .09)], 48, 'auto'), torus(gl, (x, y, .09), .44, .008), starship(x, y, .22, .48, v)) for x, y in ((.75, 1.65), (1.95, 1.65))]
    for x in (.3, 1.15, 2.0): [path(iv, [(x + math.sin(t) * .0, .25 + .6 * k / 10, .1 + .75 * math.sin(math.pi * k / 10)) for k in range(11)], .05) for t in (0,)]; [path(iv, [(x + q, .25 + .6 * k / 10, .1 + .75 * math.sin(math.pi * k / 10)) for k in range(11)], .035) for q in (.25, .5)]; box(mat('clear', '#b9a2ff', a=.3), x, .5, .05, .5, .04, .6, 0)
    spire_0(2.72, .45, .2, .9, i_()['isik'], 0, False); takim(.35, 2.4, 9, 3, .19); [lathe(g, p, 2.82, [(.06, 0), (.03, .1), (.025, .6), (.05, .66)], 16) for p in (.15, 1.5, 2.8)]; [ball(mat('gem', i_()['isik'], p=2), p, 2.82, .73, .05, 3) for p in (.15, 1.5, 2.8)]; bayrak(2.5, 2.6, 0, 1.0)


# ------------------------------------------------------------ KOMUTA: mazgallı karargâh, sancaklar, işaret kulesi
def komuta_m(e):
    a, v = A[0], V(); yard(e, 2)
    if e == 1 or (a == 'mogol' and e < 4): otag(.85, .85, .62, 1.15); [tus(1.6, .5 + i * .28, .03, .85) for i in range(3)]; [bayrak(.35 + i * .4, 1.75, .03, .95, .7) for i in range(3)]; [asker(1.15 + i * .25, 1.5 - i * .25 + .1, .03) for i in range(2)]; lathe(mat('hide', '#8a3a2a'), 1.55, 1.6, [(.1, .03), (.13, .12), (.11, .22)], 18); cyl(mat('hide', '#e6d8b8'), 1.55, 1.6, .22, .11, .008); return
    if a == 'cing' and e < 5:  # davul kulesi: eğimli taş kaide üstünde iki kat saçaklı köşk
        m = mat('block', '#8a857a'); put(m, [(.2, .2, .03), (1.65, .2, .03), (1.65, 1.55, .03), (.2, 1.55, .03), (.3, .3, .65), (1.55, .3, .65), (1.55, 1.45, .65), (.3, 1.45, .65)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], .006); mazgal(.3, .3, .65, 1.25, 1.15, m, .05); fbox(mat('soil', '#1c1611'), 'y', .2, .2, 1.45, 1.35, .58, .03, .3, .4, .002, .06, 0); uzun(.45, .45, .95, .85, .36, 1, e, .67, None, None, None, None, False); sacak(.45, .45, 1.03, .95, .85, .2, '#c98f2a', .16, .12); uzun(.58, .57, .7, .6, .3, 1, e, 1.16, None, None, None, None, False); sacak(.58, .57, 1.46, .7, .6, .34, '#c98f2a', .16, .14); [bayrak(.3 + i * .33, 1.78, .03, .95, .65) for i in range(0, 5, 1) if i not in (1, 2)]; [asker(p, 1.68, .03) for p in (.7, 1.15)]; [fener(p, 1.6, .5) for p in (.25, 1.6)]; return
    if e < 5:  # iç kale: kalın taş gövde, mazgal, köşe burçları
        m = mat('block', {2: '#a39a88', 3: '#9a9184', 4: '#b5a888'}[e]); h = .75 + .06 * e; box(m, .3, .3, .03, 1.15, 1.15, h, .008); windows(.3, .3, .25, 1.15, 1.15, h - .2, 2.6, 1, .05, .2, TAS(), cam(e), arch=True); mazgal(.3, .3, h + .03, 1.15, 1.15, m); [burc(p, q, .16, h + .18, m, e > 2) for p, q in ((1.45, 1.45), (.32, 1.45), (1.45, .32))]; door(.3, .3, 1.15, 1.15, .45, .24, .38, mat('vplanks', '#4a2c1a'), TAS(), .03)
        fbox(mat('cloth', v), 'y', .3, .3, 1.15, 1.15, .18, .35, .16, .4, .012, .01, 0); fbox(mat('cloth', v), 'y', .3, .3, 1.15, 1.15, .8, .35, .16, .4, .012, .01, 0); fbox(mat('cloth', v2_()), 'x', .3, .3, 1.15, 1.15, .5, .35, .18, .4, .012, .01, 0); box(m, .55, .55, h, .5, .5, .5, .006); mazgal(.55, .55, h + .5, .5, .5, m, .05); bayrak(.8, .8, h + .5, .8, 1.2)
        box(mat('planks', '#8a5c38'), .9, 1.66, .03, .4, .24, .13, .004); box(mat('cloth', '#e6d8b0'), .94, 1.69, .16, .32, .18, .004, 0); [asker(p, q, .03) for p, q in ((.8, 1.78), (1.42, 1.78), (1.75, 1.0))]; bayrak(.14, 1.86, .03, 1.3, .9); bayrak(1.86, .2, .03, 1.1, .8); return
    if e == 5:  # kurmay binası: simetrik cephe, ortada kule, telgraf direği, önünde toplar
        uzun(.2, .25, 1.6, .85, .8, 2, 5, .03, None); z = alinlik(.72, 1.1, .56, .5, 4, .03, TAS(), .16); box(duvar(5), .78, .45, .8, .44, .44, .55, .005); saat(1.0, .67, .22, 1.12, .13); mazgal(.78, .45, 1.35, .44, .44, TAS(), .05); bayrak(1.0, .67, 1.35, .75, 1.2); [field_gun(.5 + i * 1.0, 1.68, .75) for i in range(2)]; [asker(p, 1.5, .03) for p in (.75, 1.25)]; tube(wood(), (1.85, .5, 0), (1.85, .5, 1.1), .014); [tube(wood(), (1.72, .5, z_), (1.98, .5, z_), .01) for z_ in (.95, 1.05)]; [lamp(p, 1.88, 5) for p in (.2, 1.8)]; return
    if e == 6:  # genelkurmay: eğimli beton kütle, anten ormanı
        m = mat('concrete', '#a8a69c'); [prism(m, [(.2 + k, .2 + k), (1.6 - k, .2 + k), (1.6 - k, 1.5 - k), (.2 + k, 1.5 - k)], .03 + i * .2, .15, .008) for i, k in enumerate((0, .05, .1, .15))]; [box(cam(6), .22 + k, .22 + k, .18 + i * .2, 1.36 - 2 * k, 1.26 - 2 * k, .06, 0) for i, k in enumerate((0, .05, .1))]; box(m, .55, .5, .8, .6, .55, .3, .01); dish(.75, .75, 1.1, 1.3); dish(1.15, .55, .8, .7); r = mat('paint', '#b8392f'); [tube(r if i % 2 else mat('paint', '#efe8dc'), (1.35, .4, .8 + i * .14), (1.35, .4, .94 + i * .14), .014 - i * .001) for i in range(8)]; door(.2, .2, 1.4, 1.3, .55, .3, .17, mat('metal', '#2f353a'), m, .03); [asker(p, 1.7, .03) for p in (.7, 1.15)]; car(1.5, 1.52, '#4d5a38'); [flag_0(.25 + i * .2, 1.85, .03, .9, c, .7, '#c9ced0') for i, c in enumerate((v, '#efe8dc', v2_()))]; return
    if e == 7:  # harekât merkezi: ince gövde üstünde halka köprüüstü
        m = mat('paint', '#4f5b64', coat=.4); gl = mat('glow', i_()['isik'], p=5); prism(m, [(.25, .25), (1.6, .25), (1.75, .4), (1.75, 1.6), (1.6, 1.75), (.25, 1.75)], .03, .3, .02); tube(m, (.95, .95, .3), (.95, .95, 1.2), .2, .15, 30); lathe(mat('glass', '#0d2430', sky='#5fb0c8', lit=.15, glow='#ffd48a', power=.8, cell=.03), .95, .95, [(.2, 1.1), (.55, 1.28), (.55, 1.42), (.3, 1.5)], 44); [torus(gl, (.95, .95, z_), r_, .01) for z_, r_ in ((1.28, .56), (1.43, .56), (.34, .5))]; lathe(m, .95, .95, [(.32, 1.49), (.28, 1.56), (.02, 1.6)], 30); tube(mat('metal', '#c5ccd2'), (.95, .95, 1.55), (.95, .95, 2.05), .012, .004); dish(1.5, .5, .33, .8); levha('y', .5, 1.76, .1, .8, .16, i_()['isik']); takim(1.0, 1.84, 0, 0); bayrak(.14, 1.86, .03, 1.2, .9); return
    if e == 8: p = mat('panel', '#d3d7da'); lathe(p, .9, .9, [(.72, .03), (.68, .3), (.5, .36)], 8, False); ball(mat('panel', '#eceef0', w=.14, h=.14), .9, .9, .78, .48, 5); torus(mat('paint', v), (.9, .9, .42), .5, .025); [dish(x, y, .03, 1.0) for x, y in ((1.65, .55), (.5, 1.68))]; [tube(mat('metal', '#aab2ba'), (x, y, .3), (x, y, 1.5), .012, .003) for x, y in ((1.4, 1.25), (1.25, 1.4))]; door(.3, .3, 1.2, 1.26, .55, .2, .2, mat('paint', v), p, .03); bayrak(1.85, 1.3, .03, 1.1, .9); [asker(1.5 + i * .15, 1.75 - i * .15, .03) for i in range(3)]; return
    iv, g = IV(), GOLD(); lathe(mat('metal', '#3b3560'), .95, .95, [(.85, .03), (.85, .1), (.7, .14)], 8, False); [path(iv, [(.95 + math.cos(q) * r_, .95 + math.sin(q) * r_, z_) for r_, z_ in ((.72, .1), (.62, .5), (.35, .9), (.3, 1.2), (.5, 1.5))], .05) for q in [i * 1.2566 + .3 for i in range(5)]]; ball(mat('gem', i_()['isik'], p=1.3), .95, .95, 1.1, .2, 4); [torus(g, (.95, .95, 1.1), .32 + k * .1, .012, (.5 * k + .2, .4)) for k in range(2)]; torus(mat('glow', i_()['isik'], p=5), (.95, .95, .15), .6, .01); takim(1.4, 1.6, 2, 2, .17); bayrak(.14, 1.86, .03, 1.2, .9)
v2_ = lambda: i_()['ikinci']


# ------------------------------------------------------------ DEPO: geniş kapılı ambar, istif, araba
def depo_m(e):
    a = A[0]
    if e == 1:  # kuyu ambarlar ve ayaklı silolar
        for x, y, r in ((.5, .5, .32), (1.2, .45, .3), (.45, 1.2, .3)): [rock(mat('rock', '#a39a8a'), x + math.cos(q) * r * .8, y + math.sin(q) * r * .8, 0, .07) for q in (0, 1.57, 3.14, 4.7)]; cyl(mat('planks', '#7d5a38'), x, y, .08, r, .03); lathe(mat('mud', i_()['duvar'][0][1] if a != 'mogol' else '#c2a078'), x, y, [(r * .9, .11), (r * .98, .35), (r * .9, .6)], 30); conical(mat('thatch', '#a5894a'), x, y, .58, r * 1.2, .36, .05); obox(mat('vplanks', '#5b3a26'), (x + r * .68, y + r * .68, .34), (.03, .15, .18), (0, 0, 45), .003)
        [pot(.95 + (i % 4) * .2, 1.25 + i // 4 * .24, 0, 1.3) for i in range(8)]; [sack(1.72, .9 + i * .13, 0, 1.1) for i in range(3)]; halk(1.6, 1.75); return
    if e < 5:  # ahır çatılı büyük ambar; yük vinci, açık kapı
        m = {2: TAS(), 3: mat('vplanks', '#7a5638'), 4: mat('brick', '#a8664a')}[e] if a not in ('mogol', 'rus') else mat('wood', '#80583a'); h = .5; box(mat('block', '#8f897d'), .15, .15, 0, 1.35, 1.05, .08, .008); box(m, .18, .18, .08, 1.29, .99, h, .005); r = mat('tile', '#9c6048') if a in ('osmanli', 'ispanyol') else mat('slate', '#5b6068') if a in ('britanya',) else mat('tile', '#6b6f6a') if a == 'cing' else mat('planks', '#6b4a30')
        gable(r, .18, .18, .58, 1.29, .99, .5, m, wood('#3b281a'), .09, .06, .06, 'flat' if a in ('britanya', 'rus', 'mogol') else 'round'); fbox(mat('soil', '#17110c'), 'x', .18, .18, 1.29, .99, .32, .05, .36, .42, .004, .01, 0); [fbox(mat('vplanks', '#5b3a26'), 'x', .18, .18, 1.29, .99, u, .05, .2, .42, .03, .02, .003) for u in (.11, .69)]; fbox(mat('vplanks', '#5b3a26'), 'x', .18, .18, 1.29, .99, .4, .68, .2, .2, .02, .02, .003); tube(wood('#3b281a'), (1.4, .675, 1.0), (1.78, .675, 1.0), .02); tube(mat('straw', '#b9a06a'), (1.72, .675, 1.0), (1.72, .675, .55), .005); sack(1.72, .675, .47, 1.1); [fbox(mat('soil', '#17110c'), 'y', .18, .18, 1.29, .99, .12 + i * .3, .36, .1, .1, .004, .01, 0) for i in range(4)]
        [barrel(.25 + (i % 5) * .18, 1.42 + i // 5 * .2, 0, .08, .2) for i in range(7)]; [crate(1.2 + (i % 2) * .24, 1.45 + i // 2 * .0, i // 2 * .2, .2) for i in range(4)]; cart(1.55, .95, '#c9a24a'); [sack(.95 + i * .13, 1.78, 0, 1.1) for i in range(3)]; halk(1.68, 1.72, V()); return
    if e == 5:  # antrepo: testere dişli çatı, yükleme rampası, ray
        m = mat('brick', '#8c4630'); box(m, .15, .15, 0, 1.7, 1.05, .6, .005); [fbox(mat('vplanks', '#3f5f4c'), 'y', .15, .15, 1.7, 1.05, .12 + i * .42, .1, .26, .34, .012, .02, .003) for i in range(4)]; windows(.15, .15, .3, 1.7, 1.05, .25, 3, 1, .14, .14, TAS(), cam(5), lambda s_, i, j, n: s_ == 'y')
        for i in range(4): x = .15 + i * .425; put(mat('slate', '#5b6068'), [(x, .12, .6), (x + .425, .12, .6), (x + .02, .12, .85), (x, 1.23, .6), (x + .425, 1.23, .6), (x + .02, 1.23, .85)], [(0, 1, 2), (3, 4, 5), (1, 2, 5, 4), (0, 2, 5, 3)], .003)
        box(mat('planks', '#8a5c38'), .15, 1.2, 0, 1.7, .22, .1, .004); [crate(.25 + i * .3, 1.22, .1, .17) for i in range(3)]; [barrel(1.25 + i * .17, 1.31, .1, .07, .17) for i in range(3)]; [tube(mat('metal', '#8a8d90'), (.05, y, .03), (1.95, y, .03), .008) for y in (1.6, 1.78)]; [box(wood('#4a3322'), .1 + i * .15, 1.54, 0, .06, .3, .02, .002) for i in range(13)]; box(mat('paint', V()), .5, 1.58, .1, .75, .22, .22, .006); [wheel(.6 + i * .18, 1.81, .07, .06, 'y') for i in range(4)]; heap(.87, 1.69, .1, '#3a3430', None, 8); halk(1.5, 1.68); return
    return BINA['depo'](e)


# ------------------------------------------------------------ SOSYAL ALAN: dönemin halk eğlencesi
def sosyal_m(e):
    a, v, v2 = A[0], V(), V2(); P5 = ((.35, 1.5), (.55, 1.62), (1.45, 1.55), (1.6, 1.35), (1.2, 1.75), (.9, 1.72)); t = BEY()
    if e == 0: [rock(mat('rock', '#8d8478'), .95 + math.cos(q) * .62, .95 + math.sin(q) * .62, 0, .1) for q in [i * .628 for i in range(10)]]; fire(.95, .95, 0, 1.3); [halk(.95 + math.cos(q) * .42, .95 + math.sin(q) * .42, '#8a5f3a') for q in (.2, 1.2, 2.2, 3.4, 4.4, 5.4)]; [(tube(wood('#6b4a30'), (x, y, 0), (x, y, .8), .035), ball(mat('bone', '#e8dfc8'), x, y, .86, .06, 3)) for x, y in ((.3, .3), (1.65, .3), (.3, 1.65))]; lathe(mat('hide', '#8a3a2a'), 1.6, 1.5, [(.09, 0), (.12, .1), (.1, .2)], 18); return
    if e == 1 or (e == 2 and a in ('mogol', 'rus', 'britanya')):  # şölen ateşi
        cim(.06, .06, 1.88, 1.88, '#8f9a55'); fire(.95, .95, .02, 1.5)
        if a == 'britanya': s = mat('rock', '#9a9488', moss=.3); [obox(s, (.95 + math.cos(q) * .72, .95 + math.sin(q) * .72, .22), (.09, .17, .46), (0, 0, math.degrees(q)), .02) for q in [i * .785 for i in range(8)]]; [obox(s, (.95 + math.cos(q) * .71, .95 + math.sin(q) * .71, .48), (.1, .5, .07), (0, 0, math.degrees(q)), .015) for q in (3.53, 4.32, 5.1)]
        elif a == 'mogol': otag(.4, .4, .3, .6); [tus(1.3 + i * .2, .25, 0, .8) for i in range(3)]
        elif a == 'cing': [(tube(mat('paint', '#8a2018'), (x, .3, 0), (x, .3, .5), .025)) for x in (.4, .95, 1.5)]; tube(mat('paint', '#8a2018'), (.35, .3, .48), (1.55, .3, .48), .022); [lathe(mat('metal', '#5f8a70', metal=.6), .55 + i * .27, .3, [(.05, .22), (.04, .32), (.02, .38)], 14) for i in range(4)]
        elif a == 'rus': [tube(wood('#c9a070'), (.3 + i * .1, .3, 0), (.3 + i * .1, .3, .6 + .1 * (i % 2)), .025) for i in range(5)]; logs(1.3, .3, 3, .5, .05)
        else: [column(.35 + i * .3, .3, 0, .5, .035, mat('paint', '#a8402c')) for i in range(5)]; box(mat('planks', '#6a4a2e'), .25, .18, .5, 1.4, .24, .04, .003)
        [halk(.95 + math.cos(q) * .45, .95 + math.sin(q) * .45, (v, '#d0a040', '#e0d6c0', v2)[i % 4]) for i, q in enumerate((.1, .8, 1.5, 2.3, 3.2, 4.2, 5.2))]; lathe(mat('hide', '#8a3a2a'), 1.6, 1.6, [(.09, 0), (.12, .1), (.1, .2)], 18); [pot(.3 + i * .12, 1.7, 0) for i in range(3)]; return
    if a == 'osmanli':
        if e == 2: yol_(.1, .1, 1.8, 1.8, 3); m = TAS(); box(m, .6, .4, 0, .7, .35, .75, .006); hip(mat('metal', '#8d9aa2', metal=.35), .6, .4, .75, .7, .35, .16, .14, .1, .2, 'flat'); fbox(mat('paint', '#1f6f8c'), 'y', .6, .4, .7, .35, .15, .2, .4, .4, .006, .01, 0); havuz(.65, .76, .6, .25); tree(.4, 1.3, 0, 1.1, '#4f7a34'); [bank(.9 + i * .4, 1.5) for i in range(2)]; kalabalik(P5); return
        if e == 3:  # hamam: alçak taş kütle, fil gözü delikli kubbeler, külhan bacası
            m = mat('block', '#c0ad88'); box(m, .15, .15, 0, 1.55, 1.1, .42, .006); g = mat('mud', '#c9a082')
            for x, y, r in ((.55, .7, .4), (1.25, .48, .24), (1.25, .95, .22)): lathe(m, x, y, [(r, .42), (r, .5)], 8, False); dome(g, x, y, .5, r * .95, r * .62); [(lambda q, b: ball(mat('glow', '#ffe2a0', p=1.5), x + math.cos(q) * r * .96 * math.cos(b), y + math.sin(q) * r * .96 * math.cos(b), .5 + r * .63 * math.sin(b), .016, 2))(k * .785 + b * 2, b) for b in (.45, .85, 1.2) for k in range(8)]
            box(mat('brick', '#a8664a'), .2, .2, .42, .14, .14, .6, .004); fbox(mat('vplanks', '#5b3a26'), 'y', .15, .15, 1.55, 1.1, .62, .02, .2, .3, .012, .02, .002); fbox(mat('paint', '#1f6f8c'), 'y', .15, .15, 1.55, 1.1, .55, .33, .34, .06, .008, .01, 0); fiskiye(.5, 1.6, .18); camasir(1.1, 1.5, .55); kalabalik(((.95, 1.6), (1.0, 1.42), (1.6, 1.75))); return
        if e == 4:  # kahvehane: geniş saçaklı ahşap köşk, çınar, sedirler
            uzun(.15, .15, 1.3, .7, .42, 1, 4, 0, None, None, mat('wood', '#8a5a38')); revak(.15, .15, 0, 1.3, .7, .28, wood('#5b3a26'), 6, .25); put(mat('tile', '#a8553c'), [(.08, .85, .46), (1.52, .85, .46), (1.52, 1.18, .36), (.08, 1.18, .36)], [(0, 1, 2, 3)]); tree(1.65, 1.2, 0, 1.35, '#4f7a34'); [(box(mat('planks', '#8a5c38'), x, y, 0, .32, .14, .07, .003), box(mat('cloth', v if i % 2 else v2), x + .01, y + .01, .07, .3, .12, .025, .008)) for i, (x, y) in enumerate(((.2, 1.3), (.65, 1.35), (.25, 1.65), (.75, 1.7)))]; [(cyl(mat('metal', '#c98f4a', polish=1), x, y, .08, .05, .008), tube(wood(), (x, y, 0), (x, y, .08), .008)) for x, y in ((.56, 1.52), (1.05, 1.55))]; lathe(mat('metal', '#c98f4a', polish=1), 1.3, 1.55, [(.05, .0), (.06, .1), (.03, .16), (.02, .24)], 14); kalabalik(((.35, 1.5), (.75, 1.55), (1.15, 1.75), (1.45, 1.7))); return
        if e == 5: park(e); return
    if a == 'britanya':
        if e == 3: govde(.15, .2, 1.15, .85, .62); levha('x', 1.42, .5, .42, .26, .2, '#c9952f'); tube(wood(), (1.3, .63, .64), (1.46, .63, .64), .01); [(box(mat('planks', '#8a5c38'), .3 + i * .5, 1.4, .1, .34, .12, .015, .002), [box(mat('planks', '#7a4f30'), .3 + i * .5, 1.4 + q, .05, .34, .05, .012, .002) for q in (-.09, .16)], [tube(wood(), (.34 + i * .5 + q, 1.46, 0), (.34 + i * .5 + q, 1.46, .1), .01) for q in (0, .26)]) for i in range(3)]; [barrel(1.45 + (i % 2) * .17, .95 + i // 2 * .17, 0, .075, .18) for i in range(4)]; kalabalik(((.45, 1.6), (.7, 1.3), (1.0, 1.62), (1.35, 1.72), (1.65, 1.5))); tree(1.7, .3, 0, .7, '#4f7434'); return
        if e == 4:  # yuvarlak ahşap tiyatro
            n = 20; x = y = .95; r, k = .78, .5; w, b = mat('plaster', '#ece2cc'), wood('#33251a')
            for i in range(n):
                p, q = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; c, s_ = (math.cos(p), math.sin(p)), (math.cos(q), math.sin(q)); put(w, [(x + c[0] * r, y + c[1] * r, 0), (x + s_[0] * r, y + s_[1] * r, 0), (x + s_[0] * r, y + s_[1] * r, .72), (x + c[0] * r, y + c[1] * r, .72), (x + c[0] * k, y + c[1] * k, 0), (x + s_[0] * k, y + s_[1] * k, 0), (x + s_[0] * k, y + s_[1] * k, .72), (x + c[0] * k, y + c[1] * k, .72)], [(0, 1, 2, 3), (4, 5, 6, 7)]); tube(b, (x + c[0] * r, y + c[1] * r, 0), (x + c[0] * r, y + c[1] * r, .72), .016, seg=6); [tube(b, (x + c[0] * r, y + c[1] * r, z_), (x + s_[0] * r, y + s_[1] * r, z_), .012, seg=6) for z_ in (.02, .26, .5, .71)]
                slope_tiles(mat('thatch', '#a5894a'), (x + c[0] * r * 1.08, y + c[1] * r * 1.08, .7), (x + s_[0] * r * 1.08, y + s_[1] * r * 1.08, .7), (x + s_[0] * (r + k) / 2, y + s_[1] * (r + k) / 2, .92), (x + c[0] * (r + k) / 2, y + c[1] * (r + k) / 2, .92), .05, .055, 'flat'); slope_tiles(mat('thatch', '#a5894a'), (x + c[0] * k * .95, y + c[1] * k * .95, .72), (x + s_[0] * k * .95, y + s_[1] * k * .95, .72), (x + s_[0] * (r + k) / 2, y + s_[1] * (r + k) / 2, .92), (x + c[0] * (r + k) / 2, y + c[1] * (r + k) / 2, .92), .05, .055, 'flat')
            box(mat('planks', '#8a5c38'), .7, .6, 0, .5, .35, .3, .004); gable(mat('thatch', '#a5894a'), .65, .5, .75, .6, .35, .3, w, b, .05, .05, .05, 'flat'); bayrak(.95, .68, 1.0, .5, .8); obox(mat('vplanks', '#5b3a26'), (x + r * .708, y + r * .708, .17), (.03, .24, .34), (0, 0, 45), .004); kalabalik(((1.7, 1.5), (1.55, 1.75), (1.8, 1.75), (1.35, 1.85))); return
        if e == 5: park(e); return
    if a == 'mogol' and e < 6:  # naadam: okçuluk, güreş, at yarışı
        cim(.06, .06, 1.88, 1.88, '#8f9a48'); cyl(mat('soil', '#b0905f'), .75, 1.05, .02, .4, .008); halk(.7, 1.05, v, .02, 1.1); halk(.8, 1.05, v2, .02, 1.1); [target(1.35 + i * .22, .35, .9) for i in range(2)]; [asker(1.4 + i * .22, 1.1, .02, 1, v, False) for i in range(2)]; [(tube(wood(), (.1 + i * .25, 1.9, 0), (.1 + i * .25, 1.9, .2), .01), flag_0(.1 + i * .25, 1.9, 0, .32, (v, v2, '#e9c25a')[i % 3], .25)) for i in range(7)]; (ger(.4, .4, .32, .52, 0, 3) if e < 5 else otag(.4, .4, .34, .7)); [halk(.75 + math.cos(q) * .5, 1.05 + math.sin(q) * .5, (v, '#d0a040', '#e0d6c0')[i % 3]) for i, q in enumerate((.3, .9, 1.6, 2.3, 2.9))]; tus(.95, .3, 0, .9); m = mat('hide', '#8a5a34'); [(ball(m, x, y, .17, .07, 3, (1.6, .7, .8)), [tube(m, (x + p, y + q, .15), (x + p, y + q, 0), .012) for p in (-.07, .07) for q in (-.03, .03)], path(m, [(x + .09, y, .18), (x + .15, y, .28)], .025), ball(m, x + .18, y, .29, .027, 2, (1.6, .8, .8)), halk(x, y, c, .18, .7)) for x, y, c in ((1.25, 1.5, v), (1.6, 1.62, v2))]; return
    if a == 'cing' and e < 6:
        if e < 4:  # çay evi: göl üstünde köşk, kıvrık köprü
            cim(.06, .06, 1.88, 1.88); havuz(.2, .85, 1.5, .95, mat('rock', '#9a9488')); uzun(.25, .15, .95, .6, .42, 1, e, 0, 'y'); [tube(mat('paint', '#8a2018'), (1.2 + p, 1.25 + q, 0), (1.2 + p, 1.25 + q, .45), .016) for p in (-.2, .2) for q in (-.2, .2)]; box(mat('planks', '#8a5c38'), .95, 1.0, .08, .5, .5, .03, .003); sacak(1.0, 1.05, .45, .4, .4, .3, None or '#8a857a', .14, .14); path(mat('paint', '#a8281e'), [(.5 + .05 * k, 1.35, .08 + .12 * math.sin(math.pi * k / 9)) for k in range(10)], .02); box(mat('planks', '#9a6a40'), .5, 1.28, .09, .45, .14, .02, .002); tree(1.65, .4, 0, .8, '#d08fa0'); tree(.3, 1.85, 0, .4, '#5f8f4a'); [fener(x, y, .45) for x, y in ((1.35, .5), (.18, .95))]; halk(1.15, 1.2, v, .11); halk(1.3, 1.32, v2, .11); return
        # opera sahnesi
        yol_(.06, .06, 1.88, 1.88, 4); box(TAS(), .35, .2, 0, 1.2, .8, .24, .006); [tube(mat('paint', '#a8281e'), (x, y, .24), (x, y, .78), .025) for x in (.42, 1.48) for y in (.28, .92)]; box(mat('paint', '#a32a20'), .4, .22, .24, 1.1, .03, .54, .002); sacak(.38, .24, .78, 1.14, .72, .34, '#c98f2a' if e == 4 else '#4f8f5c', .15, .16); [fener(x, 1.05, .6) for x in (.25, 1.6)]; halk(.75, .7, '#d0a040', .24, 1.15); halk(1.1, .65, '#2c5f9c', .24, 1.15); [(box(mat('planks', '#7a4f30'), .4 + i * .32, 1.25 + j * .25, 0, .24, .07, .06, .002), halk(.52 + i * .32, 1.29 + j * .25, (v, '#3f6a8a', '#e0d6c0')[(i + j) % 3], .0)) for i in range(4) for j in range(3)]; return
    if a == 'rus' and e < 6:
        if e < 5:  # banya ve salıncak
            kutuk(.15, .2, 0, .95, .8, .5); gable(mat('planks', '#6b4a30'), .15, .2, .5, .95, .8, .42, mat('vplanks', '#8a6340'), mat('paint', '#f2ece0'), .1, .07, .08, 'flat'); door(.15, .2, .95, .8, .35, .2, .32, mat('vplanks', '#5b3a26'), t); box(mat('block', '#8f897d'), .35, .35, .7, .13, .13, .5, .004); [ball(mat('clear', '#ffffff', a=.25), .42 + i * .03, .42, 1.3 + i * .12, .07 + i * .025, 3) for i in range(3)]; cyl(mat('planks', '#8a5c38'), 1.45, .5, 0, .2, .22); cyl(mat('water', '#2f7f96'), 1.45, .5, .2, .18, .025); w = wood('#8a6340'); [tube(w, (x, 1.45 + q, 0), (x, 1.45, .7), .02) for x in (.6, 1.3) for q in (-.15, .15)]; tube(w, (.55, 1.45, .7), (1.35, 1.45, .7), .022); [tube(mat('straw', '#b9a06a'), (x, 1.45, .7), (x, 1.6, .2), .005) for x in (.8, 1.1)]; box(mat('planks', '#a8482a'), .76, 1.56, .18, .38, .09, .02, .002); halk(.88, 1.6, v, .2, .8); halk(1.02, 1.6, v2, .2, .8); logs(1.3, .85, 3, .45, .045); tree(1.7, 1.2, 0, .9, '#3f6340', 'conifer'); tree(1.75, 1.7, 0, .7, '#3f6340', 'conifer'); kalabalik(((.35, 1.35), (.4, 1.6), (1.5, 1.75))); return
        box(mat('plaster', '#d9b25a'), .2, .2, 0, 1.55, 1.0, .75, .005); windows(.2, .2, .05, 1.55, 1.0, .65, 3.4, 2, .1, .18, t, cam(5), lambda s_, i, j, n: s_ == 'y'); alinlik(.45, 1.2, 1.05, .6, 7, 0, t, .2); box(t, .17, .17, .74, 1.61, 1.06, .05, .004); hip(mat('metal', '#5f8f76', metal=.3), .2, .2, .79, 1.55, 1.0, .2, 0, .1, .2, 'flat'); [lamp(x, 1.8, 5) for x in (.25, 1.7)]; kalabalik(((.6, 1.7), (.8, 1.8), (1.1, 1.72), (1.35, 1.78))); levha('x', 1.77, .4, .2, .2, .3, '#a8281e'); return  # bale tiyatrosu
    if a == 'ispanyol' and e < 6:
        yol_(.06, .06, 1.88, 1.88, 3)
        if e == 4:  # avlu tiyatrosu (corral)
            uzun(.15, .15, 1.6, .4, .75, 2, 4); uzun(.15, .55, .4, 1.15, .75, 2, 4); box(mat('planks', '#8a5c38'), .65, .6, 0, 1.0, .45, .2, .004); box(mat('cloth', '#a32a20'), .65, .58, .2, 1.0, .03, .5, .002); halk(.95, .8, '#d0a040', .2, 1.15); halk(1.3, .78, v, .2, 1.15); [halk(.7 + i * .2, 1.25 + j * .2, (v, v2, '#e0d6c0', '#3f6a8a')[(i + j) % 4]) for i in range(5) for j in range(3)]; lamp(1.8, 1.8, 4); return
        fiskiye(.95, .95, .38, e)  # plaza: çeşme, portakal ağaçları, gitar
        [uzun(*q, .5, 1, e, 0, None) for q in ((.12, .12, 1.0, .28),)]; revak(.12, .12, 0, 1.0, .28, .28, t, 5, .12); [tree(x, y, 0, .55, '#5f8a3a', 'oak', '#e08a2a') for x, y in ((1.65, .35), (.3, 1.65), (1.7, 1.7))]; [masa(x, y, (v, v2)[i % 2]) for i, (x, y) in enumerate(((.35, .8), (1.4, 1.5), (1.65, 1.05)))]; kalabalik(((.55, 1.45), (.75, 1.55), (1.0, 1.6), (1.35, .6), (1.15, 1.72))); return
    if e == 2: cim(.06, .06, 1.88, 1.88); amfi(.95, .95, .85, 5); kalabalik(((.9, .95), (1.02, 1.0), (1.4, 1.5), (1.6, 1.35))); [tree(x, y, 0, .6, '#4b6a34', 'conifer') for x, y in ((1.7, .5), (.4, 1.7))]; return
    if e == 3: uzun(.15, .15, 1.2, .7, .45, 1, e, 0, 'y'); fiskiye(1.0, 1.4, .25, e); kalabalik(P5); return
    if e in (4, 5): park(e); return
    if e == 6: eglence(); return
    isik = i_()['isik']
    if e == 7:  # dijital park: holografik sahne, su oyunları
        cim(.06, .06, 1.88, 1.88, '#5f9a45'); [yol_(*q, 7, i * .003) for i, q in enumerate(((.85, .06, .2, 1.88), (.06, .85, 1.88, .2)))]; cyl(mat('paint', '#e6e9ea', coat=.6), .95, .95, 0, .45, .07); cyl(mat('glow', isik, p=2.5), .95, .95, .07, .38, .006); lathe(mat('clear', isik, a=.14), .95, .95, [(.38, .08), (.5, .9)], 40); [torus(mat('glow', isik, p=4), (.95, .95, .25 + k * .2), .2 + .05 * k, .007, (.3 * k, .2)) for k in range(3)]; ball(mat('gem', isik, p=2), .95, .95, .5, .1, 4); [(tube(mat('metal', '#c5ccd2'), (x, y, 0), (x, y, .5), .014), lathe(mat('paint', '#e6e9ea'), x, y, [(.02, .48), (.24, .56), (.24, .58), (.02, .54)], 30), torus(mat('glow', isik, p=4), (x, y, .565), .24, .006)) for x, y in ((.4, .4), (1.55, .4), (.4, 1.55))]; [masa(x, y, None, False) for x, y in ((.4, .62), (1.5, .62))]; havuz(1.25, 1.25, .55, .5); [tube(mat('clear', '#dff3ff', a=.5), (1.35 + i * .12, 1.5, .06), (1.35 + i * .12, 1.5, .3 + .08 * (i % 2)), .008, .003, 6) for i in range(4)]; kalabalik(((.5, 1.1), (.7, 1.5), (1.4, .95), (1.5, 1.05), (.95, 1.6), (1.1, 1.72))); [tree(x, y, 0, .5, '#4fa552') for x, y in ((1.75, 1.1), (.3, 1.15))]; return
    if e == 8:  # koloni bahçesi: kubbe altında plaj ve palmiyeler
        p = mat('panel', '#cfd3d8'); lathe(p, .95, .95, [(.85, 0), (.85, .14), (.8, .17)], 50, 'auto'); cyl(mat('soil', '#e0c890'), .95, .95, .1, .8, .05); cim(.4, .4, .55, .9, '#5f9a45', .13); cyl(mat('water', '#2f9fc0'), 1.2, 1.0, .14, .32, .02); [tree(x, y, .15, .5, '#4f9a45', 'palm') for x, y in ((.55, .7), (.75, 1.3), (1.1, .45))]; [(masa(x, y, c)) for x, y, c in ()]; [halk(x, y, c, .15) for x, y, c in ((.95, 1.45, v), (1.1, 1.4, v2), (1.45, 1.35, '#e0d6c0'), (.8, .95, '#d0a040'))]; dome(mat('clear', '#bfe6ee', a=.14), .95, .95, .17, .8, .7); [ribs(p, .95, .95, .17, .8, .7, q) for q in [i * .7854 for i in range(8)]]; torus(mat('paint', v), (.95, .95, .17), .81, .018); return
    lathe(mat('metal', '#3b3560'), .95, .95, [(.9, 0), (.9, .05), (.82, .08)], 60); iv, g = IV(), GOLD(); lathe(mat('water', '#3a2f8a'), .95, .95, [(.5, .07), (.5, .1), (.001, .1)], 40); torus(g, (.95, .95, .1), .5, .02); [path(mat('glow', isik, p=3), [(.95 + math.cos(q + k * .09) * (.45 - .035 * k), .95 + math.sin(q + k * .09) * (.45 - .035 * k), .1 + .085 * k - .0 * k) for k in range(12)], .009) for q in [i * 1.0472 for i in range(6)]]; ball(mat('gem', isik, p=2), .95, .95, 1.12, .1, 4); [(kristal_(.95 + math.cos(q) * .72, .95 + math.sin(q) * .72, .06, .42, c)) for q, c in ((.3, '#ff9fe0'), (1.35, '#7fffb0'), (2.5, '#4fd0ff'), (3.6, '#ffb04a'), (4.6, '#ff9fe0'), (5.5, '#7fffb0'))]; [halk(.95 + math.cos(q) * .64, .95 + math.sin(q) * .64, c, .07) for q, c in ((.8, v), (1.0, '#e0d6f0'), (1.8, v2))]  # ışık bahçesi


def park(e):
    """Millet bahçesi / halk parkı: müzik köşkü, yollar, çiçek tarhları, banklar."""
    a = A[0]; cim(.06, .06, 1.88, 1.88); cyl(mat('soil', '#c9b48a'), .95, .95, .01, .62, .02); [yol_(*q, e, i * .003) for i, q in enumerate(((.86, .06, .18, 1.88), (.06, .86, 1.88, .18)))]; cyl(TAS(), .95, .95, 0, .38, .12); w = mat('paint', '#f0e8d8')
    [column(.95 + math.cos(q) * .32, .95 + math.sin(q) * .32, .12, .42, .018, w) for q in [i * .785 + .39 for i in range(8)]]; [tube(w, (.95 + math.cos(q) * .32, .95 + math.sin(q) * .32, .22), (.95 + math.cos(q + .785) * .32, .95 + math.sin(q + .785) * .32, .22), .007) for q in [i * .785 + .39 for i in range(8)]]; lathe(w, .95, .95, [(.37, .54), (.37, .58)], 32); conical(mat('metal', V(), metal=.1, rust=0), .95, .95, .58, .4, .3, .05); ball(ALTIN(), .95, .95, .92, .025, 3); [halk(.95 + p, .95 + q, '#24427f', .12) for p, q in ((-.1, .1), (.1, -.05), (.05, .15))]
    for x, y in ((.3, .3), (1.6, .3), (.3, 1.6), (1.6, 1.6)): cyl(mat('soil', '#5a4029'), x, y, .02, .15, .02); scatter(mat('leaf', '#4f8a3c'), [(x + math.cos(q) * r, y + math.sin(q) * r, .05 + R.random() * .03) for q, r in [(R.random() * 6.3, R.random() ** .5 * .14) for _ in range(160)]], .02); [ball(mat('paint', ('#d0402c', '#e9c25a', '#d070a0', '#f0e8f0')[i % 4]), x + math.cos(i * 2.4) * .012 * i ** .9, y + math.sin(i * 2.4) * .012 * i ** .9, .09, .014, 2) for i in range(1, 15)]
    [tree(x, y, 0, .65, '#4f7a34', 'conifer' if a in ('osmanli', 'rus') else 'oak') for x, y in ((.55, .18), (.18, .6), (1.78, .65), (.62, 1.8))]; bank(1.25, 1.5); bank(.45, 1.35); [lamp(x, y, 5) for x, y in ((.7, .7), (1.25, 1.25), (1.25, .65))]; kalabalik(((1.45, 1.1), (1.55, .95), (.95, 1.6), (1.05, 1.72), (.5, .95), (1.72, 1.3)))


def eglence():
    """Çağdaş sosyal alan: dönme dolap, açık hava kafesi, çocuk parkı; her imparatorluğun kendi simgesiyle."""
    a, v, v2 = A[0], V(), V2(); cim(.06, .06, 1.88, 1.88, '#5f9a45'); yol_(.06, 1.2, 1.88, .22, 6); yol_(1.05, .06, .2, 1.88, 6, .003)
    if a in ('britanya', 'ispanyol'):  # mahalle sahası: tribün, kale
        box(mat('soil', '#5a9440'), .12, .55, .02, .86, .6, .006, .002) ; [box(mat('paint', '#f2f0e8'), *q, .002, 0) for q in ((.14, .57, .028, .82, .01), (.14, 1.13, .028, .82, .01), (.14, .57, .028, .01, .56), (.95, .57, .028, .01, .56), (.545, .57, .028, .01, .56))]; torus(mat('paint', '#f2f0e8'), (.55, .85, .028), .1, .005); [box(mat('concrete', '#c9c6bc'), .12, .14 + i * .1, 0, .86, .1, .32 - i * .08, .003) for i in range(4)]; [halk(.2 + i * .1, .19 + j * .1, (v, v2, '#e8e0d0')[(i * 2 + j) % 3], .32 - j * .08, .6) for i in range(8) for j in range(3)]; [halk(x, y, c, .03, .8) for x, y, c in ((.35, .75, v), (.45, .95, v2), (.65, .8, v), (.8, 1.0, v2))]; w = mat('paint', '#ffffff'); [path(w, [(x, .76, .02), (x, .76, .14), (x, .94, .14), (x, .94, .02)], .006) for x in (.14, .96)]; [(tube(mat('metal', '#aeb6bb'), (x, .5, 0), (x, .5, .8), .01), box(mat('glow', '#fff4d0', p=5), x - .05, .49, .78, .1, .02, .06, 0)) for x in (.15, .95)]
    else:  # dönme dolap
        x, y, z, r = .55, .5, .78, .6; m = mat('paint', '#e8ecef', coat=.5); [(torus(m, (x, y + q, z), r, .012, (math.pi / 2, 0), 60, 8), [tube(m, (x, y + q, z), (x + math.cos(k) * r, y + q, z + math.sin(k) * r), .006, seg=5) for k in [i * .5236 for i in range(12)]]) for q in (-.06, .06)]; [tube(m, (x + p, y + q, 0), (x, y + q * .6, z), .018) for p in (-.3, .3) for q in (-.14, .14)]; [(lathe(mat('paint', (v, v2, '#e9c25a')[i % 3]), x + math.cos(i * .5236) * r, y, [(.03, z + math.sin(i * .5236) * r - .12), (.055, z + math.sin(i * .5236) * r - .09), (.055, z + math.sin(i * .5236) * r - .03), (.02, z + math.sin(i * .5236) * r)], 14)) for i in range(12)]
    [masa(px, py, c) for px, py, c in ((1.5, .3, v), (1.75, .6, v2), (1.48, .85, v))]; box(mat('paint', '#f0ece4'), 1.35, 1.52, 0, .4, .25, .22, .006); put(mat('cloth', v), [(1.32, 1.77, .25), (1.78, 1.77, .25), (1.78, 1.92, .17), (1.32, 1.92, .17)], [(0, 1, 2, 3)]); fbox(cam(6), 'y', 1.35, 1.52, .4, .25, .05, .1, .3, .09, .006, .01, 0)
    box(mat('soil', '#e0c890'), .2, 1.5, .01, .7, .38, .02, .004); tube(mat('paint', '#d0402c'), (.3, 1.6, .3), (.6, 1.6, .3), .01); [tube(mat('paint', '#2f6a9a'), (q, 1.6 + s_, 0), (q, 1.6, .3), .009) for q in (.3, .6) for s_ in (-.07, .07)]; [tube(mat('metal', '#777777'), (q, 1.6, .3), (q, 1.63, .1), .003) for q in (.4, .5)]; put(mat('paint', '#e9c25a'), [(.72, 1.6, .24), (.8, 1.6, .24), (.8, 1.85, .03), (.72, 1.85, .03)], [(0, 1, 2, 3)]); [tube(mat('paint', '#2f6a9a'), (q, 1.59, 0), (q, 1.59, .26), .008) for q in (.72, .8)]; kalabalik(((.95, 1.3), (1.15, .6), (1.15, .9), (1.3, 1.3), (.5, 1.75), (1.6, 1.3), (1.1, 1.7))); [tree(px, py, 0, .5, '#4c8a34') for px, py in ((1.8, 1.05), (.15, 1.35), (1.8, .15))]


# ------------------------------------------------------------ bağlantı
_govde = I.govde
def govde_y(x, y, w, d, h, z=0, e=None, roof=None, dr=True, tacli=False, **k):
    """Osmanlı'nın düz yapılarından kubbe kalkar: 1. çağda toprak dam, 6. çağda kırma çatı."""
    e_ = e or E[0]
    if A[0] == 'osmanli' and e_ in (1, 6): return uzun(x, y, w, d, h, max(1, round(h / .34)), e_, z, 'y' if dr and z == 0 else None, None, mat('mud', '#c2a078') if e_ == 1 else mat('plaster', '#dccdb0'))
    return _govde(x, y, w, d, h, z, e, roof, dr, tacli, **k)
I.govde = govde_y; govde = govde_y
_sav = I.savunma_i
def savunma_m(e):
    if e > 6: return BINA['savunma'](e)
    if A[0] != 'osmanli' or e > 3: return _sav(e)
    m = mat('block', '#9a9184'); box(m, .12, .12, 0, .76, .76, .12, .01); burc(.5, .5, .29, [0, .8, .95, 1.1][e], m, True); bayrak(.88, .14, .1, .8, .6)
BOY.update(arastirma=3, kisla=3); BINA['sosyal'] = sosyal_m
OZEL.update(merkez=merkez_m, ev=ev_m, altin=altin_m, arastirma=arastirma_m, kisla=kisla_m, komuta=komuta_m, depo=depo_m, sosyal=sosyal_m, savunma=savunma_m)


def cek_m(imp, tur, e, yol, ornek=18):
    A[0], E[0] = imp, e; TACLI[0] = False
    reset(hash_s(tur) + e); yama(imp, e); Y.pod, Y.spire, Y.smart = I.pod_i, I.spire_i, I.smart_i; globals().update(pod=I.pod_i); n = BOY.get(tur, 2); (OZEL.get(tur) or BINA[tur])(e)
    if e < 8 and tur not in ('gida', 'arastirma', 'kisla', 'sosyal'): tufts(.1, .1, n - .2, n - .2, 26 * n, ['#8a8a45', '#a39a55', '#7d8f45', '#5f7a35', '#6d8a3d', '#6f7a45', '#5f8a40', '#3f7a5a'][e])
    flush(); U = UST[n] + 30; w, h = n * 64 + 90, n * 32 + U + 24; light(amb=.85 if e < 8 else .7, sky='#a9c6e6' if e < 7 else '#8fa0d8', sun=4.6); setup(w, h, ornek, OLCEK); iso_camera(w, h, w / 2, U); shoot(yol)


if __name__ == '__main__':
    import sys, os, time, traceback
    out, *isler = sys.argv[1:]
    for i in isler:
        imp, tur, e = i.split(':'); t = time.time(); ad = f'{imp}-{tur}{e}' if imp != 'tas' else f'{tur}0'
        try: cek_m('osmanli' if imp == 'tas' else imp, tur, int(e), os.path.join(out, ad + '.png'), int(os.environ.get('ORNEK', 18))); print(i, round(time.time() - t, 1), flush=True)
        except Exception: print('HATA', i, flush=True); traceback.print_exc()
