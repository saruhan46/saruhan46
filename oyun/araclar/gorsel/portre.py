"""Yönetici, komutan ve hükümdar portreleri. Kişilerin tamamı kurgudur."""
from askerler import *

F = lambda *a: [(n, k) for n, k in a]
YUZ = {
 'genis': F(('head/head-square', .6), ('chin/chin-width-incr', .7), ('chin/chin-jaw-drop-incr', .3), ('nose/nose-scale-horiz-incr', .5)),
 'ince': F(('head/head-oval', .7), ('cheek/l-cheek-bones-incr', .5), ('cheek/r-cheek-bones-incr', .5), ('nose/nose-point-up', .3)),
 'sert': F(('head/head-rectangular', .7), ('chin/chin-prominent-incr', .6), ('eyebrows/eyebrows-trans-down', .5), ('nose/nose-hump-incr', .6), ('chin/chin-cleft-incr', .6)),
 'yuvarlak': F(('head/head-round', .8), ('cheek/l-cheek-volume-incr', .5), ('cheek/r-cheek-volume-incr', .5), ('nose/nose-volume-incr', .5)),
 'kartal': F(('head/head-invertedtriangular', .5), ('nose/nose-hump-incr', .9), ('nose/nose-scale-vert-incr', .4), ('cheek/l-cheek-bones-incr', .7), ('cheek/r-cheek-bones-incr', .7)),
}
# kadin, irk (Avrupa, Asya, Afrika), yaş, kas, kilo, yüz, ten, saç, sakal, göz, başlık, giysi, giysi rengi, zemin
K = {
 'bora': (0, (.7, .3, 0), .25, .95, .6, 'genis', '#a5714e', '#2d1c14', 1.0, '#4a2f18', 'kemik', 'post', '#8a5a33', '#6b5138'),
 'inanna': (1, (.6, 0, .4), 0, .7, .45, 'ince', '#9a633f', '#1c1412', 0, '#3a2412', 'tac', 'tunc', '#c4772f', '#8a5a2c'),
 'leon': (0, (1, 0, 0), .2, .85, .5, 'sert', '#c8946c', '#5a3a22', 0, '#4f6a4a', 'galea', 'lorika', '#a32c2c', '#6e3a34'),
 'alaca': (1, (.7, .3, 0), .05, .7, .5, 'ince', '#d0a07c', '#7a2f1c', 0, '#4c6a78', 'bork', 'zincir', '#2f5d8a', '#3c5670'),
 'ferro': (0, (1, 0, 0), .45, .7, .75, 'yuvarlak', '#b88060', '#3b2a20', .45, '#3a2412', 'tuylu', 'yaka', '#5b3a78', '#54405f'),
 'nevra': (1, (1, 0, 0), .4, .55, .45, 'kartal', '#d3a888', '#26211f', 0, '#5a6a70', 'kasket', 'subay', '#37474f', '#4d5a60'),
 'atlas': (0, (.2, 0, .8), .2, 1.0, .55, 'sert', '#7a4c32', '#14100e', .06, '#2c1a10', 'bere', 'kamuflaj', '#4b5b32', '#55603f'),
 'siber': (1, (.2, .8, 0), 0, .6, .4, 'ince', '#b9c6ce', '#23c4b0', 0, '#35e0d0', 'vizor', 'siber', '#1f3b57', '#173a4a'),
 'orion': (0, (.8, .2, 0), .5, .75, .5, 'sert', '#c39271', '#e8e2d6', .12, '#4c6a88', 'cam', 'uzay', '#d8dee6', '#2b3350'),
 'nova': (1, (.4, .3, .3), 0, .8, .45, 'kartal', '#8478cc', '#f4d35e', 0, '#ffd76a', 'hale', 'galaksi', '#3a1f6b', '#3a2566'),
 'umay': (1, (.5, .5, 0), .95, .4, .55, 'yuvarlak', '#a5714e', '#d8d2c6', 0, '#4a2f18', 'kemik', 'post', '#6d7f3a', '#5e6a3c'),
 'hattu': (0, (.8, 0, .2), .3, 1.0, .65, 'genis', '#94603e', '#201612', .8, '#3a2412', 'bant', 'onluk', '#a4551f', '#7a4526'),
 'solon': (0, (1, 0, 0), .9, .45, .45, 'kartal', '#c9a07e', '#ece7dc', 1.3, '#5a6a70', 'defne', 'toga', '#e9e1cf', '#7d7664'),
 'ahi': (0, (.9, .1, 0), .55, .6, .6, 'yuvarlak', '#b58460', '#4a3324', 1.0, '#4a3018', 'sarik', 'kaftan', '#1f6f5c', '#2c5c50'),
 'bianca': (1, (1, 0, 0), .1, .5, .5, 'ince', '#dcb494', '#8a4a21', 0, '#5a7a4a', 'tuylu', 'yaka', '#8c2f4b', '#6e3a4c'),
 'watson': (0, (1, 0, 0), .5, .5, .65, 'genis', '#c8967a', '#33261f', .35, '#4c5a68', 'silindir', 'frak', '#2c3238', '#565049'),
 'defne': (1, (.9, .1, 0), .15, .7, .45, 'sert', '#bd8a66', '#1f1916', 0, '#4a3018', 'kasket2', 'kamuflaj', '#56683a', '#56603c'),
 'piksel': (0, (.1, .9, 0), 0, .5, .4, 'ince', '#9ed6cd', '#0f7c8a', 0, '#35e0d0', 'vizor', 'siber', '#17324a', '#14424c'),
 'luna': (1, (.2, .1, .7), .1, .6, .5, 'yuvarlak', '#8f5d3e', '#151110', 0, '#3a2412', 'cam', 'uzay', '#e4e8ee', '#2b3350'),
 'zeta': (0, (.3, .5, .2), .25, .7, .4, 'kartal', '#74b896', '#e9f7ef', 0, '#ffd76a', 'hale', 'galaksi', '#4a2c82', '#2c4a4c'),
}

