"""Kırk birlik: her biri iki takım rengi ve üç duruşla."""
from donanim import *
import yapilar as Y

PM = 19  # 1x ölçekte bir metrenin pikseli
ADIM = {0: dict(ayak_r=(-.17, .12, 0), ayak_l=(.2, -.12, 0), kok=(0, 0, -.025)), 1: dict(ayak_r=(-.36, .09, .07), ayakr_e=38, ayak_l=(.32, -.09, .0), kok=(0, 0, -.055)), 2: dict(ayak_r=(.32, .09, 0), ayak_l=(-.36, -.09, .07), ayakl_e=38, kok=(0, 0, -.055))}
SIRT = {}
ADIM[3] = dict(ayak_r=(-.34, .13, .03), ayakr_e=30, ayak_l=(.4, -.1, 0), kok=(.1, 0, -.09))  # hamle
# ---- İmparatorluk kılığı
IMP = [None]
DOGU = {'osmanli', 'mogol', 'cing', 'rus'}
BASLIK = {
 'osmanli': dict(tunc='sivri', galea='sivri', sovalye='sivri', tuylu='kecebork', sako='fes', modern='bordo'),
 'britanya': dict(galea='tunc', tuylu='tudor', sako='ayi', modern='brodie'),
 'mogol': dict(tunc='kurk', galea='kurk', sovalye='sivri', tuylu='kurk', sako='kurk'),
 'cing': dict(tunc='hasir', galea='sivri', sovalye='sivri', tuylu='sancak', sako='sancak'),
 'rus': dict(tunc='kalpak', galea='sisak', sovalye='sisak', tuylu='kalpak', modern='usanka'),
 'ispanyol': dict(tuylu='morion', modern='bere'),
}
# 5. çağ alayları: ceket, pantolon, çapraz kayış, etek boyu
SINIF = ['']
ALAY = {
 'osmanli': ('#26365f', '#2b3c66', '#2a1c14', -2.0), 'britanya': ('#b3202a', '#2b3038', '#ece8dc', -2.5), 'mogol': ('#1f6f86', '#4a3426', '#c9682a', -4.4),
 'cing': ('#2b4a78', '#26334a', '#d9a520', -3.4), 'rus': ('#2a5a3c', '#e4e0d2', '#ece8dc', -2.5), 'ispanyol': ('#ece6d6', '#ece6d6', '#c4571f', -2.9),
}
# 6. çağın kamuflajı
KAMU = {'osmanli': '#6e6a46', 'britanya': '#8d7d5a', 'mogol': '#7f7048', 'cing': '#4c6a4e', 'rus': '#4a5638', 'ispanyol': '#6f6238'}
baslik_0 = baslik
def baslik(tur, h, renk, m=None):
    if IMP[0] == 'britanya' and SINIF[0] == 'menzilli' and tur == 'sako': return baslik_0('sako', h, renk, m)
    return baslik_0(BASLIK.get(IMP[0], {}).get(tur, tur), h, renk, m)


def kaftanli(s, cag, T):
    """Doğu imparatorluklarının 2-4. çağ kılığı: uzun kaftan, kuşak, çizme, üstünde zırh ya da sırma."""
    a = IMP[0]; B = s.bas(); K = mat('cloth', T); et = lambda alt: (lambda c: c[1] > alt and not kol(c)); gov = lambda *q, **k: (lambda c: govde(c, *q, **k)); ic = mat('cloth', {'osmanli': '#e6dcc4', 'mogol': '#8a5a34', 'cing': '#2c3f6b', 'rus': '#8c2c24'}[a])
    yeni = a == 'osmanli' and cag == 4
    if yeni: s.kabuk(mat('cloth', '#2f4f8f'), lambda c: pantolon(c, alt=-5.0), .2, fonk=lambda p: .42 * max(0, math.sin((p[1] + 5.0) / 5.4 * math.pi)), kiris=.16); s.kabuk(LE('#d09a2c'), lambda c: c[1] < -4.9, .18, 'body', kiris=.06)
    else: s.kabuk(mat('cloth', '#4a3a30'), lambda c: pantolon(c, alt=-4.2), .2, kiris=.1); s.kabuk(LE({'cing': '#17130f', 'rus': '#8c2c24' if cag == 4 else '#3a2417'}.get(a, '#3a2417')), lambda c: c[1] < -4.2, .16, 'body', kiris=.06)
    boy = -2.3 if yeni else -4.1
    s.kabuk(K, gov(alt=.3, kolu=4.0, boyun=6.1), .18, kiris=.08); s.kabuk(K, et(boy), .2, 'helper-skirt', kiris=.24); s.kabuk(ic, lambda c: et(boy)(c) and abs(c[0]) < .22 and c[2] > 0, .26, 'helper-skirt'); s.kabuk(ic, lambda c: c[1] > 1.6 and 3.55 < abs(c[0]) < 4.05, .26); s.kabuk(mat('cloth', {'osmanli': '#d8b25a', 'mogol': '#c9682a', 'cing': '#a32a20', 'rus': '#d9c27a'}[a]), lambda c: govde(c, alt=.5, kolu=1.8) and c[1] < 1.25, .32, kiris=.05)
    if cag < 4:
        z = mat('mail', '#a9b0b6') if a in ('osmanli', 'rus') else LE('#5a3423'); s.kabuk(z, lambda c: govde(c, alt=1.2, kolu=1.6, boyun=5.8), .28, kalin=.008)
        for i in range(4): y = 1.5 + i * .85; s.kabuk(ST() if a != 'mogol' else BZ(), lambda c, y=y: govde(c, alt=y, kolu=1.3) and c[1] < y + .6 and c[2] > .1 and not kol(c), .36, kalin=.006)
        s.kabuk(ST() if a != 'mogol' else LE('#6a3c26'), lambda c: c[1] > 3.3 and 1.45 < abs(c[0]) < 2.5, .34, kalin=.008); s.kabuk(ST(), lambda c: c[1] > 1.6 and 3.0 < abs(c[0]) < 3.5, .28, kalin=.005)
    else:
        [s.kabuk(GD(), (lambda c, y=y: govde(c, alt=y, kolu=1.0) and c[1] < y + .14 and c[2] > .3 and abs(c[0]) < .85), .24, kalin=.003) for y in (1.9, 2.6, 3.3, 4.0, 4.7)]; bandolier(s, LE('#5a3a22'))
    baslik({2: 'galea', 3: 'sovalye', 4: 'tuylu'}[cag], B, T)
    if a != 'cing': s.sac('#2a1c14' if a != 'rus' else '#6b4a2c', sakalli, 2600, .22 if a != 'rus' else .7, tara=(0, -1, .5), carp=False, agirlik=.4, adim=4, kalin=.0016)


