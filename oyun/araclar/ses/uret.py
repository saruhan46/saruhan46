"""Oyunun bütün sesleri burada sıfırdan sentezlenir; kayıt ya da hazır örnek kullanılmaz.
Kullanım: python uret.py [ad…]   Gerekenler: numpy, ffmpeg. Çıktı: public/ses/*.mp3"""
import os, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np

F = 44100; HEDEF = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'ses'); g = np.random.default_rng(7); TAU = 2 * np.pi
zaman = lambda s: np.arange(int(s * F)) / F
gurultu = lambda s: g.standard_normal(int(s * F))
def zarf(s, a=.004, d=8.0): t = zaman(s); return np.minimum(1, t / a) * np.exp(-t * d) * np.minimum(1, (s - t) / .01)
def suz(x, alt=0, ust=F / 2, yum=.15):
    """Frekans bandını yumuşak kenarlarla geçirir."""
    X = np.fft.rfft(x, 2 * len(x)); f = np.fft.rfftfreq(2 * len(x), 1 / F) + 1e-6; k = 1 / (1 + (f / ust) ** (1.4 / yum)) * (1 / (1 + (alt / f) ** (1.4 / yum)) if alt else 1); return np.fft.irfft(X * k)[:len(x)]
def sin_(f, s, faz=0): f = np.broadcast_to(f, int(s * F)); return np.sin(TAU * np.cumsum(f) / F + faz)
def kat(s, *p):
    """(başlangıç sn, ses, kuvvet) parçalarını üst üste koyar."""
    o = np.zeros(int(s * F))
    for b, x, k in p: i = int(b * F); n = min(len(x), len(o) - i); o[i:i + n] += x[:n] * k if n > 0 else 0
    return o
def yanki(x, sure=1.2, k=.25, parlak=5000, ek=.8):
    n = int(sure * F); h = g.standard_normal(n) * np.exp(-np.arange(n) / F * 5.5 / sure); h = suz(h, 150, parlak); h /= np.sqrt((h ** 2).sum()); x = np.concatenate([x, np.zeros(int(ek * F))]); N = len(x) + n; return x + k * np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(h, N))[:len(x)]
def modlar(fs, s, d, k=None): t = zaman(s); return sum((k[i] if k else 1 / (i + 1)) * np.sin(TAU * f * t + i) * np.exp(-t * d * (1 + i * .35)) for i, f in enumerate(fs)) * np.minimum(1, t / .001)
perde = lambda n: 440 * 2 ** ((n - 69) / 12)

# ---- Çalgılar
def tel(f, s, sert=.5, sonum=.996):
    """Karplus-Strong: saz, gitar, guzheng, balalayka."""
    n = int(F / f); q = (n + .5) * f / F; s0, s = s, s * 1.06; b = suz(g.uniform(-1, 1, max(n, 64)), 0, 1500 + 9000 * sert)[:n]; N = int(s * F); o = np.zeros(N + n + 1); o[:n] = b
    for i in range(n, N + 1, n): m = min(n, N + n - i); o[i:i + m] = sonum * .5 * (o[i - n:i - n + m] + np.concatenate([[o[i - n - 1] if i > n else 0], o[i - n:i - n + m - 1]]))
    M = int(s0 * F); return np.interp(np.arange(M) * q, np.arange(len(o)), o) * np.minimum(1, np.linspace(s0 / .03, 0, M))  # tam perdeye çek
def ufle(f, s, nefes=.15, tit=5.0, kat_=(1, .35, .12), a=.06):
    t = zaman(s); v = f * (1 + .006 * np.sin(TAU * tit * t) * np.minimum(1, t / .35)); x = sum(k * sin_(v * (i + 1), s) for i, k in enumerate(kat_)); return (x + nefes * suz(gurultu(s), f * .9, f * 3.5)) * np.minimum(1, t / a) * np.minimum(1, (s - t) / .08)
