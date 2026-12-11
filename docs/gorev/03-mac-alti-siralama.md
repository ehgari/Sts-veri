# Maç altındaki en başarılı protokol listesinin sırası
**Sorun (kullanıcı):** kart altında açılan "En iyi N protokol" listesi doğru başarı sırasında değil.
**İlgili kod:** detailHtml, curRows(m,t) (şu an önce toplam-grup başarısına, sonra kendi başarısına göre sıralıyor), bestFor (kartın seçtiği protokol aynı mantıkta olmalı).
**Yapılacak:** satırdaki görünen oran ile sıra uyumlu olsun; her satırda Kendi % (n) ve Toplam %; liste kartın türüyle sınırlı; ilk satır = kartta görünen protokol. Sıra kuralı belirsizse kullanıcıya tek satırla sor (öneri: kartın tahminiyle aynı sonucu verenler önce, kendi başarısına göre).
**Durum:** PR #48'de curRows toplam başarıya göre sıralanıyor; kullanıcı bunu yanlış buluyor.

## Kurallar (hepsi için)
- Sadece kullanıcı "yap" deyince çalış. Kısa sade Türkçe. Bahis oranı yok; API-Football'a dokunma.
- Sadece bu dosyayı oku; DEVIR.md'nin tamamını okuma. İş bitince dur.
- Kod öncesi çakışma kontrolü: `grep -o 'function [A-Za-z0-9_]*' index.html | sort | uniq -d`. Uygulama değişince sw.js önbellek adını artır.
- Test: yerelde headless (scripts/headless.js) + gerçek veri (`git show origin/data:sts-data.json`). PR main'e; assignee ehgari; birleştirmeyi dene.
