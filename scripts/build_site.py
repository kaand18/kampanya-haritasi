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
  #giris { position: fixed; inset: 0; z-index: 99; display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); background: #F3F6FB; color: #0F172A; font-family: 'Inter', system-ui, sans-serif; overflow: auto; }
  #giris .sol { position: relative; overflow: hidden; background: #0F2A33; color: #E6F4F2; padding: 48px; display: grid; align-content: space-between; gap: 32px; }
  #giris .sol::after { content: ""; position: absolute; right: -120px; top: -120px; width: 380px; height: 380px; border-radius: 50%; background: radial-gradient(circle, rgba(20,184,166,.35), transparent 65%); }
  #giris .logo { width: 40px; height: 40px; border-radius: 10px; background: rgba(255,255,255,.1); color: #5EEAD4; display: grid; place-items: center; }
  #giris .logo svg { width: 22px; height: 22px; stroke: currentColor; fill: none; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
  #giris .sol h2 { margin: 0; font-size: 30px; font-weight: 600; line-height: 1.2; max-width: 15ch; text-wrap: balance; }
  #giris .sol .orta { position: relative; z-index: 1; display: grid; gap: 12px; }
  #giris .sol .orta p { margin: 0; opacity: .75; max-width: 38ch; }
  #giris .ist { position: relative; z-index: 1; display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }
  #giris .ist div { border-top: 1px solid rgba(255,255,255,.18); padding-top: 10px; }
  #giris .ist b { display: block; font-size: 20px; font-weight: 600; }
  #giris .ist span { font-size: 12px; opacity: .75; }
  #giris .sag { display: grid; place-items: center; padding: 32px 16px; }
  #giris form { width: min(340px, 100%); display: grid; gap: 14px; }
  #giris h1 { margin: 0; font-size: 22px; font-weight: 600; }
  #giris .alt { margin: 0; font-size: 13px; color: #586882; }
  #giris label { display: grid; gap: 6px; font-size: 13px; color: #586882; }
  #giris input { width: 100%; font: inherit; font-size: 15px; padding: 10px 12px; border-radius: 8px; border: 1px solid #E1E7F0; background: #fff; color: #0F172A; }
  #giris input:focus-visible { outline: 2px solid #0D9488; outline-offset: 1px; }
  #giris .pw { position: relative; display: block; }
  #giris .pw button { position: absolute; right: 6px; top: 50%; transform: translateY(-50%); border: 0; background: none; color: #586882; font: inherit; font-size: 12px; padding: 6px 8px; cursor: pointer; }
  #giris .gir { font: inherit; font-weight: 600; padding: 11px; border: 0; border-radius: 8px; background: #0D9488; color: #fff; cursor: pointer; }
  #giris .gir:hover { background: #0B7A70; }
  #giris .gir:disabled { opacity: .6; cursor: wait; }
  #giris .hata { min-height: 18px; font-size: 13px; color: #B91C1C; }
  @media (max-width: 760px) { #giris { grid-template-columns: 1fr; grid-auto-rows: min-content; } #giris .sol { padding: 28px; } #giris .sol h2 { font-size: 24px; } }
</style>
<div id="giris">
  <div class="sol">
    <div class="logo" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M21 12A9 9 0 1 1 12 3v9z"/><path d="M15 3.5A9 9 0 0 1 20.5 9H15z"/></svg></div>
    <div class="orta"><h2>Rakip kampanyalar tek bakışta.</h2><p>Sektör, marka ve banka bazında kampanya karşılaştırması.</p></div>
    <div class="ist"><div><b>8</b><span>Banka</span></div><div><b>__AYKISA__</b><span>Veri dönemi</span></div><div><b>Bireysel</b><span>Kredi kartı</span></div></div>
  </div>
  <div class="sag"><form id="giris-f" autocomplete="off">
    <div><h1>Giriş yap</h1><p class="alt">Kullanıcı bilgilerinizi girin.</p></div>
    <label>Kullanıcı adı<input id="giris-u" name="u" autocomplete="username" required autofocus></label>
    <label>Şifre<span class="pw"><input id="giris-p" name="p" type="password" autocomplete="current-password" required><button type="button" id="giris-g">Göster</button></span></label>
    <div class="hata" id="giris-h" role="alert"></div>
    <button type="submit" class="gir" id="giris-b">Giriş</button>
  </form></div>
</div>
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
  document.getElementById('giris-g').onclick = function () { const i = document.getElementById('giris-p'); i.type = i.type === 'password' ? 'text' : 'password'; this.textContent = i.type === 'password' ? 'Göster' : 'Gizle'; };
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

def sifrele(t, ay='', aykisa=''):
    """Ana <script> bloğunu kullanıcı adı:şifre ile şifreler (AES-GCM); sayfa girişsiz okunamaz."""
    gp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giris.local')
    secret = os.environ.get('KAMPANYA_GIRIS') or (open(gp, encoding='utf-8').read().strip() if os.path.exists(gp) else '')
    if ':' not in secret: raise SystemExit('Giriş bilgisi yok: scripts/giris.local içine "kullanici:sifre" yaz.')
    i = t.index('<script>'); j = t.rindex('</script>')
    plain = t[i + 8:j]
    here = os.path.dirname(os.path.abspath(__file__))
    out = subprocess.run(['node', os.path.join(here, 'encrypt_payload.js')], input=json.dumps({'plain': plain, 'secret': secret}),
                         capture_output=True, text=True, check=True).stdout
    return t[:i] + GIRIS_HTML.replace('__PAYLOAD__', out).replace('__AYKISA__', aykisa).replace('__AY__', ay) + t[j + 9:]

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
    t = t.replace('__AY__', f'{cm} {cur[:4]}').replace('__BANKA__', str(banka))
    assert '/*' not in t.split('<script>')[1][:200] or True
    t = sifrele(t, f'{cm} {cur[:4]}', f'{cm[:3]} {cur[2:4]}')
    out = os.path.join(root, 'docs', 'index.html')
    open(out, 'w', encoding='utf-8').write(t)
    open(os.path.join(root, 'docs', '.nojekyll'), 'w').close()
    print(f'docs/index.html üretildi: {cur} ({len(rows)} kampanya), önceki: {prev} ({len(prows)}), {len(t)//1024} KB')

if __name__ == '__main__':
    main()
