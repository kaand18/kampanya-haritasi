# Banka bazında çekim rehberi

Kaynak klasör: `~/Projects/banka-kampanyalari/<banka>/`. Her bankanın çıktısı `<banka>/rows.json` olur; `pipeline/normalize.py` bunları okur
(`SRC` sözlüğü). Genel akış `AYLIK_GUNCELLEME.md` içinde. Bu dosya yalnız **her bankanın nasıl çekildiğini** anlatır.

Ortak kurallar
- Çalıştırmadan önce `rows.json` (ve girdi dosyaları) `_bak<AAGG>` ile yedeklenir, ör. `cp rows.json rows.json_bak1216`.
- Çalışma klasörü her zaman o bankanın klasörüdür (betikler göreli yol kullanır).
- Tarihli betikler (`*_1207.py`) ay-bağımsız değildir: `sed 's/1207/1216/g'` ile yeni tarihe kopyalanır, içindeki "bugün" sabiti de düzeltilir.
- Bankalar bağımsızdır; biri bozulursa diğerleri eski veriyle kalabilir (snapshot'a yalnız yenilenen bankalar alınabilir, bkz. en altta).
- Tüm bankalar bittikten sonra: `cd pipeline && python3 normalize.py && analysis.py && dash_data.py && marka_kademe.py && tarih_kararlari_uygula.py && ozel_grup.py`.
- **Etiket tuzağı:** `marka_kademe.py` etiketi olmayan kampanyayı sessizce atar. Yeni kampanya çıktısında sektör verisinde yoksa
  `~/.claude/skills/kampanya-marka-sektor/labels_<ay>.json` dosyasına eklenir (banka, baslik, marka_kampanyasi, marka, sektor, kitle, kaynak).
  Eksikleri bulmak için: `dashboard/data.json` satırlarında `(b, ad)` anahtarı etiket dosyasında olmayanlar.

## Ziraat (Bankkart) — bankkart.com.tr
Klasör `ziraat/`. Sıra: `crawl_<T>.py` → `detail_<T>.py` → `build_<T>.py` → `full_<T>.py` → `unify_<T>.py` → `rows_unified.json`.
- crawl: `api/Campaigns/GetMoreShow?indexNo=<sayfa>&CategoryId=<1..120>&arsiv=<""|true>&type=Bireysel`, çıktı `bk/all_<T>.json`.
- detail: her kampanyanın sayfasından dönem/sektör/koşul; `bk/detail_<T>.json` (~189 boş koşul normaldir, eski durum).
- build: `bk/rows_<T>.json` + xlsx; full: tam koşul metni `bk/full_<T>.json`; unify: `rows_unified.json` (normalize'ın okuduğu dosya).
- Yeni tarih için 5 betiğin hepsi `sed 's/1207/<T>/g'` ile kopyalanır. Süre ~3 dk.

## Akbank (Axess) — axess.com.tr
Klasör `akbank/`. Sıra: `list_axess.py` → `detail.py` → `build.py` → `rows.json`. Betikler tarihsizdir, doğrudan çalışır.
- list_axess: `ajax/kampanya-ajax.aspx` ile tüm/biten/kategori listeleri (`axess_lists.json`).
- detail: tüm kampanya sayfaları + ticari liste (`detail_raw.json`). build: tarihleri metinden çıkarır, `rows.json`.
- `crawl_ek.py` (akbank.com Ajax.aspx/GetCampaigns) ek kaynaktır, normalde çalıştırılmaz.
- build.py içinde `2026-12-01` arşiv eşiği sabittir; ay dönünce güncellenmeli.

## Vakıfbank — iki kaynak
Klasör `vakifbank/`.
1. **vakifkart.com.tr** (asıl, `normalize.py` doğrudan `vk/pages/*.gz` okur): `vk_crawl.py` liste ve detayları `vk/pages/` önbelleğine yazar;
   var olan önbellek **yeniden çekilmez**. Yenilemek için önce `vk/pages/L_Aktif_*.gz` ve `L_Arşiv_1..8.gz` silinir (yedek `vk/pages_bak<T>`),
   sonra `vk_crawl.py`, sonra `vk_active_detail.py` (aktiflerin detayını tazeler).
2. **vakifbank.com.tr** (`rows.json`): `crawl.py` (`plugins/GetCampaigns`, `raw.json`) → `detail.py` (`detail.json`) → `build.py` (`rows.json`).
- Tuzak: normalize.py Vakıf "En Çok Ziyaret" ayrıştırması kırılgandır (bkz. proje notları); sonuçta `vakif_eski_cakisan_atilan` sayısına bakılır.

## Garanti (Bonus) — bonus.com.tr
Klasör `garanti/`. Liste HTML'i elle çekilir: `curl -A Mozilla/5.0 https://www.bonus.com.tr/kampanyalar -o b_<T>.html`.
Sıra: `detail_<T>.py` (b_<T>.html'deki linkler + Paracard sayfası → `detail_raw_<T>.json`) → `build_<T>.py` (`rows_<T>.json`) → `cp rows_<T>.json rows.json`.
- Tarihli betikler `sed 's/1207/<T>/g; s/2026,12,7/<yıl,ay,gün>/g'` ile kopyalanır (build'de `TODAY` sabiti var).
- `crawl_garanti.py` (garantibbva.com.tr ana site arşivi) kullanılmaz; çoğu kredi/müşteri edinme kampanyasıdır.

## Halkbank (Paraf) — paraf.com.tr
Klasör `halkbank/`. Sıra: `list_crawl.py` (aktif/geçmiş liste) → `detail.py` (`details.json`) → `build.py` (`rows.json`).
- Liste uç noktası (sitenin JS'inden çözüldü): `/content/parafcard/tr/kampanyalar/_jcr_content/root/responsivegrid/filter.filtercampaigns.all.json`
  (aktif) ve `...filtercampaigns.all.pastcampaign.json` (geçmiş). `X-Requested-With: XMLHttpRequest` ve Referer başlığı gerekir.
- 16 Aralık 2026: 195 aktif, 1.198 geçmiş.

## İş Bankası (Maximum) — maximum.com.tr
Klasör `isbankasi/`. Sıra: `crawl.py` (`lists.json` + `pages/*.html`) → `build.py` (`rows.json`).
- `pages/` önbelleği URL'nin md5'iyle tutulur ve **yeniden çekilmez**; yenilemek için `mv pages pages_bak<T>; mkdir pages`.

## QNB — qnbcard.com.tr / qnb.com.tr
Klasör `qnb/`. Sıra: `crawl.py` (qnbcard `api/Campaigns`, sektör kırılımlı, `all.json`) → `crawl_ek.py` (qnb.com.tr ek kampanyalar, `all_ek.json`)
→ `build.py` (`rows.json`) → `build_ek.py` (`rows_ek.json`).

## Yapı Kredi (World) — worldcard.com.tr / yapikredi.com.tr
Klasör `yapikredi/`. Liste HTML'i elle: `curl -A Mozilla/5.0 https://www.worldcard.com.tr/kampanyalar -o k.html` (sektör id/key'leri buradan okunur).
Sıra: `crawl.py` (`api/campaigns`, `list_raw.json`) → `detail.py` (`details.json`, BeautifulSoup gerekir) → `yk.py` (yapikredi.com.tr/kampanyalar/detay, `yk_site.json`) → `build.py` (`rows.json`).

## Snapshot'a yalnız bazı bankaları almak
Bir banka çekilmediyse eski snapshot satırları korunur: eski `sektor_kampanya.json` içinden o bankaların satırları + yeni çıktıdaki yenilenen bankaların satırları
birleştirilip `scripts/add_snapshot.py <ay> <tarih> <birleşik.json> --replace` ile yazılır. `data/snapshots/meta.json` notuna hangi bankanın hangi tarihli olduğu yazılır.
