"""Altı imparatorluğun mimarisi: duvar, çatı, kule ve taç takımları; her çağın binaları bunlarla kurulur."""
import yapilar as Y
from yapilar import *

ALTIN = lambda: mat('metal', '#d9a441', polish=1)
# vurgu: bayrak ve boya; isik: gelecek çağların ışığı; duvar[çağ 1..6]: (malzeme, renk)
IMP = {
 'osmanli': dict(vurgu='#b3262b', ikinci='#1f8f86', isik='#ff6a5a', duvar=[('mud', '#c2a078'), ('block', '#b8a88c'), ('ashlar', '#cdbb98'), ('ashlar', '#d8c8a6'), ('plaster', '#d8b48a'), ('concrete', '#d6cbb8')], ahsap='#5b3a26', cerceve='#f0e6d2', cati='#a8553c'),
 'britanya': dict(vurgu='#24427f', ikinci='#a33a2c', isik='#6aa8ff', duvar=[('mud', '#a89878'), ('block', '#8f8a80'), ('block', '#9a9386'), ('brick', '#9c4d38'), ('brick', '#8f4330'), ('brick', '#a86650')], ahsap='#33251a', cerceve='#ece6d8', cati='#4a5566'),
 'mogol': dict(vurgu='#1f7f9a', ikinci='#c9682a', isik='#52d6ff', duvar=[('cloth', '#d9cdb4'), ('cloth', '#e0d6c0'), ('cloth', '#e8e0cf'), ('plaster', '#e6dcc4'), ('plaster', '#dcd0b6'), ('concrete', '#dcd8cc')], ahsap='#a8482a', cerceve='#c9682a', cati='#e6decd'),
 'cing': dict(vurgu='#d9a520', ikinci='#a32a20', isik='#ffc24a', duvar=[('mud', '#b58c62'), ('planks', '#8a4a34'), ('plaster', '#a8402e'), ('plaster', '#a8382a'), ('brick', '#8a857a'), ('concrete', '#d8cdbc')], ahsap='#a32a20', cerceve='#2f6f5c', cati='#c98f2a'),
 'rus': dict(vurgu='#2c6f45', ikinci='#2c5f9c', isik='#7affb0', duvar=[('wood', '#8a6340'), ('wood', '#7d5636'), ('wood', '#80583a'), ('plaster', '#e6e0d2'), ('plaster', '#d9b25a'), ('concrete', '#d2cabc')], ahsap='#6b4527', cerceve='#f2ece0', cati='#4f7f5c'),
 'ispanyol': dict(vurgu='#c4571f', ikinci='#d9a83a', isik='#ffa04a', duvar=[('mud', '#cfae80'), ('plaster', '#dccbaa'), ('ashlar', '#d2b98a'), ('plaster', '#eee6d4'), ('plaster', '#efe4cc'), ('concrete', '#e0d4bc')], ahsap='#4f2f1c', cerceve='#d9a860', cati='#b5603c'),
}
A = ['osmanli']  # seçili imparatorluk
E = [3]  # seçili çağ
i_ = lambda: IMP[A[0]]
duvar = lambda e: mat(*i_()['duvar'][max(0, min(5, e - 1))])
cam = lambda e: mat('glass', '#1c1a18' if e < 6 else '#1d3a48', sky='#5f6a70' if e < 6 else '#a8cde2', lit=.38, glow='#ffc36b', power=1.3)


# ------------------------------------------------------------ çatılar
def sacak(x, y, z, w, d, h, col='#c98f2a', ov=.13, kalk=.13):
    """Çin çatısı: içbükey yamaç, köşelerde yukarı kıvrılan saçak, sırlı oluklu kiremit."""
    m, r = mat('tile', col), mat('paint', col, coat=.6); x, y, w, d = x - ov, y - ov, w + 2 * ov, d + 2 * ov; n, k = 18, 8; i = min(w, d) / 2 * .96
    def P(s, u, t):
        g = i * t; zz = z + h * (t ** 1.55) + kalk * abs(u * 2 - 1) ** 4 * (1 - t) ** 2.2
        if s == 0: return (x + g + (w - 2 * g) * u, y + d - g, zz)
        if s == 1: return (x + w - g, y + g + (d - 2 * g) * u, zz)
        if s == 2: return (x + g + (w - 2 * g) * u, y + g, zz)
        return (x + g, y + g + (d - 2 * g) * u, zz)
    for s in range(4):
        v = [P(s, a / n, b / k) for b in range(k + 1) for a in range(n + 1)]; put(m, v + [(p, q, c - .022) for p, q, c in v[:n + 1]], [(b * (n + 1) + a, b * (n + 1) + a + 1, (b + 1) * (n + 1) + a + 1, (b + 1) * (n + 1) + a) for b in range(k) for a in range(n)] + [(a, a + 1, (k + 1) * (n + 1) + a + 1, (k + 1) * (n + 1) + a) for a in range(n)], 0, True)
        if s < 2:
            L = w if s == 0 else d; c = int(L / .05)
            for a in range(1, c): u = a / c; g = min(u, 1 - u) * L; T = min(1, g / i + .02); path(r, [P(s, .5 + (u - .5) * L / max(.02, L - 2 * i * t), t) for t in [T * q / 6 for q in range(7)]], .0085)
            path(mat('paint', i_()['cerceve']), [(p, q, c_ - .03) for p, q, c_ in [P(s, a / 16, 0) for a in range(17)]], .014)
    for s, u in ((0, 0), (0, 1), (2, 1), (2, 0)): path(r, [tuple(Vector(P(s, u, b / 8)) + Vector((0, 0, .012))) for b in range(9)], .018); e = P(s, u, 0); ball(ALTIN(), e[0], e[1], e[2] + .03, .018, 2)
    a, b = (P(0, .0, 1), P(0, 1., 1)) if w >= d else (P(1, 0., 1), P(1, 1., 1)); tube(r, (a[0], a[1], a[2] + .015), (b[0], b[1], b[2] + .015), .026, seg=10)
    for q in (a, b): lathe(ALTIN(), q[0], q[1], [(.024, q[2] + .02), (.03, q[2] + .05), (.006, q[2] + .09)], 10)
    return z + h


def kursun(x, y, z, r, e=4, h=None, alem=True, kasnak=.1):
    """Kurşun kaplı kubbe, pencereli kasnak ve altın alem."""
    c = mat('metal', {5: '#5f9484', 6: '#a9b8bd'}.get(e, '#8a9aa0') if e < 7 else '#d5e2e6', rust=.05, metal=.45 if e < 7 else .9); h = h or r * .78; w = duvar(e) if e < 7 else mat('panel', '#e6e2d8')
    if kasnak: lathe(w, x, y, [(r * 1.03, z), (r * 1.03, z + kasnak)], 40); [obox(cam(e), (x + math.cos(a) * r * 1.03, y + math.sin(a) * r * 1.03, z + kasnak * .55), (.012, .035, kasnak * .6), (0, 0, math.degrees(a)), 0) for a in [k * 2 * math.pi / max(8, int(r * 40)) for k in range(max(8, int(r * 40)))]]
    z += kasnak; torus(c, (x, y, z), r * 1.04, .012); dome(c, x, y, z, r, h)
    n = max(8, int(r * 36))
    for i in range(n):
        a = 2 * math.pi * i / n; path(c, [(x + math.cos(a) * r * 1.004 * math.cos(b), y + math.sin(a) * r * 1.004 * math.cos(b), z + h * 1.004 * math.sin(b)) for b in [j * .172 for j in range(10)]], .005)
    if alem: g = ALTIN(); s = .5 + r; lathe(g, x, y, [(.02 * s, z + h - .01), (.028 * s, z + h + .03 * s), (.008 * s, z + h + .05 * s), (.018 * s, z + h + .08 * s), (.005 * s, z + h + .11 * s), (.005 * s, z + h + .17 * s)], 12); torus(g, (x, y, z + h + .2 * s), .032 * s, .008 * s, (math.pi / 2, math.pi / 4), 20, 6, .78) if A[0] == 'osmanli' else ball(g, x, y, z + h + .18 * s, .02 * s, 2)
    return z + h


