# Sektör Kampanya Haritası

8 bankanın (Ziraat, Garanti, İş Bankası, Yapı Kredi, Akbank, QNB, Vakıfbank, Halkbank) bireysel kredi kartı kampanyalarını sektör ve marka bazında karşılaştıran sayfa.

Canlı sayfa: GitHub Pages (`docs/index.html`).

## Yapı

| Yer | Ne işe yarar |
|---|---|
| `db/kampanya.sqlite` | Veritabanı. Her ay bir "snapshot" eklenir, eski aylar silinmez. |
| `db/schema.sql` | Tablolar: `snapshots` (ay, çekim tarihi), `kampanyalar` (ay başına satırlar). |
| `data/snapshots/` | İlk yükleme için aylık JSON dosyaları (Kasım ve Aralık 2026). |
| `scripts/init_db.py` | `data/snapshots` içeriğini boş veritabanına aktarır. |
| `scripts/add_snapshot.py` | Yeni ayın kampanyalarını veritabanına ekler. |
| `scripts/build_site.py` | Veritabanındaki son ay (ve bir önceki) ile `docs/index.html` üretir. |
| `site/template.html` | Sayfa şablonu (tasarım ve hesaplar). |

## Yeni ay ekleme

```bash
python3 scripts/add_snapshot.py 2027-01 2027-01-03 yeni_ay.json   # ay, çekim tarihi, kampanya dosyası
python3 scripts/build_site.py
git add -A && git commit -m "Ocak 2027 verisi" && git push
```

Aynı ay iki kez eklenemez; günlük çekimde güncellemek için `--replace` kullanılır.

## Yol haritası

1. Veritabanı, site ve yayın (bu depo).
2. Bankalardan aylık çekim betikleri (ayın 1-5'inde günlük) ve inceleme listesi: yeni/değişen kampanyalar onaya düşer, onaylanınca yayınlanır.
3. Daha önce etiketlenmiş marka ve kampanyalar yeniden etiketlenmez; yalnız yenileri etiketlenir.

Kampanya verisi bankaların herkese açık sitelerinden alınmıştır. Etiketler (sektör, marka, kitle) kısmen yapay zekâ çıktısıdır ve elle kontrol edilmiştir.
