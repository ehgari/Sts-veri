# Tutarlılık matrisi testi (2026-12-10)

Veri: data dalı sts-data.json, 56.892 maç (2022-08 → 2026-12-06). Her maç sadece kendi tarihinden önceki maçlarla (sızıntısız).
Matris: 9 protokol (1E…9EOD) × pencere (3-9, 15, 20, 40) × dönem (10 hf, 1/2/6 ay, 1 y, 4 y) × Grup/Genel (3ET/4TD/6ETD/83TO4D = Grup) × 8 tür.
Etkenler: protokol uyum oranı (her dönemde ayrı + tüm dönemler), dönemler arası uyum (10hf/1y/4y min), pencere uyumu (x5 = x8), kısa (x3) ve uzun (x15-40) çizgi, takımın geçmiş isabeti, lig tabanı, favori gücü (gol farkı / toplam gol, 10hf/1y/4y × x5/x9/x40).
Yöntem: eski %75 eğitim (kural ve denklem burada kuruldu), yeni %25 iki yarıda doğrulama (~57 hafta). Kurallar 1-3 etkenin kesişimi, ayrıca lojistik denklem (tüm etkenler).
Karşılaştırma: basit favori = 9EOD x9 4y gol farkı en büyük maçlar, aynı hacimde.

## Doğrulanan (iki yarıda da taban ve favorinin üstünde)
| Tür | Kural | Eğitim / Yarı1 / Yarı2 | Maç/hafta | Taban | Favori (aynı hacim) |
|---|---|---|---|---|---|
| MS 1X2 | 4y x9 güç ≥1.46 & 10hf x5 güç ≥1.5 & dönemler uyumu ≥0.96 | 81 / 89 / 86 (n25) | 0.4 | 40 | ~62-72 |
| MS 1X2 (gevşek) | 4y x9 ≥1.46 & 10hf x5 ≥1.5 & dönemler ≥0.8 | 78 / 81 / 80 (n36) | 0.6 | 40 | ~70 |
| MS 3.5 Üst | lig tabanı ≥0.41 & 4y x40 toplam gol ≥3.16 & takım isabeti ≥0.45 | 55 / 58 / 59 (n172) | 1.8 | 31 | ~47 |

Not: örnek az (MS 1X2 n25-36). Daha gevşek eşikte (1-3 maç/hf) son yarı %52-62'ye düşüyor: doğrulanmadı.

## Doğrulanmayan / kazanç yok
- İY skor, MS skor, MS 0.5 Alt: eğitimde %21-41 çıkan kurallar ikinci yarıda tabana düştü (şans eseri).
- İYS, İY/MS, İY 2.5 Üst: denklem tabanı geçiyor (İY/MS üst%10 %39-41, taban 19) ama basit favoriyi GEÇMİYOR (%44).
- MS 1X2 denklem üst %5: %67-68 (~15 maç/hf) = basit favori %67. Ek kazanç yok.
- Saf uyum (dünkü %95 bulgusu): bu veride uyum ≥0.95 → %57 (n1019), uyum 1.0 → %60. Aynı hacimde favori ~%65: uyum, favori gücünün zayıf bir vekili.
- Grup/Genel, pencere 5=8, x3 kısa çizgi: ağırlıkları küçük, tek başına kazanç yok.

## Matematik (denklem ağırlıkları, standart)
MS 1X2: favori gücü 4y x5 +0.34, lig tabanı +0.23, uyum 4y +0.14, uyum Grup +0.10, uzun çizgi +0.09, tüm dönem uyumu -0.19.
Genel: en güçlü iki etken = favori gücü ve lig tabanı. Uyum ancak farklı dönemlerin aynı yönü göstermesi (kesişim) olarak işe yarıyor.

## Öneri
Bulunan yapı 10-13'ten farklı: "dönem kesişimi" = uzun dönem (4y) güç + kısa dönem (10hf) güç + dönemler arası uyum aynı anda. Bu yeni bir üreteç standardı → 14 (adı kullanıcının). Üreteç her türde bu 3 etkenli kesişimi tarar, eşikleri eski %75'te seçer, yeni %25'in iki yarısında favoriyi geçerse ekler.