def sogan(x, y, z, r, col, e=4, kasnak=.22):
    """Soğan kubbe: dar boyun, şişkin gövde, sarmal kaburga, altın uç."""
    w = mat('plaster', '#ece6d8') if e < 7 else mat('panel', '#e6e2d8'); m = mat('paint', col, coat=.9, rough=.22, wear=.15) if e < 9 else mat('gem', col, p=.25); lathe(w, x, y, [(r * .74, z), (r * .74, z + kasnak), (r * .86, z + kasnak + .02), (r * .86, z + kasnak + .035)], 32)
    for i in range(8): a = i * .785 + .2; obox(cam(e), (x + math.cos(a) * r * .74, y + math.sin(a) * r * .74, z + kasnak * .5), (.012, r * .2, kasnak * .55), (0, 0, math.degrees(a)), 0)
    z += kasnak + .03; pr = [(.72, 0), (.92, .16), (1.0, .4), (.97, .62), (.82, .9), (.55, 1.18), (.28, 1.42), (.1, 1.62), (.03, 1.8)]; lathe(m, x, y, [(r * a, z + r * b) for a, b in pr], 40, True); g = ALTIN()
    for i in range(14): a = i * .4488; path(g if i % 2 else m, [(x + math.cos(a + b * .55) * r * q * 1.006, y + math.sin(a + b * .55) * r * q * 1.006, z + r * b) for q, b in pr[:-1]], .0065)
    t = z + r * 1.78; lathe(g, x, y, [(r * .05 + .006, t - .01), (.012, t + .04), (.022, t + .06), (.004, t + .09), (.003, t + .2)], 10); return t


def ger(x, y, r, h, z=0, e=3, kapi=True):
    """Keçe çadır: ince kaburga izleri, bağ ipleri, süslü kuşak, boyalı ahşap kapı, tepe halkası."""
    f, o, ip = mat('cloth', i_()['duvar'][min(2, max(0, e - 1))][1]), mat('wood', '#a8482a'), mat('straw', '#9c7a4a'); b = mat('cloth', i_()['vurgu']); H = h * .58; w = .012
    lathe(f, x, y, [(r * .99, z), (r * 1.02, z + H * .5), (r, z + H), (r * 1.05, z + H + .01), (r * .6, z + H + h * .26), (r * .2, z + h * .97)], 64, True, 1, w)
    for q in (.28, .62): torus(ip, (x, y, z + H * q), r * 1.022, .006, seg=60, sides=6)
    lathe(b, x, y, [(r * 1.026, z + H * .8), (r * 1.022, z + H * .97)], 64); n = max(12, int(r * 40))
    for i in range(n): a = 2 * math.pi * i / n; obox(mat('cloth', '#e9c25a'), (x + math.cos(a) * r * 1.03, y + math.sin(a) * r * 1.03, z + H * .885), (.006, r * .09, H * .07), (0, 0, math.degrees(a)), 0)
    for i in range(18): a = i * .349; path(ip, [(x + math.cos(a) * r * 1.055, y + math.sin(a) * r * 1.055, z + H + .01), (x + math.cos(a + .17) * r * .62, y + math.sin(a + .17) * r * .62, z + H + h * .265), (x + math.cos(a + .1) * r * .2, y + math.sin(a + .1) * r * .2, z + h * .98)], .0045)
    lathe(b, x, y, [(r * .46, z + H + h * .322), (r * .2, z + h * .985)], 48); torus(o, (x, y, z + h * .985), r * .19, .018); [tube(o, (x - math.cos(a) * r * .19, y - math.sin(a) * r * .19, z + h * .985), (x + math.cos(a) * r * .19, y + math.sin(a) * r * .19, z + h * .985), .008) for a in (.3, 1.35, 2.4)]
    if kapi: a = math.pi / 4 + .25; c, s = math.cos(a), math.sin(a); dk = min(H * .9, .3); obox(o, (x + c * r * 1.0, y + s * r * 1.0, z + dk / 2), (.07, .2, dk), (0, 0, math.degrees(a)), .006); obox(mat('paint', i_()['vurgu']), (x + c * (r + .037), y + s * (r + .037), z + dk / 2), (.008, .13, dk * .82), (0, 0, math.degrees(a)), .002); [obox(ALTIN(), (x + c * (r + .043), y + s * (r + .043), z + dk * q), (.006, .07, .02), (0, 0, math.degrees(a)), 0) for q in (.3, .68)]
    return z + h


def tus(x, y, z, h):
    """Tuğ: direk ucunda at kılı."""
    tube(wood('#4f3520'), (x, y, z), (x, y, z + h), .011); torus(ALTIN(), (x, y, z + h - .03), .035, .008); scatter(mat('straw', '#201a16'), [(x + math.cos(a) * .035 * (1 + q * .4), y + math.sin(a) * .035 * (1 + q * .4), z + h - .04 - q * .2) for a, q in [(R.random() * 6.3, R.random()) for _ in range(240)]], .012); lathe(ALTIN(), x, y, [(.014, z + h), (.02, z + h + .03), (.002, z + h + .1)], 10)


# ------------------------------------------------------------ taç ve kule: uzaktan tanınan siluet
def tac(x, y, z, r, e=4):
    a = A[0]
    if a == 'osmanli': return kursun(x, y, z, r, e)
    if a == 'rus': return sogan(x, y, z, r * .82, ['#2c5f9c', '#2c7f58', '#c9982e'][(int(x * 7) + e) % 3] if e < 7 else '#3f9fd0', e)
    if a == 'mogol':
        if e >= 7: lathe(mat('panel', '#eceae2'), x, y, [(r * 1.05, z), (r * 1.05, z + r * .5), (r * .6, z + r * .8), (r * .22, z + r * 1.0)], 48); torus(mat('glow', i_()['isik'], p=5), (x, y, z + r * .5), r * 1.06, .01); torus(ALTIN(), (x, y, z + r), r * .22, .02); return z + r
        return ger(x, y, r * 1.05, r * 1.25, z, 3, False)
    if a == 'cing': w = r * 1.7; m = mat('paint', '#a8382a') if e < 7 else cam(7); box(m, x - w / 2, y - w / 2, z, w, w, r * .5, .003); c = '#c98f2a' if e < 8 else '#e0b040'; sacak(x - w / 2, y - w / 2, z + r * .5, w, w, r * .5, c, .1, .1); box(m, x - w * .3, y - w * .3, z + r * .72, w * .6, w * .6, r * .42, .003); return sacak(x - w * .3, y - w * .3, z + r * 1.14, w * .6, w * .6, r * .55, c, .09, .09)
    if a == 'britanya':
        w = r * 1.35; s = duvar(e) if e < 7 else mat('panel', '#dfe3e6'); t = mat('concrete', '#d8d0c0'); box(s, x - w / 2, y - w / 2, z, w, w, r * 1.1, .004); e > 2 and saat(x, y, w / 2, z + r * .58, r * .42); box(t, x - w * .56, y - w * .56, z + r * 1.1, w * 1.12, w * 1.12, .035, .004)
        if e < 3: conical(mat('thatch', '#9c8248'), x, y, z + r * 1.1, w * .85, r * 1.7, .09); return z + r * 2.8
        for p in (-1, 1):
            for q in (-1, 1): conical(mat('slate', '#4a5566'), x + p * w * .48, y + q * w * .48, z + r * 1.1 + .03, .045, .2)
        hip(mat('slate', '#4a5566') if e < 7 else mat('glass', '#16344a', sky='#8fc0e0'), x - w * .42, y - w * .42, z + r * 1.1 + .035, w * .84, w * .84, r * 1.5, .0, .05, .05, 'flat'); tube(ALTIN(), (x, y, z + r * 2.55), (x, y, z + r * 2.55 + .2), .007); return z + r * 2.7
    w = r * 1.3; s = mat('plaster', '#f0e8d6') if e < 7 else mat('panel', '#efe8dc'); t = mat('plaster', '#d9a860'); box(s, x - w / 2, y - w / 2, z, w, w, r * 1.1, .004)
    for sd in 'yx': window(sd, x - w / 2, y - w / 2, w, w, w * .28, z + r * .25, w * .44, r * .4, t, mat('soil', '#241810'), arch=True); 
    lathe(mat('metal', '#a9793a'), x + w * .0, y + w * .5, [(.05, z + r * .3), (.035, z + r * .42), (.01, z + r * .5)], 14); lathe(mat('metal', '#a9793a'), x + w * .5, y, [(.05, z + r * .3), (.035, z + r * .42), (.01, z + r * .5)], 14)
    box(t, x - w * .55, y - w * .55, z + r * 1.1, w * 1.1, w * 1.1, .035, .004); hip(mat('tile', '#b5603c'), x - w / 2, y - w / 2, z + r * 1.1 + .035, w, w, r * .62, .05); ball(ALTIN(), x, y, z + r * 1.78, .024, 2); return z + r * 1.8


