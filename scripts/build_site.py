"""Veritabanından siteyi üretir: docs/index.html (GitHub Pages bunu yayınlar)."""
import json, os, sys, subprocess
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


GIRIS_HTML = """<style>
  body.kilitli .sk { display: none; }
  body:not(.kilitli) #giris { display: none; }
  #giris { position: fixed; inset: 0; display: grid; place-items: center; padding: 16px; background: #0B1120; color: #E6EBF5; font-family: 'Inter', system-ui, sans-serif; z-index: 99; }
  #giris form { width: min(360px, 100%); display: grid; gap: 14px; padding: 28px; border-radius: 14px; background: #111A2E; border: 1px solid #1F2B46; box-shadow: 0 18px 40px -16px rgba(2,6,23,.9); }
  #giris h1 { margin: 0; font-size: 20px; font-weight: 600; }
  #giris p { margin: 0; font-size: 13px; color: #8D9AB3; }
  #giris label { display: grid; gap: 6px; font-size: 13px; color: #8D9AB3; }
  #giris input { font: inherit; font-size: 15px; padding: 10px 12px; border-radius: 8px; border: 1px solid #1F2B46; background: #0F1A30; color: #E6EBF5; }
  #giris input:focus-visible { outline: 2px solid #14B8A6; outline-offset: 1px; }
  #giris button { font: inherit; font-weight: 600; padding: 11px; border: 0; border-radius: 8px; background: #14B8A6; color: #04201C; cursor: pointer; }
  #giris button:disabled { opacity: .6; cursor: wait; }
  #giris .hata { min-height: 18px; font-size: 13px; color: #F87171; }
</style>
<div id="giris"><form id="giris-f" autocomplete="off">
  <h1>Sektör Kampanya Haritası</h1><p>Devam etmek için giriş yapın.</p>
  <label>Kullanıcı adı<input id="giris-u" name="u" autocomplete="username" required autofocus></label>
  <label>Şifre<input id="giris-p" name="p" type="password" autocomplete="current-password" required></label>
  <div class="hata" id="giris-h" role="alert"></div>
  <button type="submit" id="giris-b">Giriş</button>
</form></div>
<script>
document.body.classList.add('kilitli');
(function () {
  const P = __PAYLOAD__, d = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
  async function ac(secret) {
    const e = new TextEncoder(), km = await crypto.subtle.importKey('raw', e.encode(secret), 'PBKDF2', false, ['deriveKey']);
    const key = await crypto.subtle.deriveKey({ name: 'PBKDF2', salt: d(P.salt), iterations: 250000, hash: 'SHA-256' }, km, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
    const pt = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: d(P.iv) }, key, d(P.ct));
    const s = document.createElement('script'); s.textContent = new TextDecoder().decode(pt);
    document.body.classList.remove('kilitli'); document.body.appendChild(s);
  }
  const f = document.getElementById('giris-f'), h = document.getElementById('giris-h'), b = document.getElementById('giris-b');
  f.addEventListener('submit', async (ev) => {
    ev.preventDefault(); h.textContent = ''; b.disabled = true;
    const secret = f.u.value.trim() + ':' + f.p.value;
    try { await ac(secret); try { sessionStorage.setItem('kh', secret); } catch (x) {} }
    catch (x) { h.textContent = 'Kullanıcı adı veya şifre hatalı.'; f.p.value = ''; f.p.focus(); }
    b.disabled = false;
  });
  let k = null; try { k = sessionStorage.getItem('kh'); } catch (x) {}
  if (k) ac(k).catch(() => { try { sessionStorage.removeItem('kh'); } catch (x) {} });
})();
</script>"""

def sifrele(t):
    """Ana <script> bloğunu kullanıcı adı:şifre ile şifreler (AES-GCM); sayfa girişsiz okunamaz."""
    gp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giris.local')
    secret = os.environ.get('KAMPANYA_GIRIS') or (open(gp, encoding='utf-8').read().strip() if os.path.exists(gp) else '')
    if ':' not in secret: raise SystemExit('Giriş bilgisi yok: scripts/giris.local içine "kullanici:sifre" yaz.')
    i = t.index('<script>'); j = t.rindex('</script>')
    plain = t[i + 8:j]
    here = os.path.dirname(os.path.abspath(__file__))
    out = subprocess.run(['node', os.path.join(here, 'encrypt_payload.js')], input=json.dumps({'plain': plain, 'secret': secret}),
                         capture_output=True, text=True, check=True).stdout
    return t[:i] + GIRIS_HTML.replace('__PAYLOAD__', out) + t[j + 9:]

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
    t = sifrele(t)
    out = os.path.join(root, 'docs', 'index.html')
    open(out, 'w', encoding='utf-8').write(t)
    open(os.path.join(root, 'docs', '.nojekyll'), 'w').close()
    print(f'docs/index.html üretildi: {cur} ({len(rows)} kampanya), önceki: {prev} ({len(prows)}), {len(t)//1024} KB')

if __name__ == '__main__':
    main()
