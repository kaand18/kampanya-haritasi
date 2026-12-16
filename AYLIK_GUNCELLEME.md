# Aylık güncelleme (ay başında sohbetten tetiklenir)

Kullanıcı Claude Code sohbetinde "X ayı verilerini çek" der. Akış:

1. **Çekim.** Çalışma klasörü `~/Projects/banka-kampanyalari`. Her bankanın klasöründeki en güncel
   `crawl*.py` → `detail*.py` → `build*.py` betikleri çalıştırılır (ör. `ziraat/crawl_1202.py`).
   Betikler ay-bağımsız değil; yeni ay için en güncel kopyası alınıp tarih/yol düzeltilir.
   Vakıfbank (Vakıfkart sitesi) ve Akbank en kırılgan olanlar; site açılmıyorsa atla, kullanıcıya söyle.
2. **Normalleştirme ve etiket.** `pipeline/`: `normalize.py` → `analysis.py` → `dash_data.py` → `marka_kademe.py`
   → `tarih_kararlari_uygula.py` → `ozel_grup.py`. Sonuç: `dashboard/sektor_kampanya.json`.
   Daha önce etiketlenmiş marka/kampanya yeniden etiketlenmez; yalnız yeniler etiketlenir (skill: `kampanya-marka-sektor`).
3. **Veritabanına ekle (henüz yayınlama).**
   `python3 scripts/add_snapshot.py YYYY-MM YYYY-MM-DD ../banka-kampanyalari/dashboard/sektor_kampanya.json`
   Gün içinde tekrar çekilirse `--replace`.
4. **İnceleme listesi.** `python3 scripts/inceleme.py YYYY-MM` çıktısı kullanıcıya gösterilir:
   yeni markalar, segmenti boş markalar, bitişi olmayanlar, %100 üstü getiri, sektörü atanmamış marka kampanyaları.
   Kullanıcı düzeltmeleri söyler; düzeltmeler pipeline dosyalarına (`kayit_duzeltmeleri.json` vb.) işlenip adım 2-3 tekrarlanır.
5. **Yayın (kullanıcı onayından sonra).** `data/snapshots/YYYY-MM.json` olarak kaydet (`meta.json`'a çekim tarihi ekle),
   `python3 scripts/build_site.py`, sonra `git add -A && git commit && git push`. Site GitHub Pages'ten birkaç dakikada güncellenir.

Kural: kullanıcı onaylamadan push yapılmaz.

## Çekim rehberi ve giriş ekranı
- Her bankanın nasıl çekildiği: `BANKA_CEKIM_REHBERI.md`.
- Site giriş ekranlıdır: `build_site.py` ana script bloğunu `kullanici:sifre` ile AES-GCM şifreler (`scripts/encrypt_payload.js`, Node gerekir).
  Giriş bilgisi `scripts/giris.local` dosyasındadır (git'e girmez) ya da `KAMPANYA_GIRIS` ortam değişkeniyle verilir. Dosya yoksa derleme durur.
