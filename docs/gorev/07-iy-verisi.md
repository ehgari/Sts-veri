# İlk yarı (İY) verisi eksikliği
**Durum:** 57.343 maçın %37,4'ünde İY yok (21.461). 17 lig %100 İY'siz: MLS, Arjantin, Brezilya A, Meksika, Romanya, Japonya, Polonya, Çin, İsveç, Norveç, Rusya, İsviçre, Danimarka, Avusturya, İrlanda, Finlandiya.
**Kod:** extra_sources.py (openfootball_leagues, espn_*; PR #40 kısmen ekledi, etkisi ölçülmedi), build_data.py. Yalnız ücretsiz anahtarsız kaynak (openfootball, ESPN, football-data, GitHub arşivi).
**Yapılacak:** data.yml çalıştıktan sonra coverage.txt'ten İY'li oranı ölç; eksik ligler için ücretsiz kaynak ara; ölçümü yaz.

## Kurallar (hepsi için)
- Sadece kullanıcı "yap" deyince çalış. Kısa sade Türkçe. Bahis oranı yok; API-Football'a dokunma.
- Sadece bu dosyayı oku; DEVIR.md'nin tamamını okuma. İş bitince dur.
- Kod öncesi çakışma kontrolü: `grep -o 'function [A-Za-z0-9_]*' index.html | sort | uniq -d`. Uygulama değişince sw.js önbellek adını artır.
- Test: yerelde headless (scripts/headless.js) + gerçek veri (`git show origin/data:sts-data.json`). PR main'e; assignee ehgari; birleştirmeyi dene.
