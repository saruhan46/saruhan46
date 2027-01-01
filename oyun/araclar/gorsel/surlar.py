"""Çit, sur ve kapı parçaları: dikme (d), x ve y yönünde bağlantı (x, y), iki yönde kapı (kx, ky). Köken karonun ortası."""
from yapilar import *

CANVAS = (150, 132, 52, 84)  # genişlik, yükseklik, köken x, köken y (1x)
TAS = {1: ('mud', '#b98d5c'), 2: ('ashlar', '#c4b99f'), 3: ('block', '#8d877b'), 4: ('ashlar', '#b59a72'), 5: ('brick', '#8c4630'), 6: ('concrete', '#a7aaa8'), 7: ('metal', '#39454e'), 8: ('panel', '#d3d7da'), 9: ('metal', '#3b3560')}
tas = lambda e: mat(*TAS[e])
ISIK = {7: '#35e0d0', 8: '#ff9a3a', 9: '#c9a2ff'}


def kirac(eks, a, b, t, z, h, m, bev=.005):
    """Eksen boyunca a..b arası, t kalınlığında kutu."""
    box(m, a, -t / 2, z, b - a, t, h, bev) if eks == 'x' else box(m, -t / 2, a, z, t, b - a, h, bev)


P = lambda eks, u, v, z: (u, v, z) if eks == 'x' else (v, u, z)
def kazik(x, y, h, r, c='#7a5636'): w = wood(c); tube(w, (x, y, 0), (x + R.uniform(-.01, .01), y + R.uniform(-.01, .01), h), r, r * .9, 9); tube(w, (x, y, h), (x, y, h + r * 2.4), r * .9, .004, 9)


def sur(par, e):
    eks = par[-1]; H = [.56, .6, .62, .7, .5, .6, .62, .62, .6, .62][e]; T = [.16, .24, .24, .24, .34, .18, .16, .16, .16, .14][e]
    if e == 0:
        if par == 'd': kazik(0, 0, .72, .075); [rock(mat('rock', '#8d8478', moss=.5), x, y, 0, .07) for x, y in ((.1, .06), (-.02, .13))]; return
        [kazik(*P(eks, u, R.uniform(-.012, .012), 0)[:2], H + R.uniform(-.05, .05), .052) for u in [.1 + i * .1 for i in range(9)]]; [tube(mat('cloth', '#a58a5a'), P(eks, .06, .06, z), P(eks, .94, .06, z), .014) for z in (.2, .4)]; return
    m = tas(e); g = ISIK.get(e)
    if par == 'd':
        if e < 5:
            r = T / 2 + .06; box(m, -r, -r, 0, 2 * r, 2 * r, H + .14, .008)
            if e > 1: box(m, -r - .025, -r - .025, H + .1, 2 * r + .05, 2 * r + .05, .05, .006); [box(m, x, y, H + .15, .09, .09, .09, .005) for x in (-r - .02, r - .07) for y in (-r - .02, r - .07)]
            else: [box(m, x, y, H + .14, .08, .08, .08, .012) for x in (-r, r - .08) for y in (-r, r - .08)]
        elif e == 5: box(m, -.13, -.13, 0, .26, .26, H + .1, .005); box(mat('ashlar', '#cfc4ae'), -.16, -.16, H + .1, .32, .32, .05, .008); ball(mat('ashlar', '#cfc4ae'), 0, 0, H + .22, .08, 3)
        elif e == 6: box(m, -.1, -.1, 0, .2, .2, H + .12, .01); [tube(mat('metal', '#5b6266'), (0, 0, H + .1), (a * .09, a * .09, H + .26), .009) for a in (-1, 1)]; box(mat('paint', '#d9a520'), -.103, -.103, .3, .206, .206, .05, .002)
        elif e < 9: prism(m, [(math.cos(a) * .15, math.sin(a) * .15) for a in [i * 1.0472 for i in range(6)]], 0, H + .14, .012); lathe(mat('glow', g, p=6), 0, 0, [(.155, H - .02), (.155, H + .02)], 6); ball(mat('glow', g, p=5), 0, 0, H + .17, .045, 3)
        else: lathe(m, 0, 0, [(.16, 0), (.16, .06), (.07, .12), (.06, H), (.12, H + .06)], 30); torus(GOLD(), (0, 0, .07), .15, .012); ball(mat('gem', '#ffd76a', p=4), 0, 0, H + .16, .075, 4)
        return
    a, b = .08, .92
    if e < 5:
        kirac(eks, a, b, T, 0, H, m, .008); n = 4; kirac(eks, a, b, T + .05, H - .02, .05, m, .006) if e > 1 else 0
        if e < 5: [kirac(eks, .12 + i * .2, .12 + i * .2 + .11, .07 if e < 4 else T * .5, H + .02, .1, m, .006) for i in range(n)]
        if e == 4: kirac(eks, a, b, T + .1, 0, .16, m, .01)
    elif e == 5: kirac(eks, a, b, T, 0, H, m, .004); kirac(eks, a, b, T + .06, 0, .1, mat('ashlar', '#b9ae98'), .006); kirac(eks, a, b, T + .06, H, .05, mat('ashlar', '#cfc4ae'), .006); [box(m, *P(eks, u - .05, T / 2, 0)[:2], .1, *((.1, .04) if eks == 'x' else (.04, .1)), H - .1, .003) for u in (.33, .67)]
    elif e == 6:
        kirac(eks, a, b, .3, 0, .08, m, .02); kirac(eks, a, b, T, .05, H, m, .01); [kirac(eks, u, u + .012, T + .012, .1, H - .1, mat('concrete', '#7d807e'), .001) for u in (.35, .64)]; w = mat('metal', '#8a9196'); [path(w, [P(eks, .04 + i * .02, math.cos(i * 1.1) * .06, H + .13 + math.sin(i * 1.1) * .06) for i in range(47)], .0045)]
    elif e < 9: kirac(eks, a, b, T, 0, H, m, .014); kirac(eks, a, b, T + .012, H * .62, .035, mat('glow', g, p=6), .002); kirac(eks, a, b, T + .05, 0, .09, mat('metal', '#2b343b' if e == 7 else '#5b636b'), .01); [kirac(eks, u, u + .02, T + .008, .1, H - .14, mat('metal', '#20282e' if e == 7 else '#8f989f'), .002) for u in (.36, .64)]
    else:
        kirac(eks, a, b, .1, 0, .1, m, .01); kirac(eks, a, b, .112, .05, .016, GOLD(), .002); kirac(eks, a, b, .06, H, .035, GOLD(), .006); kirac(eks, a, b, .03, .1, H - .1, mat('clear', '#b9a2ff', a=.4), .002); [tube(mat('glow', '#d9baff', p=5), P(eks, u, 0, .1), P(eks, u, 0, H), .008) for u in (.3, .5, .7)]


