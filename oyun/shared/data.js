// Oyunun bütün içeriği. Dengeyi değiştirmek için önce buraya, sonra rules.js'e bakın.
export const AGES = [
  'Taş Devri', 'Tunç Çağı', 'Demir Çağı', 'Orta Çağ', 'Rönesans',
  'Sanayi Çağı', 'Modern Çağ', 'Dijital Çağ', 'Uzay Çağı', 'Galaksi Çağı',
];

export const RES = { gida: 'Gıda', malzeme: 'Malzeme', altin: 'Altın', bilgi: 'Bilgi' };

const b = (names, size, cost, time, desc) => ({ names: names.split('|'), size, cost, time, desc });
export const BUILDINGS = {
  merkez: b('Kabile Ateşi|Reis Sarayı|Akropol|Kale|Belediye Sarayı|Valilik|Hükümet Konağı|Akıllı Yönetim Kulesi|Koloni Komutası|Galaktik Konsey',
    3, { gida: 150, malzeme: 200 }, 20, 'Şehrin kalbi. Çağ atlamak için yükseltilir; az miktarda her kaynağı üretir.'),
  ev: b('Deri Çadır|Kerpiç Ev|Taş Ev|Ahşap Konak|Kâgir Konak|İşçi Apartmanı|Apartman|Akıllı Konut|Yaşam Modülü|Yörünge Konutu',
    2, { malzeme: 60, gida: 30 }, 8, 'Nüfus sağlar. İşçiler ve askerler nüfustan gelir.'),
  gida: b('Toplayıcı Kampı|Buğday Tarlası|Zeytinlik|Değirmenli Çiftlik|Meyve Bahçesi|Konserve Fabrikası|Modern Sera|Dikey Tarım Kulesi|Hidroponik Kubbe|Besin Sentezleyici',
    2, { malzeme: 60 }, 8, 'Gıda üretir.'),
  malzeme: b('Odun Kesim Yeri|Bakır Ocağı|Demir Ocağı|Taş Ocağı|Kereste Atölyesi|Çelik Fabrikası|Petrol Rafinerisi|Kompozit Tesisi|Asteroit Madeni|Karanlık Madde Ocağı',
    2, { gida: 60, malzeme: 20 }, 8, 'Malzeme üretir.'),
  altin: b('Takas Yeri|Pazar|Agora|Lonca|Banka|Borsa|Alışveriş Merkezi|Veri Borsası|Uzay Limanı Pazarı|Yıldız Ticaret Loncası',
    2, { malzeme: 90, gida: 40 }, 12, 'Altın üretir.'),
  arastirma: b('Şaman Çadırı|Bilgeler Avlusu|Felsefe Okulu|Manastır Koleji|Gözlemevi Koleji|Üniversite|Üniversite Kampüsü|Yapay Zekâ Kampüsü|Koloni Üniversitesi|Yıldız Enstitüsü',
    3, { malzeme: 100, altin: 40 }, 15, 'Avlusu, derslikleri ve kitaplığıyla geniş bir kampüs. Bilgi üretir ve teknoloji ağacını açar.'),
  kisla: b('Avcı Kampı|Savaşçı Evi|Lejyon Kampı|Şövalye Ocağı|Tüfekçi Kışlası|Ordugâh|Askerî Üs|Siber Harp Üssü|Uzay Piyadesi Üssü|Yıldız Filosu Tersanesi',
    3, { malzeme: 120, gida: 60 }, 15, 'Talim alanı ve koğuşlarıyla geniş bir ordugâh. Asker eğitir; seviyesi ve sayısı eğitimi hızlandırır.'),
  sosyal: b('Şölen Ateşi|Şölen Alanı|Açık Hava Tiyatrosu|Han|Tiyatro|Halk Parkı|Kent Parkı|Dijital Park|Bahçe Kubbesi|Işık Bahçesi',
    2, { malzeme: 80, altin: 30 }, 10, 'Halkın buluştuğu yer. Halk mutlu oldukça bütün üretim artar.'),
  savunma: b('Gözcü Kazığı|Kerpiç Kule|Taş Kule|Okçu Kulesi|Top Burcu|Makineli Siper|Hava Savunma Bataryası|Lazer Kulesi|Plazma Kulesi|Kalkan Üreteci',
    1, { malzeme: 80, altin: 30 }, 10, 'Şehre saldırıldığında savunmaya katılır.'),
  depo: b('Erzak Çukuru|Küp Ambarı|Tahıl Ambarı|Kale Ambarı|Tüccar Deposu|Antrepo|Lojistik Merkezi|Otomatik Depo|Kargo Modülü|Hiperuzay Deposu',
    2, { malzeme: 100 }, 10, 'Kaynak kapasitesini artırır.'),
  komuta: b('Ulular Çadırı|Reisler Otağı|Strateji Odası|Divan|Harp Okulu|Kurmay Karargâhı|Genelkurmay|Harekât Merkezi|Filo Köprüsü|Galaktik Komuta',
    2, { malzeme: 150, altin: 100 }, 20, 'Komutanlar burada göreve alınır. Seviyesi bütün orduyu güçlendirir.'),
};

