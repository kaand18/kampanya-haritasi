-- Sektör Kampanya Haritası veritabanı. Her ay bir "snapshot" eklenir, eski aylar silinmez.
CREATE TABLE IF NOT EXISTS snapshots (
  ay           TEXT PRIMARY KEY,   -- 'YYYY-MM'
  cekim_tarihi TEXT NOT NULL,      -- verinin bankalardan çekildiği gün
  notu         TEXT,
  eklendi      TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS kampanyalar (
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  ay      TEXT NOT NULL REFERENCES snapshots(ay),
  banka   TEXT NOT NULL,
  baslik  TEXT NOT NULL,
  link    TEXT,
  sektor  TEXT,
  marka   TEXT,
  kademe  TEXT,        -- marka segmenti A/B/C
  kapsam  TEXT,        -- Marka / Sektör geneli / Genel
  kitle   TEXT,        -- Genel kitle / Yeni müşteri / Premium / ...
  odul    TEXT,        -- Taksit / Puan / İndirim/İade / Diğer
  tg      TEXT,        -- '|' ile ayrılmış etiketler (Emekli, Affluent, Troy ...)
  ts INTEGER, og REAL, ogn TEXT, tv REAL, gt REAL, tut REAL, birim TEXT,
  adet REAL, brm REAL, erm REAL, kh REAL, ko REAL, kad INTEGER,
  taksit INTEGER, erteleme INTEGER, odak INTEGER,
  bitis   TEXT
);
CREATE INDEX IF NOT EXISTS ix_k_ay ON kampanyalar(ay);
CREATE INDEX IF NOT EXISTS ix_k_banka ON kampanyalar(ay, banka);
CREATE INDEX IF NOT EXISTS ix_k_marka ON kampanyalar(marka);