# İmparatorluk komutanları: taban kişiden farkları. (irk, ten, saç, göz) ve çağ sırasıyla inanna leon alaca ferro nevra atlas için (başlık, giysi, renk)
SOY = {
 'osmanli': ((.8, .2, 0), ['#b98a64', '#c39a74'], ['#231813', '#3a2519'], '#4a3018', '#5a3330', [('bork', 'tunc', '#b3262b'), ('sivri', 'zincir', '#b3262b'), ('bork', 'zincir', '#1f8f86'), ('sarik', 'kaftan', '#8f2226'), ('kasket', 'subay', '#5a1f24'), ('bere', 'kamuflaj', '#55603c')]),
 'britanya': ((1, 0, 0), ['#dcb598', '#e2bda2'], ['#8a4a24', '#6b4a30'], '#5a7a8a', '#34435e', [('tac', 'tunc', '#24427f'), ('tunc', 'zincir', '#24427f'), ('tuylu', 'zincir', '#a33a2c'), ('tuylu', 'yaka', '#24427f'), ('kasket', 'subay', '#1f3560'), ('bere', 'kamuflaj', '#4b5b42')]),
 'mogol': ((0, 1, 0), ['#c0905f', '#cf9f74'], ['#17110e', '#1f1613'], '#2c1c10', '#2c4a55', [('kurk', 'post', '#1f7f9a'), ('sivri', 'zincir', '#c9682a'), ('kurk', 'kaftan', '#1f7f9a'), ('kurk', 'kaftan', '#c9682a'), ('kurk', 'subay', '#1b5a6e'), ('bere', 'kamuflaj', '#6b6440')]),
 'cing': ((0, 1, 0), ['#d6ad84', '#e0bb96'], ['#15100f', '#1b1412'], '#2c1c10', '#5e4a26', [('tac', 'tunc', '#d9a520'), ('sivri', 'zincir', '#a32a20'), ('sancak', 'kaftan', '#a32a20'), ('sancak', 'kaftan', '#c9981f'), ('kasket', 'subay', '#6e5416'), ('bere', 'kamuflaj', '#56603c')]),
 'rus': ((1, 0, 0), ['#dfba9e', '#e4c2a8'], ['#a87a48', '#6b4a2c'], '#5a7f95', '#34503f', [('kalpak', 'post', '#2c6f45'), ('sisak', 'zincir', '#2c6f45'), ('kalpak', 'kaftan', '#2c5f9c'), ('kalpak', 'kaftan', '#2c6f45'), ('kasket', 'subay', '#214f34'), ('usanka', 'kamuflaj', '#5a644c')]),
 'ispanyol': ((.9, 0, .1), ['#c69470', '#cf9f7c'], ['#1f1510', '#35211a'], '#3f2a18', '#6a4430', [('tac', 'tunc', '#c4571f'), ('galea', 'lorika', '#a8481c'), ('tuylu', 'zincir', '#c4571f'), ('morion', 'yaka', '#7a2f1c'), ('kasket', 'subay', '#6e3418'), ('bere', 'kamuflaj', '#6b6440')]),
}
for a, (irk, ten, sac, goz, zem, don) in SOY.items():
    for i, (ad, d) in enumerate(zip(('inanna', 'leon', 'alaca', 'ferro', 'nevra', 'atlas'), don)):
        k = list(K[ad]); k[1] = irk; k[6] = ten[k[0]]; k[7] = sac[i % 2] if ad != 'nevra' else sac[0]; k[9] = goz; k[10:13] = d; k[13] = zem
        k[5] = ['ince', 'genis', 'sert', 'yuvarlak', 'kartal'][(i + list(SOY).index(a)) % 5]; k[8] = {'leon': .35, 'ferro': .9 if a != 'cing' else .25, 'atlas': .05}.get(ad, 0) * (1 if a != 'britanya' else .4); K[f'{a}-{ad}'] = tuple(k)
