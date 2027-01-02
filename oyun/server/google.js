// Google ile giriş (OpenID Connect, yetki kodu + PKCE). Yalnızca hesabın değişmez numarası (sub) saklanır; e-posta istenmez.
import { createHash, randomBytes, timingSafeEqual } from 'node:crypto';

const YETKI = 'https://accounts.google.com/o/oauth2/v2/auth', KOD = 'https://oauth2.googleapis.com/token';
const SURE = 10 * 60e3, TEK_SURE = 60e3, EN_COK = 5000;
const rast = () => randomBytes(32).toString('base64url'), ozet = v => createHash('sha256').update(v).digest('base64url');
const esit = (a, b) => { const x = Buffer.from(a), y = Buffer.from(b); return x.length === y.length && timingSafeEqual(x, y); };

/** ayar: id, sir, adres (oyunun dış adresi). istek: testte değiştirilebilen fetch. */
export function googleGiris({ id, sir, adres, istek = fetch }) {
  const bekleyen = new Map(), kodlar = new Map(), donus = `${adres.replace(/\/$/, '')}/api/google/donus`;
  const temizle = (m, now) => { for (const [k, v] of m) if (v.son < now) m.delete(k); if (m.size > EN_COK) m.delete(m.keys().next().value); };
  return {
    /** Girişi başlatır. bag: yalnızca başlatan tarayıcıda duran çerez; başkasının girişini kimse tamamlayamaz. */
    basla(uygulama) {
      const now = Date.now(), durum = rast(), bag = rast(), dogrula = rast(), tek = rast();
      temizle(bekleyen, now); bekleyen.set(durum, { bag: ozet(bag), dogrula, tek, uygulama: !!uygulama, son: now + SURE });
      const q = new URLSearchParams({ client_id: id, redirect_uri: donus, response_type: 'code', scope: 'openid', state: durum, nonce: tek, code_challenge: ozet(dogrula), code_challenge_method: 'S256', prompt: 'select_account' });
      return { bag, url: `${YETKI}?${q}` };
    },
    /** Google'dan dönüş: { sub } ya da uygulama için { kod }. Geçersizse null. */
    async don({ state, code }, bag) {
      const now = Date.now(), b = bekleyen.get(state); bekleyen.delete(state);
      if (!b || b.son < now || !code || (!b.uygulama && !(bag && esit(ozet(bag), b.bag)))) return null;
      const r = await istek(KOD, { method: 'POST', headers: { 'content-type': 'application/x-www-form-urlencoded' }, signal: AbortSignal.timeout(10e3), body: new URLSearchParams({ grant_type: 'authorization_code', code, client_id: id, client_secret: sir, redirect_uri: donus, code_verifier: b.dogrula }) });
      if (!r.ok) return null;
      // Belirteç doğrudan Google'dan TLS ile geldi; imza yerine alıcı, süre ve tek kullanımlık değer denetlenir.
      let t; try { t = JSON.parse(Buffer.from((await r.json()).id_token.split('.')[1], 'base64url')); } catch { return null; }
      if (!['https://accounts.google.com', 'accounts.google.com'].includes(t.iss) || t.aud !== id || !(t.exp * 1000 > now) || t.nonce !== b.tek || typeof t.sub !== 'string' || !t.sub) return null;
      if (!b.uygulama) return { sub: t.sub };
      const kod = rast(); temizle(kodlar, now); kodlar.set(kod, { sub: t.sub, bag: b.bag, son: now + TEK_SURE });
      return { kod };
    },
    /** Uygulama, tarayıcıdan aldığı tek kullanımlık kodu kendi çereziyle bozdurur. */
    kod(kod, bag) { const k = kodlar.get(kod); kodlar.delete(kod); return k && k.son > Date.now() && bag && esit(ozet(bag), k.bag) ? k.sub : null; },
  };
}
