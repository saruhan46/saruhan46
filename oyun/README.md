# Çağlar

Taş Devri'nden Galaksi Çağı'na uzanan, tarayıcıda oynanan çok oyunculu şehir ve strateji oyunu. Bu repodaki Ajanda uygulamasından bağımsızdır.

- **6 imparatorluk:** Osmanlı, Britanya, Moğol, Çing, Rus, İspanyol. Seçim kalıcıdır; binalar, askerler, komutanlar, çağ adları, müzik ve üstünlükler ona göre değişir.
- **10 çağ**, her birinde kendi adı ve görünümüyle 11 bina, 6 teknoloji ve silahlarıyla 4 birlik.
- **10 komutan** orduyu güçlendirir ve seviye atlar; **10 yönetici** binalara atanıp üretimi, inşaatı, eğitimi veya araştırmayı hızlandırır.
- **Online:** hesap, ortak dünya haritası, diğer şehirlere saldırı, canlı bildirim, sıralama. Tek başına oynamak için 50 karşılaşmalık sefer.
- **Çit, sur, kapı ve köprü** sürüklenerek döşenir; surlar savunanı güçlendirir, akarsuyun iki kıyısını birleştiren köprüler altın kazandırır.
- **Elmas** bekleyen işi hızlandırır, yeni inşaat ekibi tutar, depoyu doldurur. Hiçbir bina üretmez; satın alınır ya da seyrek hediye olarak gelir.
- **Ayarlar:** ses, müzik, günün saati, çizim kalitesi, dil (Türkçe, İngilizce).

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
| `DINLE` | Dinlenen adres; `127.0.0.1` verilirse yalnızca aynı makineden erişilir | hepsi |
| `HTTPS` | `1`: oturum çerezi yalnızca HTTPS üzerinden gider | kapalı |
| `PROXY` | `1`: istemci adresi ters vekilin `X-Forwarded-For` başlığından okunur | kapalı |
| `DENEME` | `1`: geliştirici denemesi; bekleme, kaynak ve elmas sınırı yoktur. Herkese açık sunucuda kapalı bırakın | kapalı |
| `ADRES` | Oyunun dışarıdan görünen adresi, örneğin `https://oyun.example.com`. Google girişi için gerekir | |
| `GOOGLE_ID`, `GOOGLE_SIR` | Google OAuth istemcisi; verilince "Gmail hesabınla devam et" düğmesi açılır | |
| `ODEME_SAYFASI`, `ODEME_ANAHTARI` | Ödeme sayfasının adresi ve bildirim imza anahtarı; verilince elmas satışı açılır | |

İnternete açarken sunucuyu HTTPS sağlayan bir ters vekilin arkasına koyun ve `HTTPS=1 PROXY=1` verin. Parola sıfırlama yoktur.

### Sunucuya kurmak

Boş bir Ubuntu 24.04 sunucuda (1 GB bellek yeter) yönetici olarak:

```
bash <(curl -fsSL https://raw.githubusercontent.com/saruhan46/saruhan46/claude/admiring-franklin-m4jhl7/oyun/sunucu/kur.sh)
```

Oyunu hizmet olarak kurar; HTTPS, güvenlik duvarı ve günlük yedeği ayarlar. Sonrasında `caglar durum`, `caglar guncelle`, `caglar google`, `caglar deneme ac/kapat`, `caglar yedek`, `caglar kayit` komutları kullanılır. Yedekler aynı diskte durur; sağlayıcının kendi yedeğini de açın.

### Gmail ile giriş

Google Cloud Console'da "Web uygulaması" türünde bir OAuth istemcisi açın ve yönlendirme adresi olarak `ADRES/api/google/donus` yazın. Oyun Google'dan yalnızca hesabın değişmez numarasını saklar; e-posta adresi ve ad istenmez.

### Elmas satışı

Paketler ve fiyatlar `shared/magaza.js` içindedir. Oyuncu `ODEME_SAYFASI` adresine gönderilir; kart bilgisi oyuna hiç gelmez. Ödeme tamamlanınca ödeme tarafı `POST /api/odeme/bildirim` adresine gövdeyi `ODEME_ANAHTARI` ile HMAC-SHA256 imzalayıp `x-imza` başlığıyla gönderir; elmas ancak o zaman eklenir ve aynı ödeme iki kez sayılmaz. Seçtiğiniz ödeme kuruluşunun bildirimini bu biçime çeviren küçük bir bağlantı gerekir. Google Play'de yayımlanan uygulamalarda dijital ürünler için Play'in kendi ödeme sistemi gerekebilir; yayımlamadan önce güncel kurallarına bakın.

## Oyun kuralları