def saat(x, y, yar, z, r):
    for sd in 'yx':
        c = Vector((x, y + yar + .006, z)) if sd == 'y' else Vector((x + yar + .006, y, z)); u = Vector((1, 0, 0)) if sd == 'y' else Vector((0, 1, 0)); o = Vector((0, 1, 0)) if sd == 'y' else Vector((1, 0, 0))
        for rr, m, q in ((r, ALTIN(), 0), (r * .88, mat('glow', '#f4e6c0', p=1.0), .008)): put(m, [tuple(c + o * q)] + [tuple(c + o * q + u * math.cos(a) * rr + Vector((0, 0, math.sin(a) * rr))) for a in [2 * math.pi * i / 36 for i in range(36)]], [(0, i + 1, (i + 1) % 36 + 1) for i in range(36)])
        for a, L in ((1.1, .7), (2.6, .5)): tube(mat('metal', '#1a1817'), tuple(c + o * .014), tuple(c + o * .014 + u * math.cos(a) * L * r + Vector((0, 0, math.sin(a) * L * r))), .007, seg=5)


def kule(x, y, h, r, e=3):
    """İmparatorluğun simge kulesi. h: gövde yüksekliği."""
    a, w = A[0], duvar(e)
    if a == 'osmanli':
        s, t = mat('ashlar', '#d8ccb0') if e < 6 else mat('concrete', '#dcd2c0'), mat('plaster', '#f0e6d2'); q = r * 1.05; box(s, x - q, y - q, 0, 2 * q, 2 * q, h * .7, .006); [box(t, x - q - .015, y - q - .015, v * h, 2 * q + .03, 2 * q + .03, .03, .003) for v in (.34, .68)]; windows(x - q, y - q, h * .36, 2 * q, 2 * q, h * .3, 1 / (2 * q), 1, q * .6, h * .13, t, cam(e), arch=True)
        if e == 5: saat(x, y, q, h * .2, q * .55)
        box(mat('paint', '#1f8f86'), x - q * .72, y - q * .72, h * .7, q * 1.44, q * 1.44, h * .24, .003); [column(x + a_ * q * .88, y + b_ * q * .88, h * .7, h * .25, .02, t) for a_ in (-1, 0, 1) for b_ in (-1, 0, 1) if a_ or b_]; box(t, x - q * 1.05, y - q * 1.05, h * .94, q * 2.1, q * 2.1, .035, .003); conical(mat('metal', '#77878e', metal=.4), x, y, h * .94 + .035, q * 1.2, q * 3.0, .2); lathe(ALTIN(), x, y, [(.014, h * .94 + q * 2.95), (.022, h * .94 + q * 3.05), (.004, h * .94 + q * 3.3)], 10)
    elif a == 'britanya':
        t = mat('concrete', '#d8d0c0'); box(w, x - r, y - r, 0, 2 * r, 2 * r, h, .006)
        for q in [.33 * h, .66 * h, h - .04]: box(t, x - r - .015, y - r - .015, q, 2 * r + .03, 2 * r + .03, .035, .004)
        for p, q in ((1, 1), (-1, 1), (1, -1)): [box(t, x + p * r - .03, y + q * r - .03, i * .085, .06, .06, .05, .003) for i in range(int(h / .085))]
        windows(x - r, y - r, .05, 2 * r, 2 * r, h * .9, 1 / (2 * r), 3, r * .4, h * .14, t, cam(e), arch=True); tac(x, y, h, r * 1.45, e)
    elif a == 'mogol':
        o = wood('#7a4a2c'); [tube(o, (x + p * r, y + q * r, 0), (x + p * r * .75, y + q * r * .75, h), .03) for p in (-1, 1) for q in (-1, 1)]
        for k in range(1, 4): z = h * k / 4; s = r * (1 - .25 * k / 4); [tube(o, (x - s, y + p * s, z), (x + s, y + p * s, z), .016) for p in (-1, 1)]; [tube(o, (x + p * s, y - s, z), (x + p * s, y + s, z), .016) for p in (-1, 1)]; tube(o, (x - s, y + s, z - h / 4), (x + s, y + s, z), .013); tube(o, (x + s, y - s, z - h / 4), (x + s, y + s, z), .013)
        box(mat('planks', '#8a5c38'), x - r * 1.05, y - r * 1.05, h, r * 2.1, r * 2.1, .04, .004); ger(x, y, r * .85, r * 1.5, h + .04, 2, False); tus(x + r * .95, y + r * .95, h, .5)
    elif a == 'cing':
        s = mat('ashlar', '#cfc8b8'); box(s, x - r * 1.5, y - r * 1.5, 0, r * 3, r * 3, .1, .006); k = max(2, round(h / .5)); z = .1
        for j in range(k):
            q = r * (1.15 - .2 * j); H = h / k * .62; box(mat('plaster', '#a8382a'), x - q, y - q, z, 2 * q, 2 * q, H, .004); windows(x - q, y - q, z, 2 * q, 2 * q, H, 1 / (2 * q), 1, q * .7, H * .5, mat('wood', '#2f6f5c'), cam(e), bars=3); [tube(mat('paint', '#8f2a1e'), (x + a_ * q * 1.06, y + b_ * q * 1.06, z), (x + a_ * q * 1.06, y + b_ * q * 1.06, z + H), .016) for a_, b_ in ((-1, 1), (1, 1), (1, -1))]; z += H; sacak(x - q, y - q, z, 2 * q, 2 * q, h / k * .42, {1: '#8a7a62', 4: '#4f8f5c', 5: '#6b6f6a'}.get(e, i_()['cati']), .11, .11); z += h / k * .3
        lathe(ALTIN(), x, y, [(.03, z + .02), (.04, z + .07), (.012, z + .1), (.022, z + .14), (.003, z + .24)], 12)
    elif a == 'rus':
        if e <= 3: kutuk(x - r, y - r, 0, 2 * r, 2 * r, h); hip(mat('planks', '#6b4a30'), x - r, y - r, h, 2 * r, 2 * r, r * 1.5, .07, .07, .08, 'flat'); sogan(x, y, h + r * 1.2, r * .5, '#7d6a4a' if e < 3 else '#b08a3a', e, .1)
        else: box(w, x - r, y - r, 0, 2 * r, 2 * r, h, .005); [box(mat('plaster', '#f6f1e6'), x - r - .015, y - r - .015, q, 2 * r + .03, 2 * r + .03, .035, .004) for q in (.02, h * .5, h - .03)]; windows(x - r, y - r, 0, 2 * r, 2 * r, h, 1 / (2 * r), 2, r * .45, h * .2, mat('plaster', '#f6f1e6'), cam(e), arch=True); tac(x, y, h, r * 1.15, e)
    else:
        box(w, x - r, y - r, 0, 2 * r, 2 * r, h, .005); t = mat('plaster', '#d9a860'); [box(t, x - r - .018, y - r - .018, q, 2 * r + .036, 2 * r + .036, .04, .004) for q in (h * .55, h - .04)]; box(mat('ashlar', '#b99c6c'), x - r - .01, y - r - .01, 0, 2 * r + .02, 2 * r + .02, .12, .004); windows(x - r, y - r, h * .1, 2 * r, 2 * r, h * .42, 1 / (2 * r), 1, r * .4, h * .15, t, cam(e), arch=True); tac(x, y, h, r * 1.45, e)
    return h