def giydir(s, cag, T, sinif='piyade', h=None):
    """Çağın üniforması. T: takım rengi."""
    K = mat('cloth', T); koyu = mat('cloth', T, k=1); B = s.bas(); deri = tenmat('#c08a62' if cag not in (1,) else '#9a6440'); gov = lambda *a, **k: (lambda c: govde(c, *a, **k)); et = lambda alt: (lambda c: c[1] > alt and not kol(c))
    kap = lambda c: False
    if 2 <= cag <= 4 and IMP[0] in DOGU: kaftanli(s, cag, T)
    elif cag == 0:
        hd = LE('#7a5232'); s.kabuk(hd, lambda c: govde(c, alt=.2, kolu=2.05) and (c[0] < 1.0 or c[1] < 4.3), .16, kiris=.12); s.kabuk(hd, et(-2.2), .25, 'helper-skirt', kiris=.2); r = lambda c: govde(c, alt=.2, kolu=2.05) and (c[0] < 1.0 or c[1] < 4.3); s.sac('#5f3d22', r, 9000, .7, tara=(0, -1, .1), kabar=.55, agirlik=.4, carp=False, adim=5, kalin=.0028, kume=0) if True else 0
        sg = lambda c: c[1] < -5.4; s.kabuk(LE('#5a3a22'), sg, .16, 'body', kiris=.1); s.kabuk(K, lambda c: govde(c, alt=.55, kolu=1.8) and c[1] < 1.5, .3); s.kabuk(K, lambda c: 3.0 < abs(c[0]) < 3.5 and c[1] > 1.6, .1)
        s.sac('#2a1a10', sacli, 7000, 1.5, tara=lambda q: (q[0], -.3, -1), kalin=.0022, dalga=.5); s.sac('#2a1a10', sakalli, 3000, .5, tara=(0, -1, .3), carp=False, agirlik=.4, adim=5, kalin=.0018)
    elif cag == 1:
        s.kabuk(mat('cloth', '#e3dac4'), et(-2.6), .1, 'helper-skirt', kiris=.12); s.kabuk(mat('mail', '#a8672a'), gov(alt=.6, kolu=2.5), .2); s.kabuk(K, lambda c: govde(c, alt=.5, kolu=1.8) and c[1] < 1.15, .3); s.kabuk(BZ(), lambda c: abs(c[0]) > 3.45 and 1.6 < c[1] and abs(c[0]) < 4.0, .12); s.kabuk(BZ(), lambda c: -7.0 < c[1] < -4.2, .12); s.kabuk(LE(), lambda c: c[1] < -7.35, .12, 'body'); pelerin(s, T); baslik('tunc', B, T); s.sac('#17100c', sakalli, 3000, .5, tara=(0, -1, .3), carp=False, agirlik=.4, adim=5, kalin=.0018)
    elif cag == 2:
        s.kabuk(K, gov(alt=.3, kolu=2.75), .14, kiris=.06); s.kabuk(K, et(-2.7), .12, 'helper-skirt', kiris=.18); z = IR()
        for i in range(6): y = .9 + i * .5; s.kabuk(z, lambda c, y=y: govde(c, alt=y - .02, kolu=1.75) and c[1] < y + .52 and not kol(c), .24 + .03 * (i % 2), kalin=.007)
        s.kabuk(z, lambda c: 3.9 < c[1] < 5.6 and 1.0 < abs(c[0]) < 2.4, .3, kalin=.007); s.kabuk(LE('#4a2c1a'), et(-1.2), .24, 'helper-skirt', fonk=lambda p: -.1 if math.sin(math.atan2(p[0], p[2]) * 11) < 0 else 0); s.kabuk(LE(), lambda c: c[1] < -5.9, .1, 'body'); s.kabuk(BZ(), lambda c: -7.0 < c[1] < -3.9 and c[2] > .1, .13); baslik('galea', B, T); IMP[0] in (None, 'ispanyol') and kask_sac(B, T, [((math.cos(a) * .139 - .004, 0, math.sin(a) * .146 - .010), (math.cos(a), 0, math.sin(a))) for a in [.45 + i * .25 for i in range(10)]])
    elif cag == 3:
        ml = mat('mail', '#b5bcc2'); z = ST(); s.kabuk(ml, gov(alt=.3, kolu=4.0, boyun=6.2), .12); s.kabuk(ml, et(-3.0), .1, 'helper-skirt'); s.kabuk(K, gov(alt=.3, kolu=1.85), .22, kiris=.06); s.kabuk(K, et(-2.9), .22, 'helper-skirt', kiris=.22); s.kabuk(LE('#3a2417'), lambda c: govde(c, alt=.75, kolu=1.8) and c[1] < 1.15, .3); s.kabuk(z, lambda c: c[1] > 3.3 and 1.45 < abs(c[0]) < 2.5, .3, kalin=.007); s.kabuk(z, lambda c: c[1] > 1.6 and 2.85 < abs(c[0]) < 3.35, .24, kalin=.007); s.kabuk(z, lambda c: c[1] > 1.6 and 3.4 < abs(c[0]) < 4.05, .15); s.kabuk(z, lambda c: c[1] < -.6 and not kol(c), .1); s.kabuk(z, lambda c: -4.3 < c[1] < -3.3 and not kol(c), .22); s.kabuk(z, lambda c: c[1] < -7.0, .12, 'body'); s.kabuk(z, el_, .06, 'body'); baslik('sovalye', B, T)
    elif cag == 4:
        if IMP[0] == 'britanya': K = mat('cloth', '#a8202a')  # Tudor muhafızının kırmızısı
        s.kabuk(K, gov(alt=.5, kolu=4.1), .18, fonk=lambda p: .28 * max(0, math.sin((abs(p[0]) - 1.7) * 2.6)) if 1.7 < abs(p[0]) < 2.9 and p[1] > 1.6 else 0, kiris=.09); s.kabuk(mat('cloth', '#d8b25a'), lambda c: govde(c, alt=.5, kolu=.13) and c[2] > 0 and c[1] < 5.4, .25); s.kabuk(mat('cloth', '#4a3a30'), lambda c: pantolon(c, alt=-4.2), .16, fonk=lambda p: .5 * max(0, math.sin((p[1] + 3.9) / 4.6 * math.pi)), kiris=.12); s.kabuk(mat('cloth', '#e2dac6'), lambda c: c[1] < -3.6 and not kol(c), .05); s.kabuk(LE('#3a2417'), lambda c: c[1] < -4.6, .14, 'body', kiris=.06); s.kabuk(LE('#3a2417'), lambda c: govde(c, alt=.6, kolu=1.8) and c[1] < 1.0, .3); yaka(s, B); baslik('tuylu', B, T); [None for _ in [0]]; IMP[0] in (None, 'britanya') and tuy_h(B, (.0, -.1, .06), (-.6, -.5, .7), .3, '#ece6d8'); s.sac('#3b2a20', sakalli, 2500, .3, tara=(0, -1, .5), carp=False, agirlik=.4, adim=4, kalin=.0016); bandolier(s, LE('#5a3a22'))
    elif cag == 5:
        ck, pt, ky, boy = ALAY.get(IMP[0], (T, '#c9c3b2', '#e8e4d8', -2.5))
        if IMP[0] == 'britanya' and SINIF[0] == 'menzilli': ck, pt, ky = '#2f5a3a', '#2b3038', '#17130f'
        K = mat('cloth', ck); uzun = IMP[0] in ('mogol', 'cing')
        s.kabuk(K, gov(alt=.4, kolu=4.1, boyun=6.1), .15, kiris=.06); s.kabuk(K, lambda c: et(boy)(c) and (uzun or c[2] < .95), .16, 'helper-skirt', kiris=.1); s.kabuk(mat('cloth', pt), lambda c: pantolon(c), .1, kiris=.07)
        s.kabuk(mat('cloth', T if ck != T else '#e8e4d8'), lambda c: c[1] > 1.6 and 3.5 < abs(c[0]) < 4.05, .22); s.kabuk(LE('#17130f'), lambda c: c[1] < -4.9, .13, 'body'); w = mat('cloth', ky); (bandolier if uzun else carpraz)(s, w); s.kabuk(w, lambda c: govde(c, alt=.85, kolu=1.8) and c[1] < 1.2, .26); [ball(GD(), *(s.dunya(s.v_yuzey((q * .42, y, 1.6)))), .011, 2) for y in (2.0, 2.6, 3.2, 3.8, 4.4, 5.0) for q in (-1, 1)]; s.kabuk(GD(), lambda c: c[1] > 4.3 and 1.35 < abs(c[0]) < 2.05, .3); obox(LE('#4a3020'), tuple(Vector(s.sirt()) + Vector((-.09, 0, .02))), (.14, .3, .3), (0, 0, 0), .02); baslik('sako', B, T)
    elif cag == 6:
        cm = mat('camo', KAMU.get(IMP[0], '#5f6a42')); s.kabuk(cm, gov(alt=.3, kolu=4.1), .15, kiris=.12); s.kabuk(cm, lambda c: pantolon(c, alt=-6.6), .18, kiris=.16); s.kabuk(LE('#2e2419'), lambda c: c[1] < -6.2, .14, 'body'); v = mat('cloth', '#4a4d35'); s.kabuk(v, gov(alt=1.0, kolu=1.5), .32, kalin=.012); G = s.kemik('spine01'); 
        with cerceve(s.on()): [obox(v, (.03, y, z), (.045, .075, .1), (0, 0, 0), .01) for y in (-.12, -.04, .04, .12) for z in (-.17,)]; obox(v, (.02, .08, .02), (.03, .08, .08), (0, 0, 0), .01)
        obox(v, tuple(Vector(s.sirt()) + Vector((-.13, 0, 0))), (.2, .34, .44), (0, 0, 0), .05); s.kabuk(K, lambda c: c[1] > 1.6 and 2.45 < abs(c[0]) < 2.95, .24); s.kabuk(mat('cloth', '#33352a'), lambda c: -4.4 < c[1] < -3.3 and c[2] > .1, .3); s.kabuk(LE('#26221c'), el_, .05, 'body'); baslik('modern', B, T)
    elif cag == 7:
        s.kabuk(mat('cloth', '#1d2429'), lambda c: govde(c, alt=.2, kolu=4.1, boyun=6.2) or pantolon(c, alt=-6.6), .1); a = mat('paint', '#2f3d48', coat=.6); tm = mat('paint', T, coat=.6); zirh(s, a, tm); d = mat('metal', '#59646d'); g = mat('glow', '#35e0d0', p=6)
        for q, S in ((1, 'R'), (-1, 'L')): iskelet(s, S, q, d, g)
        s.kabuk(mat('cloth', '#14181b'), el_, .06, 'body'); obox(a, tuple(Vector(s.sirt()) + Vector((-.12, 0, .03))), (.15, .28, .36), (0, 0, 0), .04); [tube(g, tuple(Vector(s.sirt()) + Vector((-.2, q * .07, -.1))), tuple(Vector(s.sirt()) + Vector((-.2, q * .07, .15))), .008) for q in (-1, 1)]; baslik('siber', B, T)
    elif cag == 8:
        w = mat('cloth', '#dfe2e4'); s.kabuk(w, lambda c: govde(c, alt=.2, kolu=4.2, boyun=6.0), .42, kiris=.2, frek=1.6); s.kabuk(w, lambda c: pantolon(c, alt=-6.6), .4, kiris=.22, frek=1.6); tm = mat('paint', T, coat=.4); [s.kabuk(tm, f, .62, kalin=.006) for f in (lambda c: c[1] > 1.6 and 2.35 < abs(c[0]) < 2.6, lambda c: -2.3 < c[1] < -2.0 and not kol(c))]; s.kabuk(mat('paint', '#cfd4d8', coat=.4), lambda c: govde(c, alt=2.4, kolu=1.45), .62, kalin=.01); s.kabuk(mat('paint', '#6c757d'), lambda c: c[1] < -6.2, .24, 'body'); s.kabuk(mat('paint', '#6c757d'), el_, .16, 'body'); s.kabuk(mat('paint', '#6c757d'), lambda c: govde(c, alt=.6, kolu=1.8) and c[1] < 1.05, .62)
        with cerceve(s.on()): obox(mat('paint', '#8c959c'), (.055, 0, -.02), (.06, .17, .12), (0, 0, 0), .012); [ball(mat('glow', c, p=5), .088, -.05 + i * .035, .0, .008, 1) for i, c in enumerate(('#ff5a4a', '#ffd35a', '#5affa0'))]; obox(tm, (.087, .0, -.05), (.004, .14, .02), (0, 0, 0), 0)
        p = Vector(s.sirt()); obox(mat('paint', '#d5dade', coat=.4), tuple(p + Vector((-.2, 0, .04))), (.24, .42, .58), (0, 0, 0), .05); obox(tm, tuple(p + Vector((-.325, 0, .12))), (.01, .3, .08), (0, 0, 0), .004); baslik('uzay', B, T)
    else:
        s.kabuk(mat('cloth', '#241a44'), lambda c: govde(c, alt=.2, kolu=4.1, boyun=6.2) or pantolon(c, alt=-6.6), .1); zirh(s, mat('paint', '#5a4a9a', coat=1, rough=.2, wear=.08), mat('paint', T, coat=1, rough=.25), GD()); s.kabuk(mat('paint', '#5a4a9a', coat=1, rough=.2), el_, .08, 'body'); g = mat('glow', '#ffd76a', p=6)
        with cerceve(s.on()): ball(mat('gem', '#ffd76a', p=2), .045, 0, .03, .04, 3, (.5, 1, 1)); torus(GD(), (.045, 0, .03), .045, .008, (0, math.pi / 2), 30, 8); [path(g, [(.035, q * .05, .05), (.03, q * .12, .1), (.0, q * .16, .14)], .005) for q in (-1, 1)]
        pelerin(s, T, 1.0); baslik('galaksi', B, T)
    s.ten(deri, lambda c: (cag > 0 and c[1] > 7.95 and c[2] < 1.15) or (cag == 8) or (cag > 5 and el_(c)) or (cag > 0 and (c[1] < 5.2 and not el_(c)) and not (cag in (1, 2) and (c[1] < -2.4 or abs(c[0]) > 2.6))))
    if cag < 7 and cag != 3: s.goz()


