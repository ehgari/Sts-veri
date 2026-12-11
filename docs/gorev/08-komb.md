# KOMB üreteci doğrulama
**Kod:** scripts/komb_uretec.js, .github/workflows/komb.yml, ana.yml; durum komb/durum.json (data dalı).
**Durum:** tam tarama run 48802887043 çalışıyordu (bitişi doğrulanmadı). PR #48: data.yml artık komb/, ozellik/, kapsam/ klasörlerini data dalından silmiyor (önceden her cron'da siliyordu).
**Yapılacak:** run sonucunu oku (komb/rapor.md: gerçek geçen / şansla geçen), gen.json'da g:"KOMB" ürün sayısı, uygulamada görünüm. Şansla geçen oranı yüksekse eşikleri sıkılaştır.

## Kurallar (hepsi için)
- Sadece kullanıcı "yap" deyince çalış. Kısa sade Türkçe. Bahis oranı yok; API-Football'a dokunma.
- Sadece bu dosyayı oku; DEVIR.md'nin tamamını okuma. İş bitince dur.
- Kod öncesi çakışma kontrolü: `grep -o 'function [A-Za-z0-9_]*' index.html | sort | uniq -d`. Uygulama değişince sw.js önbellek adını artır.
- Test: yerelde headless (scripts/headless.js) + gerçek veri (`git show origin/data:sts-data.json`). PR main'e; assignee ehgari; birleştirmeyi dene.