K['britanya-atlas'] = K['britanya-atlas'][:1] + ((.1, 0, .9), .3, 1.0, .55, 'sert', '#70452e', '#14100e', .06, '#2c1a10') + K['britanya-atlas'][10:]
# Hükümdarlar
K.update({
 'osmanli-hukumdar': (0, (.8, .2, 0), .45, .75, .6, 'kartal', '#bd8f6a', '#2a1c15', 1.1, '#4a3018', 'sarik', 'kaftan', '#a01f25', '#5e2a28'),
 'britanya-hukumdar': (0, (1, 0, 0), .55, .7, .6, 'sert', '#dcb598', '#8a5a34', .55, '#5a7a8a', 'tac', 'kaftan', '#24427f', '#2f3f5e'),
 'mogol-hukumdar': (0, (0, 1, 0), .5, .95, .75, 'genis', '#bd8d5e', '#17110e', .6, '#2c1c10', 'kurk', 'kaftan', '#1f7f9a', '#2a4a56'),
 'cing-hukumdar': (1, (0, 1, 0), .3, .55, .45, 'ince', '#e2bd9a', '#120e0d', 0, '#2c1c10', 'tac', 'kaftan', '#d0981a', '#6a4f1e'),
 'rus-hukumdar': (0, (1, 0, 0), .5, .85, .65, 'genis', '#dfba9e', '#7a5632', 1.25, '#5a7f95', 'kalpak', 'kaftan', '#2c6f45', '#2f4d3c'),
 'ispanyol-hukumdar': (1, (.95, 0, .05), .25, .55, .45, 'kartal', '#d4a684', '#2a1a13', 0, '#4a3018', 'tac', 'yaka', '#a8401a', '#6a3a26'),
})
KAPALI = ('kasket', 'bere', 'tuylu', 'silindir', 'kasket2', 'bork', 'galea', 'sarik', 'sivri', 'kurk', 'kalpak', 'sancak', 'sisak', 'morion', 'usanka', 'tunc')