def zirh(s, a, tm, kenar=None):
    s.kabuk(a, lambda c: govde(c, alt=2.9, kolu=1.5), .3, kalin=.012); s.kabuk(a, lambda c: govde(c, alt=1.2, kolu=1.5) and c[1] < 2.8, .2, kalin=.008); s.kabuk(tm, lambda c: c[1] > 3.6 and 1.45 < abs(c[0]) < 2.5, .4, kalin=.012); s.kabuk(a, lambda c: c[1] > 1.6 and 3.2 < abs(c[0]) < 4.05, .26, kalin=.008); s.kabuk(a, lambda c: -2.9 < c[1] < -.6 and not kol(c) and c[2] > -.35, .24, kalin=.01); s.kabuk(kenar or tm, lambda c: -4.25 < c[1] < -3.3 and c[2] > .05 and not kol(c), .32, kalin=.012); s.kabuk(a, lambda c: -6.6 < c[1] < -4.5 and not kol(c), .22, kalin=.01); s.kabuk(a, lambda c: c[1] < -6.7, .22, 'body', kalin=.01); s.kabuk(kenar or a, lambda c: govde(c, alt=.5, kolu=1.8) and c[1] < 1.1, .3, kalin=.01)


def iskelet(s, S, q, d, g):
    o = Vector((0, q * .1, 0)); f = lambda b, y=.09: Vector(s.dunya(s.P[b + '.' + S])) + Vector((0, q * y, 0)); h, k, a = f('upperleg01', .12), f('lowerleg01', .085), f('foot', .07); u, e, w = f('upperarm01', .09), f('lowerarm01', .07), f('wrist', .06); [tube(d, tuple(x), tuple(y), .016) for x, y in ((h, k), (k, a), (u, e), (e, w))]; [(ball(d, *x, .036, 3), tube(g, tuple(x + Vector((0, q * .03, 0))), tuple(x + Vector((0, q * .04, 0))), .014)) for x in (h, k, e)]


def pelerin(s, T, uz=1.05):
    n, k = 14, 12; a = Vector(s.dunya(s.P['clavicle.L'])); M = s.kemik('spine01'); v = []
    for j in range(k + 1):
        t = j / k
        for i in range(n + 1): u = (i / n - .5) * 2; p = M @ Vector((-.09 - .05 * (1 - u * u), u * .19, .02)); v.append(Vector((p.x - .05 - .28 * t ** 1.3 - .03 * math.cos(u * 11) * t, p.y * (1 + .55 * t) + .02 * math.sin(t * 5), p.z - uz * t * (1 - .0 * abs(u)))))
    mesh(mat('cloth', T), v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)], 1, .008)


def yaka(s, B):
    w = mat('cloth', '#eee9dc'); M = s.kemik('neck01'); n = 60; v = []
    for r, z in ((.065, .04), (.135, .075), (.135, .06), (.065, .02)):
        for i in range(n): a = 2 * math.pi * i / n; v.append(M @ Vector((math.cos(a) * r, math.sin(a) * r, z + (.014 * math.sin(a * 15) if r > .1 else 0))))
    mesh(w, v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)], 1)


def tuy_h(B, p, d, L, c):
    with cerceve(B): tuy(p, d, L, c)


def carpraz(s, m):
    for q in (-1, 1): s.kabuk(m, lambda c, q=q: govde(c, alt=.9, kolu=1.6) and abs(c[0] * q - (c[1] - 3.0) * .48) < .24, .25, kalin=.005)
def bandolier(s, m): s.kabuk(m, lambda c: govde(c, alt=.9, kolu=1.6) and abs(c[0] - (c[1] - 3.0) * .48) < .24, .3, kalin=.006)


def on(s):
    """Göğüs önü çerçevesi."""
    b = s.kan[:13380]; i = np.where((np.abs(b[:, 0]) < .25) & (np.abs(b[:, 1] - 4.2) < .3) & (b[:, 2] > .5))[0]; p = Vector(s.dunya(s.v[i].mean(0))); M = s.kemik('spine02').to_3x3().normalized().to_4x4(); M.translation = p + M.to_3x3() @ Vector((.03, 0, 0)); return M
