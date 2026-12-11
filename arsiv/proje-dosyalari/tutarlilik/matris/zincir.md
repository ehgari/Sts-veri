# Olasılık zinciri keşfi (2026-12-10)

Matris: 288 hücre = 9 protokol × 8 pencere (x3-9, x40) × 4 dönem (10hf, 6ay, 1y, 4y); Grup/Genel protokolle gelir (3ET/4TD/6ETD/83TO4D = Grup).
Zincir = hücrelerin AYNI sonucu vermesi (2'li → 3'lü → 4'lü) ve/veya lig ve/veya uyum eşiği. Her tür ayrı, her sonuç sınıfı ayrı (ev/X/dep, İY/MS 9'lu, skorlar, üst).
Sızıntısız. Zincir eski %75'te seçildi; yeni %25'in iki yarısında (~57 hafta) ikisinde de taban+10 puan üstü ve eğitimden en fazla 12 puan düşük olan geçti.
Şans kontrolü: test sonuçları karıştırılınca geçen sayısı → MS1X2 11 (gerçek 1803), İYS 0 (1201), MS3.5Ü 19 (1287), İY/MS 1 (628). Yani bulunanlar şans değil (ama çoğu aynı sinyalin varyasyonu).

## A) ÜRETEÇ adayı: geniş uyum (288 hücrenin oranı)
| Tür / sonuç | Uyum | Eğitim / Y1 / Y2 | Maç/hf | Taban |
|---|---|---|---|---|
| MS 1 (ev) | ≥%95 | 64 / 64 / 65 | 12.3 | 44 |
| MS 1 (ev) | %100 | 64 / 69 / 65 | 5.3 | 44 |
| MS 2 (dep) | ≥%95 | 58 / 59 / 69 | 0.9 | 30 |
| MS 2 (dep) | %100 | 57 / 80 / 73 | 0.3 | 30 |
| MS 3.5 Üst | ≥%90 | 43 / 41 / 49 | 3.0 | 31 |
| İYS 1 | ≥%80 | 47 / 42 / 51 | 4.5 | 34 |
Dünkü %95 → %64 bulgusu geniş matriste aynen doğrulandı (önceki %57 sadece 4y × x3-9 içindi).
Beraberlik (X), skorlar, 0.5A, İY 2.5Ü: uyumla kazanç yok.

## B) PROTOKOL adayları: doğrulanan zincirler (en iyiler)
| Tür / sonuç | Zincir | Eğitim / Y1 / Y2 | n test | Maç/hf | Taban |
|---|---|---|---|---|---|
| MS 2 (dep) | 4TDx7·1y + 9EODx40·4y + 1Ex5·6ay + 2Dx5·6ay | 76 / 74 / 74 | 86 | 1.5 | 30 |
| MS 2 (dep) | 4TDx9·1y + 71EO2Dx40·4y + 3ETx8·4y + 2Dx5·10hf | 86 / 80 / 80 | 20 | 0.35 | 30 |
| MS 1 (ev) | 4TDx8·1y + 1Ex9·4y + lig Portekiz | 77 / 78 / 80 | 52 | 0.9 | 44 |
| İYS 1 | 83TO4Dx7·1y + 9EODx40·4y + 1Ex5·10hf | 79 / 81 / 83 | 22 | 0.4 | 34 |
| MS 3.5 Üst | 71EO2Dx6·4y + 83TO4Dx40·4y + 83TO4Dx6·6ay + 3ETx3·6ay | 69 / 65 / 77 | 54 | 0.9 | 31 |
| İY/MS 1/1 | 1Ex4·10hf + 9EODx40·4y + 83TO4Dx5·1y + 9EODx5·10hf | 76 / 65 / 80 | 25 | 0.44 | 27 |
| İY/MS 1/1 | 5EDx3·4y + 9EODx40·4y + 83TO4Dx9·1y | 73 / 65 / 64 | 42 | 0.74 | 27 |
| İY 2.5 Üst | 3ETx7·4y + 3ETx9·4y + 3ETx4·4y | 16 / 40 / 40 | 15 | 0.27 | 13 | (zayıf: eğitim düşük, az örnek)
| MS skor 0-1 | 2Dx6·1y + 9EODx40·4y + 4TDx40·4y | 30 / 20 / 20 | 20 | 0.35 | 7 | (zayıf)
Bulunamadı: İY skor, MS 0.5 Alt, beraberlikler, 1/2-2/1 dönüşler.
Tam liste: zincir_*.json (tür başına ilk 40).

## Ortak matematik (zincirlerin yapısı)
Geçen zincirlerin çoğu aynı iskelette: UZUN çizgi (x40 · 4y) + KISA/yakın çizgi (x3-5 · 10hf/6ay) + GRUP hücresi (3ET/4TD/83TO4D) aynı sonucu veriyor.
Yani "uzun dönem = yakın dönem = grup" kesişimi. Üreteç bu iskeleti tarayıp her türde yeni zincir çıkarabilir.

## Öneri
- 14 = UYUM üreteci (A): her tür/sonuçta 288 hücre uyum oranı + o seviyenin geçmiş başarısı. Sürekli çalışır.
- 15 = ZİNCİR üreteci (B): uzun+kısa+grup kesişimi zincirlerini tarar; iki yarıda geçenleri 15-1, 15-2… protokol olarak ekler (yukarıdaki tablo ilk ürünler).
- 10-13'e eklenmesi uygun değil: yöntem farklı (farklı standart → 14, 15 kuralı).
