import { fileURLToPath } from 'node:url';
import { createApp } from './app.js';

const env = process.env;
const port = Number(env.PORT ?? 3000);
const hiz = Number(env.OYUN_HIZI ?? 1);
if (!(hiz > 0)) throw new Error('OYUN_HIZI sıfırdan büyük bir sayı olmalı.');
const { server } = createApp({
  dbPath: env.VERITABANI ?? fileURLToPath(new URL('../veri/oyun.db', import.meta.url)),
  hiz, proxy: env.PROXY === '1', secure: env.HTTPS === '1',
});
server.listen(port, () => console.log(`Çağlar oyunu hazır: http://localhost:${port} (hız ${hiz}x)`));
const stop = () => { server.close(() => process.exit(0)); server.closeAllConnections(); };
process.on('SIGINT', stop);
process.on('SIGTERM', stop);
