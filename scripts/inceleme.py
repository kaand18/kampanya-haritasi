"""Bir ayın verisini önceki aylarla kıyaslayıp "emin olmadıklarım" listesini üretir.
Kullanım: python3 scripts/inceleme.py 2026-12   (ay veritabanında olmalı)"""
import os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db
ay = sys.argv[1] if len(sys.argv) > 1 else None
c = db.connect()
ms = [r[0] for r in c.execute('select ay from snapshots order by ay')]
ay = ay or ms[-1]
onceki = [m for m in ms if m < ay]
cur = db.rows_of(c, ay)
def bos(x): return x in (None, '')
out = []
def blok(baslik, satirlar, ek=''):
    out.append(f'\n## {baslik} ({len(satirlar)})' + (f'\n{ek}' if ek else ''))
    for s in satirlar[:60]: out.append('- ' + s)
    if len(satirlar) > 60: out.append(f'- ... +{len(satirlar) - 60} satır daha')
f = lambda r: f"{r['banka']}: {r['baslik']} [{r['sektor']}]"
sayim = collections.Counter(r['banka'] for r in cur)
out.append(f'# {ay} inceleme listesi\n\nToplam {len(cur)} kampanya. ' + ', '.join(f'{b} {n}' for b, n in sorted(sayim.items())))
if onceki:
    p = db.rows_of(c, onceki[-1]); ps = collections.Counter(r['banka'] for r in p)
    out.append(f'\nÖnceki ay ({onceki[-1]}) ile banka farkı: ' + ', '.join(f"{b} {sayim[b] - ps.get(b, 0):+d}" for b in sorted(sayim)))
    bilinen = {(r['marka'] or '') for m in onceki for r in db.rows_of(c, m)}
    yeni = sorted({r['marka'] for r in cur if r['marka'] and r['marka'] not in bilinen})
    blok('Daha önce hiç görülmemiş markalar (marka adı, sektör ve segment kontrol edilmeli)', [f"{m} ({', '.join(sorted({r['sektor'] for r in cur if r['marka'] == m}))})" for m in yeni])
    bk = {(r['banka'], r['baslik']) for m in onceki for r in db.rows_of(c, m)}
    yk = [r for r in cur if (r['banka'], r['baslik']) not in bk]
    blok('Yeni kampanya başlıkları (önceki aylarda yok)', [f(r) for r in yk])
blok('Segmenti (A/B/C) boş marka', [f"{m}" for m in sorted({r['marka'] for r in cur if r['marka'] and bos(r['kademe'])})])
blok('Bitiş tarihi olmayan', [f(r) for r in cur if bos(r['bitis'])])
blok('Birim getiri %100 ve üstü (hesap hatası olabilir)', [f"{f(r)} → %{r['og']}" for r in cur if r['og'] and r['og'] >= 100])
blok('Sektörü "Genel / Çok Sektörlü" olan marka kampanyaları (sektör atanmamış olabilir)', [f(r) for r in cur if r['kapsam'] == 'Marka' and r['sektor'] == 'Genel / Çok Sektörlü'])
blok('Başlığı çok kısa ya da boş', [f(r) for r in cur if len((r['baslik'] or '').strip()) < 8])
print('\n'.join(out))
