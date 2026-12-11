# Hız: açılış ve sekme geçişi
**Amaç:** açılışta ve sekme/filtre geçişinde telefonda ağır tarama olmasın.
**Sorun (kullanıcı):** açılış çok yavaş; geçişlerde tarama yapıp yavaşlıyor.
**İlgili kod (index.html):** init (en altta), getStats/preGet/statsAdd/genStats, computeStats/loadWins, predsFor/buildPreds, bestFor/poolMap/curRows (maç başına tüm protokolleri tarar; bestCache anahtarı "P|..."), filteredMatches (en çok 400 maç), renderMatches.
**Fikirler:** bestFor sonucunu maç+tür+filtre anahtarıyla önbellekle; poolMap'i maç başına bir kez hesapla; Tümü türünde 18 tür × ~1400 protokol taramasını azalt; sekme geçişinde statSig aynıysa hesap yapma; kartları sayfa sayfa çiz.
**Ölç:** Playwright + CPU 4x throttle (CDP Emulation.setCPUThrottlingRate); süreleri yaz (açılış, Maçlar, Protokol, filtre değişimi), önce/sonra rakamla.
**Durum:** ölçüm başlatıldı, bitmedi. Telefonda doğrulanmadı.

## Kurallar (hepsi için)
- Sadece kullanıcı "yap" deyince çalış. Kısa sade Türkçe. Bahis oranı yok; API-Football'a dokunma.
- Sadece bu dosyayı oku; DEVIR.md'nin tamamını okuma. İş bitince dur.
- Kod öncesi çakışma kontrolü: `grep -o 'function [A-Za-z0-9_]*' index.html | sort | uniq -d`. Uygulama değişince sw.js önbellek adını artır.
- Test: yerelde headless (scripts/headless.js) + gerçek veri (`git show origin/data:sts-data.json`). PR main'e; assignee ehgari; birleştirmeyi dene.