def yay(f, s, a=.09, parlak=3500): t = zaman(s); v = f * (1 + .005 * np.sin(TAU * 5.3 * t) * np.minimum(1, t / .3)); n = min(18, int(parlak / f) + 2); return suz(sum(sin_(v * i, s, i) / i ** 1.1 for i in range(1, n + 1)), f * .6, parlak) * np.minimum(1, t / a) * np.minimum(1, (s - t) / .1) * .6
def koro(f, s, a=.25, unlu=(600, 1040)): x = sum(yay(f * 2 ** (c / 1200), s, a, 4000) for c in (-11, -4, 3, 9)); return (suz(x, unlu[0] - 180, unlu[0] + 180) + .5 * suz(x, unlu[1] - 200, unlu[1] + 200)) * .8
def bakir(f, s, a=.05): t = zaman(s); e = np.minimum(1, t / a) * np.minimum(1, (s - t) / .08); x = sum(sin_(f * i, s) * np.exp(-i * .22) * np.minimum(1, e * 1.4) ** (i * .5) for i in range(1, 14)); return x * e * .5
def davul(f=70, s=.5, d=8, tok=.3): t = zaman(s); return sin_(f * (1 + 1.4 * np.exp(-t * 32)), s) * np.exp(-t * d) + tok * suz(gurultu(s), 700, 4500) * np.exp(-t * 60)
trampet = lambda s=.16: suz(gurultu(s), 900, 8000) * zarf(s, .001, 28) + .5 * davul(190, s, 26, 0)
zil = lambda s=.07, alt=5000: suz(gurultu(s), alt) * zarf(s, .001, 50)
gong = lambda s=3.0: modlar([98, 147, 202, 263, 331, 418, 517], s, 1.3, [1, .7, .6, .5, .4, .25, .2])
can = lambda f, s=1.4, d=3.2: modlar([f, f * 2, f * 2.76, f * 5.4], s, d, [1, .5, .3, .12])

# ---- Kısa sesler
tahta = lambda f=420, s=.16: modlar([f, f * 2.4, f * 4.1], s, 38) + .5 * suz(gurultu(s), 300, 3500) * zarf(s, .001, 70)
tas = lambda s=.22: suz(gurultu(s), 160, 1900) * zarf(s, .001, 24) + .8 * davul(95, s, 24, .2)
def celik(f=1900, s=.7): f *= g.uniform(.94, 1.06); return modlar([f, f * 1.47, f * 2.09, f * 2.83, f * 3.9], s, 7, [1, .8, .7, .5, .3]) * .5 + suz(gurultu(s), 2500, 12000) * zarf(s, .001, 32)
def vin(a, b, s, k=.5): t = np.linspace(0, 1, int(s * F)); x = gurultu(s); o = np.zeros_like(x); P = 12; [np.add.at(o, slice(None), suz(x, (a + (b - a) * i / P) * .7, (a + (b - a) * i / P) * 1.4) * np.maximum(0, 1 - np.abs(t * P - i))) for i in range(P + 1)]; return o * np.sin(np.pi * t) ** k
def patla(s=1.6, f=52): t = zaman(s); return 1.1 * sin_(f * (1 + 1.5 * np.exp(-t * 14)), s) * np.exp(-t * 3.4) + np.tanh(2.5 * suz(gurultu(s), 30, 900) * np.exp(-t * 4)) * .9 + .6 * suz(gurultu(s), 900, 6000) * np.exp(-t * 15) + .25 * suz(gurultu(s), 200, 2600) * (g.random(int(s * F)) > .996) * 9 * np.exp(-t * 2.5)
def tufek(s=.5): t = zaman(s); return np.tanh(3 * suz(gurultu(s), 250, 9000) * np.exp(-t * 42)) + .7 * sin_(130 * (1 + np.exp(-t * 40)), s) * np.exp(-t * 20) + .2 * suz(gurultu(s), 200, 1800) * np.exp(-t * 7)
def lazer(a, b, s=.32): t = zaman(s); f = b + (a - b) * np.exp(-t * 13); return (sin_(f, s) + .5 * sin_(f * 2.01, s) + .3 * np.sign(sin_(f * .5, s))) * zarf(s, .002, 9)
ok_ = lambda s=.34: .5 * vin(900, 3200, s, 1.5) + kat(s, (0, tel(150, .2, .3, .97), .6), (s - .09, tahta(260, .08), .5))
def nara(s=1.8, n=26):
    o = np.zeros(int(s * F))
    for _ in range(n): L = g.uniform(.7, 1.3); f = g.uniform(105, 210); t = zaman(L); x = sum(sin_(f * (1 + .25 * np.sin(np.pi * t / L)) * i, L, g.uniform(0, 6)) / i for i in range(1, 16)) + .25 * gurultu(L); o = o + kat(s, (g.uniform(0, s - L), (suz(x, 480, 820) + .6 * suz(x, 1000, 1400)) * np.sin(np.pi * t / L) ** .7, 1))
    return o
