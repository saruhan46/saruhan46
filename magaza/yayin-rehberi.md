# Ajanda'yı Google Play'de yayınlama

Menü adları Play Console'da zaman zaman değişir. Buradaki yanıtlar sürüm 1.7 içindir.

## 1. Hesap

[play.google.com/console](https://play.google.com/console) adresinde geliştirici hesabı açın. Google bir defalık 25 dolar ücret alır ve kimlik doğrular. İletişim e-postanız mağaza sayfasında herkese görünür.

Kişisel hesap 13 Kasım 2023'ten sonra açıldıysa, herkese açık yayından önce **en az 12 kişiyle 14 gün aralıksız kapalı test** gerekir ([Google'ın sayfası](https://support.google.com/googleplay/android-developer/answer/14151465)). Ayrılanlar olabileceği için 15 kişi kadar bulun.

### Tacir (trader) beyanı

Google her geliştiriciden AB/AEA ve Birleşik Krallık yasalarına göre "tacir" olup olmadığını beyan etmesini ister ([Google'ın sayfası](https://support.google.com/googleplay/android-developer/answer/17594752)). Yeni hesaplarda bu, hesap açılırken yapılır; eski hesaplar için son gün 1 Şubat 2027'dir.

- **Tacir değilim:** Uygulamayı hobi olarak, ücretsiz ve hiçbir gelir elde etmeden yayınlıyorsanız genellikle uygun seçenek budur.
- **Tacirim:** Uygulamayı işiniz ya da mesleğiniz kapsamında yayınlıyor veya ondan gelir elde ediyorsanız. İletişim bilgileriniz ve D-U-N-S numaranız mağazada görünür.

Bu hukuki bir beyandır, kararı siz verirsiniz. Durumunuz değişirse beyanı güncelleyin.

## 2. Uygulamayı oluşturun

**Uygulama oluştur:** ad `Ajanda: Zihin Haritası ve Plan`, dil Türkçe, tür Uygulama, Ücretsiz. Ücretsiz yayınlanan uygulama sonradan ücretli yapılamaz. Paket adı `com.saruhan.ajanda` da ilk yüklemeden sonra değişmez.

## 3. Mağaza sayfası

Metinler `metinler.md` içinde. Görseller:

| Play Console alanı | Dosya |
|---|---|
| Uygulama simgesi | `simge-512.png` |
| Öne çıkan grafik | `tr/one-cikan-gorsel.png` |
| Telefon ekran görüntüleri | `tr/telefon/` |
| 7 inç ve 10 inç tablet | `tr/tablet/` (ikisine de aynıları) |
| Video | `tr/tanitim-videosu.mp4`. Önce YouTube'a yükleyin, buraya bağlantısını yazın. Herkese açık ya da liste dışı olsun, para kazanma kapalı olsun. |

İngilizce sayfa için aynı işi `en/` klasörüyle yapın. Kategori: **Verimlilik**.

## 4. Uygulama içeriği soruları

| Soru | Yanıt |
|---|---|
| Gizlilik politikası | `https://github.com/saruhan46/saruhan46/blob/HEAD/GIZLILIK.md` |
| Uygulama erişimi | Özel erişim gerekmez, giriş yok |
| Reklam | Yok |
| Reklam kimliği | Kullanılmıyor |
| İçerik derecelendirmesi | Yardımcı/verimlilik uygulaması; şiddet, cinsellik, kumar, kullanıcılar arası paylaşım: hayır |
| Hedef kitle | 13 yaş ve üstünü seçin; çocukları hedeflemiyor |
| Veri güvenliği | Kullanıcı verisi toplanmıyor ve paylaşılmıyor |
| Devlet, finans, sağlık uygulaması | Hayır |

Veri güvenliği notu: Web bağlantısı veriyi yalnızca kullanıcının kendi tarayıcısına, kullanıcı açtığında gönderir. Geliştiriciye bir şey ulaşmadığı için yanıt "toplanmıyor". Formu gönderen siz olduğunuzdan son karar sizindir.

### Tam zamanlı alarm (`USE_EXACT_ALARM`)

Seçim: **Takvim**. Açıklama:

```
Ajanda is a planner with a calendar (day, week and month views). Users set a reminder time for a dated task, and the app must show the notification at exactly that time.
```

Google bunu kabul etmezse bana yazın; izin, kullanıcının elle açtığı türe çevrilebilir.

### Ön plan hizmeti (`connectedDevice`)

```
The user starts the "Web link" in the app to use their maps, plan and notes from a browser on a computer in the same local network. The service keeps this connection alive while the user works on the computer and the tablet screen is off. It is started only by the user, shows an ongoing notification with a "Close" button, and stops by itself after an hour without a connected browser. If it were interrupted, the user would lose the connection while editing.
```

Google burada özelliği gösteren bir video bağlantısı ister. Tablette ekran kaydı alın (20-30 saniye yeter): **Web bağlantısı > Bağlantıyı aç**, bildirimin görünmesi, bilgisayarda kodun girilmesi, bildirimdeki **Kapat**. YouTube'a liste dışı yükleyin. Tanıtım videosu bildirimi göstermediği için bunun yerine geçmez.

## 5. Yükleme

1. **Test > Dahili test** bölümünde sürüm oluşturun, `Ajanda-1.7.aab` dosyasını yükleyin. Play Uygulama İmzalama önerisini kabul edin.
2. Uygulamayı kendi tabletinizde deneyin.
3. **Kapalı test** açın, 12+ kişiyi e-posta ile ekleyin, 14 gün kullanmalarını isteyin.
4. **Üretim erişimi için başvur** düğmesiyle başvurun, onay gelince üretime yayınlayın.

## 6. Tabletinizdeki sürüm

Google imzayı kendi oluşturduğunda Play'den gelen uygulama, dosyadan kurduğunuzun üzerine kurulmaz. Geçerken: **Ayarlar > Yedek al**, eskisini kaldırın, Play'den kurun, **Geri yükle**. Yedeği almadan kaldırmayın, bütün kayıtlar silinir.

## 7. İmza anahtarı

İlk sürümle verilen `Ajanda-imza-anahtari.zip` artık Play'deki yükleme anahtarınızdır. Güvenli bir yerde iki kopya saklayın, kimseyle paylaşmayın.