export const CLASSES = {
  piyade: { name: 'Piyade', atk: 10, hp: 40, pop: 1, time: 12, cost: { gida: 30, malzeme: 10 }, beats: 'hizli', tech: null },
  menzilli: { name: 'Menzilli', atk: 14, hp: 28, pop: 1, time: 15, cost: { gida: 25, malzeme: 25 }, beats: 'agir', tech: 'silah' },
  hizli: { name: 'Hızlı', atk: 17, hp: 48, pop: 2, time: 22, cost: { gida: 60, altin: 20 }, beats: 'menzilli', tech: 'ticaret' },
  agir: { name: 'Ağır', atk: 30, hp: 95, pop: 3, time: 36, cost: { gida: 60, malzeme: 80, altin: 30 }, beats: 'piyade', tech: 'zirh' },
};

// [birlik adı, silahı]
const U = {
  piyade: [['Sopalı Savaşçı', 'Meşe sopa'], ['Tunç Mızraklı', 'Tunç mızrak'], ['Lejyoner', 'Kısa kılıç ve kalkan'], ['Kılıçlı Şövalye', 'Uzun kılıç'], ['Tüfekçi', 'Fitilli tüfek'], ['Hat Piyadesi', 'Süngülü tüfek'], ['Komando', 'Piyade tüfeği'], ['Zırhlı Asker', 'Dış iskelet ve akıllı tüfek'], ['Uzay Piyadesi', 'Lazer tüfeği'], ['Plazma Muhafızı', 'Plazma kılıcı']],
  menzilli: [['Sapancı', 'Deri sapan'], ['Kısa Yaylı Okçu', 'Kısa yay'], ['Ciritçi', 'Demir uçlu cirit'], ['Arbaletçi', 'Çelik arbalet'], ['Humbaracı', 'El humbarası'], ['Keskin Nişancı', 'Yivli tüfek'], ['Roketatarcı', 'Roketatar'], ['Drone Operatörü', 'Silahlı drone'], ['İyon Topçusu', 'İyon topu'], ['Foton Nişancısı', 'Foton mızrağı']],
  hizli: [['Kurt Terbiyecisi', 'Eğitilmiş kurtlar'], ['Savaş Arabası', 'Tunç mızrak ve at arabası'], ['Hafif Süvari', 'Eğri kılıç'], ['Mızraklı Süvari', 'Süvari mızrağı'], ['Tabancalı Süvari', 'Çakmaklı tabanca'], ['Hafif Süvari Alayı', 'Karabina'], ['Zırhlı Cip', 'Ağır makineli'], ['Elektrikli Akıncı', 'Darbe silahı'], ['Süzülen Motor', 'Lazer blasteri'], ['Işık Akıncısı', 'Kuantum blasteri']],
  agir: [['Mamut Binicisi', 'Fildişi ve kaya'], ['Koçbaşı', 'Tunç başlı koç'], ['Savaş Fili', 'Zırhlı fil'], ['Mancınık', 'Taş gülle'], ['Şahi Topu', 'Dökme top'], ['Buharlı Zırhlı', 'Seri atışlı top'], ['Ana Muharebe Tankı', '120 mm top'], ['Savaş Robotu', 'Ray topu'], ['Uzay Kruvazörü', 'İyon bataryası'], ['Yıldız Gemisi', 'Nova topu']],
};
export const unitName = (cls, age) => U[cls][age][0];
export const unitWeapon = (cls, age) => U[cls][age][1];

