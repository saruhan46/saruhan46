"""Dikişsiz zemin, yol, uçurum, su, bulut ve uzay dokuları (yalnızca numpy + PIL)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

G = np.random.default_rng


def fbm(w, h, beta=2.0, seed=0, sx=1.0, sy=1.0, lo=0):
    """Kenarları birbirine oturan bulutumsu gürültü, 0..1."""
    f = np.fft.rfft2(G(seed).standard_normal((h, w))); ky = np.fft.fftfreq(h)[:, None] * h * sy; kx = np.fft.rfftfreq(w)[None] * w * sx
    k = np.sqrt(kx ** 2 + ky ** 2); k[0, 0] = 1; a = k ** (-beta / 2); a[k < lo] *= .15; a[0, 0] = 0; v = np.fft.irfft2(f * a, (h, w)); lo_, hi = np.percentile(v, (1, 99)); return np.clip((v - lo_) / (hi - lo_), 0, 1)


def huc(n, adet, seed, kare=0.0, sutun=None):
    """Periyodik Voronoi: en yakın iki uzaklık ve hücre no. kare>0: ızgaraya yakın dizilim."""
    g = G(seed)
    if kare:
        m = int(round(adet ** .5)); s = n / m; P = np.array([((i + (.5 if j % 2 else 0) + g.uniform(-.5, .5) * (1 - kare)) * s % n, (j + .5 + g.uniform(-.5, .5) * (1 - kare)) * s) for j in range(m) for i in range(m)])
    else: P = g.random((adet, 2)) * n
    y, x = np.mgrid[:n, :n].astype(np.float32); d1 = np.full((n, n), 1e9, np.float32); d2 = d1.copy(); no = np.zeros((n, n), int)
    for i, (a, b) in enumerate(P):
        dx = np.abs(x - a); dx = np.minimum(dx, n - dx); dy = np.abs(y - b); dy = np.minimum(dy, n - dy); d = np.hypot(dx, dy) if not kare else (dx ** 4 + dy ** 4) ** .25; m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); no[m] = i; d1 = np.where(m, d, d1)
    return d1, d2, no


def renk(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def isik(z, k, a=(-.6, -.6)): return 1 + k * (a[0] * (np.roll(z, -1, 1) - np.roll(z, 1, 1)) + a[1] * (np.roll(z, -1, 0) - np.roll(z, 1, 0))) * -1
def kar(a, b, t): return a + (b - a) * t[..., None]
def yaz(a, yol): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(yol)


# toprak, çim koyu, çim açık, çiçek
CIM = [('#8a6f47', '#5f6a2c', '#9aa04c', None), ('#b08f5c', '#7d7a36', '#c0ad60', None), ('#93784d', '#4f6e2b', '#93ae52', '#f2e9c4'), ('#7a6545', '#3f6428', '#7d9f48', '#e8e2f2'), ('#8a7049', '#4a7230', '#92b357', '#e9a8b8'),
       ('#76674f', '#566235', '#8b9455', None), ('#7a6a4c', '#3f7132', '#7fb050', '#f5f2dc'), ('#3f5a52', '#1f5a4c', '#4fa286', '#8ff5e2'), None, ('#4a3a78', '#40307a', '#8a72c8', '#ffd98a')]


def cim(i, n=1024):
    if CIM[i] is None:  # Mars: kızıl toprak ve çakıl
        z = fbm(n, n, 2.2, 5); r = fbm(n, n, 1.1, 6); c = kar(renk('#8f5338'), renk('#c98a62'), z * .55 + r * .45); d1, d2, no = huc(n, 420, 7); q = G(8).random(420) ** 2 * 11; R = q[no]; m = d1 < R; h = np.where(m, np.sqrt(np.maximum(0, R ** 2 - d1 ** 2)), 0); c = np.where(m[..., None], kar(renk('#7a4a36'), renk('#d6a07c'), r), c); return c * isik(z * 40 + r * 5 + h * 1.3, .10)[..., None]
    t, k, a, f = CIM[i]; g = G(20 + i); z = fbm(n, n, 2.4, 30 + i, lo=3); r = fbm(n, n, 1.0, 40 + i); c = kar(renk(t) * .72, renk(t), r) * isik(z * 30 + r * 6, .08)[..., None]; S = 2; im = Image.fromarray(np.clip(c * .8, 0, 255).astype(np.uint8)).resize((n * S, n * S), 2); d = ImageDraw.Draw(im); N = 74000 if i not in (0, 1) else 46000
    P = g.random((N, 2)) * n; P = P[np.argsort(P[:, 1])]; ka, aa = renk(k), renk(a)
    for x, y in P:
        w = z[int(y) % n, int(x) % n]
        if w < (.40 if i in (0, 1) else .17) * (.6 + .8 * g.random()): continue
        L = (5 + 9 * g.random()) * (.6 + .6 * w); e = g.normal(0, 3.2); q = g.random() * .75 + w * .25; q = q * q if g.random() < .5 else q; cc = tuple(int(v) for v in np.clip((ka * .8 + (aa - ka * .8) * q) * (.94 + .12 * g.random()), 0, 255))
        for ox in ((0, -n) if x > n - 20 else (0, n) if x < 20 else (0,)):
            for oy in ((0, n) if y < 20 else (0,)): X, Y = (x + ox) * S, (y + oy) * S; d.line([(X, Y), (X + e * S * .4, Y - L * S * .55), (X + e * S, Y - L * S)], fill=cc, width=2 if g.random() < .6 else 3)
    if f:
        for x, y in g.random((130, 2)) * (n - 16) + 8:
            if z[int(y), int(x)] > .55: q = 3 + 2 * g.random(); d.ellipse([x * S - q, y * S - q * .7, x * S + q, y * S + q * .7], fill=f)
    return np.asarray(im.resize((n, n), 1), float)


def tas(n, adet, seed, a, b, derz, kare=0.0, kabar=9, pay=5.0):
    d1, d2, no = huc(n, adet, seed, kare); e = np.clip((d2 - d1 - 2) / pay, 0, 1); r = fbm(n, n, 1.2, seed + 1); t = G(seed).random(no.max() + 1)[no]; c = kar(renk(a), renk(b), t * .7 + r * .3); return kar(renk(derz) * (.7 + .5 * r[..., None]), c, e) * isik(e * kabar + r * 4, .09)[..., None]


def levha(n, bol, a, b, derz, cizgi=None, seed=3):
    y, x = np.mgrid[:n, :n]; s = n / bol; u, v = x % s, y % s; k = np.minimum(np.minimum(u, s - u), np.minimum(v, s - v)); e = np.clip((k - 1.5) / 3, 0, 1); no = (x // s + bol * (y // s)).astype(int); t = G(seed).random(no.max() + 1)[no]; r = fbm(n, n, 1.4, seed); c = kar(renk(derz), kar(renk(a), renk(b), t * .55 + r * .45), e)
    if cizgi: m = np.exp(-((k - 9) / 1.8) ** 2) * (t > .86); c = c + renk(cizgi) * m[..., None] * .7
    return c * isik(e * 8 + r * 3, .08)[..., None]


def yol_(i, n=512):
    if i < 2:
        z = fbm(n, n, 2.0, 50 + i); r = fbm(n, n, .9, 60 + i); c = kar(renk('#7d6242' if i == 0 else '#a5855a'), renk('#b7976a' if i == 0 else '#d9bd8c'), z * .5 + r * .5); d1, _, no = huc(n, 170, 9 + i); R = (G(4).random(170) ** 2 * 9)[no]; m = d1 < R; h = np.where(m, np.sqrt(np.maximum(0, R * R - d1 * d1)), 0); return np.where(m[..., None], c * .55 + 95, c) * isik(z * 22 + r * 7 + h * 1.4, .10)[..., None]
    if i == 2: return tas(n, 150, 11, '#8f8672', '#c9bea4', '#5a4d38')
    if i == 3: return tas(n, 300, 12, '#6d6a66', '#a5a097', '#3d3a30')
    if i == 4: return tas(n, 196, 13, '#8d7763', '#bfa78c', '#4e4031', .75)
    if i == 5: return tas(n, 256, 14, '#5e5752', '#8d8279', '#35302c', .9)
    if i == 6: r = fbm(n, n, .5, 15); z = fbm(n, n, 2.2, 16); return kar(renk('#4b4d50'), renk('#85878a'), r * .7 + z * .3) * isik(r * 6, .08)[..., None]
    if i == 7: return levha(n, 8, '#22323c', '#3a4f5b', '#0f181d', '#2fd6c4')
    if i == 8: return levha(n, 4, '#b9aaa0', '#ddd2c8', '#6b5a50')
    return levha(n, 4, '#4a3d8c', '#7a68c4', '#231a4c', '#ffcf6a', 5)


UC = [('#5a3f28', '#a5825a'), ('#76532f', '#c19a66'), ('#6d5a42', '#b8a37e'), ('#4d473f', '#8f877a'), ('#694b33', '#ad8762'), ('#453b34', '#857468'), ('#585a58', '#a3a5a0'), ('#1f2f38', '#4d6875'), ('#58382c', '#a87058'), ('#251c50', '#5f4f9c')]
def ucurum(i, w=1024, h=256):
    """Dikey kırıklı kaya yüzü: enine sıkıştırılmış hücreler ve yatay katmanlar."""
    n = 1024; d1, d2, no = huc(n, 150, 70 + i); y = (np.arange(h) * 1.9).astype(int) % n; x = (np.arange(w)) % n; d1, d2, no = d1[y][:, x], d2[y][:, x], no[y][:, x]; g = G(75 + i); t = g.random(no.max() + 1)[no]; ex = g.uniform(-1, 1, no.max() + 1)[no]
    z = fbm(w, h, 2.3, 71 + i); r = fbm(w, h, 1.5, 90 + i); s = fbm(w, h, 2.2, 80 + i, .2, 2.2); e = np.clip((d2 - d1) / 9, 0, 1); v = np.clip(t * .42 + z * .3 + s * .28, 0, 1); f = (1 + ex * .16) * (.62 + .38 * e); return kar(renk(UC[i][0]) * .8, renk(UC[i][1]), v) * f[..., None] * isik(r * 16 + z * 18, .05)[..., None]


SU = [('#1f5a66', '#4f9a96'), ('#1d6a78', '#5db3a8'), ('#175a80', '#4aa0b8'), ('#1c4a68', '#4a86a0'), ('#1f5f7a', '#58a3ae'), ('#2c4650', '#637f82'), ('#17618c', '#4fa8c8'), ('#0b2236', '#1f5a6c')]
def su(i, n=1024):
    a = fbm(n, n, 4.2, 100, .7, 1.5, 7); b = fbm(n, n, 4.4, 101, .75, 1.6, 18); z = fbm(n, n, 3.4, 102); h = (1 - np.abs(a * 2 - 1)) * .6 + (1 - np.abs(b * 2 - 1)) * .4; e = isik(h, 1.0, (-.25, -1)) - 1; e = e / (np.percentile(np.abs(e), 98) + 1e-9); c = kar(renk(SU[i][0]), renk(SU[i][1]), np.clip(.18 + z * .3 + h * .28 + e * .2, 0, 1)); p = np.clip(e - .72, 0, 1) ** 1.3; return c + p[..., None] * (150 if i < 7 else 80)


def bulut(i, w=640, h=320):
    a = fbm(w * 2, h * 2, 3.2, 120 + i, 1, 1.5, 3)[:h, :w]; b = fbm(w * 2, h * 2, 2.5, 130 + i)[:h, :w]; y, x = np.mgrid[:h, :w]; r = np.hypot((x / w - .5) * 2, (y / h - .5) * 2); m = np.clip(1 - r, 0, 1); v = np.clip(m * 1.5 + (a - .5) * .9 + (b - .5) * .5 - .12, 0, 1) * np.clip(m * 5, 0, 1); v = v * v * (3 - 2 * v); g = np.clip(.86 + (b - .5) * .12 + (a - .5) * .16 - (y / h - .5) * .16, .7, 1)
    return np.dstack([g * 255, g * 255, np.minimum(255, g * 262), v * 225])


def uzay(i, w=1600, h=1000):
    g = G(200 + i); A = {8: ('#0c0a14', '#43253a', '#7a4a3c'), 9: ('#0a0620', '#3a1f78', '#8a4a9c')}[i]; a = fbm(w, h, 2.7, 210 + i); b = fbm(w, h, 2.2, 220 + i); c = kar(renk(A[0]), renk(A[1]), np.clip(a * 1.5 - .45, 0, 1)); c = kar(c, renk(A[2]), np.clip(a * b * 2.2 - .75, 0, 1) * .75) * (.55 + .6 * b[..., None]); im = np.clip(c, 0, 255); s = np.zeros((h, w, 3))
    for x, y, q, t in zip(g.integers(3, w - 3, 2600), g.integers(3, h - 3, 2600), g.random(2600) ** 7, g.random(2600)):
        s[y, x] += (np.array([200, 215, 255]) if t < .6 else np.array([255, 225, 190])) * (.25 + q)
        if q > .35: s[y - 1:y + 2, x - 1:x + 2] += 110 * q
    p = np.asarray(Image.fromarray(np.clip(s, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), float); im = im + s + p * 2.2
    if i == 9:  # sarmal gökada
        y, x = np.mgrid[:h, :w]; X, Y = x - w * .80, y - h * .24; X, Y = X * .92 + Y * .39, (-X * .39 + Y * .92) * 2.3; r = np.hypot(X, Y); th = np.arctan2(Y, X); k = .5 + .5 * np.cos(2 * th - np.log(r + 6) * 5.2); d = fbm(w, h, 1.6, 230); v = np.exp(-r / 95) * (.25 + k ** 2.2 * (.35 + d)) * 1.5; im = im + v[..., None] * np.array([190, 160, 255]) + (np.exp(-r / 22) * 1.3)[..., None] * np.array([255, 225, 170]) + ((G(3).random((h, w)) > .985) * v * 260)[..., None]
    return im


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); sec = [int(x) for x in sys.argv[2:]] or range(10)
    for i in sec:
        yaz(cim(i), f'{o}/zemin{i}.png'); yaz(yol_(i), f'{o}/yol{i}.png'); yaz(ucurum(i), f'{o}/ucurum{i}.png')
        if i < 8: yaz(su(i), f'{o}/su{i}.png')
        else: yaz(uzay(i), f'{o}/su{i}.png')
        if i < 3: Image.fromarray(bulut(i).astype(np.uint8), 'RGBA').save(f'{o}/bulut{i}.png')
        print(i, flush=True)