def giysi(s, g, r, B):
    c = mat('cloth', r); gv = lambda *a, **k: (lambda q: govde(q, *a, **k))
    if g == 'post':
        f = lambda q: govde(q, alt=1, kolu=2.3) and not (abs(q[0]) < .55 and q[1] > 4.7 and q[2] > 0); s.kabuk(LE('#6d4a30'), f, .2, kiris=.15); s.sac('#6a4a30', f, 34000, .75, tara=(0, -1, .25), kabar=.75, agirlik=.4, carp=False, adim=6, kalin=.0011, dalga=.35); M = s.kemik('neck01')
        for i in range(19):
            a = -1.9 + i * .21; p = M @ Vector((math.cos(a) * .105 + .03, math.sin(a) * .125, -.045 - .075 * math.cos(a) - .012)); t = Vector((math.cos(a) * .02, 0, -.045)); (lathe_t(mat('bone', '#e6dcc0'), tuple(p), tuple(p + t), .009) if i % 2 else ball(mat('paint', '#b5432a' if i % 4 else '#2f7f8a'), *p, .011, 3))
    elif g == 'tunc': s.kabuk(mat('cloth', '#e6dcc4'), gv(alt=1, kolu=2.2), .08); pulzirh(s, BZ(), gv(alt=1, kolu=2.0)); s.kabuk(c, lambda q: q[1] > 4.6 and .75 < abs(q[0]) < 2.4, .3, kiris=.08); gerdan(s, GD(), 3)
    elif g == 'lorika':
        s.kabuk(c, gv(alt=1, kolu=2.75, boyun=6.0), .12, kiris=.07); z = ST(); [s.kabuk(z, (lambda q, y=y: govde(q, alt=y, kolu=1.8) and q[1] < y + .55 and not kol(q)), .22 + .03 * (i % 2), kalin=.006) for i, y in enumerate((1, 1.5, 2, 2.5, 3, 3.5, 4.0, 4.5))]; [s.kabuk(z, (lambda q, a=a: q[1] > 3.6 and a < abs(q[0]) < a + .36), .3 + .05 * i, kalin=.006) for i, a in enumerate((2.1, 1.75, 1.4, 1.05))]
        with cerceve(s.on()): [(lathe_y(GD(), .02, y, .03, .03), ) for y in (-.09, .09)]
    elif g == 'zincir': s.kabuk(mat('mail', '#b5bcc2'), gv(alt=1, kolu=4, boyun=6.35), .12); s.kabuk(c, gv(alt=1, kolu=1.75, boyun=5.2), .24, kiris=.08); s.kabuk(ST(), lambda q: q[1] > 3.4 and 1.45 < abs(q[0]) < 2.5, .32, kalin=.007); s.sac('#8a7560', lambda q: q[1] > 4.7 and .5 < abs(q[0]) < 1.6, 14000, .45, tara=(0, -.6, .1), kabar=1, agirlik=.3, carp=False, adim=5, kalin=.001, dalga=.4)
    elif g == 'yaka': s.kabuk(c, gv(alt=1, kolu=4), .2, kiris=.08, fonk=lambda p: .35 * max(0, math.sin((abs(p[0]) - 1.6) * 2.2)) if abs(p[0]) > 1.6 else 0); [s.kabuk(GD(), (lambda q, x=x: govde(q, alt=1, kolu=x + .035) and abs(q[0]) > x - .035 and q[2] > 0 and q[1] < 5.5), .26, kalin=.003) for x in (.05, .55, 1.0)]; fircali_yaka(s)
    elif g in ('subay', 'frak'):
        s.kabuk(mat('cloth', '#e9e4d8'), lambda q: govde(q, alt=1, kolu=.75, boyun=6.25), .1); s.kabuk(c, lambda q: govde(q, alt=1, kolu=4, boyun=6.0 if g == 'subay' else 5.8) and (g == 'subay' or q[2] < .3 or abs(q[0]) > max(.08, (q[1] - 2.4) * .22)), .2, kiris=.05); s.kabuk(c, lambda q: 5.45 < q[1] < 6.3 and abs(q[0]) < .85, .16) if g == 'subay' else 0
        if g == 'subay':
            [ball(GD(), *s.dunya(s.v_yuzey((q * .5, y, 1.5))), .0095, 3) for y in (2.2, 2.9, 3.6, 4.3, 5.0) for q in (-1, 1)]; s.kabuk(GD(), lambda q: q[1] > 4.6 and 1.15 < abs(q[0]) < 1.95 and abs(q[2] - .1) < .42, .3, kalin=.007); s.kabuk(mat('cloth', '#8c2c2c'), lambda q: 5.6 < q[1] < 6.15 and abs(q[0]) < .8 and q[2] > .1, .2); nisan(s, 3)
        else: papyon(s); s.kabuk(mat('cloth', '#6a4a30'), lambda q: govde(q, alt=1, kolu=.9) and q[1] < 4.4 and q[2] > .2 and abs(q[0]) < .9, .15); path(GD(), [tuple(s.dunya(s.v_yuzey((-.8 + i * .16, 2.6 - .4 * math.sin(i / 10 * math.pi), 1.5)))) for i in range(11)], .003)
    elif g == 'kamuflaj': s.kabuk(mat('camo', '#5c6640'), gv(alt=1, kolu=4, boyun=5.9), .18, kiris=.12); s.kabuk(mat('camo', '#5c6640'), lambda q: 5.3 < q[1] < 6.1 and abs(q[0]) < 1.0 and (q[2] < .55 or abs(q[0]) > .25), .32, kalin=.006); s.kabuk(mat('cloth', '#3f4530'), gv(alt=1, kolu=1.35, boyun=4.9), .34, kalin=.012); nisan(s, 2); [s.kabuk(GD(), (lambda q, x=x: q[1] > 4.7 and x < abs(q[0]) < x + .1 and abs(q[2]) < .32), .3, kalin=.003) for x in (1.35, 1.55, 1.75)]
    elif g == 'siber': s.kabuk(mat('cloth', '#141c22'), gv(alt=1, kolu=4, boyun=6.35), .1); zirh(s, mat('paint', r, coat=1, rough=.2), mat('paint', '#dfe6ea', coat=1)); gl = mat('glow', '#35e0d0', p=6); [path(gl, [tuple(s.dunya(s.v_yuzey((q * (.25 + i * .12), 4.9 - .1 * i, 1.4)) ) + np.array([.022, 0, 0])) for i in range(8)], .0025) for q in (-1, 1)]; s.kabuk(mat('paint', '#dfe6ea', coat=1), lambda q: 5.75 < q[1] < 6.15 and abs(q[0]) < .9, .2, kalin=.008)
    elif g == 'uzay': w = mat('cloth', '#dfe2e4'); s.kabuk(w, gv(alt=1, kolu=4.2, boyun=5.9), .4, kiris=.16, frek=1.6); s.kabuk(mat('paint', '#cfd4d8', coat=.4), lambda q: govde(q, alt=1.5, kolu=1.35, boyun=4.9), .58, kalin=.012); s.kabuk(mat('paint', r if r != '#d8dee6' else '#c9732a', coat=.4), lambda q: q[1] > 3 and 2.2 < abs(q[0]) < 2.42, .6, kalin=.006); nisan(s, 1); [tube(mat('paint', '#7d868e'), tuple(s.dunya(s.v_yuzey((q * 1.0, 4.9, .9))) + np.array([.03, 0, 0])), tuple(s.dunya(s.v_yuzey((q * .8, 2.4, 1.4))) + np.array([.06, 0, 0])), .012) for q in (-1, 1)]
    elif g == 'galaksi':
        s.kabuk(mat('cloth', '#1d1440'), gv(alt=1, kolu=4, boyun=6.35), .1); zirh(s, mat('paint', r, coat=1, rough=.18, wear=.05), GD(), GD()); M = s.kemik('neck01')
        for q in (-1, 1):
            n = 12; v = [M @ Vector((-.12 + .15 * t, q * (.12 + .035 * math.sin(t * 3)), z * (1.0 - .55 * t) - .05)) for t in [i / n for i in range(n + 1)] for z in (.0, .24)]; mesh(mat('paint', r, coat=1, rough=.2), v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], 1, .008); path(GD(), [tuple(v[2 * i + 1]) for i in range(n + 1)], .006)
        with cerceve(s.on()): ball(mat('gem', '#ffd76a', p=1.8), .05, 0, .06, .028, 3, (.5, 1, 1)); torus(GD(), (.05, 0, .06), .034, .006, (0, math.pi / 2), 40, 10)
    elif g == 'onluk': s.kabuk(mat('cloth', '#cdbb98'), gv(alt=1, kolu=2.3, boyun=5.5), .12, kiris=.1); s.kabuk(LE('#5a3520'), lambda q: govde(q, alt=1, kolu=1.15) and q[2] > .1 and q[1] < 4.5, .24, kiris=.04, kalin=.008); [s.kabuk(LE('#4a2a18'), (lambda q, k=k: q[1] > 4.3 and abs(q[0] - k * 1.0) < .17), .22, kalin=.006) for k in (-1, 1)]
    elif g == 'toga': s.kabuk(mat('cloth', '#d8cfba'), gv(alt=1, kolu=2.6, boyun=5.7), .12, kiris=.1); s.kabuk(mat('cloth', r), lambda q: govde(q, alt=1, kolu=3.0) and q[0] > (q[1] - 5.6) * .75 - .1 + (0 if q[2] > 0 else -.6), .38, kiris=.2, frek=3.0, kalin=.01); s.kabuk(mat('cloth', '#7a2f4a'), lambda q: govde(q, alt=1, kolu=2.2) and abs(q[0] - ((q[1] - 5.6) * .75 - .1)) < .16 and q[2] > 0, .46, kiris=.1, kalin=.004)
    elif g == 'kaftan': s.kabuk(mat('cloth', '#e6dcc4'), lambda q: govde(q, alt=1, kolu=.8, boyun=5.95), .12); s.kabuk(c, lambda q: govde(q, alt=1, kolu=4, boyun=5.8) and (q[2] < .2 or abs(q[0]) > max(.1, (q[1] - 2.6) * .2)), .26, kiris=.1); [s.kabuk(GD(), (lambda q, k=k: govde(q, alt=1, kolu=1.2) and q[2] > .2 and abs(q[0] * k - max(.16, (q[1] - 2.6) * .2 + .06)) < .055), .33, kalin=.003) for k in (-1, 1)]; s.sac('#6a4a34', lambda q: q[1] > 4.75 and .45 < abs(q[0]) < 1.25, 16000, .32, tara=(0, -.8, .1), kabar=1, agirlik=.3, carp=False, adim=5, kalin=.001, dalga=.4)


