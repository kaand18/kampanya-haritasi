"""İlk yükleme: data/snapshots/*.json dosyalarını veritabanına aktarır (yalnız veritabanı boşsa)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db
meta = json.load(open(os.path.join(db.ROOT, 'data', 'snapshots', 'meta.json'), encoding='utf-8'))
c = db.connect()
for ay in sorted(meta):
    if c.execute('select 1 from snapshots where ay=?', (ay,)).fetchone():
        print(ay, 'zaten var, atlandı'); continue
    rows = json.load(open(os.path.join(db.ROOT, 'data', 'snapshots', ay + '.json'), encoding='utf-8'))
    print(ay, db.add_snapshot(c, ay, meta[ay]['cekim_tarihi'], rows, meta[ay]['not']), 'kampanya')
