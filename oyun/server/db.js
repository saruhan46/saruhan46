import { DatabaseSync } from 'node:sqlite';
import { mkdirSync } from 'node:fs';
import { dirname } from 'node:path';

export function openDb(path) {
  if (path !== ':memory:') mkdirSync(dirname(path), { recursive: true });
  const db = new DatabaseSync(path);
  db.exec(`
    PRAGMA journal_mode = WAL;
    PRAGMA foreign_keys = ON;
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY, name TEXT NOT NULL, name_key TEXT NOT NULL UNIQUE,
      pw TEXT NOT NULL, created INTEGER NOT NULL, x INTEGER NOT NULL, y INTEGER NOT NULL, state TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS sessions (
      hash TEXT PRIMARY KEY, user INTEGER NOT NULL REFERENCES users(id), expires INTEGER NOT NULL
    );
    CREATE TABLE IF NOT EXISTS reports (
      id INTEGER PRIMARY KEY, user INTEGER NOT NULL REFERENCES users(id),
      at INTEGER NOT NULL, seen INTEGER NOT NULL DEFAULT 0, data TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS odemeler (
      islem TEXT PRIMARY KEY, user INTEGER NOT NULL REFERENCES users(id),
      paket TEXT NOT NULL, elmas INTEGER NOT NULL, at INTEGER NOT NULL
    );
    CREATE INDEX IF NOT EXISTS reports_user ON reports(user, id);
  `);
  // Eski veritabanına sonradan eklenen sütunlar.
  const sutun = new Set(db.prepare('PRAGMA table_info(users)').all().map(c => c.name));
  if (!sutun.has('google')) db.exec('ALTER TABLE users ADD COLUMN google TEXT');
  if (!sutun.has('adsiz')) db.exec('ALTER TABLE users ADD COLUMN adsiz INTEGER NOT NULL DEFAULT 0');
  db.exec('CREATE UNIQUE INDEX IF NOT EXISTS users_google ON users(google) WHERE google IS NOT NULL');
  return db;
}

export function tx(db, fn) {
  db.exec('BEGIN IMMEDIATE');
  try { const r = fn(); db.exec('COMMIT'); return r; }
  catch (e) { db.exec('ROLLBACK'); throw e; }
}
