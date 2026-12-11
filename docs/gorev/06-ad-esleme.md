# Takım adı eşleme + kadın/erkek ayrımı
**Amaç:** ESPN/API/football-data adları aynı takıma bağlansın; kadın ligi erkek takımla karışmasın.
**İlgili kod:** scripts/isim_esle.py (PAIRS, unify, tag_women), build_data.py (finalize), extra_sources.py (key, Pool, merge), index.html (teamKey, buildAutoAlias, dedupeMatches, sameMatch), docs/ISIM-ESLESME.md.
**Durum:** kod main'de ama veri Action'ı yeni kodla çalışmadı: data dalında 0 "(K)" etiketi, 412 satırda "https:" ekli lig adı var. Önce "Gecmis veriyi guncelle" çalıştır, sonra ölç (dünkü maçların skorlanabilir oranı: önce 16-21/51).
**Yapılacak:** Action sonrası ölçüm, eksik alias'lar, belirsiz listesi (coverage.txt günlüğü).

## Kurallar (hepsi için)
- Sadece kullanıcı "yap" deyince çalış. Kısa sade Türkçe. Bahis oranı yok; API-Football'a dokunma.
- Sadece bu dosyayı oku; DEVIR.md'nin tamamını okuma. İş bitince dur.
- Kod öncesi çakışma kontrolü: `grep -o 'function [A-Za-z0-9_]*' index.html | sort | uniq -d`. Uygulama değişince sw.js önbellek adını artır.
- Test: yerelde headless (scripts/headless.js) + gerçek veri (`git show origin/data:sts-data.json`). PR main'e; assignee ehgari; birleştirmeyi dene.
