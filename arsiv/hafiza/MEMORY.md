# STS proje notları (dizin — ayrıntı alt dosyalarda, gerektiğinde oku)
## KESİN KURALLAR
- Sadece kullanıcı kelimesi kelimesine "yap" yazınca iş/test/kod/GitHub başlar. Şikayet, soru, "beklemeye gerek yok" ONAY DEĞİL; not al.
- "yap" denince işin TAMAMI tek seferde, yeni kısa thread'de; ara tur, ara onay yok. Uzun thread'leri sürdürme (token = önbellek okuma).
- ÇOK kısa yaz (2-3 satır), uzun liste yok; kullanıcı uzun mesaj okuyamıyor. Protokol matrisi yeniden tasarımı başladı (12:50).
- KURAL (16:00): Her zaman ucuz model seç (proje varsayılanı claude-sonnet-5-5; koordinatör de Sonnet).
- Kısa, sade Türkçe. Uydurma yok, abartılı vaat yok ("token harcamaz" gibi). Doğrulanmayanı söyle. Kapsam/eksik konusunda açık ol.
- Bahis oranları ASLA kullanılmaz. API-Football'a dokunma (100 istek sadece uygulamanın dün/bugün/yarını için). Ücretli API önerme.
- Elle yapabileceği basit adımları kullanıcıya bırak (token tasarrufu). Baştan başlamayı teklif etme, mevcut kodu baz al.
- Yeni not: bu dizine değil ilgili alt dosyaya yaz (bekleyen → bekleyenler.md, test → bulgular.md, tanım → protokoller.md).
- DEVİR NOTU (2026-12-11 01:00): Yeni koordinatör ESKİ sohbeti okumasın; bekleyenler.md SON bölümünü (20:48 sonrası) oku. Kullanıcı 2 haftadır "uzun sohbeti devret, tekrar okuma" diyor: küçük notları thread'lere tek tek GÖNDERME, biriktir; "yap" gelince tek mesajla yeni kısa Sonnet thread. Ana üreteç/ÖZ/AĞN işi GitHub'da (ana.yml; PR #25-#30), telefon kilitlenme düzeltmesi PR #30 + kalıcı hesap thread'i çalışıyor. Kullanıcı yalnız mobilde; doğrudan link ver. Kızgın: eksik/yalan/gereksiz soru istemiyor, kısa yaz.
## Proje
- STS = Skor Tahmin Sistemi, tek dosya HTML/JS PWA. Repo github.com/ehgari/Sts-veri (public), uygulama ehgari.github.io/Sts-veri/. Veri GitHub Action ile günlük ("data" dalı). Proje dosyaları: sts/ (index.html, analiz/, tutarlilik/matris/).
- Kullanıcının türleri: MS/İY skor, 1/2-2/1 dönüş, MS3.5Ü/İY2.5Ü, 0.5 alt (0-0).
- Protokol seti: 1-9 kaynak (1E,2D,3ET,4TD,5ED,6ETD,71EO2D,83TO4D,9EOD + X seti); 10FLT,11EN6,12UYO/UYX,13KRM üreteç; ürünler N-1,N-2. Farklı yeni üreteç standardı → 14,15,16...
## Dosyalar
- bekleyenler.md — ertelenen 14/15/16 üreteç paketi + ekran hataları (ÖNCE BUNU OKU)
- bulgular.md — 2026-12-10 matris/zincir/0-0 test sonuçları
- protokoller.md — protokol kesin tanımları, eski kararlar/testler, eski bekleyen ekran notları
- 13krm.md — 13KRM Poisson formülü
- veri-kaynaklari.md — veri kaynağı, GitHub, API, UI kararları
- Sürüm geçmişi: 12.x–14.5 yayında (PR #1–#13); ayrıntı protokoller.md.
