# Zihin haritalı ajanda – tasarım

**Amaç:** Xiaomi Pad 7 Pro'da fikirden (harita) plana (görev) ve nota uygulama değiştirmeden geçmek. Docear'dan ilham alır, daha moderndir.

## Kapsam (onaylandı)
- **Bugün:** günün görevleri + ajanda sayfası (yazı ve kalem) yan yana; günler arasında kaydırma.
- **Harita:** sonsuz tuval; dal ekleme, sürükleme, renk, daraltma, iki parmakla yakınlaştırma, geri alma.
- **Plan:** hafta ve ay takvimi; Yapılacak / Yapılıyor / Bitti panosu; tarih, öncelik, hatırlatma.
- **Notlar:** defterler ve sayfalar; klavye + kalem; çizgili, kareli, noktalı kâğıt.
- **Bağlantılar:** dal tek dokunuşla göreve veya sayfaya dönüşür ve bağlı kalır.
- **Genel:** Türkçe; açık/koyu tema; yatay/dikey; hesapsız, internetsiz; yedek dosyası alma ve geri yükleme.

## Kapsam dışı
PDF/kaynakça yönetimi, bulut eşitleme.

## Yaklaşımlar
1. **Yerel Kotlin + Compose (seçildi):** kalem ve büyük haritalar için en akıcı yol.
2. Flutter: çok platformlu, ama kalem gecikmesi ve ek katman; başka platform istenmiyor.
3. Web/PWA: hızlı geliştirme, ama hatırlatma ve kalem desteği zayıf.

## Kendi kararlarım (kullanıcı belirtmedi)
- Klavye/kalem sorusu yanıtsız kaldı: iki giriş eşit sayılır.
- Kalem algılanınca parmak kaydırır, kalem çizer; "parmakla çiz" ayrıca açılabilir.
- Teslim: doğrudan kurulabilen, imzalı APK.