- Üstünlük çemberi: piyade → hızlı → menzilli → ağır → piyade.
- Çağ atlamak için on şart (altı teknoloji, merkez ve belirli binaların seviyesi, sefer zaferi) ve kaynak gerekir.
- Binaların çoğu bir teknolojiye, ileri seviyeleri başka binaların seviyesine bağlıdır. Gerekenler bina kartında görünür.
- Her imparatorluğun bir altın çağı vardır; o çağda üstünlükleri iki katına çıkar.
- Yeni şehir 72 saat korunur; saldırırsa koruması biter. Yağmalanan şehir 6 saat korunur. En fazla bir çağ farkı olan şehirlere saldırılabilir.
- Şehir 128 x 128 karelik bir dünyanın ortasında başlar; dışı karanlıktır. Sınırdaki bölgeler altın ve malzemeyle açılır (her çağda 4 tane). Her bölge bir üretimi kalıcı olarak %2 artırır: ova ve kıyı gıdayı, orman malzemeyi, çöl altını, dağ eteği bilgiyi. Denize, göle, akarsuya ve dağa bina kurulmaz; akarsuya köprü kurulur.
- Kaynaklar siz yokken de depo dolana kadar birikir.
- Yükseltmek her zaman yıkıp yeniden kurmaktan ucuzdur: yeni bina çağın seviyesine kadarki bütün bedeli ister, yıkım ayrıca altın tutar ve malzeme geri gelmez.
- Sosyal alanlar halkı mutlu eder; mutluluk bütün üretimi en çok %20 artırır.
- Elmas: başlangıçta 20, iki günde bir 8, çağ atlayınca 10, düşman kalesi alınca 3. Kalan her 10 dakika 1 elmastır.

## Kod

- `shared/`: içerik (`data.js`), imparatorluklar (`imparatorluk.js`), kurallar (`rules.js`), savaş (`battle.js`), dünya haritası (`harita.js`, `arazi.js`). Kararı sunucu verir; istemci aynı dosyaları yalnızca göstermek için kullanır.
- `server/`: HTTP, oturum, SQLite, canlı bildirim.
- `public/`: arayüz. Yazı tipleri Rowdies ve Figtree (OFL).
- `public/img/`: oyunun görselleri. `js/art.js` bunları yükleyip yerleştirir; ölçüleri `js/gorsel.js` içindedir.
- `public/js/ceviri.js`: İngilizce. Oyun metinleri Türkçe yazılır; yeni metin eklenince karşılığı buraya eklenir. Tarayıcı konsolunda `ceviriEksik()` çevrilmemiş olanları listeler.
- `public/ses/`: sesler ve müzik. Hepsi `araclar/ses/uret.py` ile sentezlenir (numpy ve ffmpeg gerekir).
- `araclar/gorsel/`: görsellerin kaynağı. Oyunu çalıştırmak için gerekmez.

### Görselleri yeniden üretmek

Binalar, birlikler, portreler ve arazi Python ile yazılmış üç boyutlu sahnelerdir ve Blender (Cycles) ile çekilir. İnsan bedenleri [MakeHuman](https://github.com/makehumancommunity/makehuman) projesinin CC0 lisanslı temel modelinden biçimlenir. Portrelerdeki kişiler kurgudur.

```
pip install bpy numpy pillow
git clone --depth 1 https://github.com/makehumancommunity/makehuman
export MAKEHUMAN=$PWD/makehuman/makehuman/data
cd oyun/araclar/gorsel
mkdir -p cikti/{bina,ibina,ibirlik,portre,iportre,isur,doga,ins}
OLCEK=2 ORNEK=28 python yapilar.py cikti/bina ev:0               # Taş Devri binaları ortaktır
OLCEK=2 ORNEK=18 python imparator.py cikti/ibina rus:ev:3        # imparatorluk:tür:çağ (1-9)
OLCEK=4 ORNEK=12 python askerler.py cikti/ibirlik piyade:3:rus:0 # sınıf:çağ:imparatorluk:duruş (0-2, kimi birlikte 3: vuruş)
BOY=448 ORNEK=64 python portre.py cikti/portre bora              # imparatorluk portreleri cikti/iportre: rus-leon, rus-hukumdar
python surlar.py cikti/isur sx:3                                 # parça:çağ
python doga.py cikti/doga agac:3:0 savas:3                  # diğerleri: kaya koylu simge
OLCEK=2 ORNEK=18 python mimari.py cikti/ibina osmanli:kisla:4 # 1. çağdan sonraki konut, saray, kampüs, kışla, sosyal alan...; tas:kisla:0 cikti/bina içine
OLCEK=2 ORNEK=18 python insaat.py cikti/ins temel:2:4 iskele:3:4 kopru:x:4  # şantiyeler (boy:çağ) ve köprüler
python dokular.py cikti/doku
python dunya.py cikti ../../public/img/dunya                # büyük dünya haritası ve shared/arazi.js
python paket.py cikti                                       # kırpar, WebP'ye çevirir, js/gorsel.js'i yazar
```

`paket.py` bütün parçaların `cikti` altında olmasını bekler.


`npm test` kuralları, sunucuyu, eksik görsel olup olmadığını ve bir bot ile bütün çağların oyun süresini sınar.

## Android deneme APK'sı

`android/yap.sh` oyunun internetsiz, tek kişilik sürümünü `android/cikti/caglar.apk` olarak üretir (komut dosyanın başında). `android/yerel.js` sunucunun yerini tutar: kurallar aynı `shared/rules.js` dosyasından gelir, kayıt telefonda durur, öteki şehirleri bilgisayar yönetir. 

Deneme sürümünde geliştirici denemesi açıktır; `DENEME=0` verilirse oyun normal kurallarla başlar. `SUNUCU=https://oyun.example.com` verilirse APK o sunucuya bağlanan çevrimiçi sürüm olur: üyelik, Gmail girişi ve elmas satışı yalnızca bu sürümde çalışır.

İmza dosyasını depoya koymayın ama saklayın; aynı imza olmadan yeni sürüm eskisinin üstüne kurulmaz.
