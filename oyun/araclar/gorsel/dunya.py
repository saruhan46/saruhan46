"""Şehrin içinde durduğu büyük dünya: ova, orman, çöl, dağ, göl, akarsu, sahil ve deniz (numpy + PIL).
Kullanım: python dunya.py <png kökü> <hedef klasör> [ölçek] [gezegen...]
Gezegen: 0 Dünya, 1 Mars (Uzay Çağı), 2 Galaksi Çağı gezegeni. Coğrafya üçünde de aynıdır.
Ölçek 1 iken görseli 1024'lük parçalara böler ve shared/arazi.js'i yazar; küçük ölçek tek önizleme verir.

U = x - y (ekranda sağa), V = x + y - 128 (ekranda aşağı); ikisi de -128..128 kare.
"""
import os, sys
import numpy as np
from PIL import Image
from dokular import fbm, renk, kar, isik

KOK, HEDEF = sys.argv[1], sys.argv[2]; S = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; SEC = [int(a) for a in sys.argv[4:] if a[0] != '-'] or [0, 1, 2]
W, H = int(8192 * S), int(4096 * S); gw, gh = 2048, 1024; ZP = 39.2  # bir birim yüksekliğin pikseli
BURA = os.path.dirname(os.path.abspath(__file__)); f4 = np.float32
yum = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
buyut = lambda a: np.asarray(Image.fromarray(a.astype(f4)).resize((W, H), Image.BICUBIC))
def g_(beta, seed, lo=0): return fbm(gw, gh, beta, seed, lo=lo).astype(f4)
U, V = np.meshgrid((np.arange(gw) + .5) / 8 - 128, (np.arange(gh) + .5) / 4 - 128); U, V = U.astype(f4), V.astype(f4)


def nehir(P, w0, w1):
    """Düğüm noktalarından geçen kıvrımlı akarsu: genişlik - uzaklık (kare)."""
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = np.full(U.shape, -99, f4); n = 16; m = (len(P) - 1) * n; k = 0
    for i in range(1, len(P)):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(n) / n:
            p = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3); w = w0 + (w1 - w0) * k / m; k += 1; np.maximum(out, w - np.hypot(U - p[0], V - p[1]), out)
    return out


