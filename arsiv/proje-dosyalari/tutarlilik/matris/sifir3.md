# 0-0 ters tarama, 3. tur (2026-12-10)
Yöntem: 0-0 biten maçların maç öncesi profili (208 etken, son 1-90) → en ayırt edici 150 koşul → 2-5 halkalı kesişimler, her halkada veri daraltılarak (eğitimde en az 8 maç). 500 denklem, tam liste: sifir3_tum.txt. Taban %6.5.

## En ayırt edici etkenler (0-0 olasılığını ~2 kat yapan)
Lig son 200 gol ort. ≤2.15 · lig 0-0 oranı ≥%12-14 · dep tüm son 90'da 0-0 ≥%14 · ev/dep tüm son 90 gol ort. ≤2.12 · ev tüm son 40-90 2.5 alt ≥%66 · ev evde son 40 gol ≤2.05.

## Ana sonuç (dürüst)
- Eğitimde %40+ tutan 293 denklem çıktı. Yeni veride bunların toplam başarısı %5.1 (3601 maç). Karıştırılmış veride aynı sayı %4.2.
- Yani veriyi daraltmak eğitimde oranı yükseltiyor ama yeni maçlarda tutmuyor: ezber (şans).
- 0-0 için yeni veride gerçekten tutan tavan bu veriyle %20-30 (sifir.md, sifir2.md). %40+ sadece 2-5 maçlık örneklerde görülüyor, kanıt sayılmaz.
- Yeni veride ≥%25 kalanlar (en iyi): dep tüm son 40 1.5 alt ≥%40 & ev evde son 5 0-0 ≥%40 → eğitim %20 (166), yeni %25 (48), 0.8/hf.

## Öneri
0-0 üreteci (16) için daraltılmış ezber denklemleri değil, sifir.md/sifir2.md'deki iki yarıda tutan %20-30'luk kurallar kullanılmalı.