# ------------------------------------------------------------ gövdeler
def kutuk(x, y, z, w, d, h, col='#8a6340'):
    """Yatay tomruk duvar, köşe geçmeleriyle."""
    m, u = mat('wood', col), mat('straw', '#b08a5a'); s = .062; n = int(h / s); box(m, x + .02, y + .02, z, w - .04, d - .04, h, .002)
    for i in range(n):
        q = z + s * (i + .5); tube(m, (x - .05, y + d, q), (x + w + .05, y + d, q), s * .54, seg=9); tube(m, (x + w, y - .05, q + s * .4), (x + w, y + d + .05, q + s * .4), s * .54, seg=9); tube(u, (x + w + .049, y + d, q), (x + w + .053, y + d, q), s * .46, seg=9); tube(u, (x + w, y + d + .049, q + s * .4), (x + w, y + d + .053, q + s * .4), s * .46, seg=9)


def oyma(x, y, z, w, d, e, nx=3, nz=1, h=.5, uw=.1):
    """Rus pencere çerçevesi: oymalı beyaz ahşap tac."""
    t = mat('paint', '#f2ece0'); windows(x, y, z, w, d, h, nx, nz, uw, min(.17, h * .36), t, cam(e), (lambda s, i, j, n: s == 'y' and i == n // 2 and j == 0), sill=t, shutters=mat('paint', i_()['ikinci']))


def revak(x, y, z, w, d, h, t, n=None, dr=.16):
    """Kemerli giriş revağı, sol (y) yüzde."""
    n = n or max(2, round(w / .24)); [column(x + w * i / n, y + d + dr, z, h, .024, t) for i in range(n + 1)]
    for i in range(n): a, b = x + w * i / n, x + w * (i + 1) / n; c = (a + b) / 2; r = (b - a) / 2 - .012; path(t, [(c + math.cos(q) * r, y + d + dr, z + h + math.sin(q) * r * .8) for q in [k * math.pi / 8 for k in range(9)]], .016)
    box(t, x - .02, y + d, z + h + .09, w + .04, dr + .04, .035, .004); return z + h + .125


def govde(x, y, w, d, h, z=0, e=None, roof=None, dr=True, tacli=False, **k):
    """İmparatorluğun o çağdaki bina gövdesi (1-6. çağ). Dönen: çatı tepesi."""
    e = e or E[0]; a = A[0]; I = i_(); m = duvar(e); t = mat('plaster' if e < 6 else 'concrete', I['cerceve']) if a not in ('mogol', 'cing') else mat('wood', I['cerceve']); f = max(1, round(h / (.4 if e < 5 else .32))); g = cam(e); gir = lambda s, i, j, n: dr and z == 0 and s == 'y' and i == n // 2 and j == 0; n0 = max(1, round(3 * w)); ort = w * (n0 // 2 + .5) / n0
    kp = lambda uw=.16, kh=.28, ahs=None: dr and door(x, y, w, d, ort - uw / 2, uw, min(kh, h * .62), mat('vplanks', ahs or I['ahsap']), t, z)
    if a == 'mogol':
        if e <= 4:
            r = min(w, d) * .5; H = max(.5, min(h * 1.15, r * 1.5))
            if e >= 2: box(mat('planks', '#8a5c38', row=.1), x, y, z, w, d, .07, .008); [tube(wood('#6b4226'), (q, y + d, z), (q, y + d, z + .17), .012) for q in [x + w * i / 8 for i in range(9)] if abs(q - x - w / 2) > .12]; tube(wood('#6b4226'), (x, y + d, z + .17), (x + w * .36, y + d, z + .17), .01); tube(wood('#6b4226'), (x + w * .64, y + d, z + .17), (x + w, y + d, z + .17), .01)
            zz = z + (.07 if e >= 2 else 0)
            if e == 4: box(m, x + .04, y + .04, zz, w - .08, d - .08, h * .5, .005); windows(x + .04, y + .04, zz, w - .08, d - .08, h * .5, 3, 1, .1, h * .22, mat('paint', '#c9682a'), g, gir); door(x + .04, y + .04, w - .08, d - .08, ort - .1, .17, h * .36, mat('vplanks', '#1f7f9a'), mat('paint', '#c9682a'), zz); box(mat('paint', I['vurgu']), x, y, zz + h * .5, w, d, .05, .004); return ger(x + w / 2, y + d / 2, r * .9, H, zz + h * .5 + .05, 3, False)
            if abs(w - d) > .45: q = min(w, d) / 2; ger(x + (w if w > d else d) * 0 + q * 1.0, y + q, q, H, zz, e); return ger(x + w - q * .8, y + d - q * .8, q * .8, H * .8, zz, e)
            return ger(x + w / 2, y + d / 2, r * .98, H, zz, e)
        box(m, x, y, z, w, d, h, .005); o = mat('paint', '#c9682a'); [box(mat('paint', I['vurgu']), x - .01, y - .01, z + h * i / f - .05, w + .02, d + .02, .045, .003) for i in range(1, f + 1)]; windows(x, y, z, w, d, h, 3 if e == 5 else 4, f, .11, h / f * .48, o, g, gir, sill=mat('plaster', '#efe8d8')); kp(.2, .28, '#1f7f9a'); box(mat('paint', '#c9682a'), x - .03, y - .03, z + h, w + .06, d + .06, .04, .004)
        return ger(x + w / 2, y + d / 2, min(w, d) * .46, min(w, d) * .5, z + h + .04, 3, False)
    if a == 'cing':
        s = mat('ashlar', '#cfc8b8'); tz = .09 if z == 0 else 0
        if tz: box(s, x - .06, y - .06, z, w + .12, d + .12, tz, .006); [box(s, x + ort - .14, y + d + .05 + i * .035, z, .28, .04, tz * (1 - i / 3), .003) for i in range(3)]
        z += tz; box(m, x, y, z, w, d, h, .004); rd, gr = mat('paint', '#a8281e' if e > 1 else '#7a5236', coat=.3), mat('wood', '#2f6f5c'); kat = 1 if h < .75 else 2; H = h / kat
        for j in range(kat):
            zz = z + H * j
            for sd, L in (('y', w), ('x', d)):
                n = max(2, round(L / .27)); [tube(rd, *(((x + L * i / n, y + d + .05, zz), (x + L * i / n, y + d + .05, zz + H)) if sd == 'y' else ((x + w + .05, y + L * i / n, zz), (x + w + .05, y + L * i / n, zz + H))), .02, seg=12) for i in range(n + 1)]
            windows(x, y, zz, w, d, H, 3.4, 1, .13, H * .42, gr, g, (lambda s, i, j_, n: gir(s, i, j, n)), bars=3); [box(gr if q else mat('paint', '#2c5f9c'), x - .055, y - .055, zz + H - .07 + q * .03, w + .11, d + .11, .03, .002) for q in (0, 1)]
            if j < kat - 1: sacak(x + .06, y + .06, zz + H - .04, w - .12, d - .12, .12, roof or I['cati'], .2, .09); 
        if dr: door(x, y, w, d, ort - .11, .2, min(.3, H * .7), mat('vplanks', '#8a2018'), gr, z)
        c = roof or ('#8a7a62' if e == 1 else {4: '#4f8f5c', 5: '#6b6f6a', 6: '#b8862a'}.get(e, I['cati'])); return sacak(x, y, z + h, w, d, min(w, d) * .36, c, .15, .15)
    if a == 'rus' and e <= 3:
        box(mat('block', '#8f897d'), x - .02, y - .02, z, w + .04, d + .04, .07, .01); kutuk(x, y, z + .06, w, d, h - .06, I['duvar'][e - 1][1]); oyma(x, y, z + .03, w, d, e, 2.6, f, h); kp(.16, .28); sl = min(d * .62, .62); gable(mat('planks' if e > 1 else 'thatch', '#6b4a30' if e > 1 else '#a08850'), x, y, z + h, w, d, sl, mat('vplanks', '#8a6340'), mat('paint', '#f2ece0') if e > 1 else wood(), .1, .07, .08, 'flat'); return z + h + sl
    if a == 'osmanli' and e in (2, 3, 4, 5) and not k.get('tas'):
        al = z + h * .46 if h > .55 else z; ta = mat(*I['duvar'][e - 1]) if e != 5 else mat('block', '#b0a48e'); c = ('#e9dcc0', '#d9c29a', '#c9806a')[int(x * 10 + w * 7) % 3]; sv = mat('plaster', c); o = .07 if al > z else 0; ah = mat('wood', I['ahsap'])
        if al > z: box(ta, x, y, z, w, d, h * .46, .006); [box(ah, x - .002, y - .002, z + h * q, w + .004, d + .004, .018, .002) for q in (.15, .32)]; windows(x, y, z, w, d, h * .46, 2, 1, .09, .1, ah, g, gir)
        X, Y_, W, D, H = x - .0, y - .0, w + o, d + o, z + h - al; box(sv, X, Y_, al, W, D, H, .005); [fbox(ah, sd, X, Y_, W, D, 0, al + q, L, .028, .014, .03) for sd, L in (('y', W), ('x', D)) for q in (0, H - .03)]
        for sd, L in (('y', W), ('x', D)):
            n = max(2, round(L / .2)); [fbox(ah, sd, X, Y_, W, D, min(L - .024, max(0, L * i / n - .012)), al, .024, H, .012, .03) for i in range(0, n + 1, 1 if L < .6 else 2)]; [window(sd, X, Y_, W, D, L * (i + .5) / n - .042, al + H * .24, .084, H * .5, mat('paint', '#f0e6d2'), g, None, 1) for i in range(n)]
        if al > z: [tube(ah, (x + q, y + d, al - .13), (x + q, y + d + o, al), .012, seg=5) for q in [w * i / 6 for i in range(7)]]; [tube(ah, (x + w, y + q, al - .13), (x + w + o, y + q, al), .012, seg=5) for q in [d * i / 6 for i in range(7)]]
        if W > .8: cx = X + W * .5; box(sv, cx - .17, Y_ + D, al + .02, .34, .1, H - .02, .004); [window('y', cx - .17, Y_ + D, .34, .1, q, al + H * .26, .075, H * .46, mat('paint', '#f0e6d2'), g, None, 1) for q in (.03, .13, .23)]
        kp(.17, .26); hip(mat('tile', roof or I['cati']), X, Y_, z + h, W, D, min(w, d) * .27, .13); cz = z + h + min(w, d) * .12; box(ta, x + w * .25, y + d * .3, cz, .1, .1, .28, .005); box(mat('tile', I['cati']), x + w * .25 - .015, y + d * .3 - .015, cz + .28, .13, .13, .025, .004); return z + h + min(w, d) * .27
    if a == 'osmanli':
        box(m, x, y, z, w, d, h, .006); box(t, x - .02, y - .02, z + h - .05, w + .04, d + .04, .04, .004); windows(x, y, z, w, d, h, 3, f, .1, h / f * .42, t, g, gir, arch=True); kp(); box(mat('metal', '#8a9aa0', metal=.4) if e > 1 else m, x - .015, y - .015, z + h, w + .03, d + .03, .05, .005); r = min(w, d) * .36
        return kursun(x + w / 2, y + d / 2, z + h + .05, r, e, None, e > 1) if e > 1 else (dome(m, x + w / 2, y + d / 2, z + h + .03, r * 1.2, r * 1.1), z + h + r)[1]
    if a == 'britanya' and e <= 3:
        if e == 3: return timber_0(x, y, w, d, h, roof or I['cati'], z)
        box(mat('block', '#8f8a80'), x, y, z, w, d, h * (.35 if e == 1 else 1), .012)
        if e == 1: box(m, x + .01, y + .01, z + h * .35, w - .02, d - .02, h * .65, .012)
        [fbox(wood('#4a3422'), sd, x, y, w, d, min(L - .04, L * i / 4), z, .04, h, .016, .03) for sd, L in (('y', w), ('x', d)) for i in range(5)]; windows(x, y, z, w, d, h, 2, 1, .09, .11, wood('#4a3422'), g, gir); kp(); sl = d * .7; gable(mat('thatch', '#b0924e' if e == 1 else '#9c8248'), x, y, z + h, w, d, sl, m, wood('#4a3422'), .12, .03, .05, 'flat'); [tube(mat('straw', '#7a6230'), (x - .1 + i * (w + .2) / 7, y + d / 2 - .06, z + h + sl - .03), (x - .1 + (i + 1) * (w + .2) / 7, y + d / 2 + .07, z + h + sl - .03), .012) for i in range(7)]; return z + h + sl
    if a == 'ispanyol' and e == 1: mud_0(x, y, w, d, h, z, dr, '#d6b88c'); return z + h
    # taş, tuğla ve sıvalı kent yapıları
    box(m, x, y, z, w, d, h, .005); box(mat('ashlar', '#a89c86') if e < 5 else t, x - .012, y - .012, z, w + .024, d + .024, .08, .005); [box(t, x - .018, y - .018, z + h * i / f - .014, w + .036, d + .036, .026, .003) for i in range(1, f)]; box(t, x - .035, y - .035, z + h - .03, w + .07, d + .07, .045, .005)
    for p, q in ((x + w, y + d), (x, y + d), (x + w, y)): [box(t, p - .03, q - .03, z + .08 + j * .085, .045 if j % 2 else .036, .045 if j % 2 else .036, .06, .003) if 0 else box(t, p - (.045 if p > x else .012), q - (.045 if q > y else .012), z + .08 + j * .085, .057, .057, .055, .003) for j in range(int((h - .1) / .085))]
    if a == 'rus': oyma(x, y, z, w, d, e, 3, f, h)
    else: windows(x, y, z, w, d, h, 3.2 if e < 6 else 4, f, .105, h / f * .46, t, g, gir, sill=t, arch=a == 'ispanyol' or e < 5, shutters=wood('#2f5f4c') if a == 'ispanyol' and e > 2 else None, bars=2 if e > 4 else 1)
    kp(.18, .28)
    if a == 'ispanyol' and dr and z == 0 and e > 2 and w > .8: u = revak(x + .05, y, 0, w - .1, d, min(.3, h * .5), t); slope_tiles(mat('tile', I['cati']), (x, y + d + .24, u - .02), (x + w, y + d + .24, u - .02), (x + w, y + d, u + .1), (x, y + d, u + .1), .05, .055, 'round')
    if a == 'britanya' and w > .8 and h > .5 and dr:
        for q in (.1, w - .32): box(t, x + q, y + d, z + .08, .22, .09, h - .2, .004); [window('y', x + q, y + d, .22, .09, .03, z + .12 + (h - .2) * j / f, .16, (h - .2) / f * .6, t, g, None, 2) for j in range(f)]
    if e == 6: box(mat('concrete', '#8a8782'), x + .02, y + .02, z + h, w - .04, d - .04, .03, 0); ac = mat('paint', '#c7cbcc'); box(ac, x + w * .15, y + d * .15, z + h + .03, w * .2, d * .18, .1, .005); tube(mat('metal', '#aeb6bb'), (x + w * .8, y + d * .2, z + h), (x + w * .8, y + d * .2, z + h + .3), .006)
    R0 = min(w, d)
    if a == 'britanya':
        hh = R0 * (.5 if e < 6 else .34); hip(mat('slate', roof or I['cati']), x, y, z + h + .015, w, d, hh, .05, .05, .05, 'flat') if e != 6 or 1 else 0; [(box(mat('brick', '#8f4330'), x + w * q, y + d * .35, z + h, .1, .17, hh + .12, .004), [cyl(mat('tile', '#b5603c'), x + w * q + .05, y + d * .35 + .05 + i * .07, z + h + hh + .12, .022, .07) for i in range(2)]) for q in ((.12, .78) if w > .7 else (.15,))]; return z + h + hh
    if a == 'rus': hh = R0 * .36; hip(mat('metal', roof or ('#3f7a58' if e < 6 else '#5b7f78'), metal=.35, rust=.1), x, y, z + h + .015, w, d, hh, .05, .09, .2, 'flat'); [box(mat('plaster', '#f0e8d8'), x + w * q, y + d * .4, z + h, .09, .12, hh + .06, .004) for q in (.2,)]; return z + h + hh
    hip(mat('tile', roof or I['cati']), x, y, z + h + .015, w, d, R0 * .3, .09); return z + h + R0 * .3


# Özgün gövdeler saklanır; yapilar içindeki kompozisyonlar artık imparatorluk gövdelerini çağırır.
timber_0, mud_0, smart_0, pod_0, spire_0 = Y.timber, Y.mud, Y.smart, Y.pod, Y.spire
B8 = {'osmanli': ('#d98a72', '#b3262b'), 'britanya': ('#6f93d6', '#24427f'), 'mogol': ('#8fd0dc', '#c9682a'), 'cing': ('#e6c066', '#a32a20'), 'rus': ('#7fc79c', '#2c6f45'), 'ispanyol': ('#e6a070', '#c4571f')}


def smart_i(x, y, w, d, h, z=0, glow=None, green=True, floors=None):
    t = smart_0(x, y, w, d, h, z, i_()['isik'], green and A[0] not in ('cing',), floors)
    if min(w, d) > .6: r = min(w, d) * .3; lathe(mat('panel', '#e6e4de'), x + w / 2, y + d / 2, [(r * 1.5, t - .01), (r * 1.5, t + .08), (r * 1.3, t + .1)], 40); return tac(x + w / 2, y + d / 2, t + .1, r, 7)
    return t
def pod_i(x, y, r, h, z=0, glass=None, stripe=None, lit=True): g, s = B8[A[0]]; t = pod_0(x, y, r, h, z, g, s, lit); return tac(x, y, t - r * .12, r * .42, 8) if r > .3 else t
def spire_i(x, y, r, h, glow='', z=0, ring=True):
    spire_0(x, y, r, h, i_()['isik'], z, ring)
    if r > .3:
        for k in range(4): a = k * math.pi / 2 + .785; q = r * 1.25; c, s = x + math.cos(a) * q, y + math.sin(a) * q; lathe(IV(), c, s, [(r * .24, z), (r * .17, z + h * .2), (r * .22, z + h * .26)], 24); tac(c, s, z + h * .26, r * .22, 9)


def yama(imp, e):
    A[0], E[0] = imp, e; g = lambda *a, **k: govde(*a[:5], z=k.get('z', a[6] if len(a) > 6 and isinstance(a[6], (int, float)) else 0), dr=k.get('dr', True))
    Y.timber = Y.temple = Y.palazzo = Y.factory = Y.office = g; Y.mud = lambda x, y, w, d, h, z=0, dr=True, col='': govde(x, y, w, d, h, z=z, dr=dr); Y.smart, Y.pod, Y.spire = smart_i, pod_i, spire_i
    f0 = flag_0; Y.flag = lambda x, y, z, h, col, s=1.0, pole='#4d3a28': f0(x, y, z, h, i_()['vurgu'], s, pole)
flag_0 = Y.flag


# ------------------------------------------------------------ kompozisyonlar (1-6. çağ)
def bayrak(x, y, z, h, s=.8): (flag_0(x, y, z, h, i_()['vurgu'], s), A[0] == 'mogol' and E[0] < 6 and tus(x + .12, y, z, h * .8))


def bitki(n, e):
    a = A[0]; k = {'osmanli': 'conifer', 'ispanyol': 'palm', 'rus': 'conifer'}.get(a, 'oak'); [tree(p, q, .03, .5 + .1 * R.random(), {'mogol': '#8a9a48', 'cing': '#5f8f4a', 'rus': '#3f6340'}.get(a, '#4f7434'), k) for p, q in ((n - .28, .3), (.28, n - .28), (n - .22, n * .52))]


def merkez_i(e):
    n = 3; a = A[0]; yard(e, n)
    if e <= 2:
        if a == 'mogol': box(mat('planks', '#8a5c38', row=.12), .55, .5, .03, 1.75, 1.75, .14, .01); ger(1.42, 1.38, .8, 1.15, .17, e); ger(.5, 2.35, .36, .55, .03, e); ger(2.45, .5, .36, .55, .03, e); kule(.4, .4, .9, .2, e); [tus(1.15 + i * .55, 2.5, .03, .9) for i in range(2)]; fire(2.45, 2.0, .03, .8)
        else: govde(.4, .4, 1.5, 1.4, .75 + .1 * e); govde(1.9, .75, .7, .9, .5); govde(.5, 1.8, .9, .6, .45); kule(.38 if a != 'cing' else 2.45, .38 if a != 'cing' else 2.35, 1.35 + .1 * e, .24, e); bayrak(2.6, 2.3, .03, 1.0)
        fire(1.95, 2.2, .03, .8); [pot(2.5 + .1 * (i % 2), 1.85 + i * .12, .03) for i in range(3)]; bitki(n, e); return
    s = mat('ashlar', '#c8beaa') if a != 'rus' else mat('block', '#a89f92'); box(s, .22, .22, .03, 2.3, 2.3, .16, .01); [box(s, 1.02, 2.52 + i * .05, .03, .8, .06, .16 - i * .04, .004) for i in range(4)]
    with cerceve(Matrix.Translation((0, 0, .19))):
        if a == 'osmanli':
            if e < 6: govde(.35, .35, 2.0, 1.9, .62, tas=1, e=e) if 0 else None
            w = duvar(e) if e != 5 else mat('ashlar', '#d6c6a6'); t = mat('plaster', '#f0e6d2'); box(w, .4, .4, 0, 1.95, 1.85, .8, .006); windows(.4, .4, 0, 1.95, 1.85, .8, 3, 2, .11, .17, t, cam(e), (lambda q, i, j, c: q == 'y' and i == c // 2 and j == 0), arch=True); box(t, .37, .37, .78, 2.01, 1.91, .05, .005); [kursun(.68 + p * 1.38, .68 + q * 1.3, .83, .22, e, None, True, .06) for p in (0, 1) for q in (0, 1)]; lathe(w, 1.375, 1.32, [(.68, .83), (.68, 1.0)], 8, False); kursun(1.375, 1.32, 1.0, .62, e, .52, True, .2); revak(.75, .4, 0, 1.25, 1.85, .42, t, 5, .2); [kursun(.88 + i * .25, 2.35, .55, .1, e, None, False, .0) for i in range(5)]; door(.4, .4, 1.95, 1.85, .87, .2, .36, mat('vplanks', '#5b3a26'), t); [kule(p, q, H_, rr, e) for p, q, H_, rr in ((.42, .42, 1.55 + .1 * e, .2), (2.35, .45, 1.15, .14), (.42, 2.15, 1.15, .14))]
        elif a == 'britanya': (govde(.35, .35, 2.0, 1.1, .7 + .1 * e), govde(.35, 1.35, .9, .95, .8), kule(1.95, 1.75, 1.35 + .08 * e, .32, e), [lathe(duvar(e), p, q, [(.16, 0), (.16, 1.25)], 24) or conical(mat('slate', '#4a5566'), p, q, 1.25, .18, .5) for p, q in ((.35, .35), (2.38, .4))])
        elif a == 'mogol':
            if e == 3: ger(1.35, 1.25, 1.0, 1.45, 0, 3); ger(.42, 2.2, .36, .6, 0, 3); ger(2.35, .45, .36, .6, 0, 3)
            else: govde(.35, .35, 2.0, 1.85, .95); ger(.5, 2.28, .3, .5, 0, 3)
            kule(2.3, 2.2, .95, .17, e); [tus(1.0 + i * .7, 2.45, 0, 1.0) for i in range(2)]
        elif a == 'cing':
            box(mat('ashlar', '#ddd6c6'), .3, .3, 0, 2.15, 2.0, .14, .006); [column(.3 + i * .195, 2.3, .14, .13, .014) for i in range(12) if i not in (5, 6)]
            with cerceve(Matrix.Translation((0, 0, .14))): govde(.5, .45, 1.75, 1.35, .7 + .1 * e); [kule(p, q, .75, .17, e) for p, q in ((.45, 2.05), (2.3, .5))] if e > 3 else 0
            [lathe(mat('metal', '#a9793a'), p, 2.1, [(.03, .14), (.07, .2), (.08, .28), (.06, .3)], 16) for p in (1.0, 1.75)]
        elif a == 'rus':
            govde(.4, .4, 1.9, 1.7, .9)
            if e == 3: kule(1.35, 1.25, 1.75, .3, 3); kule(.45, 2.1, 1.0, .2, 3); kule(2.3, .45, 1.1, .2, 3)
            else: lathe(mat('plaster', '#ece6d8'), 1.35, 1.25, [(.5, .9), (.5, 1.45)], 32); sogan(1.35, 1.25, 1.45, .5, '#c9982e', e, .28); [sogan(p, q, 1.05, .22, c, e) for p, q, c in ((.72, .7, '#2c5f9c'), (1.98, .7, '#2c7f58'), (.72, 1.8, '#2c7f58'), (1.98, 1.8, '#2c5f9c'))]; kule(.38, 2.3, 1.1, .17, e)
        else: (govde(.35, .35, 2.0, 1.2, .65 + .1 * e), govde(.35, 1.45, .85, .8, .7), kule(1.95, 1.9, 1.35 + .08 * e, .26, e), lathe(mat('plaster', '#efe6d2'), 1.2, .95, [(.36, 1.0), (.36, 1.4)], 32), dome(mat('tile', '#b5603c'), 1.2, .95, 1.4, .37, .34), ball(ALTIN(), 1.2, .95, 1.77, .035, 2))
    bayrak(.35, 2.72, .03, 1.1, .9); bayrak(2.72, 2.72, .03, 1.1, .9); bitki(n, e); [lamp(p, 2.72, e) for p in (.9, 2.0)]
    if e == 6: car(2.3, 2.52, '#2a2f36')


def ev_i(e):
    a = A[0]
    if a == 'mogol' and e <= 4: (ger(1.3, .6, .5, .78, 0, e), ger(.55, 1.35, .42, .66, 0, e), cart(1.25, 1.35, '#a08a5c'), [tube(wood('#6b4226'), (1.15 + i * .18, 1.85, 0), (1.15 + i * .18, 1.85, .2), .012) for i in range(5)], tube(wood('#6b4226'), (1.15, 1.85, .16), (1.87, 1.85, .16), .01), fire(1.0, 1.75, 0, .5)); return
    H = [0, .5, .55, .8, .95, 1.15, 1.6][e]; govde(.75, .2, 1.0, .85, H); govde(.16, 1.0, .75, .8, H * .68); tree(1.72, 1.35, 0, .7, '#5c8034', 'palm' if a == 'ispanyol' and e < 5 else 'oak'); crop(1.1, 1.55, .5, .3, '#6d8a3a', 2, .08) if e < 5 else (car(1.3, 1.45, '#a83228') if e == 6 else lamp(1.3, 1.6, 5)); [pot(1.02, 1.3 + i * .13, 0, .9) for i in range(2)] if e < 6 else 0
    if e < 5: barrel(1.05, 1.62, 0) if e > 2 else sack(1.05, 1.62, 0); tube(mat('straw', '#b9a06a'), (1.1, 1.2, .42), (1.75, 1.2, .42), .004); [put(mat('cloth', c), [(1.15 + i * .15, 1.2, .42), (1.26 + i * .15, 1.2, .42), (1.26 + i * .15, 1.215, .27), (1.15 + i * .15, 1.215, .27)], [(0, 1, 2, 3)]) for i, c in enumerate(('#e2d8c2', i_()['vurgu'], '#8aa0a8', '#e2d8c2'))]; [tube(wood(), (q, 1.2, 0), (q, 1.2, .43), .01) for q in (1.1, 1.75)]


def altin_i(e):
    h = [0, .55, .6, .7, .8, 1.0, 1.35][e]; govde(.2, .15, 1.35, 1.0, h); v = i_()['vurgu']
    if e < 6: stall(.15, 1.4, .72, .42, v, 0); stall(1.02, 1.4, .72, .42, i_()['ikinci'], 2)
    else: [tree(.3 + i * .3, 1.75, 0, .42, '#4c7c34') for i in range(3)]; car(1.25, 1.45, '#d9c06a'); car(1.52, 1.45, '#e8e6e0')
    coin_sign(1.78, 1.05, .62); [crate(1.68, .3 + i * .26, 0, .18) for i in range(3)] if e < 6 else 0; A[0] == 'mogol' and e < 4 and cart(1.55, .6, '#c9a24a')


def arastirma_i(e):
    a = A[0]; h = [0, .6, .65, .7, .8, .95, 1.5][e]
    if a == 'mogol' and e < 5: ger(.75, .8, .62, .95, 0, e)
    else: govde(.15, .15, 1.0, 1.15, h)
    x, y, r = 1.42, 1.0, .36; w = duvar(max(2, e)) if a not in ('mogol', 'rus') or e > 4 else mat('block', '#a39b8c'); H = h * .85; t = mat('plaster', '#e9e0cc'); lathe(w, x, y, [(r * 1.08, 0), (r, .1), (r, H), (r * 1.1, H + .04), (r * 1.1, H + .08)], 32)
    for i in range(7): q = i * .5 - .7; obox(cam(e), (x + math.cos(q) * r, y + math.sin(q) * r, H * .6), (.02, .1, H * .34), (0, 0, math.degrees(q)), .003)
    if a == 'osmanli': kursun(x, y, H + .08, r * .96, e)
    elif a == 'rus': sogan(x, y, H + .08, r * .9, '#2c5f9c', e, .12)
    else: dome(mat('metal', {'cing': '#b8902c', 'mogol': '#1f7f9a', 'britanya': '#5d8f80', 'ispanyol': '#b5603c'}[a], rust=.1, metal=.5), x, y, H + .08, r, r * .85)
    g = ALTIN()  # rasat aletleri: çemberli küre ve dürbün
    for q in ((0, 0), (math.pi / 2, 0), (1.0, .6), (.4, 1.2)): torus(g, (.6, 1.62, .42), .17, .009, q, 40, 8)
    ball(mat('paint', '#2c5f9c'), .6, 1.62, .42, .06, 3); tube(wood(), (.6, 1.62, 0), (.6, 1.62, .25), .03, .02)
    if e >= 4: [tube(wood('#5a3a22'), (1.1 + math.cos(q) * .12, 1.72 + math.sin(q) * .12, 0), (1.1, 1.72, .34), .01) for q in (0, 2.1, 4.2)]; tube(mat('metal', '#a9793a'), (1.02, 1.64, .28), (1.24, 1.86, .52), .035, .045)
    if e == 6: dish(.6, .6, h + .55, 1.1)
    bitki(2, e)


def kisla_i(e):
    h = [0, .5, .55, .62, .7, .8, .95][e]; box(mat('soil' if e < 5 else 'concrete', '#9a7a52' if e < 5 else '#7d7c78'), .05, 1.1, 0, 1.9, .85, .014, .003); govde(.12, .12, 1.6, .85, h); v = i_()['vurgu']
    if e < 5: [target(.5 + i * .4, 1.28) for i in range(2)]; rack(1.3, 1.25); [(tube(wood(), (.08 + i * .12, 1.94, 0), (.08 + i * .12, 1.94, .2 + .02 * (i % 2)), .014)) for i in range(16)]; tube(wood(), (.08, 1.94, .13), (1.9, 1.94, .13), .01)
    elif e == 5: field_gun(.55, 1.45, 1.0); field_gun(1.15, 1.45, 1.0)
    else: tank_veh(.85, 1.5, 1.0, '#5a6340', v)
    kule(1.72, .28, h * 1.5, .15, e) if e < 6 else 0; bayrak(.1, 1.15, 0, 1.15); bayrak(1.88, 1.15, 0, 1.15)


def komuta_i(e):
    yard(e, 2); h = [0, .65, .7, .8, .9, 1.0, 1.3][e]; govde(.25, .25, 1.25, 1.15, h); kule(1.6, 1.55, [0, .9, 1.0, 1.15, 1.3, 1.4, 1.6][e], .17, e); bayrak(.14, 1.86, .03, 1.5, 1.1); bayrak(.14, 1.1, .03, 1.1, .8); [lamp(a, 1.8, e) for a in (.6, 1.05)]; e == 6 and dish(.6, .6, h + .4, .9)
    m = mat('metal', '#a9793a') if e < 6 else mat('metal', '#3d4247'); box(mat('ashlar', '#c8beaa'), .55, 1.58, .03, .3, .18, .16, .005); ball(m, .7, 1.67, .34, .06, 3, (1, .8, 1.3)); ball(m, .7, 1.67, .47, .04, 3)


def savunma_i(e):
    a = A[0]; w = duvar(e) if a not in ('mogol',) else mat('planks', '#8a5c38'); ta = mat('block', '#9a9184') if e < 6 else mat('concrete', '#a5a39b'); x = y = .5; r = .3; h = [0, .9, 1.0, 1.15, .9, .8, .7][e]
    if e <= 3:
        box(ta, .12, .12, 0, .76, .76, .12, .01); kule(x, y, h, .2 if a == 'osmanli' else .24, e) if a != 'osmanli' else (lathe(ta, x, y, [(.33, .1), (.29, .2), (.28, h), (.34, h + .06), (.34, h + .12)], 8, False), [obox(ta, (x + math.cos(q) * .31, y + math.sin(q) * .31, h + .17), (.07, .1, .11), (0, 0, math.degrees(q)), .005) for q in [i * .785 + .39 for i in range(8)]], kursun(x, y, h + .1, .2, e, None, True, .06))
        bayrak(.86, .14, .1, h * .8, .6); return
    if e == 4: lathe(ta, x, y, [(.47, 0), (.42, h * .6), (.42, h * .62), (.45, h * .66)], 8, False); [obox(ta, (x + math.cos(q) * .4, y + math.sin(q) * .4, h * .72), (.08, .17, .14), (0, 0, math.degrees(q)), .006) for q in [i * .785 + .39 for i in range(8)]]; tac(.42, .42, h * .66, .19, e); cyl(mat('wood', '#6b4a2f'), .7, .7, h * .66, .06, .05); tube(mat('metal', '#a9793a'), (.6, .6, h * .75), (.93, .93, h * .82), .05, .04)
    elif e == 5: lathe(ta, x, y, [(.46, 0), (.42, .5), (.45, .54)], 24); tac(.38, .38, .54, .18, e); [tube(mat('metal', '#33363a'), (.62 + p, .62 - p, .6), (.95 + p, .95 - p, .74), .035, .028) for p in (-.1, .1)]; box(mat('metal', '#454a50'), .5, .5, .54, .25, .25, .12, .01)
    else: box(ta, .06, .06, 0, .88, .88, .12, .01); lathe(mat('paint', '#5f6b46'), x, y, [(.3, .12), (.28, .36)], 30); obox(mat('paint', '#5f6b46'), (x, y, .5), (.3, .42, .3), (0, 0, 45), .02); [tube(mat('paint', '#e4e0d4'), (x + p * .09 - .1, y - p * .09 - .1, .55), (x + p * .09 + .2, y - p * .09 + .2, .85), .035) for p in (-1, 0, 1)]; [lathe(mat('paint', i_()['vurgu']), 0, 0, [(.001, 0)], 3) for _ in range(0)]; dish(.25, .25, .5, .6)
    bayrak(.9, .1, .02, .95, .6)


OZEL = dict(merkez=merkez_i, ev=ev_i, altin=altin_i, arastirma=arastirma_i, kisla=kisla_i, komuta=komuta_i, savunma=savunma_i)


def cek(imp, tur, e, yol, ornek=40):
    reset(hash_s(tur) + e); yama(imp, e); n = BOY.get(tur, 2); (OZEL[tur] if 1 <= e <= 6 else BINA[tur])(e) if tur in OZEL else BINA[tur](e)
    if e > 6 and tur == 'savunma': tac(.24, .24, .1, .13, e); bayrak(.9, .12, .02, .9, .55)
    if e < 8 and tur != 'gida': tufts(.1, .1, n - .2, n - .2, 30 * n, ['#8a8a45', '#a39a55', '#7d8f45', '#5f7a35', '#6d8a3d', '#6f7a45', '#5f8a40', '#3f7a5a'][e])
    flush(); U = UST[n] + 30; w, h = n * 64 + 90, n * 32 + U + 24; light(amb=.85 if e < 8 else .7, sky='#a9c6e6' if e < 7 else '#8fa0d8', sun=4.6); s = setup(w, h, ornek, OLCEK); iso_camera(w, h, w / 2, U); shoot(yol)


if __name__ == '__main__':
    import sys, os, time, traceback
    out, *isler = sys.argv[1:]
    for i in isler:
        imp, tur, e = i.split(':'); t = time.time(); f = os.path.join(out, f'{imp}-{tur}{e}.png')
        try: cek(imp, tur, int(e), f, int(os.environ.get('ORNEK', 40))); print(i, round(time.time() - t, 1), flush=True)
        except Exception: print('HATA', i, flush=True); traceback.print_exc()