# ---------------------------------------------------------------- coğrafya
R0 = np.hypot(U, V); n1, n2, n3, n4, n5 = g_(3.0, 301, 3), g_(2.4, 302, 9), g_(2.8, 303, 4), g_(2.6, 304, 6), g_(2.2, 305, 14); uz = yum(12, 60, R0)
deniz = .75 * V - .66 * U - 19.5 + (n1 - .5) * (6 + 34 * uz) + (n2 - .5) * (5 + 6 * uz)
for a, b, r in ((-58, 34, 9), (-34, 70, 12), (-96, 22, 8), (-72, 92, 14), (12, 100, 9), (-108, 62, 7)): deniz = deniz - (30 + 2 * r) * np.exp(-(np.hypot(U - a, V - b) / r) ** 2) * (.75 + .6 * n2)
kor = .75 * U - .5 * V - 118 + (n3 - .5) * 30; kor = np.where((U > 60) & (V < -20), kor, -99); deniz = np.maximum(deniz, kor)  # uzaktaki ikinci deniz
gol = np.full(U.shape, -99, f4)
for a, b, r in ((-31, -31, 9), (80, 30, 11), (66, -46, 7), (-88, -52, 11), (54, 3, 3.2), (30, 74, 6)): gol = np.maximum(gol, r - np.hypot((U - a) * .85, V - b) + (n2 - .5) * r * .9)
irmak = np.maximum(nehir([(14, -66), (25, -48), (19, -32), (28, -15), (24, 2), (30, 17), (22, 32), (8, 44)], .9, 2.1), np.maximum(nehir([(-31, -26), (-38, -12), (-47, -3), (-54, 8)], 1.0, 1.5), nehir([(80, 34), (64, 46), (48, 52), (36, 68), (18, 78), (2, 84)], 1.0, 2.0))) + (n5 - .5) * .9
su = np.maximum(np.maximum(deniz * .7, gol), irmak); kara = -su
bant = lambda v, m, s: np.exp(-((v - m) / s) ** 2)
dag = np.maximum.reduce([bant(V, -74 + .10 * U + 10 * np.sin(U / 23), 17) * yum(-128, -96, U) * (1 - yum(50, 82, U)), 1.0 * np.exp(-(np.hypot(U - 100, V - 74) / 24) ** 2), .8 * np.exp(-(np.hypot(U + 96, V + 12) / 13) ** 2), .55 * np.exp(-(np.hypot((U - 47) * .8, V + 22) / 7) ** 2)])
sirt = 1 - np.abs(g_(4.4, 310, 9) * 2 - 1); sirt2 = 1 - np.abs(g_(4.2, 311, 24) * 2 - 1); HL = 11 * np.clip(dag - .30 + .6 * (g_(3.8, 312, 6) - .5), 0, .8) * (.10 + .66 * sirt ** 2 + .34 * sirt2 ** 1.5 * (.3 + sirt)) * yum(1.0, 7, kara); HL = np.maximum(0, np.asarray(Image.fromarray(HL.astype(f4)).resize((gw // 5, gh // 4), Image.BOX).resize((gw, gh), Image.BICUBIC))); HL = np.where(HL < .05, 0, HL)
col = U - 41 + (n3 - .5) * 42 + (n4 - .5) * 14 - 26 * yum(-30, -62, V); col = yum(-5, 5, col); orman = yum(.50, .62, n4 + .16 * yum(10, 50, -U) - .30 * col - .22 * yum(26, 6, R0)); kumsal = yum(-4.2, -2.4, deniz * .75 + (n5 - .5) * 1.6)

# ---------------------------------------------------------------- kare haritası (kurallar bunu kullanır)
def kareler():
    ix = lambda a, x, y: a[np.clip(((x + y + 1 - 128 + 128) * 4).astype(int), 0, gh - 1), np.clip(((x - y + 128) * 8).astype(int), 0, gw - 1)]
    y, x = np.mgrid[:128, :128]; dis = np.abs(x + y + 1 - 128) > 126; s = np.max([ix(su, x + a, y + b) for a in (-.3, .3) for b in (-.3, .3)], 0); m = np.full((128, 128), 'o'); m[ix(orman, x, y) > .5] = 'a'; m[ix(col, x, y) > .5] = 'c'; m[ix(kumsal, x, y) > .55] = 'k'
    ort = np.max([ix(HL, x + t, y + t) * ZP - t * 32 for t in np.arange(0, 9, .5)], 0); m[ort > 8] = 'd'  # dağın kendisi ve arkasında kalan yer
    m[s > .05] = 'n'; m[(s > .05) & (ix(gol, x, y) > -.3)] = 'g'; m[(s > .05) & (ix(deniz, x, y) > -.3)] = 'd' if 0 else 's'; m[dis] = 's'; return m


HARF = dict(o='ova', a='orman', c='çöl', k='kumsal', d='dağ', n='akarsu', g='göl', s='deniz')
if S == 1 or '--harita' in sys.argv:
    m = kareler(); open(os.path.join(BURA, '..', '..', 'shared', 'arazi.js'), 'w').write('// araclar/gorsel/dunya.py yazar; elle düzenleme. 128 x 128 kare, satır = y, sütun = x.\n// ' + ', '.join(f'{k}: {v}' for k, v in HARF.items()) + '\nexport const ARAZI = [\n' + ''.join(f"  '{''.join(r)}',\n" for r in m) + '];\n')

# ---------------------------------------------------------------- tam boy alanlar
def dose(a, w=512, x0=0, y0=0):
    """Dikişsiz dokuyu (piksel boyu w) bütün görsele döşer."""
    n = max(4, int(round(w * S))); a = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((n, n * a.shape[0] // a.shape[1]), Image.LANCZOS)); return a[(np.arange(H) + y0) % a.shape[0]][:, (np.arange(W) + x0) % a.shape[1]].astype(f4)
def dok(ad, w=512, **k): return dose(np.asarray(Image.open(os.path.join(KOK, 'doku', ad + '.png')).convert('RGB')), w, **k)
def gur(beta, seed, w=1024, lo=0, sx=1.6, sy=.8):
    a = fbm(1024, 1024, beta, seed, sx, sy, lo) * 255; return dose(np.dstack([a] * 3), w)[..., 0] / 255
def dalgalar():
    """Su dokusu; döşeme tekrarını ele veren geniş lekeler çıkarılır."""
    a = np.asarray(Image.open(os.path.join(KOK, 'doku', 'su2.png')).convert('RGB')).astype(float); n = a.shape[0]; f = np.fft.fft2(a, axes=(0, 1)); k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]) * n; f[k < 7] = 0; return dose(np.fft.ifft2(f, axes=(0, 1)).real + 128, 563) - 128
r1, r2, r3 = gur(2.2, 320), gur(1.5, 321, 700), gur(2.6, 322, 1500); suH = buyut(su) + (r1 - .5) * .9 + (r2 - .5) * .35; kum = buyut(kumsal); colH, orH = np.clip(buyut(col) + (r2 - .5) * .5, 0, 1), np.clip(buyut(orman) + (r2 - .5) * .7, 0, 1); buyuk, orta = buyut(n1), buyut(n5)
HH = buyut(HL); HH = np.where(HH > .06, HH + yum(.1, 1.8, HH) * ((1 - np.abs(gur(3.9, 323, 900, 5) * 2 - 1)) * .55 + (gur(3.2, 324, 700, 14) - .5) * .22), 0).astype(f4); HH = np.maximum(0, HH)
pu, pv = 32 * S, 16 * S; du = (np.roll(HH, -1, 1) - np.roll(HH, 1, 1)) * pu / 2; dv = (np.roll(HH, -1, 0) - np.roll(HH, 1, 0)) * pv / 2; gx, gy = du + dv, dv - du; nn = np.sqrt(gx * gx + gy * gy + 1); L = np.array([-.62, .62, 1.05]); L /= np.linalg.norm(L); isi = np.clip((-gx * L[0] - gy * L[1] + L[2]) / nn, 0, 1) / L[2]; egim = 1 - 1 / nn
golge = np.zeros((gh, gw), f4)  # dağ gölgesi
for i in range(1, 60):
    t = i * .3; d = np.roll(np.roll(HL, int(round(t * 1.41 * 8)), 1), 0, 0); golge = np.maximum(golge, yum(0, .5, d - HL - t * 1.05 / .877 * .8))
golge = buyut(golge); del du, dv, gx, gy, nn
# Ekranın her pikselinde en öndeki yüzey: zemin satırı (sy + t), yüksekliği t pikselse görünür.
kay = np.zeros((H, W), np.int16); HP = HH * ZP * S
for t in range(1, int(HP.max()) + 2): v = HP[t:] >= t; k = kay[:H - t]; k[v] = t
sat = np.minimum(np.arange(H)[:, None] + kay, H - 1); al = lambda a: np.take_along_axis(a, sat if a.ndim == 2 else sat[..., None], 0)
maske = np.clip(suH / .25 + .5, 0, 1) * (kay == 0); yz = al(HH); dagm = yum(.04, .35, yz); isi, egim, golge = al(isi), al(egim), al(golge)
if S == 1: Image.fromarray(np.dstack([np.full((H, W, 3), 255, np.uint8), (maske * 255).astype(np.uint8)]), 'RGBA').resize((2048, 1024), Image.BOX).save(f'{HEDEF}/su.webp', quality=60, method=4)


def kumul(a, b, w=900, k=.16):
    """Rüzgâr dalgalı kum tepeleri."""
    n = 1024; z = fbm(n, n, 3.6, 330, 1.7, .8, 4); q = fbm(n, n, 2.2, 331, 1.6, .8); y, x = np.mgrid[:n, :n]; rp = np.sin((x * 2 + y * 6) * 2 * np.pi * 8 / n + z * 38) * .5 + .5; h = z * 60 + rp * 1.5; c = kar(renk(a), renk(b), np.clip(z * .75 + q * .25, 0, 1)) * isik(h, k, (-.55, -.6))[..., None]; return dose(c, w)


def gezegen(g):
    T = lambda *a: np.array(a, f4)
    if g == 0:
        ot = dok('zemin2'); o2 = dok('zemin3', 560, x0=130, y0=70); ot += (o2 - ot) * yum(.35, .65, r3)[..., None]; ot += (dok('zemin0', 600, x0=60) * T(1.02, 1.0, .9) - ot) * (yum(.60, .82, orta) * .55)[..., None]; ot *= (.86 + .34 * buyuk)[..., None] * T(1.02, 1.03, .92); taban = dok('zemin3', 470) * T(.60, .68, .52); cl = kumul('#b98a50', '#e6c48c'); ks = kumul('#cdb27e', '#f0dfb4', 520, .07); sg, dr = '#4fb0ab', '#1a5a80'; dalga = dalgalar(); kaya, kaya2, kar_ = '#5c544a', '#a1978a', T(238, 243, 250); cayir = True
    elif g == 1:
        ot = dok('zemin8') * (.80 + .36 * buyuk)[..., None]; taban = dok('zemin8', 430, x0=90) * T(.62, .60, .66); cl = kumul('#a8643c', '#dfa070'); ks = kumul('#b98a6c', '#e2c0a2', 520, .07); sg, dr = '#a9c6cf', '#54808f'; dalga = None; kaya, kaya2, kar_ = '#5a3226', '#ab6a4c', T(236, 226, 222); cayir = False
    else:
        ot = dok('zemin9') * (.82 + .40 * buyuk)[..., None]; taban = dok('zemin9', 460, x0=70) * T(.66, .60, .84); cl = kumul('#8c5a94', '#e9b0b6'); ks = kumul('#9a86d8', '#d9ccff', 520, .07); sg, dr = '#58d6e0', '#1c1466'; dalga = None; kaya, kaya2, kar_ = '#2c2258', '#7c69bc', T(255, 214, 246); cayir = False
    c = ot; c += (taban - c) * (orH * .8)[..., None]; k = colH[..., None]; c += (cl - c) * k; k = np.clip(kum + (r2 - .5) * .5, 0, 1)[..., None]; c += (ks - c) * k; k = (yum(-.75, -.1, suH) * (1 - kum))[..., None]; c += (c * T(.62, .56, .5) + 14 - c) * k; del taban, cl, ks  # ıslak kıyı
    c = al(c); k = (yum(.18, .42, egim) * dagm)[..., None]  # dağ yüzü: dik yer kaya, tepe kar
    ky = kar(renk(kaya), renk(kaya2), np.clip(r2 * .55 + r1 * .5, 0, 1)).astype(f4); c += (ky - c) * np.maximum(k, yum(1.5, 3.0, yz)[..., None]); k = (yum(4.0, 5.2, yz + (r1 - .5) * 1.8) * (1 - yum(.55, .75, egim)))[..., None]; c += (kar_ - c) * k * .94
    c *= (1 + (np.clip(.34 + .72 * isi, .3, 1.5) - 1) * dagm)[..., None]; c *= (1 - .46 * golge * (1 - .5 * dagm))[..., None] * (1 - T(0, .03, .07) * golge[..., None] * 0)
    # su: derinlikle koyulaşır, kıyıda dibi görünür, kenarında köpük
    d = np.maximum(0, suH); w = kar(renk(sg), renk(dr), yum(0, 7.5, d + (r1 - .5) * 1.2)).astype(f4)
    if g == 0: w = w + dalga * .95
    elif g == 1: b = dok('su2', 640).mean(2); ca = np.exp(-(np.abs(gur(2.4, 340, 620, 4) - .5) / .012) ** 2); w = w + (b - b.mean())[..., None] * .22 + ca[..., None] * 60 + ((r1 - .5) * 34)[..., None]
    else:  # suya yansıyan bulutsu ve yıldızlar
        rn = np.random.default_rng(5); y = np.zeros((H, W), f4); m = int(26000 * S); y[rn.integers(0, H, m), rn.integers(0, W, m)] = 60 + 190 * rn.random(m) ** 3; w = w * (1 - .45 * yum(1, 5, d))[..., None] + (yum(.45, .95, r3 * .6 + r1 * .4))[..., None] * T(92, 44, 140) + (y * yum(1, 3, d))[..., None] + (np.exp(-(d / .8) ** 2) * 60)[..., None] * T(.6, 1, 1)
    sig = (.42 * np.exp(-d / .7))[..., None]; w = w * (1 - sig) + c * T(.80, .96, .92) * sig
    if g == 0: kp = np.exp(-((d - .12) / .16) ** 2) * (.35 + .8 * r2) + np.exp(-((d - .85 - (r3 - .5)) / .10) ** 2) * yum(.48, .75, r1) * .8; kp *= .35 + .65 * yum(-1.5, .5, buyut(deniz)); w += (T(246, 251, 250) - w) * np.clip(kp, 0, .9)[..., None]
    c += (w - c) * maske[..., None]; im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); del c, w
    if g != 1:  # dağ eteğindeki orman; kurulabilir yerlerin ağaçlarını oyun kendisi diker
        rn = np.random.default_rng(9); N = 120000 if g == 0 else 9000; x, y = rn.random(N) * W, rn.random(N) * H; xi, yi = x.astype(int), y.astype(int); h = HH[yi, xi]; yog = orta[yi, xi]; ok = (h > .10) & (h < 2.3 - rn.random(N)) & (colH[yi, xi] < .4) & (yog > .22 + .5 * rn.random(N)) & (suH[yi, xi] < -.7); x, y, h = x[ok], y[ok], h[ok]; sy = y - h * ZP * S; o = np.argsort(y); ag = {}
        for i in o:
            X, Y = int(x[i]), int(sy[i]); 
            if not (0 <= Y < H) or abs(sat[Y, X] - y[i]) > 14 * S + 2: continue
            v = int(rn.integers(0, 3)); b = int(rn.integers(0, 3)); q = (.62 + .13 * b) * S
            if (v, b) not in ag: t = Image.open(os.path.join(KOK, 'doga', f'agac{3 if g == 0 else 9}{v}.png')).convert('RGBA'); ag[v, b] = t.resize((max(1, round(76 * q)), max(1, round(92 * q))), Image.LANCZOS)
            im.paste(ag[v, b], (X - round(34 * q), Y - round(76 * q)), ag[v, b])
    return im


os.makedirs(HEDEF, exist_ok=True)
for g in SEC:
    im = gezegen(g)
    if S < 1: im.save(f'{HEDEF}/onizleme{g}.png'); continue
    for j in range(4):
        for i in range(8): im.crop((i * 1024, j * 1024, (i + 1) * 1024, (j + 1) * 1024)).save(f'{HEDEF}/{g}-{i}-{j}.webp', quality=74, method=4)
    if '--png' in sys.argv: im.save(f'{KOK}/dunya{g}.png')
    print('gezegen', g, flush=True)
