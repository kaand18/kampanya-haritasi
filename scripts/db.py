"""Veritabanı yardımcıları: bağlantı, snapshot ekleme/okuma."""
import json, os, sqlite3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'db', 'kampanya.sqlite')
COLS = ['banka', 'baslik', 'link', 'sektor', 'marka', 'kademe', 'kapsam', 'kitle', 'odul', 'tg', 'ts', 'og', 'ogn', 'tv', 'gt', 'tut', 'birim',
        'adet', 'brm', 'erm', 'kh', 'ko', 'kad', 'taksit', 'erteleme', 'odak', 'bitis']

def connect():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.executescript(open(os.path.join(ROOT, 'db', 'schema.sql'), encoding='utf-8').read())
    return c

def add_snapshot(c, ay, cekim, rows, notu='', replace=False):
    """Bir ayın kampanyalarını ekler. Aynı ay zaten varsa replace=True olmadan hata verir (geçmiş yanlışlıkla ezilmesin)."""
    if c.execute('select 1 from snapshots where ay=?', (ay,)).fetchone():
        if not replace:
            raise SystemExit(f'{ay} zaten var. Üzerine yazmak için --replace ver.')
        c.execute('delete from kampanyalar where ay=?', (ay,)); c.execute('delete from snapshots where ay=?', (ay,))
    c.execute('insert into snapshots(ay,cekim_tarihi,notu) values(?,?,?)', (ay, cekim, notu))
    q = 'insert into kampanyalar(ay,%s) values(?,%s)' % (','.join(COLS), ','.join('?' * len(COLS)))
    for r in rows:
        v = []
        for k in COLS:
            x = r.get(k)
            if isinstance(x, bool): x = int(x)
            if isinstance(x, list): x = '|'.join(map(str, x))
            v.append(x)
        c.execute(q, [ay] + v)
    c.commit()
    return len(rows)

def rows_of(c, ay):
    out = []
    for r in c.execute('select * from kampanyalar where ay=? order by id', (ay,)):
        d = {k: r[k] for k in COLS}
        for b in ('taksit', 'erteleme', 'odak', 'kad'):
            d[b] = bool(d[b]) if d[b] is not None else False
        d['tg'] = d['tg'] or ''
        out.append(d)
    return out
