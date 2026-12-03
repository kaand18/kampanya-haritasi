"""Yeni ay ekler.  Kullanım: python3 scripts/add_snapshot.py 2027-01 2027-01-03 kampanyalar.json [--replace]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db
a = [x for x in sys.argv[1:] if not x.startswith('--')]
if len(a) != 3:
    raise SystemExit(__doc__)
ay, cekim, dosya = a
rows = json.load(open(dosya, encoding='utf-8'))
c = db.connect()
print(ay, db.add_snapshot(c, ay, cekim, rows, replace='--replace' in sys.argv), 'kampanya eklendi')
