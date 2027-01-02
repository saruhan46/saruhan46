"""Çekilen PNG'leri kırpar, WebP'ye çevirir, public/js/gorsel.js çizelgesini yazar.
Kullanım: python paket.py <png kökü>   (kök içinde: bina portre doga doku ve imparatorluklara özel ibina ibirlik iportre isur; insaat.py çıktısı ins)"""
import os, sys, json, glob
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageEnhance

KOK = sys.argv[1]; HEDEF = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public'); IMG = os.path.join(HEDEF, 'img')
UST = {1: 120, 2: 160, 3: 210}; ALAN = dict(piyade=(74, 60, 34), menzilli=(74, 60, 34), hizli=(112, 74, 56), agir=(150, 92, 72))
IMP = 'osmanli britanya mogol cing rus ispanyol'.split()
for d in ('bina', 'birlik', 'portre', 'doga', 'doku', 'sur'): os.makedirs(os.path.join(IMG, d), exist_ok=True)


def ac(yol):
    """Gölge yakalayıcının bıraktığı çok soluk pusu siler."""
    a = np.asarray(Image.open(yol).convert('RGBA')).astype(float); al = a[..., 3]; a[..., 3] = np.clip((al - 14) * 255 / 241, 0, 255); a[:, -36:, 3] *= np.linspace(1, 0, 36) if '/bina/' in yol or '/ibina/' in yol else 1; return Image.fromarray(a.astype(np.uint8), 'RGBA')


def kutu(ims, pay=2, esik=8):
    b = [i.getchannel('A').point(lambda v: 255 if v > esik else 0).getbbox() for i in ims]; W, H = ims[0].size; return max(0, min(x[0] for x in b) - pay), max(0, min(x[1] for x in b) - pay), min(W, max(x[2] for x in b) + pay), min(H, max(x[3] for x in b) + pay)


def dizi(yollar, hedef, olcek, ox, oy, son=None, q=84):
    """Aynı boyuttaki kareleri tek şeritte birleştirir. Dönen: [kare w, kare h, köken x, köken y] (1x)."""
    ims = [ac(y) for y in yollar]; k = kutu(ims); s = (son or olcek) / olcek; w, h = round((k[2] - k[0]) * s), round((k[3] - k[1]) * s); t = Image.new('RGBA', (w * len(ims), h))
    for i, m in enumerate(ims): t.paste(m.crop(k).resize((w, h), Image.LANCZOS) if s != 1 or (w, h) != (k[2] - k[0], k[3] - k[1]) else m.crop(k), (i * w, 0))
    t.save(hedef, quality=q, method=4); e = son or olcek; return [round(w / e, 2), round(h / e, 2), round(ox - k[0] / olcek, 2), round(oy - k[1] / olcek, 2)]


C = dict(bina={}, birlik={}, doga={}, sur={}); J = lambda *a: os.path.join(KOK, *a)
def bina(f):
    ad = os.path.basename(f)[:-4]; t = ad.split('-')[-1][:-1]; i = '-' in ad or t in ('kisla', 'arastirma', 'sosyal'); n = 3 if t in ('merkez', 'kisla', 'arastirma') else 1 if t == 'savunma' else 2; C['bina'][ad] = dizi([f], f'{IMG}/bina/{ad}.webp', 2, n * 32 + (45 if i else 35), UST[n] + 30 * i, q=86)


def birlik(a):
    i, t, c = a; w, h, ox = ALAN[t]; h = 116 if (t, c) in (('agir', 0), ('agir', 3)) else h; ad = f'{i}-{t}{c}'; y = sorted(glob.glob(J('ibirlik', ad + '[0-3].png')))
    if len(y) < 3: return print('eksik birlik', ad)
    C['birlik'][ad] = dizi(y, f'{IMG}/birlik/{ad}.webp', 4, ox, h - 10) + [len(y)]
    m = ac(y[0]); m.crop(kutu([m], 4, 235)).save(f'{IMG}/birlik/{ad}-on.webp', quality=86, method=4)


def sur(f): ad = os.path.basename(f)[:-4]; C['sur'][ad] = dizi([f], f'{IMG}/sur/{ad}.webp', 2, 75, 84, q=86)