def sirt(s): b = s.kan[:13380]; i = np.where((np.abs(b[:, 0]) < .3) & (np.abs(b[:, 1] - 3.9) < .3) & (b[:, 2] < 0))[0]; return tuple(s.dunya(s.v[i].mean(0)))
def v_yuzey(s, c): b = s.kan[:13380]; i = np.argmin(((b - np.array(c)) ** 2).sum(1)); return s.v[i] + s.normaller()[i] * .28
Insan.on, Insan.sirt, Insan.v_yuzey = on, sirt, v_yuzey


def tut(s, sd, d, ek=(0, 0, 0), up=(0, 0, 1)): return yon(Vector(s.el(sd)) + Vector(ek), d, up)


def insan(cag, T, k, poz=None, **kw):
    s = Insan(kas=.72 if cag < 7 else .66, irk=((1, 0, 0), (.4, 0, .6), (1, 0, 0), (1, 0, 0), (.7, .3, 0), (1, 0, 0), (.6, .4, 0), (0, 1, 0), (.5, 0, .5), (1, 0, 0))[cag] if IMP[0] not in ('mogol', 'cing') else (.1, .9, 0)); p = dict(ADIM[k]); p.update(poz or {}); s.poz(**p); giydir(s, cag, T); return s


NISAN = lambda k: dict(el_r=(.30, .13, 1.36), el_l=(.60, .02, 1.40), don=-28, egim=5, bas=(8, 4)) if k == 0 else dict(el_r=(.20, .20, 1.08), el_l=(.38, -.10, 1.24), don=-14, egim=6)
def silah_yonu(s, k): a, b = Vector(s.el('R')), Vector(s.el('L')); return (b - a) + (Vector((0, .0, -.015)) if k == 0 else Vector((0, 0, 0)))


# ------------------------------------------------------------ birlikler
def piyade(c, T, k):
    if k == 3 and c in (0, 1, 2, 3, 9):
        s = insan(c, T, 3, dict(el_r=(.66, .16, 1.3 if c != 0 else 1.15), el_l=(.1, -.34, 1.15), egim=20, don=22)); yn = {0: (.9, -.1, -.25), 1: (1, 0, -.02), 2: (1, 0, .05), 3: (.95, -.1, -.3), 9: (.95, -.1, -.3)}[c]
        with tut(s, 'R', yn): (sopa() if c == 0 else mizrak(2.3, 1.0) if c == 1 else kilic(.52) if c == 2 else kilic(*((.8, 'egri') if IMP[0] in ('osmanli', 'mogol') else (.85, 'uzun'))) if c == 3 else plazma())
        if c in (1, 2, 3):
            with tut(s, 'L', (.5, 1, 0), (0, -.05, 0)): kalkan('yuvarlak' if c == 1 or IMP[0] in DOGU else 'scutum' if c == 2 else 'heater', T)
        return
    sal = {0: (.1, 0, 0), 1: (0, 0, 0), 2: (.06, 0, -.03)}[k]; w = lambda x, y, z: (x + sal[0], y, z + sal[2])
    if c == 0: s = insan(c, T, k, dict(el_r=w(.26, .32, 1.32), el_l=(.32, -.24, 1.08), egim=9)); 
    elif c in (1,): s = insan(c, T, k, dict(el_r=w(.18, .3, 1.12), el_l=(.34, -.2, 1.14), egim=5))
    elif c == 2: s = insan(c, T, k, dict(el_r=w(.26, .34, 1.05), el_l=(.34, -.14, 1.1), egim=7))
    elif c == 3: s = insan(c, T, k, dict(el_r=w(.3, .3, 1.22), el_l=(.32, -.2, 1.14), egim=4))
    elif c == 9: s = insan(c, T, k, dict(el_r=w(.34, .28, 1.2), el_l=(.26, -.3, 1.0), egim=6))
    else: s = insan(c, T, k, NISAN(k))
    if c == 0:
        with tut(s, 'R', (.35, .1, 1)): sopa()
    elif c == 1:
        with tut(s, 'R', (1, 0, .12) if k == 0 else (.35, 0, 1)): mizrak(2.3, 1.0)
        with tut(s, 'L', (1, .35, 0), (.07, 0, 0)): kalkan('yuvarlak', T)
    elif c == 2:
        with tut(s, 'R', (1, 0, .3)): kilic(.52)
        with tut(s, 'L', (1, .3, 0), (.1, -.02, -.05)): kalkan('yuvarlak' if IMP[0] in DOGU else 'scutum', T)
    elif c == 3:
        with tut(s, 'R', (.55, .05, 1)): kilic(*((.8, 'egri') if IMP[0] in ('osmanli', 'mogol') else (.85, 'uzun')))
        with tut(s, 'L', (1, .35, 0), (.08, 0, 0)): kalkan('yuvarlak' if IMP[0] in DOGU else 'heater', T)
    elif c == 9:
        with tut(s, 'R', (.6, .1, 1)): plazma()
    else:
        with tut(s, 'R', silah_yonu(s, k), (0, 0, .06)):
            L = tufek({4: 'musket', 5: 'musket', 6: 'piyade', 7: 'akilli', 8: 'lazer'}[c])
            if c == 5: tube(ST(), (L - .05, .02, .018), (L + .38, .02, .018), .012, .002, 6)


def menzilli(c, T, k):
    if k == 3 and c in (0, 2, 4):
        s = insan(c, T, 3, dict(el_r=(.56, .2, 1.56), el_l=(-.1, -.36, 1.1), egim=18, don=25)); a = Vector(s.el('R'))
        if c == 0: tube(LE('#4a2f1c'), tuple(a), tuple(a + Vector((.42, 0, -.1))), .008)
        if c == 2:
            with yon(Vector(s.sirt()) + Vector((-.12, .05, .1)), (-.25, .15, 1)): [(tube(wd('#7a5636'), (-.4, q, 0), (.55, q, 0), .011), tube(IR(), (.55, q, 0), (.72, q, 0), .016, .001)) for q in (-.04, .04)]
        return
    if c == 0:
        s = insan(c, T, k, dict(el_r=(-.12, .3, 1.86), el_l=(.42, -.2, 1.2), egim=4)); a = Vector(s.el('R')); b = a + Vector((.42, .12, .34)) if k != 1 else a + Vector((-.45, .1, .22)); [tube(LE('#4a2f1c'), tuple(a + Vector((0, q, 0))), tuple(b + Vector((0, q * 2, 0))), .007) for q in (-.01, .01)]; ball(LE('#6a452a'), *b, .055, 3, (1, .7, .8)); rock(mat('rock', '#8d8880', moss=0.0), *b, .05)
        obox(LE('#6a452a'), tuple(Vector(s.dunya(s.P['upperleg01.L'])) + Vector((.0, -.14, .0))), (.18, .1, .2), (0, 0, 0), .04)
    elif c == 1 or (c == 3 and IMP[0] in ('osmanli', 'mogol', 'britanya')):
        s = insan(c, T, k, dict(el_l=(.62, -.04, 1.42), el_r=(.12 if k == 0 else .3, .16, 1.42), don=-40, bas=(6, 0), dirsek_r=(-1, .5, .1))); a, b = Vector(s.el('R')), Vector(s.el('L'))
        with yon(b, b - a): yay(1.5 if IMP[0] == 'britanya' and c == 3 else 1.15, max(.05, (b - a).length - .3))
        sadak(s)
    elif c == 2:
        s = insan(c, T, k, dict(el_r=(-.2, .34, 1.62), el_l=(.5, -.16, 1.5), don=25, egim=-4) if k == 0 else dict(el_r=(.16, .3, 1.2), el_l=(.3, -.24, 1.0)))
        with tut(s, 'R', (1, -.08, .22) if k == 0 else (.7, 0, .7)): mizrak(1.7, .75, IR(), .2, .025)
        with yon(Vector(s.sirt()) + Vector((-.12, .05, .1)), (-.25, .15, 1)): [(tube(wd('#7a5636'), (-.4, q, 0), (.55, q, 0), .011), tube(IR(), (.55, q, 0), (.72, q, 0), .016, .001)) for q in (-.04, 0, .04)]
    elif c == 3:
        s = insan(c, T, k, NISAN(k))
        with tut(s, 'R', silah_yonu(s, k), (0, 0, .05)): arbalet()
        sadak(s)
    elif c == 4:
        s = insan(c, T, k, dict(el_r=(-.16, .36, 1.66), el_l=(.45, -.2, 1.35), egim=-3, don=15) if k == 0 else dict(el_r=(.22, .3, 1.15), el_l=(.25, -.28, 1.0))); a = Vector(s.el('R')) + Vector((.01, 0, .06)); ball(mat('metal', '#26282a'), *a, .075, 4); tube(BZ(), tuple(a + Vector((0, 0, .06))), tuple(a + Vector((.01, 0, .1))), .016); tube(mat('thread', '#c9b48a'), tuple(a + Vector((.01, 0, .1))), tuple(a + Vector((.05, 0, .15))), .005); ball(mat('glow', '#ff9a2e', p=9), *(a + Vector((.05, 0, .155))), .016, 2); h = Vector(s.dunya(s.P['upperleg01.R'])); [ball(mat('metal', '#26282a'), h.x + .1 - i * .1, h.y + .12, h.z + .02, .05, 3) for i in range(2)]
    elif c == 5:
        s = insan(c, T, k, NISAN(k))
        with tut(s, 'R', silah_yonu(s, k), (0, 0, .06)): tufek('yivli')
    elif c in (6, 8):
        s = insan(c, T, k, dict(el_r=(.26, .2, 1.38), el_l=(.5, .02, 1.42), don=-18, egim=4)); a = Vector(s.el('R')); d = Vector(s.el('L')) - a
        with yon(a + Vector((-.06, .02, .13)), (d.x, d.y * .4 + .02, .04)): roketatar() if c == 6 else ion()
        if c == 6: [None]
    elif c == 7:
        s = insan(c, T, k, dict(el_r=(.34, .12, 1.12), el_l=(.34, -.12, 1.12), bas=(0, -16))); m = (Vector(s.el('R')) + Vector(s.el('L'))) / 2; obox(DK(), tuple(m + Vector((.02, 0, .03))), (.14, .22, .03), (0, -25, 0), .01); obox(mat('glow', '#35e0d0', p=2.5), tuple(m + Vector((.01, 0, .05))), (.09, .16, .004), (0, -25, 0), 0)
        with cerceve(Matrix.Translation((.75, .1, 2.15 + (.05 if k == 1 else 0))) @ Matrix.Rotation(.1, 4, 'Y')): drone(T)
    else:
        s = insan(c, T, k, dict(el_r=(.06, .24, 1.2), el_l=(.52, .06, 1.3), don=-25, egim=6)); a, b = Vector(s.el('R')), Vector(s.el('L'))
        with yon(b, b - a): foton()