def adim(s=1.0, n=14, ust=1400): return kat(s, *[(max(0, g.normal(s * .3 * (k // (n // 2)) + .1 + .2 * (k // (n // 2)), .018)), suz(gurultu(.12), 70, ust) * zarf(.12, .002, 45), g.uniform(.5, 1)) for k in range(n)])
def nal(s=1.6, kisi=4): return kat(s, *[(a + i * .46 + j * .1 + g.normal(0, .01), tahta(g.uniform(190, 300), .09) + .6 * davul(85, .09, 40, .4), g.uniform(.4, .9)) for a in g.uniform(0, .3, kisi) for i in range(int((s - .5) / .46)) for j in range(3)])
def fanfar(notalar, vurus=.16, uzun=.9, cal=bakir): b = 0; p = []; [p.append((i * vurus, sum(cal(perde(n + d), vurus * 1.05 if i < len(notalar) - 1 else uzun) for d in (0, 4 if i % 2 == 0 else 3, 7)) / 2, 1)) for i, n in enumerate(notalar)]; return kat(len(notalar) * vurus + uzun, *p)
ates = lambda s: kat(s, *[(g.uniform(0, s - .1), suz(gurultu(.03), 1200, 7000) * zarf(.03, .001, 140), g.uniform(.2, 1)) for _ in range(int(s * 16))]) + .25 * suz(gurultu(s), 60, 420)
kabarcik = lambda s, n: kat(s, *[(g.uniform(0, s - .12), (lambda f: sin_(np.linspace(f, f * 2.1, int(.07 * F)), .07) * np.sin(np.pi * zaman(.07) / .07))(g.uniform(280, 900)), g.uniform(.3, .9)) for _ in range(n)])

SES = {
 # arayüz
 'tik': lambda: tahta(880, .07) * .6, 'ac': lambda: kat(.3, (0, vin(500, 1900, .2), .5), (.05, tahta(620, .09), .5)), 'kapat': lambda: kat(.26, (0, vin(1700, 450, .18), .45), (.06, tahta(360, .1), .5)),
 'hata': lambda: kat(.4, (0, bakir(147, .15), 1), (.16, bakir(110, .22), 1)), 'para': lambda: kat(.6, *[(i * .055, can(2100 * 1.12 ** (i % 3), .4, 11), .5) for i in range(5)]), 'bildirim': lambda: yanki(kat(.7, (0, can(880, .6, 5), .7), (.12, can(1318, .55, 5), .7)), .8, .2),
 # şehir
 'yerlestir': lambda: kat(.5, (0, tas(.3), 1), (.07, tahta(210, .2), .8)), 'insa': lambda: yanki(kat(1.25, *[(t, tahta(f, .22) + .35 * celik(1500, .22), k) for t, f, k in ((0, 520, 1), (.27, 480, .8), (.54, 540, 1), (.81, 500, .8), (.96, 560, .6))]), .5, .15, ek=.2), 'bitti': lambda: yanki(kat(1.3, *[(i * .11, can(perde(n), .8, 4) + .4 * tel(perde(n - 12), .8), .7) for i, n in enumerate((67, 71, 74, 79))]), 1.0, .25),
 'yik': lambda: kat(1.5, (0, patla(1.0, 60), .5), *[(g.uniform(.05, 1.0), tas(), g.uniform(.3, .9)) for _ in range(16)]), 'tasi': lambda: kat(.6, (0, suz(gurultu(.45), 150, 900) * np.sin(np.pi * zaman(.45) / .45) * (1 + .6 * sin_(23, .45)), .6), (.42, tas(.17), 1)),
 'cit': lambda: kat(.3, (0, tahta(600, .14), 1), (.11, tahta(520, .14), .8)), 'sur': lambda: kat(.5, (0, tas(.25), 1), (.16, tas(.25), .7), (.03, celik(2600, .15), .18)), 'toprak': lambda: yanki(kat(1.6, (0, vin(200, 2400, 1.3), .9), (.55, can(587, 1.0), .35), (.72, can(880, .9), .35)), 1.5, .35),
 'arastir': lambda: yanki(kat(1.3, (0, kabarcik(1.3, 30), .6), (.1, can(1174, .6, 6), .3), (.5, can(1568, .6, 6), .3), (0, ates(1.2), .2)), .8, .2), 'bulus': lambda: yanki(kat(2.0, (0, vin(400, 5200, .7), .5), *[(.3 + i * .075, can(perde(n), 1.3, 3), .45) for i, n in enumerate((72, 76, 79, 83, 86, 91))], (.5, koro(perde(60), 1.4), .4), (.5, koro(perde(67), 1.4), .3)), 1.8, .35),
 'egit': lambda: kat(1.4, (0, adim(1.3, 22), .8), *[(i * .15, trampet(), .5 if i % 4 else .9) for i in range(8)]), 'asker': lambda: yanki(kat(1.1, (0, bakir(perde(62), .2), .8), (.2, bakir(perde(67), .7), .9), (.2, davul(72, .6), .8)), .9, .25), 'komutan': lambda: yanki(kat(1.9, (0, fanfar((60, 64, 67, 72)), .6), (.48, gong(1.4), .25), (0, trampet(), .5), (.48, davul(60, .8), .9)), 1.3, .3),
 'cag': lambda: yanki(kat(5.2, (0, vin(120, 3800, 1.5, .8), .9), (1.35, patla(2.4, 44), .7), (1.35, gong(3.6), .8), (1.4, fanfar((55, 62, 67, 71, 74, 79), .19, 2.0), .55), *[(1.5, koro(perde(n), 3.2, .4), .35) for n in (55, 62, 67, 71)], *[(1.35 + i * .19, davul(62, .4), .6) for i in range(7)]), 2.6, .4, ek=1.2), 'uyari': lambda: yanki(kat(1.9, *[(i * .6, bakir(perde(57 + (i % 2) * 1), .55) + .5 * bakir(perde(50), .55), .8) for i in range(3)], *[(i * .3, davul(64, .3), .8) for i in range(6)]), 1.0, .3),
 # savaş
 'boru': lambda: yanki(kat(2.3, (0, yay(perde(43), 2.2, .3, 1500) + bakir(perde(43), 2.2, .3) + .7 * bakir(perde(50), 2.2, .5), .7), (.05, davul(52, .9, 4), 1)), 2.0, .4), 'nara': lambda: yanki(nara(), 1.0, .25), 'yuruyus': lambda: kat(2.0, *[(i * .5, adim(.5, 20, 1700), .8) for i in range(4)], *[(i * .5, davul(66, .4), .5) for i in range(4)]), 'nal': lambda: nal(),
 **{f'kilic{i}': (lambda i=i: kat(.8, (0, celik(1500 + i * 420), .8), (0, vin(900, 3000, .12), .5), (.03, tahta(230, .1), .4))) for i in range(3)}, **{f'ok{i}': (lambda i=i: ok_(.3 + i * .08)) for i in range(2)}, 'yaylim': lambda: kat(1.2, *[(g.uniform(0, .35), ok_(g.uniform(.3, .5)), g.uniform(.4, .8)) for _ in range(12)]),
 **{f'tufek{i}': (lambda i=i: yanki(tufek(.45 + i * .1), .9, .22, 3000, .5)) for i in range(2)}, 'makineli': lambda: yanki(kat(.9, *[(i * .075, tufek(.16), g.uniform(.7, 1)) for i in range(8)]), .6, .18, 3500, .3), **{f'top{i}': (lambda i=i: yanki(patla(1.5, 58 - i * 9), 1.8, .35, 1800, .9)) for i in range(2)}, 'roket': lambda: kat(1.6, (0, vin(400, 1900, .8, .6), 1), (.7, patla(.9, 60), .9)),
 **{f'lazer{i}': (lambda i=i: lazer(2600 - i * 700, 320 + i * 120)) for i in range(2)}, 'plazma': lambda: yanki(kat(.9, (0, lazer(900, 90, .5), .8), (.1, patla(.7, 70), .5), (0, can(1760, .5, 7), .25)), 1.0, .3), 'vurus': lambda: kat(.35, (0, davul(105, .25, 20, .6), 1), (0, suz(gurultu(.2), 200, 1500) * zarf(.2, .001, 30), .7)), 'kapi': lambda: kat(1.0, (0, tahta(130, .4), 1), (0, davul(55, .8, 7), 1), (.1, tahta(300, .2), .5)),
 'zafer': lambda: yanki(kat(4.0, (0, fanfar((60, 60, 60, 64, 67, 72), .17, 2.2), .55), (1.0, gong(2.6), .35), *[(.85, koro(perde(n), 2.4, .2), .3) for n in (60, 64, 67, 72)], *[(i * .17, trampet(), .4) for i in range(6)], (.85, davul(56, 1), 1), (1.2, nara(1.8, 20), .25)), 2.0, .35), 'yenilgi': lambda: yanki(kat(3.4, *[(i * .55, yay(perde(n), .9 if i < 3 else 1.7, .12, 1800) + .6 * koro(perde(n - 12), .9 if i < 3 else 1.7), .8) for i, n in enumerate((57, 56, 53, 50))], *[(i * .55, davul(50, .9, 5), .8) for i in range(4)]), 2.0, .4),
}


def dongu(x, s, gecis=1.2):
    """Sonu başına yumuşakça karışan döngü."""
    n, k = int(s * F), int(gecis * F); o = x[:n].copy(); r = np.sqrt(np.linspace(0, 1, k)); o[:k] = o[:k] * r + x[n:n + k] * r[::-1]; return o
def ruzgar(s): t = zaman(s); return suz(gurultu(s), 90, 620) * (.55 + .3 * np.sin(TAU * t / 7.3) + .15 * np.sin(TAU * t / 3.1))
def kus(): f = g.uniform(2400, 4600); L = g.uniform(.06, .16); t = zaman(L); return sin_(f * (1 + g.uniform(-.25, .3) * t / L + .06 * np.sin(TAU * 34 * t)), L) * np.sin(np.pi * t / L) ** 2
def doga_():
    s = 21.2; p = [(0, ruzgar(s), .45)]
    for _ in range(15): b = g.uniform(.2, s - 1.6); z = kus(); p += [(b + i * g.uniform(.11, .19), z, .12 * g.uniform(.5, 1)) for i in range(g.integers(2, 7))]
    return dongu(kat(s, *p), 20)
def kent(): s = 21.2; t = zaman(s); return dongu(.5 * suz(gurultu(s), 50, 380) + .1 * sin_(60, s) + kat(s, *[(g.uniform(0, 19), celik(900, .4) * .05 + tahta(300, .4) * .05, 1) for _ in range(16)], *[(b, suz(gurultu(2.0), 120, 700) * np.sin(np.pi * zaman(2.0) / 2) ** 2, .5) for b in g.uniform(0, 19, 5)]), 20)
def uzay_(): s = 21.2; t = zaman(s); return dongu(sum(sin_(f * (1 + .002 * np.sin(TAU * t / (5 + i))), s) * (.5 + .5 * np.sin(TAU * t / (9 + 2 * i) + i)) for i, f in enumerate((55, 82.5, 110, 164.8, 220, 329.6))) * .16 + .12 * suz(gurultu(s), 300, 1600) * (.5 + .5 * np.sin(TAU * t / 8)) + kat(s, *[(g.uniform(0, 19), can(g.choice([1174, 1568, 1760, 2349]), 1.6, 2.5), .05) for _ in range(8)]), 20)
def cenk(): s = 13.2; return dongu(.35 * ruzgar(s) + kat(s, *[(g.uniform(0, 11.5), nara(1.5, 7), .07) for _ in range(9)], *[(g.uniform(0, 12.4), celik(g.uniform(1300, 2600), .5), .06 * g.uniform(.4, 1)) for _ in range(34)], *[(i * .75, davul(54, .6, 6), .22 if i % 4 else .34) for i in range(17)], (0, ates(13.1), .14)), 12)
SES.update(ortam_doga=doga_, ortam_kent=kent, ortam_uzay=uzay_, ortam_savas=cenk)

# ---- Müzik: her imparatorluğa kendi dizisi, çalgısı ve vuruşu (ezgiler özgün, kurala göre üretilir)
def ezgi(r, dizi, olcu, adimlar):
    """Dizi üzerinde yumuşak gezinen, dört ölçüde bir karara dönen ezgi: (vuruş, süre, derece)."""
    o = []; d = 4; motif = None
    for m in range(olcu):
        if m % 4 in (1,) and motif: k = [(b, s, x + (1 if m % 8 == 5 else -1)) for b, s, x in motif]
        else:
            k = []; b = 0
            while b < 4 - 1e-9: s = min(4 - b, float(r.choice(adimlar))); d = int(np.clip(d + r.choice([-2, -1, -1, 1, 1, 2, 0]), 0, len(dizi) + 2)); k.append((b, s, d)); b += s
            if m % 4 == 0: motif = k
        if m % 4 == 3: k = k[:max(1, len(k) // 2)]; b = k[-1][0] + k[-1][1]; k.append((b, 4 - b, 0 if m % 8 == 7 else 4)) if b < 4 else None
        o += [(m * 4 + b, s, x) for b, s, x in k]
    return o
nota = lambda dizi, kok, d: perde(kok + 12 * (d // len(dizi)) + dizi[d % len(dizi)])
MUZIK = {  # dizi, kök, tempo, ezgi süreleri, tohum
 'osmanli': ((0, 1, 4, 5, 7, 8, 10), 62, 92, (.5, .5, 1, 1, .25), 3), 'britanya': ((0, 2, 4, 5, 7, 9, 11), 60, 104, (.5, 1, 1, .5, 1.5), 11), 'mogol': ((0, 2, 4, 7, 9), 57, 112, (1, .5, .5, 2), 5),
 'cing': ((0, 2, 4, 7, 9), 64, 80, (.5, 1, .5, .25, 2), 21), 'rus': ((0, 2, 3, 5, 7, 8, 11), 57, 88, (1, 1, .5, .5, 2), 9), 'ispanyol': ((0, 1, 4, 5, 7, 8, 10), 64, 108, (.5, .5, .25, 1), 17)}
def muzik(imp):
    dizi, kok, bpm, adimlar, toh = MUZIK[imp]; r = np.random.default_rng(toh); v = 60 / bpm; M = 12; s = M * 4 * v; p = []; N = lambda d: nota(dizi, kok, d)
    for b, u, d in ezgi(r, dizi, M, adimlar):
        L = u * v; t = b * v
        if imp == 'osmanli': p += [(t, ufle(N(d), L * 1.05, .22, 5.2, (1, .5, .2, .08)), .3), (t, tel(N(d) / 2, .8, .7), .22)]
        elif imp == 'britanya': p += [(t, ufle(N(d), L, .05, 5.5, (1, .5, .33, .2)), .22), (t, bakir(N(d) / 2, L), .22)]
        elif imp == 'mogol': p += [(t, yay(N(d), L * 1.04, .07, 2600), .34)]
        elif imp == 'cing': p += [(t, tel(N(d), 1.6, .85, .998), .42)] + ([(t, ufle(N(d), L, .18, 5.8, (1, .2, .1)), .16)] if b % 16 >= 8 else [])
        elif imp == 'rus': p += [(t + i * .085, tel(N(d), .22, .8, .99), .24) for i in range(max(1, int(L / .085)))] + [(t, koro(N(d) / 2, L * 1.05, .1), .2)]
        else: p += [(t, tel(N(d), 1.0, .75, .995), .42)] + ([(t + .02, tel(N(d + 2), .9, .7, .995), .24)] if u >= 1 else [])
    for m in range(M):
        t = m * 4 * v; kd = [0, 0, 3, 4][m % 4] if imp != 'ispanyol' else [0, 1, 2, 1][m % 4]
        if imp == 'osmanli': p += [(t + b * v, davul(f, .4, 10, k), q) for b, f, k, q in ((0, 72, .3, .7), (1, 210, .7, .25), (1.5, 210, .7, .25), (2, 72, .3, .55), (3, 210, .7, .3))] + [(t, yay(perde(38), 4 * v * 1.02, .3, 700), .16)]
        elif imp == 'britanya': p += [(t + b * v, trampet(), .2 if b % 1 else .3) for b in (0, 1, 1.5, 2, 3, 3.25, 3.5, 3.75)] + [(t, davul(60, .6, 6), .6), (t + 2 * v, davul(60, .6, 6), .45)] + [(t, yay(N(kd + i) / 2, 4 * v * 1.02, .15, 1500), .12) for i in (0, 2, 4)]
        elif imp == 'mogol': p += [(t + (b + o) * v, davul(95, .2, 18, .5), .3 if o else .5) for b in range(4) for o in (0, .5, .75)] + [(t, suz(yay(perde(33), 4 * v * 1.02, .2, 3000), 60, 1500) + .35 * ufle(perde(33) * [8, 9, 10, 12][m % 4], 4 * v * 1.02, .05, 4), .32)]
        elif imp == 'cing': p += [(t + b * v, tel(N(kd + i) / 2, 2.0, .6, .998), .2) for i, b in enumerate((0, .5, 1, 1.5, 2, 3))] + ([(t, gong(3.5), .2)] if m % 4 == 0 else []) + [(t + 2 * v, tahta(900, .1), .1)]
        elif imp == 'rus': p += [(t, koro(N(kd + i) / 2, 4 * v * 1.02, .3), .16) for i in (0, 2, 4)] + [(t, davul(58, .7, 5), .5), (t + 2 * v, davul(58, .7, 5), .3)] + [(t + b * v, zil(.06, 6500), .1) for b in (1, 1.5, 3, 3.5)]
        else: p += [(t + b * v + i * .014, tel(N(kd + i * 2) / 2, .7, .7, .99), .2) for b in (0, .75, 1.5, 2, 2.5, 3.25) for i in (0, 1, 2)] + [(t + b * v, tahta(1500, .05), .18) for b in (0, .5, .75, 1, 2, 2.5, 2.75, 3)] + [(t, davul(85, .3, 14), .4)]
    x = yanki(kat(s + 3, *p), 1.6, .3, 4500, 0); n = int(s * F); o = x[:n].copy(); o[:len(x) - n] += x[n:]; return o  # yankı başa sarar: kesintisiz döngü
SES.update({f'muzik_{i}': (lambda i=i: muzik(i)) for i in MUZIK})


def yaz(ad):
    global g; g = np.random.default_rng(sum(map(ord, ad)) * 7); x = SES[ad](); uzun = ad.startswith(('ortam', 'muzik')); x = x - x.mean(); ses = np.sqrt((x ** 2).mean()); k = min(.89 / np.abs(x).max(), (.11 if uzun else .2) / ses) if uzun else .89 / np.abs(x).max(); x = x * k
    if not uzun: n = int(.02 * F); x[-n:] *= np.linspace(1, 0, n)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(F), '-ac', '1', '-i', '-', '-b:a', '80k' if uzun else '72k', f'{HEDEF}/{ad}.mp3'], input=(x * 32767).astype('<i2').tobytes(), check=True); return f'{ad:16s} {len(x) / F:5.2f} sn  tepe {np.abs(x).max():.2f}  rms {np.sqrt((x ** 2).mean()):.3f}'


if __name__ == '__main__':
    os.makedirs(HEDEF, exist_ok=True)
    for ad in sys.argv[1:] or SES: print(yaz(ad), flush=True)
