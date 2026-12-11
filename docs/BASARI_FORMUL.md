# Toplam başarı formülü karşılaştırması (zaman sıralı, sızıntısız)

Kayıt: 50429 maç, sabit protokoller (pencere 9), 11223689 tahmin kaydı. Test: 2025-12-01 sonrası; ikinci dönem: 2026-06-01 sonrası. Her maçta tür başına en yüksek kestirimli protokol seçilir (kart gibi).

Ölçüt: **Tabana göre artı** = her türde en yüksek kestirimli %20 seçimin gerçek isabeti eksi o türün sabit oranı (türler birleşik; formülün gerçekten ayırt edip etmediğini ölçer). **En yüksek %20** = her türün en yüksek kestirimli seçimlerinin %20'sinde gerçek isabet (türler birleşik, ≥150 seçimli türler). **Beceri** = Brier skoru, türün sabit oranına göre (1=mükemmel, 0=oran kadar, <0 kötü). **≥%70 kestirim**: formülün %70 ve üstü dediği seçimlerin sayısı ve gerçekte tutma oranı.

| Formül | Seçim | En yüksek %20 (tüm test) | Tabana göre artı (tüm / 1. / 2. dönem) | Beceri (tüm) | ≥%70 kestirim: sayı → gerçek | ≥%80: sayı → gerçek |
|---|---|---|---|---|---|---|
| 1 Şimdiki: tüm geçmiş + büzme(20) | 181223 | 50.9% | 2.57 / 1.23 / 2.45 puan | 0.001 | 61969 → 80.7% | 31167 → 88.4% |
| 2 Tüm geçmiş ham oran | 181223 | 50.9% | 2.56 / 1.24 / 2.43 puan | 0.001 | 61969 → 80.7% | 31167 → 88.4% |
| 3 Tüm geçmiş Wilson alt sınır | 181223 | 50.8% | 2.48 / 1.14 / 2.41 puan | 0.002 | 61969 → 80.7% | 31167 → 88.4% |
| 4 Kayan pencere son 1 yıl + büzme(20) | 181221 | 50.9% | 2.56 / 1.52 / 1.98 puan | 0.002 | 61876 → 80.7% | 31171 → 88.4% |
| 4 Kayan pencere son 2 yıl + büzme(20) | 181222 | 50.4% | 2.03 / 0.88 / 2.75 puan | 0.001 | 61969 → 80.7% | 31167 → 88.4% |
| 5 Kayan pencere son 1 yıl Wilson alt sınır | 181220 | 50.8% | 2.41 / 1.63 / 1.83 puan | 0.003 | 61481 → 80.9% | 31167 → 88.4% |
| 5 Kayan pencere son 2 yıl Wilson alt sınır | 181222 | 50.3% | 1.89 / 0.72 / 2.51 puan | 0.002 | 61969 → 80.7% | 31167 → 88.4% |
| 6 Üstel azalan, yarı ömür 13 hafta + büzme(20) | 181222 | 50.5% | 2.15 / 0.83 / 1.67 puan | 0.002 | 59987 → 81.2% | 31173 → 88.4% |
| 6 Üstel azalan, yarı ömür 26 hafta + büzme(20) | 181222 | 50.7% | 2.37 / 1.12 / 2.32 puan | 0.002 | 61766 → 80.8% | 31169 → 88.4% |
| 6 Üstel azalan, yarı ömür 4 hafta + büzme(20) | 181132 | 50.3% | 2.01 / 0.86 / 1.64 puan | 0.000 | 58470 → 81.6% | 31466 → 88.3% |
| 6 Üstel azalan, yarı ömür 52 hafta + büzme(20) | 181223 | 50.9% | 2.52 / 1.11 / 2.47 puan | 0.001 | 61969 → 80.7% | 31167 → 88.4% |
| 6 Üstel azalan, yarı ömür 8 hafta + büzme(20) | 181215 | 50.3% | 1.98 / 0.72 / 1.52 puan | 0.001 | 59088 → 81.4% | 31175 → 88.4% |
| 7 Üstel azalan, yarı ömür 13 hafta Wilson alt sınır | 181222 | 50.4% | 2.10 / 0.61 / 1.39 puan | 0.003 | 58453 → 81.6% | 31167 → 88.4% |
| 7 Üstel azalan, yarı ömür 26 hafta Wilson alt sınır | 181222 | 50.7% | 2.37 / 1.00 / 1.94 puan | 0.003 | 60946 → 81.0% | 31167 → 88.4% |
| 7 Üstel azalan, yarı ömür 4 hafta Wilson alt sınır | 181132 | 50.3% | 1.96 / 0.78 / 1.20 puan | 0.003 | 53027 → 82.8% | 31166 → 88.4% |
| 7 Üstel azalan, yarı ömür 52 hafta Wilson alt sınır | 181223 | 50.8% | 2.47 / 0.99 / 2.26 puan | 0.002 | 61913 → 80.7% | 31167 → 88.4% |
| 7 Üstel azalan, yarı ömür 8 hafta Wilson alt sınır | 181215 | 50.4% | 2.07 / 0.60 / 1.26 puan | 0.003 | 56622 → 82.0% | 31167 → 88.4% |
| 8 Lig bazlı (Grup) + genel büzme(010) | 181223 | 51.8% | 3.53 / 3.07 / 3.96 puan | 0.001 | 56623 → 82.0% | 33835 → 88.0% |
| 8 Lig bazlı (Grup) + genel büzme(020) | 181223 | 51.8% | 3.55 / 3.17 / 4.00 puan | 0.002 | 56602 → 82.0% | 33749 → 88.0% |
| 8 Lig bazlı (Grup) + genel büzme(030) | 181223 | 51.9% | 3.61 / 3.15 / 4.05 puan | 0.002 | 56606 → 82.0% | 33686 → 88.0% |
| 8 Lig bazlı (Grup) + genel büzme(060) | 181223 | 51.9% | 3.55 / 3.17 / 4.02 puan | 0.003 | 56602 → 82.0% | 33453 → 88.0% |
| 8 Lig bazlı (Grup) + genel büzme(120) | 181223 | 52.0% | 3.63 / 3.28 / 4.12 puan | 0.003 | 56560 → 82.0% | 33014 → 88.1% |
| 9 Ortalama: şimdiki + yarı ömür 26 hafta | 181222 | 50.9% | 2.53 / 1.13 / 2.32 puan | 0.001 | 61969 → 80.7% | 31167 → 88.4% |