def sadak(s):
    with yon(Vector(s.sirt()) + Vector((-.09, .08, .02)), (-.15, .3, 1)): tube(LE('#5a3420'), (-.3, 0, 0), (.22, 0, 0), .05, .06, 18); [tube(wd('#b08d5a'), (.1, math.cos(i * 1.05) * .03, math.sin(i * 1.05) * .03), (.34, math.cos(i * 1.05) * .035, math.sin(i * 1.05) * .035), .005) for i in range(6)]; [obox(mat('cloth', '#d8d0c0'), (.32, math.cos(i * 1.05) * .035, math.sin(i * 1.05) * .035), (.08, .003, .035), (i * 50, 0, 0), 0) for i in range(6)]


def drone(T):
    a, d = mat('paint', '#2a3640', coat=.6), DK(); obox(a, (0, 0, 0), (.4, .2, .11), (0, 0, 0), .04); obox(mat('paint', T, coat=.5), (0, 0, .06), (.22, .12, .02), (0, 0, 0), .008)
    for x in (-1, 1):
        for y in (-1, 1): p = (x * .34, y * .34, .05); tube(d, (x * .14, y * .08, .01), p, .016); cyl(d, p[0], p[1], .03, .03, .05); torus(a, (p[0], p[1], .09), .19, .012); obox(mat('metal', '#8b949b'), (p[0], p[1], .09), (.36, .025, .004), (0, 0, x * y * 35), 0)
    ball(mat('glass', '#101820', sky='#6fa0c0'), .19, 0, -.05, .055, 3); [tube(d, (-.05, y * .07, -.09), (.28, y * .07, -.09), .016) for y in (-1, 1)]; ball(mat('glow', '#ff4a5a', p=9), .21, .07, .0, .014, 2)


def binici(c, T, h, poz=None, x=0, gen=.3, dy=.55, uz=.05):
    p = dict(kok=(x, 0, h - .86), ayak_r=(x + uz, gen, h - dy - .28), ayak_l=(x + uz, -gen, h - dy - .28), diz=(1, 0, .4), diz_ac=.55); p.update(poz or {}); s = Insan(kas=.7); s.poz(**p); giydir(s, c, T); return s


def tasi(p, q): return tuple(Vector(p) + Vector(q))


def hizli(c, T, k):
    if c == 0:
        with cerceve(Matrix.Translation((-.75, -.1, 0))): s = insan(0, T, k, dict(el_r=(.42, .24, 1.05), el_l=(.4, -.3, 1.35), egim=8)); a = Vector(s.el('R')) + Vector((-.75, -.1, 0)); 
        with tut_d((-.75, -.1, 0), s, 'L', (.5, -.1, 1)): sopa()
        for i, (x, y, r) in enumerate(((.55, .42, '#7d8085'), (1.25, -.2, '#5f6266'))):
            with cerceve(Matrix.Translation((x, y, 0)) @ Matrix.Scale(1.08, 4)): kurt(r, (k + i) % 3 if k else 0); torus(mat('hide', T), (.44, 0, .78), .125, .018, (0, .9), 24, 8)
            tube(LE('#4a2f1c'), tuple(a), (x + .48, y, .92), .008)
    elif c == 1:
        for y in (-.42, .42):
            with cerceve(Matrix.Translation((1.35, y, 0))): at('#8a5a36' if y > 0 else '#6d4429', kare=k if y > 0 else (0, 2, 1)[k], eyer=False); ortu_yap(T, .1, -.1, .3)
        with cerceve(Matrix.Translation((-1.25, 0, 0))):
            w = wd('#7a5230'); [Y.wheel(0, y, .5, .5, 'y', '#7a5230', .035, 6) for y in (-.62, .62)]; tube(w, (0, -.66, .5), (0, .66, .5), .035); box(w, -.45, -.5, .5, .95, 1.0, .06, .01); n = 16; A = [-1.5 + 3.0 * i / n for i in range(n + 1)]; v = [(.1 + math.cos(a) * .42, math.sin(a) * .5, z) for z in (.56, 1.12) for a in A]; o = [(x - .03, y * .95, z) for x, y, z in v]; F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; put(mat('paint', T, wear=.5), v + o, F + [tuple(q + 2 * n + 2 for q in f[::-1]) for f in F]); path(BZ(), v[n + 1:], .03); path(BZ(), v[:n + 1], .025); lathe_t(BZ(), (.53, 0, .84), (.62, 0, .84), .12); tube(w, (.4, 0, .55), (2.6, 0, 1.15), .035)
        s = binici(1, T, 1.44, dict(kok=(-1.3, 0, .54), ayak_r=(-1.45, .16, .56), ayak_l=(-1.05, -.16, .56), el_r=(-1.05, .34, 1.98), el_l=(-.88, -.2, 1.72), diz_ac=.1, diz=(1, 0, .1)))
        with tut(s, 'R', (1, 0, -.02)): mizrak(2.4, 1.0)
        a = s.el('L'); [tube(LE('#2e1c12'), tuple(a), (2.45, y, 1.55), .009) for y in (-.42, .42)]
    elif c <= 5:
        r = {2: '#9c6a42', 3: '#d9d4ca', 4: '#4f3222', 5: '#2f2723'}[c]; at(r, {3: '#b9b2a4', 2: '#241812'}.get(c, '#100c0a'), k, T, True, zirh=c == 3 and IMP[0] not in DOGU); h = 1.60
        if c == 2: s = binici(c, T, h, dict(el_r=(.32, .4, h + .82 if k != 2 else h + .7) if k != 3 else (.5, .46, h + .25), el_l=(.36, -.1, h + .12), egim=10 if k != 3 else 24))
        elif c == 3: s = binici(c, T, h, dict(el_r=(.12, .34, h + .22), el_l=(.3, -.2, h + .22), egim=12))
        elif c == 4: s = binici(c, T, h, dict(el_r=(.58, .2, h + .56), el_l=(.34, -.08, h + .12), egim=6))
        else: s = binici(c, T, h, dict(el_r=(.28, .16, h + .5), el_l=(.56, .02, h + .54), egim=8, don=-22))
        if c == 2:
            with tut(s, 'R', (.75, 0, .7) if k != 3 else (.9, .3, -.3)): kilic(.72, 'egri')
        elif c == 3:
            with tut(s, 'R', (1, -.03, .03)): mizrak(3.3, .95, ST(), .22, .04); lathe_x(ST(), .1, .13)
            with tut(s, 'L', (1, -.5, 0), (.05, -.06, 0)): kalkan('yuvarlak' if IMP[0] in DOGU else 'heater', T)
        elif c == 4:
            with tut(s, 'R', (1, 0, .02), (.0, 0, .02)): obox(wd('#5b3820'), (-.02, 0, -.03), (.13, .03, .045), (0, 45, 0), .01); tube(IR(), (.0, 0, .02), (.34, 0, .02), .014, .012); obox(wd('#5b3820'), (.12, 0, .002), (.22, .028, .025), (0, 0, 0), .006); torus(BZ(), (.33, 0, .02), .015, .004, (0, math.pi / 2), 14, 6)
        else:
            with tut(s, 'R', Vector(s.el('L')) - Vector(s.el('R')), (0, 0, .06)): tufek('karabina')
    elif c == 6: cip(T, k)
    else:
        z = 0 if c == 7 else (.42 + (.05 if k == 1 else -.03 if k == 2 else 0)); motor(c, T, k, z); s = binici(c, T, .98 + z if c == 7 else .8 + z, dict(kok=(-.2, 0, .98 + z - .9), ayak_r=(-.12, .2, .3 + z), ayak_l=(-.12, -.2, .3 + z), el_r=(.42, .26, 1.12 + z), el_l=(.42, -.26, 1.12 + z), egim=30, bas=(0, 2), diz_ac=.35))
        with yon((-.1, .33, .95 + z), (1, 0, .03)): tufek('darbe' if c == 7 else 'lazer') if c < 9 else foton()


