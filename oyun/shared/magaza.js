// Elmas paketleri. Fiyat, ödeme sağlayıcısının sayfasında gösterilir; oyun fiyat uydurmaz.
export const PAKETLER = [{ id: 'e100', elmas: 100 }, { id: 'e280', elmas: 280 }, { id: 'e650', elmas: 650 }, { id: 'e1500', elmas: 1500 }];
export const paketOf = id => PAKETLER.find(p => p.id === id);
