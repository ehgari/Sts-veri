# Olası tahminler ilgili tahmine uygun olsun
**Kural (kullanıcı):** kartın tahmini İY 0:0 skor ise olasılıklar da İY skor olmalı (İY 0:1 gibi) ve o türdeki en yüksek başarılı olanlar olmalı; başka türden (MS 2, MS 0) gelmesin.
**İlgili kod:** matchCard → CS.opt bloğu (`curRows(m, b.uy||b.xe?b.t:F.type)`, seen=predTxt). Düzeltme: curRows(m,b.t), x.t===b.t süz, kendi başarısına göre sırala, yüzde = kendi başarısı, aynı tahmin metni tekrar etmesin.
**Durum:** yapılmadı. Tümü seçiliyken farklı türler karışıyor.

## Kurallar (hepsi için)
- Sadece kullanıcı "yap" deyince çalış. Kısa sade Türkçe. Bahis oranı yok; API-Football'a dokunma.
- Sadece bu dosyayı oku; DEVIR.md'nin tamamını okuma. İş bitince dur.
- Kod öncesi çakışma kontrolü: `grep -o 'function [A-Za-z0-9_]*' index.html | sort | uniq -d`. Uygulama değişince sw.js önbellek adını artır.
- Test: yerelde headless (scripts/headless.js) + gerçek veri (`git show origin/data:sts-data.json`). PR main'e; assignee ehgari; birleştirmeyi dene.
