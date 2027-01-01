// Oyunun başında seçilen altı imparatorluk: üstünlükleri, altın çağları, dönem, bina, birlik ve komutan adları.
// Adlar kurgudur; dönemler gerçek tarihten esinlenir, ileri çağlar hayal ürünüdür.
import { BUILDINGS, COMMANDERS, unitName as U0, unitWeapon as W0, AGES } from './data.js';

const p = s => s.split('|');
/**
 * bonus: gida, malzeme, altin, bilgi (üretim), atk / hp (sınıfa göre), egitim, insaat, arastirma (hız), yagma, toprak (indirim)
 * altin: üstünlüklerin iki katına çıktığı çağ
 */
export const EMPIRES = {
  osmanli: {
    ad: 'Osmanlı İmparatorluğu', kisa: 'Osmanlı', renk: '#b3262b', ikinci: '#1f8f86', hukumdar: 'Sultan Alpkan', altin: 4,
    soz: 'Kubbeler, çarşılar ve büyük toplar.', bonus: { altin: 0.08, 'hp:agir': 0.08, 'atk:agir': 0.06 }, ozet: ['Altın üretimi +%8', 'Ağır birlik: dayanıklılık +%8, saldırı +%6'],
    donem: p('Bozkır Obaları|Anadolu Beyleri|Uç Kaleleri|Kuruluş Dönemi|Yükselme Dönemi|Islahat Dönemi|Yeni Cumhuriyet|Boğaz Ağı|Hilal Kolonisi|Yıldız Divanı'),
    bina: { merkez: { 1: 'Bey Konağı', 2: 'Uç Kalesi', 3: 'Bey Sarayı', 4: 'Saray-ı Hümayun', 5: 'Sahil Sarayı' }, ev: { 2: 'Hayatlı Ev', 3: 'Cumbalı Ev', 4: 'Ahşap Konak', 5: 'Sıra Evler' }, altin: { 3: 'Bedesten', 4: 'Kapalıçarşı', 5: 'Osmanlı Bankası' }, arastirma: { 3: 'Medrese', 4: 'Rasathane', 5: 'Darülfünun' }, kisla: { 3: 'Yaya Ocağı', 4: 'Yeniçeri Ocağı', 5: 'Nizam Kışlası' }, komuta: { 3: 'Divan', 4: 'Divan-ı Hümayun', 5: 'Harbiye' }, savunma: { 3: 'Hisar Kulesi', 4: 'Topçu Burcu' } },
    birlik: { piyade: { 3: ['Azap', 'Yatağan ve kalkan'], 4: ['Yeniçeri', 'Fitilli tüfek'], 5: ['Nizam Askeri', 'Süngülü tüfek'] }, menzilli: { 3: ['Kemankeş', 'Bileşik yay'], 4: ['Humbaracı', 'El humbarası'], 5: ['Şişhaneci', 'Yivli tüfek'] }, hizli: { 2: ['Akıncı', 'Kılıç'], 3: ['Sipahi', 'Süvari mızrağı'], 4: ['Deli', 'Çakmaklı tabanca'], 5: ['Hafif Süvari', 'Karabina'] }, agir: { 3: ['Mancınık', 'Taş gülle'], 4: ['Şahi Topu', 'Dökme top'], 5: ['Zırhlı Batarya', 'Seri atışlı top'] } },
    komutan: p('Börü Bey|Aybike Hatun|Demir Alp|Gülşah Hatun|Topçubaşı Ferhat|Nevra Hanım|Albay Yıldırım|Ada-7|Amiral Orhun|Nova Umay'),
  },
  britanya: {
    ad: 'Britanya İmparatorluğu', kisa: 'Britanya', renk: '#24427f', ikinci: '#a33a2c', hukumdar: 'Kral Edmund', altin: 5,
    soz: 'Saat kuleleri, tersaneler ve denizaşırı ticaret.', bonus: { altin: 0.08, 'atk:menzilli': 0.1, arastirma: 0.05 }, ozet: ['Altın üretimi +%8', 'Menzilli birlik: saldırı +%10', 'Araştırma hızı +%5'],
    donem: p('Taş Çember Halkı|Ada Kabileleri|Tepe Kaleleri|Şövalyeler Çağı|Tudor Dönemi|Viktorya Dönemi|Uluslar Topluluğu|Ada Ağı|Yeni Albion|Taç Takımyıldızı'),
    bina: { merkez: { 1: 'Reis Salonu', 2: 'Tepe Kalesi', 3: 'Şato', 4: 'Tudor Sarayı', 5: 'Parlamento' }, ev: { 2: 'Saz Çatılı Ev', 3: 'Ahşap Karkas Ev', 4: 'Tudor Evi', 5: 'Tuğla Sıra Ev' }, altin: { 3: 'Pazar Loncası', 4: 'Kraliyet Borsası', 5: 'Ticaret Kumpanyası' }, arastirma: { 3: 'Manastır Okulu', 4: 'Kraliyet Akademisi', 5: 'Bilim Kurumu' }, kisla: { 3: 'Şövalye Salonu', 4: 'Muhafız Kışlası', 5: 'Alay Kışlası' }, komuta: { 3: 'Yuvarlak Masa', 4: 'Özel Konsey', 5: 'Amirallik' }, savunma: { 3: 'Burç Kulesi', 4: 'Kıyı Bataryası' } },
    birlik: { piyade: { 3: ['Şövalye', 'Uzun kılıç'], 4: ['Kraliyet Muhafızı', 'Fitilli tüfek'], 5: ['Kızıl Ceketli', 'Süngülü tüfek'] }, menzilli: { 3: ['Uzun Yaycı', 'Uzun yay'], 4: ['El Bombacısı', 'El humbarası'], 5: ['Yeşil Avcı', 'Yivli tüfek'] }, hizli: { 2: ['Ada Atlısı', 'Kılıç'], 3: ['Turnuva Şövalyesi', 'Süvari mızrağı'], 4: ['Tabancalı Süvari', 'Çakmaklı tabanca'], 5: ['Ejder Süvarisi', 'Karabina'] }, agir: { 3: ['Trebuşe', 'Taş gülle'], 4: ['Kale Topu', 'Dökme top'], 5: ['Buharlı Zırhlı', 'Seri atışlı top'] } },
    komutan: p('Brannoc|Aelwen|Sör Cadmar|Leydi Rowena|Kaptan Harrow|Leydi Ashdown|Albay Thorne|Ada-7|Amiral Hale|Nova Albion'),
  },
  mogol: {
    ad: 'Moğol İmparatorluğu', kisa: 'Moğol', renk: '#1f7f9a', ikinci: '#c9682a', hukumdar: 'Temur Han', altin: 3,
    soz: 'Bozkırın atlıları, keçe otağlar ve hız.', bonus: { 'atk:hizli': 0.1, 'hp:hizli': 0.06, egitim: 0.1 }, ozet: ['Hızlı birlik: saldırı +%10, dayanıklılık +%6', 'Asker eğitimi %10 hızlı'],
    donem: p('Bozkır Avcıları|Atlı Göçerler|Boylar Birliği|Büyük Han Dönemi|Hanlıklar Dönemi|Demir Bozkır|Step Cumhuriyeti|Bozkır Ağı|Kızıl Bozkır Kolonisi|Gök Tengri Ordası'),
    bina: { merkez: { 1: 'Reis Otağı', 2: 'Boy Otağı', 3: 'Altın Otağ', 4: 'Han Sarayı', 5: 'Kurultay Sarayı' }, ev: { 1: 'Keçe Çadır', 2: 'Ger', 3: 'Büyük Ger', 4: 'Kışlak Evi', 5: 'Bozkır Apartmanı' }, altin: { 3: 'Kervan Pazarı', 4: 'İpek Yolu Hanı', 5: 'Kervan Bankası' }, arastirma: { 3: 'Gök Bilgeleri', 4: 'Han Rasathanesi', 5: 'Bozkır Akademisi' }, kisla: { 3: 'Tümen Ordugâhı', 4: 'Keşik Kışlası', 5: 'Süvari Kışlası' }, komuta: { 3: 'Noyanlar Otağı', 4: 'Kurultay', 5: 'Ordu Karargâhı' }, savunma: { 3: 'Ahşap Gözcü Kulesi', 4: 'Top Tabyası' } },
    birlik: { piyade: { 3: ['Keşik Muhafızı', 'Kılıç ve kalkan'], 4: ['Han Tüfekçisi', 'Fitilli tüfek'], 5: ['Bozkır Piyadesi', 'Süngülü tüfek'] }, menzilli: { 3: ['Bozkır Okçusu', 'Bileşik yay'], 4: ['Ateş Humbaracısı', 'El humbarası'], 5: ['Bozkır Nişancısı', 'Yivli tüfek'] }, hizli: { 2: ['Bozkır Akıncısı', 'Eğri kılıç'], 3: ['Tümen Süvarisi', 'Süvari mızrağı'], 4: ['Han Atlısı', 'Çakmaklı tabanca'], 5: ['Bozkır Süvarisi', 'Karabina'] }, agir: { 3: ['Kuşatma Mancınığı', 'Taş gülle'], 4: ['Bozkır Topu', 'Dökme top'], 5: ['Buharlı Araba', 'Seri atışlı top'] } },
    komutan: p('Kaya Bökö|Saran|Batbay Noyan|Oyuna Hatun|Ganbold|Altansar|Albay Erdem|Ada-7|Amiral Tuul|Nova Tengri'),
  },
  cing: {
    ad: 'Çing Hanedanı', kisa: 'Çing', renk: '#d9a520', ikinci: '#a32a20', hukumdar: 'İmparatoriçe Meilan', altin: 4,
    soz: 'Ejder çatılar, kalabalık şehirler ve bilgelik.', bonus: { gida: 0.08, bilgi: 0.08, nufus: 0.05 }, ozet: ['Gıda üretimi +%8', 'Bilgi üretimi +%8', 'Nüfus sınırı +%5'],
    donem: p('Sarı Nehir Halkı|Tunç Kazanlar Dönemi|Savaşan Beylikler|Sekiz Sancak Öncesi|Hanedan Dönemi|Kendini Güçlendirme|Yeni Cumhuriyet|Ejder Ağı|Yeşim Kolonisi|Göksel Divan'),
    bina: { merkez: { 1: 'Reis Salonu', 2: 'Beylik Sarayı', 3: 'Kızıl Saray', 4: 'Yasak Saray', 5: 'Yazlık Saray' }, ev: { 2: 'Avlulu Ev', 3: 'Kızıl Sütunlu Ev', 4: 'Avlulu Konak', 5: 'Tuğla Avlu Evi' }, altin: { 3: 'İpek Çarşısı', 4: 'Çay Loncası', 5: 'Gümüş Borsası' }, arastirma: { 3: 'Sınav Salonu', 4: 'İmparatorluk Rasathanesi', 5: 'Yeni Bilimler Okulu' }, kisla: { 3: 'Sancak Ordugâhı', 4: 'Sekiz Sancak Kışlası', 5: 'Yeni Ordu Kışlası' }, komuta: { 3: 'Generaller Köşkü', 4: 'Büyük Konsey', 5: 'Savaş Akademisi' }, savunma: { 1: 'Ahşap Pagoda', 2: 'Sınır Kulesi', 3: 'Nöbet Pagodası', 4: 'Ejder Bataryası' } },
    birlik: { piyade: { 3: ['Mızraklı Muhafız', 'Kılıç ve kalkan'], 4: ['Sancak Tüfekçisi', 'Fitilli tüfek'], 5: ['Yeni Ordu Eri', 'Süngülü tüfek'] }, menzilli: { 3: ['Zincir Arbaletçi', 'Arbalet'], 4: ['Barut Ustası', 'El humbarası'], 5: ['Ejder Nişancısı', 'Yivli tüfek'] }, hizli: { 2: ['Beylik Atlısı', 'Kılıç'], 3: ['Sancak Süvarisi', 'Süvari mızrağı'], 4: ['Saray Süvarisi', 'Çakmaklı tabanca'], 5: ['Yeni Süvari', 'Karabina'] }, agir: { 3: ['Kuşatma Kolu', 'Taş gülle'], 4: ['Ejder Topu', 'Dökme top'], 5: ['Buharlı Zırhlı', 'Seri atışlı top'] } },
    komutan: p('Yu Shan|Lian|General Zhao|Hua Mei|Usta Feng|Madam Lin|Albay Wei|Ada-7|Amiral Long|Nova Yue'),
  },
  rus: {
    ad: 'Rus İmparatorluğu', kisa: 'Rus', renk: '#2c6f45', ikinci: '#2c5f9c', hukumdar: 'Çar Miroslav', altin: 5,
    soz: 'Soğan kubbeler, uçsuz ormanlar ve dayanıklı ordular.', bonus: { malzeme: 0.08, 'hp:piyade': 0.1, insaat: 0.05 }, ozet: ['Malzeme üretimi +%8', 'Piyade: dayanıklılık +%10', 'İnşaat %5 hızlı'],
    donem: p('Tayga Avcıları|Orman Boyları|Nehir Beylikleri|Knezlikler Dönemi|Çarlık Dönemi|İmparatorluk Dönemi|Federasyon Dönemi|Kuzey Ağı|Buz Kolonisi|Kutup Yıldızı Birliği'),
    bina: { merkez: { 1: 'Reis İzbası', 2: 'Ahşap Kremlin', 3: 'Knez Kremlini', 4: 'Çar Kremlini', 5: 'Kışlık Saray' }, ev: { 1: 'Kütük Kulübe', 2: 'İzba', 3: 'Büyük İzba', 4: 'Tüccar Evi', 5: 'Taş Apartman' }, altin: { 3: 'Kürk Pazarı', 4: 'Panayır Yeri', 5: 'Devlet Bankası' }, arastirma: { 3: 'Kronik Yazıhanesi', 4: 'Çarlık Akademisi', 5: 'Bilimler Akademisi' }, kisla: { 3: 'Drujina Salonu', 4: 'Strelets Kışlası', 5: 'Muhafız Kışlası' }, komuta: { 3: 'Boyarlar Meclisi', 4: 'Çar Divanı', 5: 'Kurmay Başkanlığı' }, savunma: { 1: 'Kütük Kule', 2: 'Kütük Kule', 3: 'Kremlin Kulesi', 4: 'Top Burcu' } },
    birlik: { piyade: { 3: ['Drujina Savaşçısı', 'Uzun kılıç'], 4: ['Strelets', 'Fitilli tüfek'], 5: ['Muhafız Piyadesi', 'Süngülü tüfek'] }, menzilli: { 3: ['Orman Arbaletçisi', 'Arbalet'], 4: ['Grenadye', 'El humbarası'], 5: ['Tayga Nişancısı', 'Yivli tüfek'] }, hizli: { 2: ['Nehir Atlısı', 'Kılıç'], 3: ['Knez Süvarisi', 'Süvari mızrağı'], 4: ['Kazak Atlısı', 'Çakmaklı tabanca'], 5: ['Kazak Alayı', 'Karabina'] }, agir: { 3: ['Ağır Mancınık', 'Taş gülle'], 4: ['Çar Topu', 'Dökme top'], 5: ['Zırhlı Lokomotif', 'Seri atışlı top'] } },
    komutan: p('Medved|Zoryana|Voyvoda Radomir|Knyaginya Vesna|Topçu Bogdan|Kontes Irina|Albay Morozov|Ada-7|Amiral Zorin|Nova Polyarna'),
  },
  ispanyol: {
    ad: 'İspanyol İmparatorluğu', kisa: 'İspanyol', renk: '#c4571f', ikinci: '#d9a83a', hukumdar: 'Kraliçe Leonor', altin: 4,
    soz: 'Kalyonlar, kâşifler ve yeni topraklar.', bonus: { yagma: 0.15, toprak: 0.15, 'atk:piyade': 0.06 }, ozet: ['Ganimet +%15', 'Toprak genişletme %15 ucuz', 'Piyade: saldırı +%6'],
    donem: p('Mağara Ressamları|Yarımada Kabileleri|Kıyı Şehirleri|Yeniden Fetih|Keşifler Dönemi|Burbon Dönemi|Yeni Krallık|Güneş Ağı|Yeni Dünya Kolonisi|Güneş Armadası'),
    bina: { merkez: { 1: 'Kabile Salonu', 2: 'Kıyı Kalesi', 3: 'Alkazar', 4: 'Kraliyet Sarayı', 5: 'Hükümet Sarayı' }, ev: { 2: 'Sıvalı Ev', 3: 'Avlulu Ev', 4: 'Hacienda', 5: 'Balkonlu Apartman' }, altin: { 3: 'Liman Pazarı', 4: 'Hint Evi', 5: 'Kraliyet Bankası' }, arastirma: { 3: 'Çeviri Okulu', 4: 'Denizcilik Okulu', 5: 'Bilimler Akademisi' }, kisla: { 3: 'Tarikat Kalesi', 4: 'Tercio Kışlası', 5: 'Alay Kışlası' }, komuta: { 3: 'Kortes', 4: 'Savaş Konseyi', 5: 'Harp Okulu' }, savunma: { 3: 'Çan Kulesi', 4: 'Liman Bataryası' } },
    birlik: { piyade: { 3: ['Tarikat Şövalyesi', 'Uzun kılıç'], 4: ['Tercio Tüfekçisi', 'Fitilli tüfek'], 5: ['Hat Piyadesi', 'Süngülü tüfek'] }, menzilli: { 3: ['Liman Arbaletçisi', 'Arbalet'], 4: ['Kâşif Humbaracı', 'El humbarası'], 5: ['Dağ Avcısı', 'Yivli tüfek'] }, hizli: { 2: ['Yarımada Atlısı', 'Eğri kılıç'], 3: ['Hinete', 'Süvari mızrağı'], 4: ['Fatih Süvari', 'Çakmaklı tabanca'], 5: ['Ejder Süvarisi', 'Karabina'] }, agir: { 3: ['Mancınık', 'Taş gülle'], 4: ['Kalyon Topu', 'Dökme top'], 5: ['Buharlı Zırhlı', 'Seri atışlı top'] } },
    komutan: p('Ibero|Nerea|Kaptan Viriato|Doña Jimena|Don Rodrigo|Doña Isaura|Albay Vega|Ada-7|Amiral Soler|Nova Estrella'),
  },
};
export const EMP_IDS = Object.keys(EMPIRES);
const E = id => EMPIRES[id];

export const buildingNameOf = (type, era, imp) => E(imp)?.bina[type]?.[era] ?? BUILDINGS[type].names[era];
export const unitNameOf = (cls, age, imp) => E(imp)?.birlik[cls]?.[age]?.[0] ?? U0(cls, age);
export const unitWeaponOf = (cls, age, imp) => E(imp)?.birlik[cls]?.[age]?.[1] ?? W0(cls, age);
export const commanderNameOf = (id, imp) => { const i = COMMANDERS.findIndex(c => c.id === id); return E(imp)?.komutan[i] ?? COMMANDERS[i].name; };
export const donemOf = (age, imp) => E(imp)?.donem[age] ?? AGES[age];
/** İmparatorluk üstünlüğü; altın çağda iki katı. */
export const empBonus = (s, key) => (E(s.imp)?.bonus[key] ?? 0) * (E(s.imp)?.altin === s.age ? 2 : 1);
/** Aynı numara hep aynı imparatorluğu verir; `haric` hiç seçilmez. */
export const empireFor = (n, haric) => { const l = EMP_IDS.filter(i => i !== haric); return l[((n % l.length) + l.length) % l.length]; };
