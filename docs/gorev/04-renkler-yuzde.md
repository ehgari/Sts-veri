# Renkler ve kartta tahminin kendi yüzdesi
**İstek:** tahmin tanımı (metin, örn. "MS 1", "İY 0:0 · MS 1:1") AÇIK SARI; tahminler/yüzdeler AÇIK YEŞİL (kullanıcı: "Tahmin tanımı açık sarı, tahminler açık yeşil"; yorum belirsizse tek satırla sor). Ana maç kartında her tahminin kendi yüzdesi yanında yazılsın (İY ve MS ayrı: "İY 0:0 %x · MS 1:1 %y").
**İlgili kod:** matchCard (.pl.mk b, .pp, .tot), lineHtml, sepTxt, CSS değişkenleri (4 tema, hepsinde okunur olmalı).
**Durum:** yapılmadı. Şu an kartta "Kendi %X · lig a/b · genel c/d" tek satır.

## Kurallar (hepsi için)
- Sadece kullanıcı "yap" deyince çalış. Kısa sade Türkçe. Bahis oranı yok; API-Football'a dokunma.
- Sadece bu dosyayı oku; DEVIR.md'nin tamamını okuma. İş bitince dur.
- Kod öncesi çakışma kontrolü: `grep -o 'function [A-Za-z0-9_]*' index.html | sort | uniq -d`. Uygulama değişince sw.js önbellek adını artır.
- Test: yerelde headless (scripts/headless.js) + gerçek veri (`git show origin/data:sts-data.json`). PR main'e; assignee ehgari; birleştirmeyi dene.