def soluk(h, k=.62):
    v = [int(h[i:i + 2], 16) for i in (1, 3, 5)]; g = sum(v) / 3; return '#' + ''.join('%02x' % int(g + (x - g) * k) for x in v)


def lathe_y(m, x, y, z, r):
    with cerceve(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')): dome(m, 0, 0, 0, r, .012)


def pulzirh(s, m, sec):
    p, nr, r = s.kokler(sec, 1); ids, F = s.yuz('helper-tights', sec); n = s.normaller(); v = []; f = []
    for q in F:
        q = list(ids[list(q)]); c = s.dunya(s.v[q].mean(0) + n[q].mean(0) * .16); no = Vector((C * 10) @ n[q].mean(0)).normalized(); d = (Vector((0, 0, -1)) - no * no.dot(Vector((0, 0, -1)))).normalized(); w = d.cross(no); k = Vector(c); a = .019; i = len(v); v += [tuple(k - w * a - d * a), tuple(k + w * a - d * a), tuple(k + w * a + d * a * .5 + no * .004), tuple(k + d * a * 1.5 + no * .006), tuple(k - w * a + d * a * .5 + no * .004)]; f.append((i, i + 1, i + 2, i + 3, i + 4))
    s.kabuk(m, sec, .12); put(m, v, f, .0012)


def gerdan(s, m, kat):
    M = s.kemik('neck01')
    for j in range(kat):
        P = [tuple(M @ Vector((math.cos(a) * (.09 + .018 * j) + .02, math.sin(a) * (.115 + .016 * j), -.03 - (.06 + .025 * j) * max(0, math.cos(a)) - .008 * j))) for a in [-2.0 + i * .125 for i in range(33)]]; path(m, P, .005); [ball(mat('gem', '#2fa0a0' if i % 2 else '#c23a2a', p=.15), *(Vector(P[i]) + Vector((.006, 0, -.012))), .0085, 3) for i in range(6, 27, 2)] if j == kat - 1 else 0


def fircali_yaka(s):
    w = mat('cloth', '#f0ebe0'); M = s.kemik('neck02'); n = 150; k = 6; v = []
    for kat in (0, 1):
        v = []
        for j in range(k + 1):
            r = .062 + .085 * j / k
            for i in range(n): a = 2 * math.pi * i / n; v.append(M @ Vector((math.cos(a) * r, math.sin(a) * r * 1.03, .012 - .02 * kat + .0 * j + .016 * (j / k) * math.sin(a * 24 + kat * 1.5) - .02 * j / k)))
        mesh(w, v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)], 1)


