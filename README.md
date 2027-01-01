# Ajanda

Android tabletler için zihin haritası, iş planı ve sayfalı not defterini birleştiren ajanda. Xiaomi Pad 7 Pro düşünülerek yapıldı; internet ve hesap gerektirmez.

- **Bugün:** günün görevleri ve ajanda sayfası yan yana; günler arasında kaydırılır.
- **Harita:** dal ekleme, sürükleme, renk, görsel, ışıklı hareketli çizgiler, daraltma, yakınlaştırma, geri alma. Bir dal göreve veya nota dönüşür ve ona bağlı kalır. **Dosyadan ekle** ile FreeMind, Freeplane ve Docear haritaları (`.mm`, ya da birkaçını içeren `.zip`) mevcutların yanına eklenir; dalların metni, yönü ve daraltılmış hâli alınır. Haritalar iç içe olabilen klasörlerde toplanır; klasör silinince içindekiler bir üst düzeye çıkar.
- **Plan:** hafta, ay ve pano; tarih, öncelik, hatırlatma. Panoda kartı basılı tutup sürükleyin.
- **Notlar:** defterler ve sayfalar; klavye ve kalem aynı sayfada; çizgili, kareli, noktalı veya düz kâğıt. Defter sayfası aşağı ve sağa, ajanda sayfası aşağı doğru sınırsız uzar; el düğmesi seçiliyken parmak da kalem de sayfayı her yöne gezdirir. Madde işaretli, numaralı ve çok düzeyli listeler (1. / 1.1. / 1.1.1.) düğmelerle açılır; Enter listeyi sürdürür, boş maddede Enter bitirir, klavyede Tab ve Shift+Tab düzeyi değiştirir.
- **Web:** aynı ağdaki bir bilgisayarın tarayıcısından haritalar, plan ve notlar üzerinde aynı işlemler.

Kalem her zaman çizer, parmak kaydırır. Kaleminiz yoksa sayfadaki "Parmakla çiz" düğmesini açın; o zaman iki parmak kaydırır.

## Web bağlantısı

Soldaki çubukta **Web bağlantısı > Bağlantıyı aç** (telefonda **Ayarlar > Bilgisayardan bağlan**) bir adres ve altı haneli bir kod gösterir. Bilgisayarda bu adresi açıp kodu girin. Değişiklikler iki tarafta da anında görünür.

- Sayfaları tabletin kendisi sunar; veriler başka bir sunucuya gitmez. Uygulamanın internet izni yalnızca bunun içindir.
- Bilgisayar ile tablet aynı ağda olmalıdır. Trafik şifreli değildir (HTTP); yalnızca güvendiğiniz ağda açın.
- Kod her girişten sonra değişir. Giriş yapan tarayıcı, **Tanınan tarayıcıları unut** denene kadar hatırlanır.
- Bir saat hiçbir tarayıcı bağlı kalmazsa bağlantı kapanır. Yedek web'den indirilebilir, geri yükleme yalnızca tablettedir.

## Yedek

Veriler yalnızca tablettedir. **Ayarlar > Yedek al** ile dosyaya kaydedilir, **Geri yükle** ile geri alınır.

**Ayarlar > Dil** ile 11 dilden biri seçilir (Türkçe ve en çok konuşulan 10 dil); web sayfası da aynı dilde açılır. Metinlerin anahtarı Türkçeleridir, çevirileri `app/src/main/assets/lang/` altındadır.

Uygulama ilk açılışta cihazın dilini kullanır; o dil yoksa İngilizce açılır. Veriler Google bulut yedeğine girmez. Ayrıntılar: [gizlilik politikası](GIZLILIK.md).

## Google Play

Mağaza metinleri ve adım adım yayın rehberi [`magaza/`](magaza/) altındadır. Mağazaya yüklenen paket: `./gradlew bundleRelease`.

## Derleme

JDK 17+ ve Android SDK 36 gerekir.

```sh
./gradlew testDebugUnitTest        # testler
./gradlew recordRoborazziDebug     # testler + app/build/screens altına ekran görüntüleri
AJANDA_KEYSTORE=/yol/ajanda.jks AJANDA_KEYSTORE_PASSWORD=... ./gradlew assembleRelease
```

İmza anahtarı depoda değildir. Güncellemenin eski sürümün üstüne kurulabilmesi için hep aynı anahtar kullanılmalıdır.

Başlık yazı tipi: Bricolage Grotesque (SIL OFL, `licenses/`).