// Her çağın ağacı aynı biçimdedir; adlar ve maliyetler çağa göre değişir.
export const TECH_SLOTS = {
  tarim: { req: [], key: true, cost: 1, fx: 'Gıda üretimi +%10', col: 0, row: 1 },
  uretim: { req: ['tarim'], key: true, cost: 1.3, fx: 'Malzeme üretimi +%10', col: 1, row: 0 },
  silah: { req: ['tarim'], key: false, cost: 1.3, fx: 'Saldırı +%5, menzilli birlik', col: 1, row: 2 },
  ticaret: { req: ['uretim'], key: true, cost: 1.6, fx: 'Altın üretimi +%10, hızlı birlik', col: 2, row: 0 },
  zirh: { req: ['silah'], key: false, cost: 1.6, fx: 'Dayanıklılık +%5, ağır birlik', col: 2, row: 2 },
  bilim: { req: ['ticaret'], key: true, cost: 2, fx: 'Bilgi üretimi +%10', col: 3, row: 1 },
};
const T = {
  tarim: 'Toplayıcılık|Sulama|Demir Saban|Üç Tarla Sistemi|Yeni Ürünler|Konserve|Tarım Makineleri|Hassas Tarım|Hidroponik|Madde Sentezi',
  uretim: 'Taş Yontma|Bakır Dökümü|Demir Eritme|Su Değirmeni|Mekanik Atölye|Buhar Makinesi|Montaj Hattı|Robotik Üretim|Asteroit Madenciliği|Karanlık Madde İşleme',
  silah: 'Sapan|Bileşik Yay|Demir Uçlar|Arbalet|Barut|Yivli Namlu|Güdümlü Roket|Otonom Drone|İyon Silahları|Foton Silahları',
  ticaret: 'Hayvan Evcilleştirme|Tekerlek|Sikke|Kervan Yolları|Bankacılık|Demiryolu|Otoyollar|Dijital Para|Uzay Limanları|Warp Ticareti',
  zirh: 'Kalın Post|Koçbaşı Yapımı|Pul Zırh|Kuşatma Mühendisliği|Top Dökümü|Zırhlı Araç|Kompozit Zırh|Dış İskelet|Enerji Kalkanı|Nova Çekirdeği',
  bilim: 'Mağara Resmi|Yazı|Felsefe|Üniversite Geleneği|Matbaa|Elektrik|Nükleer Fizik|Yapay Zekâ|Yıldızlararası İtki|Galaktik Bilinç',
};
for (const k in T) T[k] = T[k].split('|');
export const techName = (slot, age) => T[slot][age];

