# Çağlar

Taş Devri'nden Galaksi Çağı'na uzanan, tarayıcıda oynanan çok oyunculu şehir ve strateji oyunu. Bu repodaki Ajanda uygulamasından bağımsızdır.

- **10 çağ**, her birinde kendi adı ve görünümüyle 10 bina, 6 teknoloji ve silahlarıyla 4 birlik.
- **10 komutan** orduyu güçlendirir ve seviye atlar; **10 yönetici** binalara atanıp üretimi, inşaatı, eğitimi veya araştırmayı hızlandırır.
- **Online:** hesap, ortak dünya haritası, diğer şehirlere saldırı, canlı bildirim, sıralama. Tek başına oynamak için 50 karşılaşmalık sefer.

## Çalıştırma

Node.js 22.13 veya üstü yeterli; başka paket gerekmez.

```
cd oyun
npm start
```

Sonra http://localhost:3000 adresini açın. Aynı ağdaki arkadaşlarınız `http://BİLGİSAYARIN-IP-ADRESİ:3000` ile girer.

| Ortam değişkeni | Anlamı | Varsayılan |
|---|---|---|
| `PORT` | Dinlenen kapı | 3000 |
| `OYUN_HIZI` | Üretim, inşaat, eğitim ve araştırma hızı; hızlı bir oyun için 10 deneyin | 1 |
| `VERITABANI` | Kayıt dosyası; yedek almak için sunucuyu durdurup kopyalayın | `veri/oyun.db` |
| `HTTPS` | `1`: oturum çerezi yalnızca HTTPS üzerinden gider | kapalı |
| `PROXY` | `1`: istemci adresi ters vekilin `X-Forwarded-For` başlığından okunur | kapalı |

İnternete açarken sunucuyu HTTPS sağlayan bir ters vekilin arkasına koyun ve `HTTPS=1 PROXY=1` verin. Parola sıfırlama yoktur.

## Oyun kuralları

- Üstünlük çemberi: piyade → hızlı → menzilli → ağır → piyade.
- Çağ atlamak için dört kilit teknoloji, merkezin o çağdaki en yüksek seviyesi ve kaynak gerekir.
- Yeni şehir 72 saat korunur; saldırırsa koruması biter. Yağmalanan şehir 6 saat korunur. En fazla bir çağ farkı olan şehirlere saldırılabilir.
- Şehir 128 x 128 karelik bir dünyanın ortasında başlar; dışı karanlıktır. Sınırdaki bölgeler altın ve malzemeyle açılır (her çağda 4 tane). Her bölge bir üretimi kalıcı olarak %2 artırır: ova ve kıyı gıdayı, orman malzemeyi, çöl altını, dağ eteği bilgiyi. Denize, göle, akarsuya ve dağa bina kurulmaz.
- Kaynaklar siz yokken de depo dolana kadar birikir.

## Kod

- `shared/`: içerik (`data.js`), kurallar (`rules.js`), savaş (`battle.js`), dünya haritası (`harita.js`, `arazi.js`). Kararı sunucu verir; istemci aynı dosyaları yalnızca göstermek için kullanır.
- `server/`: HTTP, oturum, SQLite, canlı bildirim.
- `public/`: arayüz. Yazı tipleri Rowdies ve Figtree (OFL).
- `public/img/`: oyunun görselleri. `js/art.js` bunları yükleyip yerleştirir; ölçüleri `js/gorsel.js` içindedir.
- `araclar/gorsel/`: görsellerin kaynağı. Oyunu çalıştırmak için gerekmez.

### Görselleri yeniden üretmek

Binalar, birlikler, portreler ve arazi Python ile yazılmış üç boyutlu sahnelerdir ve Blender (Cycles) ile çekilir. İnsan bedenleri [MakeHuman](https://github.com/makehumancommunity/makehuman) projesinin CC0 lisanslı temel modelinden biçimlenir. Portrelerdeki kişiler kurgudur.

```
pip install bpy numpy pillow
git clone --depth 1 https://github.com/makehumancommunity/makehuman
export MAKEHUMAN=$PWD/makehuman/makehuman/data
cd oyun/araclar/gorsel
mkdir -p cikti/bina cikti/birlik cikti/portre cikti/doga
OLCEK=2 ORNEK=28 python yapilar.py cikti/bina ev:3          # tür:çağ
OLCEK=4 ORNEK=14 python askerler.py cikti/birlik piyade:3:m:0  # sınıf:çağ:takım(m/k):duruş(0-2)
BOY=448 ORNEK=64 python portre.py cikti/portre bora
python doga.py cikti/doga agac:3:0 savas:3                  # diğerleri: kaya koylu temel iskele simge
python dokular.py cikti/doku
python dunya.py cikti ../../public/img/dunya                # büyük dünya haritası ve shared/arazi.js
python paket.py cikti                                       # kırpar, WebP'ye çevirir, js/gorsel.js'i yazar
```

`paket.py` bütün parçaların `cikti` altında olmasını bekler.


`npm test` kuralları, sunucuyu, eksik görsel olup olmadığını ve bir bot ile bütün çağların oyun süresini sınar.

## Android deneme APK'sı

`android/yap.sh` oyunun internetsiz, tek kişilik sürümünü `android/cikti/caglar.apk` olarak üretir (komut dosyanın başında). `android/yerel.js` sunucunun yerini tutar: kurallar aynı `shared/rules.js` dosyasından gelir, kayıt telefonda durur, öteki şehirleri bilgisayar yönetir. İmza dosyasını depoya koymayın ama saklayın; aynı imza olmadan yeni sürüm eskisinin üstüne kurulmaz.