def nisan(s, n):
    M = s.dunya(s.v_yuzey((.95, 4.0, 1.4))); [(obox(mat('cloth', c), (M[0] + .016, M[1] - .028 + .028 * i, M[2] + .012), (.004, .02, .026), (0, 0, -18), 0), lathe_y(GD(), M[0] + .017, M[1] - .028 + .028 * i, M[2] - .014, .011)) for i, c in enumerate(('#8c2c2c', '#2c4a8c', '#c9a03a')[:n])]


def papyon(s): M = s.kemik('neck01'); m = mat('cloth', '#5a1f2a'); p = M @ Vector((.085, 0, -.005)); ball(m, *p, .011, 3); [put(m, [tuple(p), tuple(p + Vector((.006, q * .045, .022))), tuple(p + Vector((.012, q * .045, 0))), tuple(p + Vector((.006, q * .045, -.022)))], [(0, 1, 2), (0, 2, 3)], .002) for q in (-1, 1)]


def cek(ad, yol, boy=384, ornek=64):
    reset(3); kd, irk, yas, kas, kilo, yz, ten, sac, sakal, goz, bas_, gy, rk, zem = K[ad]; tam = ad; ad = ad.split('-')[-1]; zem = soluk(zem); hd = list(YUZ[yz])
    if kd: hd = [(n, k * .55) for n, k in hd]
    s = Insan(kadin=bool(kd), irk=irk, yas=yas, kas=kas, kilo=kilo, hedef=hd); s.poz(el_r=(.12, .34, .82), el_l=(.12, -.34, .82), bas=(-2 if ad in ('bora', 'ferro', 'atlas', 'hattu', 'watson', 'piksel') else -13, 1), don=16)
    uzayli = ten in ('#b9c6ce', '#8478cc', '#9ed6cd', '#74b896'); m = tenmat(ten, yas, metal=ten == '#b9c6ce'); s.ten(m, lambda c: c[1] < 2.0 or (bas_ in KAPALI and c[1] > 8.02 and c[2] < (1.4 if bas_ == 'galea' else 1.12))); s.goz(goz, ek=goz if uzayli else None); B = s.bas(); giysi(s, gy, rk, B)
    kapali = bas_ in KAPALI; ust = {'galea': -.0, 'sarik': .02, 'bork': .02}.get(bas_, .02)
    sinir = (lambda c: sacli(c) and c[1] < 7.98 - .10 * c[2]) if kapali else sacli
    if bas_ != 'sarik' or kd:
        if kd:
            uzun = 3.6 if ad not in ('nevra', 'defne', 'siber') else .9
            if ad in ('nevra', 'defne'):  # ensede topuz
                s.sac(sac, sinir, 24000, 1.15, tara=lambda q: (-q[0] * .9, -.25, -1), kabar=.22, dalga=.06, agirlik=.1, kalin=.00085, adim=10); c = s.dunya(s.P['head'] + s.R['head'] @ (np.array([0, s.kafa[1] - .55, s.kafa[2] - 1.12]) - s.jh('head'))); g = np.random.default_rng(4); P = []
                for _ in range(9000): a, b = g.random() * 6.28, g.normal(0, .55); r = .036 + g.normal(0, .003); P.append([(c[0] + math.sin(b) * r * .8, c[1] + math.cos(a + k * .28) * r * math.cos(b), c[2] + math.sin(a + k * .28) * r * math.cos(b)) for k in range(7)])
                teller(np.array(P), sac, None, .0009)
            elif ad == 'luna': s.sac(sac, sinir, 42000, .62, tara=lambda q: (q[0], .2, -.5), kabar=1.0, dalga=.75, agirlik=.1, kalin=.0009, adim=16)
            elif ad == 'siber': s.sac(sac, sinir, 40000, .95, tara=lambda q: (q[0] * .3 + .35, -.45, .75 if q[2] > .1 else -.7), kabar=.45, dalga=.06, agirlik=.9, kalin=.0009, adim=12)
            else: s.sac(sac, sinir, 40000, {'umay': 3.0, 'nova': 3.6, 'bianca': 2.7}.get(ad, 2.6), tara=lambda q: (np.sign(q[0]) * (.30 if q[2] > .2 else .1), -.75, -.55 if q[2] > -.1 else -.15), kabar=.55, dalga={'bianca': .3, 'umay': .16, 'inanna': .3}.get(ad, .1), agirlik=1.3, kalin=.0009, adim=26)
        else: b = {'bora': 1.7, 'solon': .75, 'orion': .5, 'atlas': .07, 'zeta': .9, 'piksel': .75, 'hattu': .9}.get(ad, .55); s.sac(sac, sinir, 30000, b, tara=(lambda q: (.25 + q[0] * .4, .35, -.8)) if ad in ('piksel', 'zeta') else (lambda q: (q[0] * .7, -.1, -1)), kabar=.75 if ad == 'piksel' else .5, dalga=.35 if ad in ('bora', 'hattu') else .15, agirlik=.7 if b > 1 else .3, kalin=.0009, adim=12)
    s.sac(sac if ad != 'siber' else '#1a6a66', kas_, 420 if kd else 620, .07, tara=lambda q: (np.sign(q[0]), .16, -.1), kabar=.18, agirlik=0, dalga=0, carp=False, adim=4, kalin=.0005 if kd else .00065); kirpik(s, kd)
    if sakal: s.sac(sac, (lambda c: sakalli(c) and c[1] > 6.70 and abs(c[0]) < .42) if ad == 'watson' else (lambda c: sakalli(c) and abs(c[0]) < .5) if ad == 'ferro' else sakalli, int(9000 + 16000 * min(1, sakal)), .03 + sakal * .72, tara=lambda q: (q[0] * .25 + (np.sign(q[0]) * 1.0 if ad == 'watson' else 0), -1 if ad != 'watson' else -.25, .32), kabar=.35, agirlik=.5, dalga=.22 if sakal > .3 else .02, carp=False, adim=8, kalin=.0008)
    BK = B @ Matrix.Translation((-.006, 0, .026)) @ Matrix.Rotation(-.17, 4, 'Y')
    if bas_ == 'kasket2': baslik('kasket', BK, rk, '#46532f')
    elif bas_ == 'kasket': baslik('kasket', BK, rk)
    elif bas_ == 'tuylu':
        baslik('tuylu', B, '#c9a03a', '#2a1c20' if kd else '#241a2c')
        with cerceve(B): tuy((-.02, -.1 if ad == 'ferro' else .1, .06), (-.75, -.35 if ad == 'ferro' else .35, .75), .34, '#efe8da'); tuy((-.04, -.1 if ad == 'ferro' else .1, .06), (-.95, -.4 if ad == 'ferro' else .4, .45), .3, rk)
    elif bas_ == 'sarik' and '-' in tam:
        baslik(bas_, B, rk)
        with cerceve(B): tuy((.1, 0, .16), (-.15, .05, 1), .2, '#f4efe2')
    elif bas_: baslik(bas_, B, {'sivri': rk, 'kalpak': rk}.get(bas_, rk))
    if bas_ == 'galea': kask_sac(B, '#a3231c', [((math.cos(a) * .139 - .004, 0, math.sin(a) * .146 - .010), (math.cos(a), 0, math.sin(a))) for a in [.4 + i * .23 for i in range(12)]], .085, 16000, .0008)
    if ad == 'nova' or ad == 'zeta': g = mat('glow', '#ffd76a', p=3); [path(g, [tuple(s.dunya(s.v_yuzey((q * (.52 + .06 * i), 7.15 - .1 * i, 1.0))) + (np.array([-.024, 0, 0]))) for i in range(4)], .0018) for q in (-1, 1)]
    flush()
    # Işık: yumuşak ana ışık, serin dolgu, arkadan saç ışığı, bulanık boyalı fon
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = rgb(zem, 1.6); bg.inputs[1].default_value = .35; h = Vector(tuple(B.translation)); hy = Vector((h.x, -h.y, h.z))
    def alan(p, guc, boyut, renk): l = bpy.data.lights.new('l', 'AREA'); l.energy = guc; l.size = boyut; l.color = rgb(renk)[:3]; o = bpy.data.objects.new('l', l); bpy.context.collection.objects.link(o); o.location = hy + Vector(p); o.rotation_euler = Vector(p).to_track_quat('Z', 'Y').to_euler()
    alan((1.0, -.95, .75), 26, .65, '#ffe8d0'); alan((1.2, 1.1, .1), 7, 1.2, '#bcd2f0'); alan((-.9, .8, .7), 30, .4, '#ffe2b8'); alan((-.8, -.9, .5), 14, .4, '#cfe0ff')
    pm = bpy.data.materials.new('fon'); pm.use_nodes = True; n = N(pm); n.n.remove(n.n['Principled BSDF']); g = n.add('NewGeometry').outputs['Position']; t = n.add('TexNoise', {'Vector': g, 'Scale': 1.1, 'Detail': 4}).outputs[0]; r = n.add('VectorMath', {0: g, 1: (0, -.1 + hy.y, hy.z + .1)}, operation='DISTANCE'); v = n.ramp(n.add('SeparateXYZ', {0: g}).outputs[2], hy.z - .6, hy.z + .7); col = n.mix(n.ramp(t, .3, .7), rgb(zem, .55), rgb(zem, 1.35)); col = n.mix(v, n.mix(1, col, (.35, .35, .38, 1), 'MULTIPLY'), col); e = n.add('Emission', {0: col, 1: .75}); n.l.new(e.outputs[0], n.n['Material Output'].inputs[0]); me = bpy.data.meshes.new('fon'); me.from_pydata([(-1.6, -4, -2), (-1.6, 4, -2), (-1.6, 4, 5), (-1.6, -4, 5)], [], [(0, 1, 2, 3)]); me.materials.append(pm); o = bpy.data.objects.new('fon', me); bpy.context.collection.objects.link(o)
    st = setup(boy, boy, ornek); st.render.film_transparent = False; st.view_settings.exposure = .1; st.cycles.max_bounces = 6; st.cycles.transparent_max_bounces = 16; cam = bpy.data.cameras.new('k'); cam.lens = 85; o = bpy.data.objects.new('k', cam); bpy.context.collection.objects.link(o); st.camera = o; yuk = {'galea': .02, 'silindir': .06, 'bork': .05, 'hale': .03, 'tuylu': .02, 'kasket': .01, 'sivri': .07, 'sisak': .09, 'kurk': .05, 'kalpak': .05, 'sancak': .03, 'morion': .03, 'usanka': .03, 'tunc': .04}.get(bas_, 0); uz = {'silindir': 1.36, 'hale': 1.38, 'cam': 1.4, 'tuylu': 1.3, 'galea': 1.28, 'bork': 1.34, 'sivri': 1.42, 'sisak': 1.48, 'kurk': 1.36, 'kalpak': 1.34, 'sancak': 1.34, 'morion': 1.34, 'usanka': 1.28, 'tunc': 1.32}.get(bas_, 1.18); t = hy + Vector((.03, 0, -.045 + yuk)); d = Vector((1, -.42, .06)).normalized(); o.location = t + d * uz; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); shoot(yol)


def kirpik(s, kd):
    """Göz kapağı kenarına kirpik."""
    P = []; g = np.random.default_rng(8)
    for sd in 'LR':
        c = s.P['eye.' + sd]; H = s.R['head']; q = 1 if sd == 'L' else -1
        for i in range(90): t = i / 89 * 2 - 1; b = np.array([t * .165, .062 * (1 - t * t) + .012 + q * t * .012, .128 - .045 * t * t]); d = np.array([t * .5, .55, .8]); L = (.07 if kd else .045) * (.8 + .4 * g.random()); P.append([c + H @ (b + unit(d) * L * k + np.array([0, .03, 0]) * k * k) for k in (0, .5, 1)])
    teller(np.array(P), '#0d0907', s, .00035)


if __name__ == '__main__':
    import sys, os, time, traceback
    for a in sys.argv[2:]:
        t = time.time()
        try: cek(a, os.path.join(sys.argv[1], a + '.png'), int(os.environ.get('BOY', 448)), int(os.environ.get('ORNEK', 72))); print(a, round(time.time() - t, 1), flush=True)
        except Exception: print('HATA', a); traceback.print_exc()