def lathe_x(m, r, L):
    n = 24; put(m, [(x, math.cos(a) * q, math.sin(a) * q) for x, q in ((.06, r), (.06 + L * 2, .018)) for a in [2 * math.pi * i / n for i in range(n)]], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 0, 'auto')


def tut_d(o, s, sd, d): return yon(Vector(s.el(sd)) + Vector(o), d)


def lastik(x, y, r, w=.13, jant='#8b949b', gl=None):
    torus(mat('hide', '#171717'), (x, y, r), r - w * .5, w * .5, (math.pi / 2, 0), 40, 12); s = 1 if y > 0 else -1; tube(mat('metal', jant), (x, y - w * .35, r), (x, y + w * .35, r), r * .62, seg=30); [tube(DK(), (x + math.cos(a) * r * .32, y + s * w * .35, r + math.sin(a) * r * .32), (x + math.cos(a) * r * .32, y + s * w * .42, r + math.sin(a) * r * .32), r * .09, seg=10) for a in [i * 1.257 for i in range(5)]]
    if gl: torus(mat('glow', gl, p=6), (x, y + s * w * .3, r), r * .66, .012, (math.pi / 2, 0), 40, 6)


def cip(T, k):
    p, d = mat('paint', '#6d7450', wear=.55), DK(); [lastik(x, y, .38, .24) for x in (-1.15, 1.2) for y in (-.78, .78)]
    put(p, [(x, y, z) for y in (-.86, .86) for x, z in ((-1.75, .5), (1.8, .5), (1.85, .95), (.75, 1.12), (.7, 1.12), (-1.8, 1.12))], [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6), (0, 6, 7, 1), (1, 7, 8, 2), (2, 8, 9, 3), (3, 9, 10, 4), (4, 10, 11, 5), (5, 11, 6, 0)], .04); [obox(p, (x, y, .82), (.95, .3, .06), (0, 0, 0), .03) for x in (-1.15, 1.2) for y in (-.82, .82)]
    [obox(mat('soil', '#0c0c0b'), (x, y, .52), (.86, .12, .5), (0, 0, 0), .05) for x in (-1.15, 1.2) for y in (-.82, .82)]; box(mat('soil', '#1b1b18'), -1.6, -.7, 1.08, 2.2, 1.4, .05, 0); [obox(LE('#3d3a2c'), (x, y, 1.2), (.45, .48, .12), (0, 0, 0), .04) for x in (.05, -.85) for y in (-.35, .35)]; [obox(LE('#3d3a2c'), (x - .24, y, 1.45), (.12, .48, .5), (0, -10, 0), .04) for x in (.05, -.85) for y in (-.35, .35)]
    put(mat('clear', '#a8c8d0', a=.2), [(.72, -.75, 1.14), (.72, .75, 1.14), (.45, .72, 1.68), (.45, -.72, 1.68)], [(0, 1, 2, 3)]); path(p, [(.72, -.78, 1.12), (.45, -.75, 1.7), (.45, .75, 1.7), (.72, .78, 1.12)], .035); path(d, [(-.5, -.78, 1.12), (-.5, -.74, 1.95), (-.5, .74, 1.95), (-.5, .78, 1.12)], .035)
    [ball(mat('glass', '#d8d8c8', sky='#ffffff'), 1.84, y, .8, .11, 3, (.4, 1, 1)) for y in (-.6, .6)]; [obox(d, (1.86, y, .78), (.02, .05, .26), (0, 0, 0), .005) for y in (-.32, -.16, 0, .16, .32)]; obox(d, (1.92, 0, .52), (.12, 1.6, .14), (0, 0, 0), .02); [obox(mat('paint', T), (-.35, y * .868, .86), (.6, .008, .22), (0, 0, 0), 0) for y in (-1, 1)]; obox(mat('paint', T), (1.25, 0, 1.055), (.7, .5, .02), (0, 9, 0), .004)
    s = binici(6, T, 1.3, dict(kok=(.02, -.35, .42), ayak_r=(.62, -.25, .62), ayak_l=(.62, -.45, .62), el_r=(.42, -.2, 1.55), el_l=(.42, -.5, 1.55), diz_ac=.05)); torus(d, (.46, -.35, 1.56), .17, .016, (0, 1.1), 30, 8)
    s = binici(6, T, 1.9, dict(kok=(-1.0, 0, .3), ayak_r=(-1.05, .16, 1.13), ayak_l=(-.75, -.16, 1.13), el_r=(-.42, .1, 2.06), el_l=(-.42, -.1, 2.06), diz_ac=.1, diz=(1, 0, .1), egim=10)); tube(d, (-.35, 0, 1.12), (-.35, 0, 1.98), .035)
    with yon((-.3, 0, 2.08), (1, 0, .02)): obox(d, (.05, 0, 0), (.5, .1, .14), (0, 0, 0), .015); tube(d, (.3, 0, .01), (1.25, 0, .01), .022); tube(d, (.3, 0, .01), (.75, 0, .01), .04, seg=14); obox(mat('paint', '#5f6a42'), (.05, .13, -.02), (.2, .12, .18), (0, 0, 0), .01); tube(d, (1.2, 0, .01), (1.3, 0, .01), .032)
    [obox(mat('cloth', '#5a5a40'), (-1.88, y, .95), (.2, .5, .28), (0, 0, 0), .05) for y in (-.35, .35)]