with ThreadPoolExecutor(4) as h: list(h.map(bina, sorted(glob.glob(J('bina', '*0.png')) + glob.glob(J('ibina', '*.png'))))); list(h.map(birlik, [(i, t, c) for i in IMP for t in ALAN for c in range(10)])); list(h.map(sur, sorted(glob.glob(J('isur', '*.png')))))
for f in glob.glob(J('portre', '*.png')) + glob.glob(J('iportre', '*.png')): Image.open(f).convert('RGB').resize((320, 320), Image.LANCZOS).save(f'{IMG}/portre/{os.path.basename(f)[:-4]}.webp', quality=86, method=4)
for c in range(10):
    for v in range(3): C['doga'][f'agac{c}{v}'] = dizi([J('doga', f'agac{c}{v}.png')], f'{IMG}/doga/agac{c}{v}.webp', 3, 34, 76, 2)
    for v in range(2): C['doga'][f'kaya{c}{v}'] = dizi([J('doga', f'kaya{c}{v}.png')], f'{IMG}/doga/kaya{c}{v}.webp', 3, 28, 26, 2)
    C['doga'][f'koylu{c}'] = dizi([J('doga', f'koylu{c}{d}{y}{k}.png') for d in (0, 1) for y in (0, 1) for k in (1, 2)], f'{IMG}/doga/koylu{c}.webp', 5, 15, 25, 4)
    g, d = {5: (.85, 1.05), 7: (.62, .85), 8: (.85, .62), 9: (.62, .85)}.get(c, (1, .95)); m = Image.open(J('doga', f'savas{c}.png')).convert('RGB').point(lambda v: round(255 * (v / 255) ** g)); ImageEnhance.Color(m).enhance(d).save(f'{IMG}/doga/savas{c}.webp', quality=80, method=4)
def santiye(a): C['doga'][a] = dizi([J('ins', f'{a}.png')], f'{IMG}/doga/{a}.webp', 2, int(a[-1]) * 32 + 45, 34 * int(a[-1]) + 60)
with ThreadPoolExecutor(4) as h: list(h.map(santiye, [f'{a}{c}{n}' for a in ('temel', 'iskele') for c in range(10) for n in (1, 2, 3)])); list(h.map(sur, [J('ins', f'kop{k}{c}.png') for k in 'xy' for c in range(10)]))
for a in ('altin', 'malzeme', 'gida', 'bilgi', 'nufus'):
    m = Image.open(J('doga', f'simge{a}.png')).convert('RGBA'); m = m.crop(kutu([m], 1)); s = max(m.size); t = Image.new('RGBA', (s, s)); t.paste(m, ((s - m.width) // 2, (s - m.height) // 2)); t.resize((96, 96), Image.LANCZOS).save(f'{IMG}/{a}.webp', quality=88, method=4)
for f in [J('doku', k + '.png') for k in ('su2', 'zemin2', 'bulut0', 'bulut1', 'bulut2', *(f'yol{i}' for i in range(10)))]:
    m = Image.open(f); ad = os.path.basename(f)[:-4]; m.save(f'{IMG}/doku/{ad}.webp', quality=72 if not ad.startswith('bulut') else 80, method=4)
# Uygulama simgesi: çağın kalesi, çevresinde galaksi halkası
S = 1024; y, x = np.mgrid[:S, :S]; r = np.hypot(x - S * .5, y - S * .42) / S; g = np.clip(1 - r * 1.35, 0, 1)[..., None]; im = Image.fromarray((np.array([24, 16, 52]) * (1 - g) + np.array([122, 92, 190]) * g).astype(np.uint8)).convert('RGBA'); rn = np.random.default_rng(2); p = im.load()
for a, b in rn.integers(6, S - 6, (150, 2)): [p.__setitem__((int(a) + i, int(b) + j), (255, 245, 225, 255)) for i in range(3) for j in range(3)]
X, Y = x - S * .5, y - S * .60; X, Y = X * .97 - Y * .24, (X * .24 + Y * .97) * 3.1; d = np.abs(np.hypot(X, Y) - S * .415); hal = np.zeros((S, S, 4)); hal[..., :3] = (255, 208, 120); hal[..., 3] = np.clip(np.exp(-(d / 13) ** 2) * 255 + np.exp(-(d / 60) ** 2) * 90, 0, 255); arka, on = hal.copy(), hal.copy(); arka[..., 3] *= Y < 0; on[..., 3] *= Y >= 0
kale = ac(J('bina', 'merkez3.png')); kale = kale.crop(kutu([kale])); k = S * .74 / max(kale.size); kale = kale.resize((round(kale.width * k), round(kale.height * k)), Image.LANCZOS); im.alpha_composite(Image.fromarray(arka.astype(np.uint8), 'RGBA')); im.alpha_composite(kale, ((S - kale.width) // 2, int(S * .82) - kale.height)); im.alpha_composite(Image.fromarray(on.astype(np.uint8), 'RGBA'))
for b in (512, 192): im.convert('RGB').resize((b, b), Image.LANCZOS).save(f'{IMG}/ikon{b}.png', optimize=True)
open(os.path.join(HEDEF, 'js', 'gorsel.js'), 'w').write('// araclar/gorsel/paket.py yazar; elle düzenleme.\n// [genişlik, yükseklik, köken x, köken y] — 1x piksel; birlik ve köylüde tek karenin ölçüsü.\nexport const GORSEL = ' + json.dumps(C, sort_keys=True, separators=(',', ':')).replace('},', '},\n') + ';\n')
print(sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(IMG) for f in fs) // 1024, 'KB')
