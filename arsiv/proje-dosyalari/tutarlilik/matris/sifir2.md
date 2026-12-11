# 0-0 denklemleri, 2. tur (2026-12-10) — bahis oranı YOK, sadece skordan türeyen veri
Etkenler (208): ev evde / dep depte / ev tüm / dep tüm × son 1,3,5,10,20,40,90 × (0-0, 1.5 alt, 2.5 alt, İY 0-0, gol atamama, gol yememe, gol ort.) + karşılıklı son 1/3/5 + lig son 50/200/400 (0-0 oranı, gol ort.).
1-3 halkalı denklemler, eski %75'te kuruldu, yeni %25'in iki yarısında bakıldı. Taban %6.5. TUTTU = iki yarıda da ≥%13 (2× taban).
Tam listeler (her biri 400 denklem, n ve durumuyla): sifir2_n5.txt (n serbest, eğitimde ≥5) ve sifir2_n20.txt (eğitimde ≥20).

## n serbest (≥5) liste
Eşikler çok uçta: eğitimde %54-80 olanlar var ama yeni veride çoğu 0-5 maç → 237 "kısmen" (toplam testte ≥2× taban), 163 tutmadı, iki yarıda da tutan yok (maç yok). Örnek: ev evde son 20 gol ort ≤1.40 & ev evde son 40 1.5 alt ≥%57 & lig gol ≤1.98 → eğitim %80 (5), yeni %60 (5).

## n ≥20 liste — iki yarıda TUTAN 8 (karıştırma kontrolünde 0)
| Denklem | Eğitim (n) | Yarı1 (n) | Yarı2 (n) | /hf |
|---|---|---|---|---|
| dep tüm son 90 gol ≤1.83 & karşılıklı son 3 gol ≤1.0 & lig son 200 0-0 ≥%14 | 33 (21) | 40 (10) | 50 (2) | 0.2 |
| dep tüm son 90 1.5 alt ≥%46 & karşılıklı son 3 gol ≤1.0 & lig 0-0 ≥%14 | 29 (21) | 40 (10) | 33 (3) | 0.2 |
| dep depte son 40 0-0 ≥%23 & ev tüm son 20 2.5 alt ≥%65 & lig gol ≤2.15 | 27 (52) | 22 (23) | 21 (14) | 0.6 |
| ev evde son 20 1.5 alt ≥%55 & ev tüm son 20 gol ≤1.90 & lig son 50 gol ≤2.10 | 22 (111) | 23 (13) | 25 (8) | 0.4 |
| ev evde son 20 1.5 alt ≥%55 & lig son 200 gol ≤2.15 & son 50 ≤2.10 | 21 (123) | 26 (23) | 18 (11) | 0.6 |
| dep depte son 40 0-0 ≥%23 & ev tüm son 20 2.5 alt ≥%65 & ev tüm son 40 gol ≤2.05 | 29 (35) | 31 (16) | 13 (15) | 0.5 |
1. turdakiler (sifir.md) de geçerli: lig ≤2.15 & dep depte son 20 0-0 ≥%25 → %23/25 (1.3/hf); üç düşük gol çizgisi → %30/30.

## Ortak iskelet
Düşük gollü lig + deplasman takımının golsüzlüğü (depte veya tüm maçlarda, uzun pencere 20-90) + ev takımının alt çizgisi + (varsa) karşılıklı maçların golsüzlüğü.
Öneri: 16 = 0-0 üreteci; yukarıdakiler 16-1, 16-2… alt protokolleri. Uygulamaya ekleme ertelendi.
