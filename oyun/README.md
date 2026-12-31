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
- Kaynaklar siz yokken de depo dolana kadar birikir.

## Kod

- `shared/`: içerik (`data.js`), kurallar (`rules.js`), savaş (`battle.js`). Kararı sunucu verir; istemci aynı dosyaları yalnızca göstermek için kullanır.
- `server/`: HTTP, oturum, SQLite, canlı bildirim.
- `public/`: arayüz. Bütün görseller `js/art.js` içinde kodla çizilir. Yazı tipleri Rowdies ve Figtree (OFL).

`npm test` kuralları, sunucuyu ve bir bot ile bütün çağların oyun süresini sınar.