def cit(par, e):
    eks = par[-1]; c = ['#8a6440', '#96704a', '#8a6440', '#6b4d33', '#e6dfd0', '#23272b', '#8e979d', '#39454e', '#dfe3e6', '#4a3f78'][e]
    w = wood(c) if e < 4 else mat('paint' if e in (4, 8) else 'metal', c)
    if par == 'd':
        if e < 5: kazik(0, 0, .36 + .04 * (e > 1), .034, c) if e < 4 else (box(w, -.03, -.03, 0, .06, .06, .42, .004), ball(w, 0, 0, .45, .035, 3))
        elif e == 5: box(w, -.025, -.025, 0, .05, .05, .46, .003); ball(GOLD(), 0, 0, .49, .03, 3)
        elif e == 6: tube(w, (0, 0, 0), (0, 0, .5), .022, seg=14); ball(w, 0, 0, .5, .026, 2)
        else: lathe(w, 0, 0, [(.07, 0), (.07, .05), (.04, .09), (.035, .42), (.055, .45)], 20); ball(mat('glow', ISIK[e], p=6), 0, 0, .48, .035, 3)
        return
    if e < 2: [path(w, [P(eks, .02 + i * .08, math.sin(i * 1.57 + k * 3.14) * .022, .07 + k * .055) for i in range(13)], .014) for k in range(5)]; [tube(w, P(eks, u, 0, 0), P(eks, u, 0, .36), .016, seg=8) for u in (.25, .5, .75)]
    elif e < 4: [tube(w, P(eks, 0, 0, z), P(eks, 1, 0, z + R.uniform(-.01, .01)), .02, seg=9) for z in (.14, .27)]; [tube(w, P(eks, a, .01, .03), P(eks, a + .4, .01, .36), .014, seg=8) for a in ((.08, .5) if e == 2 else ())]; [kazik(*P(eks, u, 0, 0)[:2], .32, .022, c) for u in ([.14, .26, .38, .5, .62, .74, .86] if e == 3 else [])]
    elif e == 4: [kirac(eks, .02, .98, .022, z, .035, w, .002) for z in (.12, .28)]; [(kirac(eks, u, u + .06, .016, .03, .31, w, .003)) for u in [.09 + i * .11 for i in range(8)]]
    elif e == 5: [kirac(eks, .0, 1, .018, z, .02, w, .001) for z in (.08, .36)]; [(tube(w, P(eks, u, 0, .04), P(eks, u, 0, .43), .008, seg=8), tube(w, P(eks, u, 0, .43), P(eks, u, 0, .48), .014, .001, 8)) for u in [.09 + i * .091 for i in range(10)]]
    elif e == 6: tube(w, P(eks, 0, 0, .48), P(eks, 1, 0, .48), .012, seg=8); [tube(w, P(eks, .04 + i * .07, 0, .03 if k else .47), P(eks, min(.99, .04 + i * .07 + .44), 0, .47 if k else .03), .0035, seg=5) for i in range(-6, 14) for k in (0, 1) if 0 <= .04 + i * .07 <= .6]
    else: [tube(mat('glow', ISIK[e], p=7), P(eks, .03, 0, z), P(eks, .97, 0, z), .009, seg=8) for z in (.14, .26, .38)]


