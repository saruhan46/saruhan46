import { fileURLToPath } from 'node:url';
import { createApp } from './app.js';

const env = process.env;
const port = Number(env.PORT ?? 3000);
const hiz = Number(env.OYUN_HIZI ?? 1);
if (!(hiz > 0)) throw new Error('OYUN_HIZI sıfırdan büyük bir sayı olmalı.');
const hepsi = (...a) => { const v = a.map(k => env[k]); if (v.some(Boolean) && !v.every(Boolean)) throw new Error(`${a.join(', ')} birlikte verilmeli.`); return v.every(Boolean) && v; };
const g = hepsi('GOOGLE_ID', 'GOOGLE_SIR', 'ADRES'), o = hepsi('ODEME_SAYFASI', 'ODEME_ANAHTARI');
const deneme = env.DENEME === '1';
const { server } = createApp({
  dbPath: env.VERITABANI ?? fileURLToPath(new URL('../veri/oyun.db', import.meta.url)),
  hiz, proxy: env.PROXY === '1', secure: env.HTTPS === '1', deneme,
  google: g ? { id: g[0], sir: g[1], adres: g[2] } : null, odeme: o ? { sayfa: o[0], anahtar: o[1] } : null,
});
server.listen(port, env.DINLE, () => console.log(`Çağlar oyunu hazır: http://localhost:${port} (hız ${hiz}x${deneme ? ', geliştirici denemesi' : ''})`));
const stop = () => { server.close(() => process.exit(0)); server.closeAllConnections(); };
process.on('SIGINT', stop);
process.on('SIGTERM', stop);
