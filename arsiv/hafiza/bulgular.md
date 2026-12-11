# STS test bulguları (2026-12-10, kod yok; dosyalar sts/tutarlilik/matris/)
- Veri: 56.892 maç 2022-08→2026-12-06. Yöntem: sızıntısız, eski %75 kur / yeni %25 iki yarı doğrula + karıştırma (şans) kontrolü.
- rapor.md: MS1X2 dönem kesişimi %86-89 (~0.4/hf, favori %62-72); MS3.5Ü gollü lig %58-59 (~1.8/hf, taban 31). Skor/İYS/İY-MS favoriyi geçmiyor.
- zincir.md: uyum ≥%95 MS ev %64-65 ~12/hf; zincirler İYS1 81-83, MS ev 78-80, MS dep 74, 3.5Ü 65-77, 1/1 65-80. Yok: İY skor, X, dönüşler.
- sifir..sifir4.md: 0-0 taban %6.5; tutan tavan %20-30 (az maçta %33-50). Daraltma ezber (yeni veride %5). 16-1..16-9 tanımları sifir4.md.
- kesif.md (15:20): 1013 hücre (16 veri seti × 23 dönem/N × O/X/L/Ş) üzerinde DN (seyrek lojistik denklem) + DA (ağaç) üreteci önerisi. KR karmayı 2-8 puan geçiyor: İYS1 %63-64, İY/MS 1/1 %53-58, İYS2 %47-48, MS3.5A %87-90. Şans kontrolü 0. Bulunamayan: X'ler, dönüşler, 0-0, çoğu skor. Denklemler kesif_denklem.json.
- Eski testler (yuvarlama, pencere, 13KRM vb.): protokoller.md, 13krm.md, veri-kaynaklari.md.
- (2026-12-10 20:10, PR #21, scripts/sonuc/) İKİ PENCERE UYUMU testi (5=8, 4=6, 3=6, 6=9; sızıntısız kur %75 / iki yarı): tam skor ~%10, protokolün kendi tabanına ~aynı (9EOD 5=8: %10.9/11.4/10.9, taban 10.8/10.6). X3ET/X4TD'de +1-1.5 puan, uluslararası ligde fark yok (n küçük). Kullanıcı 5=8 iyi çalışıyor diyor; veri gerçek üstünlük göstermiyor (söylendi). 13KRM-a zaten tarıyordu; 16.0'da L/Ş aileleri + O/X kart uyumu eklendi (uyum ürünü 115→165).
- TİT (tam isabet takibi) testi: 1512 kombinasyon; İY skor tam isabeti taban %27 → kural %29-30 (+2-3 puan, iki doğrulama yarısında da); MS skor sadece 1 kural (+1 puan). TİTD (son 10 hafta) 3 adet, şans olasılığı yüksek. Telefonda ağır; sadece GitHub Action'da (HEADLESS) keşfedilir.