def kapi(eks, e):
    H = [.8, .85, .95, 1.05, .9, .95, .8, .85, .85, .95][e]; w = mat('vplanks', '#5a3a24') if e < 6 else mat('metal', '#39454e')
    if e == 0: [kazik(*P(eks, u, 0, 0)[:2], H, .08) for u in (-.36, .36)]; tube(wood('#7a5636'), P(eks, -.5, 0, H - .1), P(eks, .5, 0, H - .08), .05); ball(IV(), *P(eks, 0, .05, H - .03), .07, 3); kirac(eks, -.28, .28, .05, .02, .56, mat('vplanks', '#6b4a30'), .004); return
    m = tas(e)
    for u in (-.5, .28):
        kirac(eks, u, u + .22, .34, 0, H, m, .008); kirac(eks, u - .02, u + .24, .38, H, .05, m, .006)
        if e < 5: [kirac(eks, u + k * .15, u + k * .15 + .07, .34, H + .05, .09, m, .005) for k in (0, 1)]
        if e > 6: kirac(eks, u - .004, u + .224, .348, H * .6, .04, mat('glow', ISIK[e], p=6), .002)
    kirac(eks, -.3, .3, .26 if e < 6 else .2, H - .22, .2, m, .006); kirac(eks, -.28, .28, .06, .0, H - .22, w, .004)
    if e < 6: [kirac(eks, -.28, .28, .075, z, .03, mat('metal', '#2b2b2d'), .002) for z in (.12, .42)]; kirac(eks, -.006, .006, .08, 0, H - .22, mat('soil', '#14100d'), 0)
    elif e == 6: [kirac(eks, -.28 + i * .14, -.21 + i * .14, .07, .3, .07, mat('paint', '#d9a520'), .001) for i in range(4)]
    else: kirac(eks, -.01, .01, .07, 0, H - .22, mat('glow', ISIK[e], p=7), 0)


def cek(par, e, yol, ornek):
    """par: sd sx sy cd cx cy kx ky"""
    reset(ord(par[0]) + ord(par[1]) + e); (kapi(par[1], e) if par[0] == 'k' else (sur if par[0] == 's' else cit)(par[1], e)); flush(); w, h, ox, oy = CANVAS; light(amb=.85 if e < 8 else .7, sky='#a9c6e6' if e < 7 else '#8fa0d8', sun=4.6); setup(w, h, ornek, 2); iso_camera(w, h, ox + 23, oy); shoot(yol)


if __name__ == '__main__':
    import sys, os, traceback
    for i in sys.argv[2:]:
        par, e = i.split(':')
        try: cek(par, int(e), os.path.join(sys.argv[1], f'{par}{e}.png'), int(os.environ.get('ORNEK', 32)))
        except Exception: print('HATA', i); traceback.print_exc()
