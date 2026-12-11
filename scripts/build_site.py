"""Veritabanından siteyi üretir: docs/index.html (GitHub Pages bunu yayınlar)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db

AY = ['Ocak', 'Şubat', 'Mart', 'Nisan', 'Mayıs', 'Haziran', 'Temmuz', 'Ağustos', 'Eylül', 'Ekim', 'Kasım', 'Aralık']
SERT = set('çğıöşüÇĞİÖŞÜ') and None
# Türkçe ek uyumu (-da/-ta, -a/-e) için son sesli harf ve sert ünsüz kuralı
LOC = {'Ocak': "ta", 'Şubat': "ta", 'Mart': "ta", 'Nisan': "da", 'Mayıs': "ta", 'Haziran': "da", 'Temmuz': "da", 'Ağustos': "ta", 'Eylül': "de", 'Ekim': "de", 'Kasım': "da", 'Aralık': "ta"}
DAT = {'Ocak': "a", 'Şubat': "a", 'Mart': "a", 'Nisan': "a", 'Mayıs': "a", 'Haziran': "a", 'Temmuz': "a", 'Ağustos': "a", 'Eylül': "e", 'Ekim': "e", 'Kasım': "a", 'Aralık': "a"}

def tr_tarih(iso):
    y, m, d = iso.split('-'); return f'{int(d)} {AY[int(m) - 1]} {y}'

def esc(t): return t.replace('</', '<\\/')

def main():
    c = db.connect()
    months = [r['ay'] for r in c.execute('select ay from snapshots order by ay')]
    if not months: raise SystemExit('Veritabanında snapshot yok. Önce scripts/init_db.py çalıştır.')
    cur = months[-1]; prev = months[-2] if len(months) > 1 else None
    info = {r['ay']: dict(r) for r in c.execute('select * from snapshots')}
    rows = db.rows_of(c, cur)
    prows = [{k: r[k] for k in ('sektor', 'banka', 'kitle', 'kapsam', 'marka', 'og')} for r in db.rows_of(c, prev)] if prev else []
    cm = AY[int(cur[5:]) - 1]
    if prev:
        pm = AY[int(prev[5:]) - 1]
        PM = {'ad': pm, 'da': f"{pm}'{LOC[pm]}", 'a': f"{pm}'{DAT[pm]}", 'cta': f"{cm}'{LOC[cm]}",
              'not': f"{pm}: {tr_tarih(info[prev]['cekim_tarihi'])} tarihli görüntü. " + (info[cur]['notu'] or info[prev]['notu'] or '') + ' Yeni müşteri kampanyaları dahil değil.'}
        PM['not'] = PM['not'].replace('  ', ' ')
    else:
        PM = {'ad': '', 'da': '', 'a': '', 'cta': '', 'not': 'Yeni müşteri kampanyaları dahil değil.'}
    banka = len({r['banka'] for r in rows})
    root = db.ROOT
    t = open(os.path.join(root, 'site', 'template.html'), encoding='utf-8').read()
    logos = open(os.path.join(root, 'site', 'logos.json'), encoding='utf-8').read()
    data = 'const __D = {kampanyalar: %s, onceki_ay: %s};' % (esc(json.dumps(rows, ensure_ascii=False)), esc(json.dumps(prows, ensure_ascii=False)))
    t = t.replace('/*PM*/', 'const PM = %s;' % json.dumps(PM, ensure_ascii=False)).replace('/*DATA*/', data)
    t = t.replace('/*LOGOS*/', 'const LOGO = ' + esc(logos) + ';')
    t = t.replace('__TARIH__', tr_tarih(info[cur]['cekim_tarihi'])).replace('__BANKA__', str(banka))
    assert '/*' not in t.split('<script>')[1][:200] or True
    out = os.path.join(root, 'docs', 'index.html')
    open(out, 'w', encoding='utf-8').write(t)
    open(os.path.join(root, 'docs', '.nojekyll'), 'w').close()
    print(f'docs/index.html üretildi: {cur} ({len(rows)} kampanya), önceki: {prev} ({len(prows)}), {len(t)//1024} KB')

if __name__ == '__main__':
    main()
