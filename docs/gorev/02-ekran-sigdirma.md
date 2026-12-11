# Ekran: kartlar ve alanlar kompakt olsun
**Amaç:** ekrana daha çok kart/alan sığsın (alanlar yukarıdan aşağı çok uzun).
**İlgili kod:** matchCard (kart HTML), CSS .mc/.pl/.pnote/.opts/.foot2, filtre paneli (renderTop, filterRow), Protokol kartı (renderProtocols → card).
**Yapılacak:** dikey boşlukları azalt; tahmin + yüzde tek satır; olası seçenekler tek satır/yatay; not satırı küçük; filtre paneli varsayılan kapalı özet. 390 px genişlikte kontrol et.
**Durum:** yapılmadı. Ayarlar'da kart alanı seçenekleri var (cardShow).

## Kurallar (hepsi için)
- Sadece kullanıcı "yap" deyince çalış. Kısa sade Türkçe. Bahis oranı yok; API-Football'a dokunma.
- Sadece bu dosyayı oku; DEVIR.md'nin tamamını okuma. İş bitince dur.
- Kod öncesi çakışma kontrolü: `grep -o 'function [A-Za-z0-9_]*' index.html | sort | uniq -d`. Uygulama değişince sw.js önbellek adını artır.
- Test: yerelde headless (scripts/headless.js) + gerçek veri (`git show origin/data:sts-data.json`). PR main'e; assignee ehgari; birleştirmeyi dene.
