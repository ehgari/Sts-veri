# 2/1 ve 1/2 (ayrıca 0/0, İY 0.5 Alt) ürünlerini güçlendir
**Karar (kullanıcı):** "taban üstü değil" diye ELEME; zayıf ama üretilir, "zayıf" işaretli.
**Kod:** scripts/donusum_uretec.js + donusum.yml, scripts/kp/zayif_*, kesif.py (KESIF_ZAYIF), ozellik_uretec.js (ONLY_WEAK), zayif.yml, scripts/geriye_test.js.
**Durum (90 gün, sızıntısız):** 2/1 taban %3,4 → ürünler %4,5-12,5 (n 24-44); 1/2 taban %2,3 → %3,6-5,1. Veri: 2/1 = 1012, 1/2 = 826 maç.
**Yapılacak:** gerçekleşen tüm 2/1 ve 1/2 maçlarının ortak özelliklerini çıkar, ileri testte ölç; sonucu docs/TUR_KAPSAM.md'ye yaz.

## Kurallar (hepsi için)
- Sadece kullanıcı "yap" deyince çalış. Kısa sade Türkçe. Bahis oranı yok; API-Football'a dokunma.
- Sadece bu dosyayı oku; DEVIR.md'nin tamamını okuma. İş bitince dur.
- Kod öncesi çakışma kontrolü: `grep -o 'function [A-Za-z0-9_]*' index.html | sort | uniq -d`. Uygulama değişince sw.js önbellek adını artır.
- Test: yerelde headless (scripts/headless.js) + gerçek veri (`git show origin/data:sts-data.json`). PR main'e; assignee ehgari; birleştirmeyi dene.