def motor(c, T, k, z):
    col = {7: '#26323c', 8: '#dfe4e9', 9: '#5a4a9a'}[c]; g = {7: '#35e0d0', 8: '#ff8a4c', 9: '#ffd76a'}[c]; a, d, tm, gl = mat('paint', col, coat=1, rough=.2, wear=.1), DK(), mat('paint', T, coat=1, rough=.25), mat('glow', g, p=7); M = Matrix.Translation((0, 0, z))
    if c == 7: lastik(-.78, 0, .36, .22, gl=g); lastik(.85, 0, .36, .18, gl=g); [tube(d, (-.78, y, .36), (-.15, y, .5), .035) for y in (-.14, .14)]; [tube(d, (.85, y, .36), (.52, y, 1.0), .028) for y in (-.12, .12)]
    with cerceve(M):
        L = {7: 1.0, 8: 1.45, 9: 1.7}[c]; sec = [(-L * .82, .09, .72, .08), (-L * .6, .17, .72, .12), (-L * .2, .2, .62, .2), (L * .15, .22, .62, .24), (L * .45, .17, .74, .18), (L * .72, .1, .72, .1), (L, .02, .62, .03)]; n = 20; v = [(x, math.copysign(abs(math.cos(q)) ** .75, math.cos(q)) * w, zc + math.sin(q) * h) for x, w, zc, h in sec for q in [2 * math.pi * i / n for i in range(n)]]; put(a, v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(sec) - 1) for i in range(n)] + [tuple(range(n))], 0, True)
        organik(LE('#1c1c20'), [((-.45, 0, .86), .1, (-.05, 0, .84), .09), ((-.5, 0, .9), .09, (-.6, 0, .98), .05)], .02, 4); tube(d, (.4, -.3, 1.02), (.4, .3, 1.02), .018); tube(d, (.45, 0, .85), (.4, 0, 1.02), .03); [path(gl, [(-L * .55, y * .19, .74), (0, y * .235, .66), (L * .42, y * .19, .78), (L * .75, y * .1, .74)], .011) for y in (-1, 1)]; [obox(tm, (.12, y * .225, .55), (.4, .02, .13), (0, 8, y * 3), .01) for y in (-1, 1)]; put(mat('clear', '#9fd8e8', a=.25), [(.62, -.14, .93), (.62, .14, .93), (.38, .12, 1.18), (.38, -.12, 1.18)], [(0, 1, 2, 3)])
        if c > 7:
            for y in (-1, 1): put(tm if c == 9 else a, [(.1, y * .2, .6), (-.7, y * .2, .62), (-1.0, y * (.62 if c == 9 else .48), .42), (-.35, y * (.62 if c == 9 else .48), .4)] + [(.1, y * .2, .57), (-.7, y * .2, .59), (-1.0, y * (.62 if c == 9 else .48), .4), (-.35, y * (.62 if c == 9 else .48), .38)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], .006); tube(d, (-.55, y * .36, .5), (-1.12, y * .36, .52), .1, .085, 22); tube(gl, (-1.1, y * .36, .52), (-1.14, y * .36, .52), .07, .07, 22); tube(d if c == 8 else GD(), (.5, y * .24, .5), (1.05, y * .2, .48), .05, .03, 16); lathe(gl, -.2, y * .3, [(.1, .33), (.1, .345)], 24)
        else: tube(d, (-.1, 0, .42), (.25, 0, .42), .13, seg=20)


