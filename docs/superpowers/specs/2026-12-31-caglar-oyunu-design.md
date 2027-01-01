# Çağlar: çok oyunculu şehir ve strateji oyunu

Durum: onaylandı (sohbette). Kod: `oyun/`. Ajanda uygulamasına dokunmaz.

## Amaç
Küçük bir arkadaş grubunun tarayıcıda, telefonda veya bilgisayarda birlikte oynadığı, Taş Devri'nden Galaksi Çağı'na giden Türkçe oyun.

## İlk sürümde
- 10 çağ, 10 bina türü (her çağda ayrı ad ve görünüm), çağ başına 6 teknoloji ve 4 birlik.
- 10 komutan (orduya bonus, yetenek, tecrübe), 10 yönetici (binaya atanır).
- Hesap, ortak dünya haritası, oyunculara saldırı, tek kişilik sefer, sıralama, raporlar, yeni oyuncu koruması.
- Savaşı sunucu hesaplar, istemci canlandırır.

## Kapsam dışı
İttifak ve sohbet (ikinci adım), gerçek parayla satış, mağaza sürümü.

## Yaklaşımlar
1. **Node ve bağımlılıksız web istemcisi (seçilen):** tek komutla çalışır, küçük grup için tek süreç ve SQLite yeter.
2. Hazır oyun motoru (Unity/Godot): görseli güçlü, ama indirme gerekir ve menü ağırlıklı oyunda yavaş ilerler.
3. Bulut arka ucu (Firebase vb.): sunucu bakımı yok, ama hile koruması zor ve hizmete bağımlı.

## Yapı
- `shared/data.js` içerik, `shared/rules.js` saf kurallar, `shared/battle.js` savaş. İstemci aynı kuralları yalnızca göstermek için çalıştırır; karar sunucunundur.
- `server/` HTTP, oturum, SQLite, canlı bildirim (SSE).
- `public/` arayüz; bütün çizimler kodla üretilir.

## Adımlar
1. Kurallar ve savaş, testleriyle. 2. Dengeyi bot ile sınama. 3. Sunucu ve testleri. 4. Arayüz. 5. Tarayıcıda iki oyuncuyla deneme.
