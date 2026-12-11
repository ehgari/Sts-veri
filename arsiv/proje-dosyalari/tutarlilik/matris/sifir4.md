# 0-0 tam matris + 16 üreteci (2026-12-10) — bahis oranı yok, kod yok
Malzeme 1032 etken: ev evde / dep depte / ev tüm / dep tüm × dönem (10 hf, 1/2/6 ay, 1 y, 4 y) × son 3/5/10/20/40/90 × (0-0, 1.5 alt, 2.5 alt, İY 0-0, atamama, yememe, gol ort.) + karşılıklı ve lig × dönem (0-0 oranı, gol ort.).
0-0 profili (ters) → en ayırt edici 200 koşul → 2-4 halkalı 600 denklem (ileri). Sızıntısız, eski %75 kur, yeni %25 iki yarı. Taban %6.5.
Sonuç: 600 denklemden 30'u iki yarıda da ≥2× taban (karıştırma kontrolünde 1). Tutanların yeni verideki ortalaması %20.
Listeler: sifir4_tum.txt (600, n'li), sifir4_16.txt (tutan 30 = 16 alt protokolleri).

## En ayırt edici etkenler (0-0'ı ~2 kat yapan)
Lig gol ort. (her dönemde) ≤2.1-2.2 · lig 0-0 oranı ≥%12 · ev tüm 1 y son 40 gol ≤1.98 / 2.5 alt ≥%70.

## 16 = 0-0 ÜRETECİ (tanım)
Her maçta 1032 etkeni hesaplar; 0-0 biten geçmiş maçların profilinden 2-4 halkalı kesişimler kurar; eski %75'te seçer, yeni %25'in iki yarısında da ≥2× taban tutanları 16-n alt protokolü olarak ekler; sürekli tarar. Uyarı: eğitimde %40+ olup az maçlı olanlar yeni veride düşüyor (sifir3.md), üreteç iki yarı şartını korumalı.

## 16 alt protokolleri (ilk set, dönem varyantları birleştirildi)
| Kod | Denklem | Eğitim (n) | Yeni % (n; yarı1/yarı2) | /hf |
|---|---|---|---|---|
| 16-1 | dep tüm 4y son40 1.5 alt ≥%40 & ev tüm 1 ay son5 gol ≤1.4 & ev tüm 4y son40 0-0 ≥%15 | 39 (23) | 50 (6; 67/33) | 0.1 |
| 16-2 | dep tüm 4y son40 1.5 alt ≥%40 & ev tüm 1 ay son5 gol ≤1.4 | 22 (46) | 33 (12; 29/40) | 0.2 |
| 16-3 | dep tüm 4y son40 1.5 alt ≥%40 & ev evde (6 ay–4 y) son5 0-0 ≥%40 | 21 (164) | 26 (47; 23/31) | 0.8 |
| 16-4 | lig gol ≤2.16 & ev evde son5 0-0 ≥%40 | 19 (294) | 22 (64; 23/19) | 1.1 |
| 16-5 | lig (6 ay) gol ≤2.19 & ev evde son5 0-0 ≥%40 | 19 (316) | 21 (66; 23/17) | 1.2 |
| 16-6 | lig gol ≤2.15 & dep depte son20 0-0 ≥%25 (1. tur) | 15 | 24 (76; 23/25) | 1.3 |
| 16-7 | lig gol ≤2.16 & ev tüm son10 gol ≤1.90 & dep tüm son20 gol ≤1.73 (1. tur) | 17 | 30 (33; 30/30) | 0.6 |
| 16-8 | dep depte son40 0-0 ≥%23 & ev tüm son20 2.5 alt ≥%65 & lig gol ≤2.15 (2. tur) | 27 (52) | 22 (37; 22/21) | 0.6 |
| 16-9 | dep tüm son90 gol ≤1.83 & karşılıklı son3 gol ≤1.0 & lig 0-0 ≥%14 (2. tur) | 33 (21) | 42 (12; 40/50) | 0.2 |
Tamamı ~haftada 4-5 farklı maç (çakışmalar var). Gerçekçi tavan: az maçta %33-50, haftada ~1 maçta %21-26.