def don90(m=1.0, x=0, z=0): return cerceve(Matrix.Translation((x, 0, z)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Scale(m, 4))


def agir(c, T, k):
    if c == 0:
        fil(True, k); s = binici(0, T, 2.95, dict(el_r=(.2, .36, 3.75), el_l=(.45, -.2, 3.2)), .1, gen=.5, dy=.45); 
        with tut(s, 'R', (.5, .1, 1)): mizrak(1.9, .8, mat('bone', '#e6dcc0'), .3, .04)
        ortu_fil(T, 2.0, .74, .55)
    elif c == 1:
        w, w2 = wd('#6f4c2e'), mat('planks', '#7d5836', row=.16); [Y.wheel(x, y, .42, .42, 'y', '#6b4a2f', .05, 8) for x in (-1.2, 1.2) for y in (-.95, .95)]; [tube(w, (x, -1.0, .42), (x, 1.0, .42), .06) for x in (-1.2, 1.2)]; [obox(w, (0, y, .55), (3.6, .14, .16), (0, 0, 0), .01) for y in (-.72, .72)]; [obox(w, (x, y, 1.2), (.12, .12, 1.3), (0, 0, 0), .01) for x in (-1.55, 0, 1.55) for y in (-.72, .72)]; X = 1.8
        slope_tiles(mat('hide', '#8a5f3c'), (-X, 1.0, 1.7), (X, 1.0, 1.7), (X, 0, 2.55), (-X, 0, 2.55), .45, .3); slope_tiles(mat('hide', '#8a5f3c'), (-X, -1.0, 1.7), (X, -1.0, 1.7), (X, 0, 2.55), (-X, 0, 2.55), .45, .3); [obox(mat('cloth', T), (x, 1.02, 1.56), (.55, .02, .42), (0, 0, 0), .004) for x in (-1.2, -.4, .4, 1.2)]; tube(wd('#5b3f28'), (-1.9, 0, 1.05), (2.3 + (.35 if k == 1 else 0), 0, 1.05), .19, .19, 20); sw = .35 if k == 1 else 0; tube(BZ(), (2.2 + sw, 0, 1.05), (2.5 + sw, 0, 1.05), .23, .23, 20); lathe_t(BZ(), (2.5 + sw, 0, 1.05), (2.95 + sw, 0, 1.05), .22); [tube(mat('straw', '#b9a06a'), (x, 0, 1.2), (x, 0, 2.4), .022) for x in (-1.1, 1.1)]; [torus(BZ(), (x, 0, 1.05), .195, .025, (0, math.pi / 2), 26, 8) for x in (-1.0, 0, 1.0, 1.8)]
        with cerceve(Matrix.Translation((-2.1, .35, 0))): insan(1, T, k, dict(el_r=(.45, .15, 1.1), el_l=(.45, -.2, 1.1), egim=22))
    elif c == 2:
        fil(False, k); ortu_fil(T, 1.75, .72, .5); w = mat('planks', '#7a5230', row=.12); box(w, -.75, -.5, 2.45, 1.25, 1.0, .5, .02); [box(wd('#5b3820'), -.75 + a, -.5 + b, 2.45, .07, .07, .62, .008) for a in (0, 1.18) for b in (0, .93)]; [obox(mat('paint', T), (-.12, y * .505, 2.72), (1.0, .02, .3), (0, 0, 0), .004) for y in (-1, 1)]; [path(LE('#2e1c12'), [(x, y * .5, 2.5), (x, y * .74, 2.0), (x, y * .7, 1.4)], .03) for x in (-.55, .35) for y in (-1, 1)]
        s = binici(2, T, 3.4, dict(kok=(-.2, 0, 1.85), ayak_r=(-.4, .15, 2.55), ayak_l=(.0, -.15, 2.55), el_r=(.1, .34, 3.85), el_l=(.25, -.2, 3.6), diz=(1, 0, .1), diz_ac=.1))
        with tut(s, 'R', (1, .05, .1)): mizrak(2.2, .9, IR(), .22, .03)
        lathe_x_at(BZ(), 1.62, 2.55, .25)
    elif c == 3:
        w = wd('#6f4c2e'); [Y.wheel(x, y, .36, .36, 'y', '#6b4a2f', .05, 8) for x in (-1.2, 1.3) for y in (-.85, .85)]; [obox(w, (0, y, .5), (3.4, .16, .18), (0, 0, 0), .012) for y in (-.6, .6)]; [obox(w, (x, 0, .5), (.16, 1.3, .16), (0, 0, 0), .012) for x in (-1.6, -.2, 1.6)]; ax = Vector((.2, 0, 2.25)); [tube(w, (x, y, .55), (.2, y * .8, 2.25), .075) for x in (-.75, 1.15) for y in (-.6, .6)]; tube(w, (.2, -.62, 2.25), (.2, .62, 2.25), .07); an = {0: 28, 1: 5, 2: 28}[k]; d = Vector((-math.cos(math.radians(an)), 0, -math.sin(math.radians(an)))) if k != 1 else Vector((-.35, 0, .94)); a, b = ax + d * 2.3, ax - d * .95; tube(w, tuple(a), tuple(b), .06, .1); bx = b + Vector((0, 0, -.42)); [tube(IR(), tuple(b), tuple(bx + Vector((x, 0, .2))), .02) for x in (-.2, .2)]; obox(mat('planks', '#5b4028', row=.12), tuple(bx), (.75, .75, .62), (0, 0, 0), .02); [rock(mat('rock', '#8d8880', moss=0.0), bx.x + R.uniform(-.25, .25), R.uniform(-.25, .25), bx.z + .3, .16) for _ in range(9)]; sp = a + Vector((-.1, 0, -.5 if k != 1 else .4)); rock(mat('rock', '#9a958c', moss=0.0), *tuple(sp + Vector((0, 0, -.12))), .24); [tube(mat('straw', '#b9a06a'), tuple(a), tuple(sp + Vector((0, y, 0))), .014) for y in (-.12, .12)]; tube(wd(), (.2, .6, 2.25), (.2, .6, 3.3), .025); put(mat('cloth', T), [(.2, .6, 3.3), (.2, .6, 2.85), (-.35, .62, 3.0), (-.75, .6, 3.08)], [(0, 1, 2, 3)])
        with cerceve(Matrix.Translation((-1.9, .55, 0))): insan(3, T, k, dict(el_r=(.35, .2, 1.3), el_l=(.4, -.2, 1.2)))
    elif c in (4, 5):
        if c == 4:
            with don90(3.4, .25): Y.field_gun(0, 0, 1.0, True)
            with cerceve(Matrix.Translation((-1.35, .75, 0))): s = insan(4, T, k, dict(el_r=(.5, .1, 1.05), el_l=(.35, -.25, 1.0), egim=10)); a = Vector(s.el('R')) + Vector((-1.35, .75, 0))
            with yon(a, (.9, -.2, .15)): tube(wd('#7a5636'), (-.5, 0, 0), (.8, 0, 0), .014); ball(mat('glow', '#ff8a2e', p=8), .82, 0, 0, .03)
            [ball(mat('metal', '#2a2b2d'), -.6 + (i % 3) * .2, .95 + i // 3 * .17, .1, .1, 3) for i in range(5)]; ball(mat('metal', '#2a2b2d'), -.4, 1.03, .27, .1, 3); flag_kucuk(T, -.9, -.8)
        else: buharli(T, k)
    elif c == 6:
        with don90(3.3): Y.tank_veh(0, 0, 1.0, '#6a7350', T)
    elif c == 7:
        with don90(2.5): Y.mech(0, 0, 1.0, T, {0: 0, 1: 1.57, 2: -1.57}[k])
    elif c == 8:
        with don90(2.35, z=1.05 + (.07 if k == 1 else 0)): Y.fighter(0, 0, 0, 1.0, T)
    else:
        with don90(2.75, z=1.0 + (.08 if k == 1 else 0)): Y.starship(0, 0, 0, 1.0, T)


def lathe_x_at(m, x, z, r):
    with cerceve(Matrix.Translation((x, 0, z)) @ Matrix.Rotation(1.1, 4, 'Y')): dome(m, 0, 0, 0, r, .1)


def ortu_fil(T, z0, r, alt):
    n, k = 14, 22; v = []
    for i in range(n + 1):
        x = -.95 + 1.55 * i / n
        for j in range(k + 1): a = (j / k - .5) * 3.5; b = max(-1.5, min(1.5, a)); v.append(Vector((x, math.sin(b) * (r + .05), 1.8 + math.cos(b) * (r + .05) - max(0, abs(a) - 1.5) * alt * 2 + (.06 if x > .2 else 0))))
    F = [(i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j) for i in range(n) for j in range(k)]; mesh(mat('cloth', T), v, F, 1, .02); [path(GD(), [tuple(v[i * (k + 1) + j]) for i in range(n + 1)], .022) for j in (0, k)]


def flag_kucuk(T, x, y): tube(wd(), (x, y, 0), (x, y, 2.3), .022); mesh(mat('cloth', T), [Vector((x - .75 * i / 10, y + .06 * math.sin(i * .9), 2.28 - .48 * j)) for i in range(11) for j in (0, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(10)], 1, .006)


def buharli(T, k):
    p, d = mat('metal', '#6b645c', rust=.35), mat('metal', '#3f3c39', rust=.4); [lastik_d(x, y, .5, d) for x in (-1.5, -.5, .5, 1.5) for y in (-.95, .95)]
    put(p, [(x, y, z) for y in (-.95, .95) for x, z in ((-2.1, .5), (2.1, .5), (2.35, .95), (1.7, 1.55), (-2.0, 1.55), (-2.2, .9))], [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)] + [(i, 6 + i, 6 + (i + 1) % 6, (i + 1) % 6) for i in range(6)], .02); [ball(BZ(), x, y * .955, z, .028, 2) for y in (-1, 1) for x in [-1.9 + i * .25 for i in range(16)] for z in (.62, 1.45)]; [obox(mat('paint', T), (-.2, y * .955, 1.05), (3.3, .012, .22), (0, 0, 0), 0) for y in (-1, 1)]
    lathe(p, .35, 0, [(.72, 1.55), (.7, 2.05), (.45, 2.22), (.02, 2.28)], 32, 'auto'); [ball(BZ(), .35 + math.cos(a) * .715, math.sin(a) * .715, 1.95, .025, 2) for a in [i * .4 for i in range(16)]]; tube(d, (.9, 0, 1.85), (2.35, 0, 1.92), .11, .09, 20); [tube(d, (2.3, math.cos(a) * .055, 1.92 + math.sin(a) * .055), (2.6, math.cos(a) * .055, 1.935 + math.sin(a) * .055), .03, seg=10) for a in [i * 1.047 for i in range(6)]]; torus(BZ(), (2.55, 0, 1.93), .085, .016, (0, math.pi / 2), 24, 8)
    tube(BZ(), (-1.85, 0, 1.85), (-.55, 0, 1.85), .36, seg=28); [torus(d, (x, 0, 1.85), .365, .025, (0, math.pi / 2), 30, 8) for x in (-1.7, -1.2, -.7)]; [lathe(d, -1.6, y, [(.11, 1.9), (.1, 2.75), (.16, 2.85), (.16, 2.95)], 22) for y in (-.32, .32)]


def lastik_d(x, y, r, d):
    s = 1 if y > 0 else -1; tube(d, (x, y - .1, r), (x, y + .1, r), r, seg=32); tube(mat('metal', '#5a5550', rust=.5), (x, y + s * .1, r), (x, y + s * .12, r), r * .8, seg=32); tube(BZ(), (x, y + s * .12, r), (x, y + s * .16, r), r * .2, seg=16); [tube(d, (x + math.cos(a) * r * .55, y + s * .115, r + math.sin(a) * r * .55), (x + math.cos(a) * r * .55, y + s * .135, r + math.sin(a) * r * .55), .035, seg=8) for a in [i * .785 for i in range(8)]]


ALAN = dict(piyade=(74, 60, 34), menzilli=(74, 60, 34), hizli=(112, 74, 56), agir=(150, 92, 72))  # genişlik, yükseklik, köken x (1x)
YUKSEK = {('agir', 0): 116, ('agir', 3): 116}  # mızrak ve mancınık kolu için
TK = dict(osmanli='#b3262b', britanya='#24427f', mogol='#1f7f9a', cing='#d9a520', rus='#2c6f45', ispanyol='#c4571f')


def kamera(w, h, ox, oy, acik=26, dik=13):
    cam = bpy.data.cameras.new('k'); cam.type = 'ORTHO'; cam.ortho_scale = max(w, h) / PM; o = bpy.data.objects.new('k', cam); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; a, b = math.radians(-90 + acik), math.radians(dik); d = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))); q = d.to_track_quat('Z', 'Y'); o.rotation_euler = q.to_euler(); o.location = d * 40 + q @ Vector((1, 0, 0)) * ((w / 2 - ox) / PM) + q @ Vector((0, 1, 0)) * ((oy - h / 2) / PM); cam.clip_end = 200


def cek(cls, c, tk, k, yol, olcek, ornek):
    IMP[0] = tk; SINIF[0] = cls; reset(7 + c); globals()[cls](c, TK[tk], k); flush(); w, h, ox = ALAN[cls]; h = YUKSEK.get((cls, c), h); light(amb=.95, sun=4.4); setup(w, h, ornek, olcek); kamera(w, h, ox, h - 10); shoot(yol)


if __name__ == '__main__':
    import sys, os, time
    out, *isler = sys.argv[1:]
    for i in isler:
        cls, c, tk, k = i.split(':'); t = time.time(); f = os.path.join(out, f'{tk}-{cls}{c}{k}.png')
        try: cek(cls, int(c), tk, int(k), f, float(os.environ.get('OLCEK', 4)), int(os.environ.get('ORNEK', 14))); print(i, round(time.time() - t, 1), flush=True)
        except Exception: import traceback; print('HATA', i); traceback.print_exc()