export const ABILITIES = {
  baskin: ['Baskın', 'İlk turda hasar %60 artar'],
  kalkan: ['Kalkan Duvarı', 'İlk iki turda alınan hasar %40 azalır'],
  sifa: ['Şifacılar', 'Kayıpların %25’i daha geri döner'],
  yagma: ['Yağma', 'Ganimet %50 artar'],
  ofke: ['Son Direniş', 'Ordu yarının altına inince hasar %35 artar'],
  kusatma: ['Kuşatma', 'Düşman kulelerinin gücü yarıya iner'],
};
const c = (id, name, title, cls, ability, look) => ({ id, name, title, cls, ability, look });
export const COMMANDERS = [
  c('bora', 'Kaya Bora', 'Mamut Avcısı', 'piyade', 'baskin', { skin: '#b97a56', hair: '#2d1c14', hat: 'kemik', cloth: '#8a5a33', beard: 1 }),
  c('inanna', 'Tunçel Inara', 'Tunç Reis', 'menzilli', 'yagma', { skin: '#a8683f', hair: '#1c1412', hat: 'tac', cloth: '#c4772f' }),
  c('leon', 'Leon Demirel', 'Lejyon Generali', 'piyade', 'kalkan', { skin: '#d9a27a', hair: '#5a3a22', hat: 'migfer', cloth: '#a32c2c' }),
  c('alaca', 'Alaca Hatun', 'Kale Fatihi', 'agir', 'kusatma', { skin: '#e3b48f', hair: '#7a2f1c', hat: 'bork', cloth: '#2f5d8a' }),
  c('ferro', 'Ferro Topçubaşı', 'Barut Ustası', 'agir', 'baskin', { skin: '#c98d65', hair: '#3b2a20', hat: 'tuylu', cloth: '#5b3a78', beard: 1 }),
  c('nevra', 'Nevra Çelik', 'Demiryolu Mareşali', 'hizli', 'sifa', { skin: '#e6bc9a', hair: '#26211f', hat: 'kasket', cloth: '#37474f' }),
  c('atlas', 'Atlas Yıldırım', 'Kara Kuvvetleri Komutanı', 'agir', 'ofke', { skin: '#8d5a3c', hair: '#14100e', hat: 'bere', cloth: '#4b5b32' }),
  c('siber', 'Ada-7', 'Siber Stratejist', 'menzilli', 'kalkan', { skin: '#c7d3da', hair: '#23c4b0', hat: 'vizor', cloth: '#1f3b57' }),
  c('orion', 'Orion Kutlu', 'Filo Amirali', 'hizli', 'yagma', { skin: '#d6a47f', hair: '#e8e2d6', hat: 'cam', cloth: '#d8dee6' }),
  c('nova', 'Nova Andromeda', 'Galaksi Muhafızı', 'agir', 'ofke', { skin: '#8f86d8', hair: '#f4d35e', hat: 'hale', cloth: '#3a1f6b' }),
];

const m = (id, name, title, spec, look) => ({ id, name, title, spec, look });
export const MANAGERS = [
  m('umay', 'Umay Ana', 'Toplayıcıların Büyüğü', 'gida', { skin: '#b57d58', hair: '#d8d2c6', hat: 'kemik', cloth: '#6d7f3a' }),
  m('hattu', 'Hattu Usta', 'Dökümcübaşı', 'malzeme', { skin: '#a06a45', hair: '#201612', hat: 'bant', cloth: '#a4551f', beard: 1 }),
  m('solon', 'Solon Bilge', 'Kanun Koyucu', 'merkez', { skin: '#dcb08c', hair: '#ece7dc', hat: 'defne', cloth: '#e9e1cf', beard: 1 }),
  m('ahi', 'Ahi Yusuf', 'Lonca Başkanı', 'altin', { skin: '#c79168', hair: '#4a3324', hat: 'sarik', cloth: '#1f6f5c', beard: 1 }),
  m('bianca', 'Bianca Mercan', 'Gözlemevi Müdürü', 'arastirma', { skin: '#ecc7a6', hair: '#8a4a21', hat: 'tuylu', cloth: '#8c2f4b' }),
  m('watson', 'Cemil Buharlı', 'Fabrika Müdürü', 'malzeme', { skin: '#dba884', hair: '#33261f', hat: 'silindir', cloth: '#2c3238', beard: 1 }),
  m('defne', 'Albay Defne', 'Eğitim Komutanı', 'kisla', { skin: '#cf9a74', hair: '#1f1916', hat: 'kasket', cloth: '#56683a' }),
  m('piksel', 'Piksel', 'Yapay Zekâ Yöneticisi', 'arastirma', { skin: '#a9e5dc', hair: '#0f7c8a', hat: 'vizor', cloth: '#17324a' }),
  m('luna', 'Luna Arslan', 'Koloni Valisi', 'gida', { skin: '#a56f4c', hair: '#151110', hat: 'cam', cloth: '#e4e8ee' }),
  m('zeta', 'Zeta Prime', 'Galaktik Hazinedar', 'altin', { skin: '#7fc6a4', hair: '#e9f7ef', hat: 'hale', cloth: '#4a2c82' }),
];
