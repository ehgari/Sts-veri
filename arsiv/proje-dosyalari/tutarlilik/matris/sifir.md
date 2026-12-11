# MS 0-0 (0.5 Alt) denklem keşfi (2026-12-10)

Veri 56.892 maç, sızıntısız. 137 etken: ev takımı evde / dep takımı depte / iki takımın tüm maçları × son 5-10-20 (0-0 oranı, gol atamama, gol yememe, 1.5 alt oranı, gol ortalaması, İY 0-0, İY önde/geride), karşılıklı maç 0-0 ve gol ort., lig 0-0 ve gol ort. (son 400 ve son 120 maç), Poisson P(0-0), 288 protokol hücresinde 0-0 / 0.5A payı.
Eski %75'te seçildi, yeni %25'in iki yarısında (57 hafta) doğrulandı. Taban (test) %6.5.
Şans kontrolü: sonuçlar karıştırılınca geçen 0, gerçek veride 185. Bulunanlar şans değil.

## Doğrulanan denklemler (Eğitim / Yarı1 / Yarı2, test maçı, maç/hafta)
| Kural | Başarı | n | /hf |
|---|---|---|---|
| Lig gol ort. ≤2.16 (son 400) & ev takımı tüm son 10 gol ort. ≤1.90 & dep takımı tüm son 20 gol ort. ≤1.73 | 17 / 30 / 30 | 33 | 0.6 |
| Lig gol ort. ≤2.16 & ev tüm son 20 1.5 alt oranı ≥%40 & dep depte son 20 0-0 oranı ≥%25 | 15 / 23 / 43 | 45 | 0.8 |
| Lig gol ort. ≤2.15 (son 120) & dep depte son 20 0-0 oranı ≥%25 | 15 / 23 / 25 | 76 | 1.3 |
| Lig gol ort. ≤2.15 (son 120) & dep depte son 20 gol ort. ≤1.71 | 14 / 21 / 21 | 75 | 1.3 |
| Ev evde son 20 gol ort. ≤2.25 & dep depte son 20 gol ort. ≤1.71 | 13 / 19 / 20 | 93 | 1.6 |
| Lig gol ort. ≤2.15 & dep depte son 20 0-0 oranı ≥%20 | 16 / 20 / 18 | 129 | 2.3 |

Yani 0-0 olasılığı tabana göre 3-4,5 kat. Ortak iskelet: DÜŞÜK GOLLÜ LİG + DEPLASMAN takımının depteki golsüzlüğü (0-0 / düşük gol, son 20) + ev takımının düşük gol çizgisi.
Lojistik denklem (tüm etkenler) kurallardan zayıf: üst %2 → %13 (3.3/hf).
Protokol hücreleri (288'de 0-0 payı) ilk sıralarda yok: golsüzlüğü takım/lig gol çizgisi yakalıyor, skor protokolleri değil.

Not: Uygulama "0.5 Alt" sinyalini şu an protokol skorundan üretiyor (%6-9). Bu kurallar o sinyalin yerine geçebilir (15 zincir / yeni üreteç adayı). Uygulamaya ekleme ertelendi.