**1. dönemde seçilen (tabana göre artı):** 8 Lig bazlı (Grup) + genel büzme(120)
2. dönemde (görülmemiş): tabana göre artı 4.12 puan, beceri 0.001; şimdiki formül: 2.45 puan, beceri -0.002.
2. dönemde sıralama: 8 Lig bazlı (Grup) + genel büzme(120) > 8 Lig bazlı (Grup) + genel büzme(030) > 8 Lig bazlı (Grup) + genel büzme(060)

## Tür başına (tüm test): seçilen formül ve şimdiki
| Tür | Seçim | Taban | Şimdiki en yüksek %20 | Seçilen en yüksek %20 |
|---|---|---|---|---|
| hs | 7635 | 28.3% | 31.7% | 30.6% |
| fs | 11769 | 11.8% | 12.3% | 13.8% |
| hr | 7635 | 41.5% | 42.2% | 43.4% |
| fr | 11769 | 45.9% | 52.6% | 51.9% |
| h25 | 1341 | 14.5% | 14.9% | 17.5% |
| o35 | 5430 | 35.9% | 40.7% | 41.9% |
| r11 | 3411 | 33.2% | 40.3% | 37.9% |
| r01 | 3586 | 15.1% | 15.2% | 17.3% |
| r21 | 600 | 3.5% | 3.3% | 5.0% |
| r20 | 2196 | 5.7% | 3.0% | 4.5% |
| r00 | 5008 | 16.1% | 16.1% | 17.5% |
| r10 | 2781 | 4.9% | 4.5% | 4.8% |
| r12 | 400 | 2.8% | 3.8% | 3.8% |
| r02 | 2179 | 13.4% | 12.8% | 12.6% |
| r22 | 1826 | 24.9% | 32.0% | 32.5% |
| hfs | 7635 | 3.8% | 4.5% | 4.8% |
| hfr | 7635 | 26.0% | 37.1% | 37.1% |
| i05a | 2609 | 30.7% | 33.0% | 31.2% |
| i05u | 7515 | 71.7% | 73.1% | 74.1% |
| i15a | 6785 | 64.3% | 66.5% | 64.0% |
| i15u | 5558 | 36.8% | 38.4% | 40.7% |
| i25a | 7635 | 87.1% | 87.0% | 87.7% |
| m05u | 11769 | 93.6% | 94.9% | 94.9% |
| m15a | 1129 | 27.2% | 27.4% | 33.2% |
| m15u | 11765 | 77.5% | 79.5% | 82.0% |
| m25a | 8010 | 48.5% | 50.8% | 53.6% |
| m25u | 10481 | 55.2% | 59.4% | 61.5% |
| m35a | 11522 | 68.9% | 71.6% | 74.1% |
| m45a | 11763 | 84.1% | 85.9% | 89.0% |
| m45u | 1846 | 21.5% | 26.5% | 28.9% |

**Uygulanan:** 8 Lig bazlı (Grup) + genel büzme(030) (büzme 10-120 arası fark gürültü düzeyinde; ortadaki 30 alındı, en iyi sayıya göre seçilmedi).

## Uygulanan formülde kestirim ≥%70 olan seçimler, türe göre (test dönemi)
| Tür | Sayı | Gerçek tutma | Kestirim ort. |
|---|---|---|---|
| m05u | 11769 | 93.6% | 92.9% |
| m45a | 11763 | 84.1% | 86.6% |
| m15u | 10855 | 78.1% | 76.8% |
| m35a | 8578 | 71.1% | 75.4% |
| i25a | 7635 | 87.1% | 88.3% |
| i05u | 4986 | 72.7% | 73.5% |
| i15a | 1020 | 64.2% | 71.9% |
