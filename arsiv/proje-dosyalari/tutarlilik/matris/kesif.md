# Denklem keşfi — tüm türler (2026-12-10) · bahis oranı yok, kod/GitHub/API değişmedi
Veri: 56.892 maç (data dalı, 2022-08→2026-12). Sızıntısız: her maç sadece öncesiyle. Eski %75'te kuruldu, yeni %25 iki yarıda (~28'er hf) doğrulandı.

## Matris (1013 hücre)
- Veri: EK,EZ,EG,DK,DZ,DG,AK,AG ve T'li hali (aynı turnuva). Ev/dep çiftleri: EKDK, EZDZ, EGDG, EKDG, EGDK; A setleri tek.
- Son N × dönem (23 kombinasyon): 10hf 1/3/5/7/10 · 1ay 1/3/5 · 2ay 3/5/7 · 6ay 5/7/10/20 · 1y 7/10/20/40 · 4y 10/20/40/90 (N'in en az yarısı yoksa boş).
- Hesap: O ortalama (at+yedi)/2 · X çarpım at×yedi/lig · L lig oranlı (konuma göre lig ev/dep ortalamasına oranla) · Ş eşleştirme √(at×yedi). İY ve MS ayrı λ → Poisson ile her sınıfın olasılığı. + Lig (1y) hücresi.
- Lig ayrı denklem olarak çalıştırılmadı; lig ortalaması L/X hesabında ve Lig hücresinde.

## Yöntem (mevcut üreteçlerden farklı)
- DN = DENKLEM üreteci: sınıf başına 1013 hücreden en ilişkili 120'si → seyrek (L1) lojistik denklem, en çok 12 halka, ağırlıklı toplam. Skor eşiği eğitimde "en yüksek %q" (q=0.5..30).
- DA = DENKLEM AĞACI üreteci: aynı hücrelerle karar ağaçları toplamı (doğrusal olmayan kesişimler). Koda dökmesi DN'den zor.
- Geçme şartı: iki yarıda da yarı başına ≥15 maç, başarı ≥ taban+10 puan (nadir sınıfta ≥2×taban), KR karma tabanını (tüm hücrelerin ortalama olasılığı, aynı hacim) iki yarıda da ≥2 puan geçmek, eğitimden düşüş ≤12 puan.
- Şans kontrolü: eğitim sonuçları karıştırılıp aynısı yapıldı → 7 türün hiçbirinde geçen yok (gerçekte 35). Bulunanlar şans değil.
- "UY-dışı" sütunu: seçilen maçlardan hücrelerin %90'ından azının aynı sonucu verdiği (uyum üretecinin yakalamadığı) kısım. ZN çakışması ölçülmedi.

## Doğrulananlar
Kod: ÜRETEÇ-anaprotokol-TÜR.no (ana halka = en ağır terim; diğer halkalar açıklamada, ağırlık standart sapma başına).
| Tür sınıf | Kod | Yeni Y1 / Y2 (n) | Eğitim | Maç/hf | Taban | KR karma Y1/Y2 | UY-dışı (n) | Eşik | Halkalar |
|---|---|---|---|---|---|---|---|---|---|
| MS 1 | DN-O40EGDGT-MS1.1 | %80 / %74 (360/328) | %77 | 12.1 | %44 | %76 / %70 | %77 (133) | ilk %5 | O40EGDGT·4y(+0.20), O20EGDGT·4y(+0.17), O10EGDGT·4y(+0.05), O10EGDG·4y(+0.03)
| MS 1 | DA-O40EGDGT-MS1.1 | %81 / %73 (330/283) | %80 | 10.8 | %44 | %76 / %70 | %74 (125) | ilk %5 | ağaç; ana halka DN ile aynı
| MS 1 | DA-O40EGDGT-MS1.2 | %74 / %69 (681/653) | %74 | 23.5 | %44 | %71 / %66 | %66 (385) | ilk %10 | ağaç; ana halka DN ile aynı
| MS 2 | DA-O20EGDGT-MS2.1 | %49 / %49 (1369/1353) | %52 | 48.0 | %30 | %47 / %47 | %49 (2722) | ilk %20 | ağaç; ana halka DN ile aynı
| IYS 1 | DN-O40EGDGT-IY1.1 | %64 / %63 (86/86) | %61 | 3.0 | %34 | %57 / %58 | %59 (117) | ilk %2 | O40EGDGT·4y(+0.17), O10EGDG·4y(+0.06), O20EGDGT·4y(+0.06), O10EZDZT·4y(+0.03)
| IYS 1 | DN-O40EGDGT-IY1.2 | %57 / %57 (263/242) | %56 | 8.9 | %34 | %52 / %54 | %56 (421) | ilk %5 | O40EGDGT·4y(+0.17), O10EGDG·4y(+0.06), O20EGDGT·4y(+0.06), O10EZDZT·4y(+0.03)
| IYS 2 | DN-L40EGDGT-IY2.1 | %38 / %41 (522/521) | %41 | 18.4 | %26 | %35 / %37 | %40 (1043) | ilk %10 | L40EGDGT·4y(+0.12), O20EGDGT·4y(+0.11), O10EGDG·4y(+0.06), L90EGDGT·4y(+0.04)
| IYS 1 | DA-O40EGDGT-IY1.1 | %58 / %57 (177/175) | %68 | 6.2 | %34 | %52 / %54 | %56 (274) | ilk %5 | ağaç; ana halka DN ile aynı
| IYS 1 | DA-O40EGDGT-IY1.2 | %48 / %48 (836/880) | %55 | 30.3 | %34 | %43 / %43 | %47 (1595) | ilk %20 | ağaç; ana halka DN ile aynı
| IYS 2 | DA-L40EGDGT-IY2.1 | %47 / %48 (215/222) | %56 | 7.7 | %26 | %41 / %40 | %47 (437) | ilk %5 | ağaç; ana halka DN ile aynı
| IYS 2 | DA-L40EGDGT-IY2.2 | %39 / %43 (449/465) | %49 | 16.2 | %26 | %35 / %37 | %41 (914) | ilk %10 | ağaç; ana halka DN ile aynı
| IYMS 1/1 | DN-O40EGDGT-IYMS1/1.1 | %58 / %53 (229/215) | %52 | 7.8 | %27 | %49 / %47 | %53 (369) | ilk %5 | O40EGDGT·4y(+0.19), O10EGDG·4y(+0.11), O20EGDGT·4y(+0.06), O10EZDZT·4y(+0.05)
| IYMS 1/1 | DN-O40EGDGT-IYMS1/1.2 | %49 / %49 (482/447) | %47 | 16.4 | %27 | %45 / %45 | %48 (845) | ilk %10 | O40EGDGT·4y(+0.19), O10EGDG·4y(+0.11), O20EGDGT·4y(+0.06), O10EZDZT·4y(+0.05)
| IYMS 2/2 | DN-O40EGDGT-IYMS2/2.1 | %38 / %42 (219/205) | %41 | 7.5 | %17 | %34 / %37 | %40 (424) | ilk %5 | O40EGDGT·4y(+0.18), O20EGDGT·4y(+0.16), O10EGDG·1y(+0.10), O10EGDGT·4y(+0.02)
| IYMS 2/2 | DN-O40EGDGT-IYMS2/2.2 | %32 / %36 (491/487) | %36 | 17.3 | %17 | %29 / %31 | %34 (978) | ilk %10 | O40EGDGT·4y(+0.18), O20EGDGT·4y(+0.16), O10EGDG·1y(+0.10), O10EGDGT·4y(+0.02)
| IYMS 1/1 | DA-O40EGDGT-IYMS1/1.1 | %59 / %64 (66/55) | %69 | 2.1 | %27 | %55 / %61 | %59 (74) | ilk %2 | ağaç; ana halka DN ile aynı
| IYMS 1/1 | DA-O40EGDGT-IYMS1/1.2 | %55 / %55 (177/154) | %62 | 5.9 | %27 | %49 / %47 | %53 (262) | ilk %5 | ağaç; ana halka DN ile aynı
| IYMS 2/2 | DA-O40EGDGT-IYMS2/2.1 | %34 / %36 (429/407) | %42 | 14.8 | %17 | %29 / %31 | %35 (836) | ilk %10 | ağaç; ana halka DN ile aynı
| IYMS 2/2 | DA-O40EGDGT-IYMS2/2.2 | %29 / %31 (815/828) | %35 | 29.0 | %17 | %26 / %28 | %30 (1643) | ilk %20 | ağaç; ana halka DN ile aynı
| IYAU 0.5Ü | DN-L90EGDG-IY0.5Ü.1 | %90 / %91 (30/22) | %84 | 0.9 | %72 | %80 / %87 | %90 (52) | ilk %0.5 | Lig·1y(+0.10), L90EGDG·4y(+0.06), L40EGDGT·4y(+0.04), X20EGDGT·6ay(+0.02)
| IYAU 0.5Ü | DN-L90EGDG-IY0.5Ü.2 | %86 / %92 (50/60) | %84 | 1.9 | %72 | %81 / %82 | %89 (110) | ilk %1 | Lig·1y(+0.10), L90EGDG·4y(+0.06), L40EGDGT·4y(+0.04), X20EGDGT·6ay(+0.02)
| IYAU 1.5Ü | DN-L90EGDG-IY1.5Ü.1 | %68 / %52 (50/50) | %51 | 1.8 | %36 | %56 / %35 | %60 (100) | ilk %1 | Lig·1y(+0.08), L90EGDG·4y(+0.06), L40EGDGT·4y(+0.04), L20EGDG·6ay(+0.02)
| IYAU 1.5Ü | DN-L90EGDG-IY1.5Ü.2 | %78 / %50 (27/20) | %54 | 0.8 | %36 | %62 / %21 | %66 (47) | ilk %0.5 | Lig·1y(+0.08), L90EGDG·4y(+0.06), L40EGDGT·4y(+0.04), L20EGDG·6ay(+0.02)
| IYAU 2.5Ü | DN-L90EGDG-IY2.5Ü.1 | %33 / %29 (45/51) | %17 | 1.7 | %13 | %15 / %21 | %31 (96) | ilk %1 | Lig·1y(+0.11), L90EGDG·4y(+0.03), L20EZDZ·4y(+0.03), L40EGDGT·4y(+0.03)
| IYAU 2.5Ü | DN-L90EGDG-IY2.5Ü.2 | %35 / %29 (23/24) | %18 | 0.8 | %13 | %23 / %13 | %32 (47) | ilk %0.5 | Lig·1y(+0.11), L90EGDG·4y(+0.03), L20EZDZ·4y(+0.03), L40EGDGT·4y(+0.03)
| MSAU 2.5A | DN-L40EGDG-MS2.5A.1 | %60 / %60 (505/392) | %62 | 15.8 | %46 | %57 / %56 | %60 (894) | ilk %10 | Lig·1y(+0.13), L40EGDG·4y(+0.07), L20EGDGT·4y(+0.04), X40EKDK·4y(+0.03)
| MSAU 3.5A | DN-L40EGDGT-MS3.5A.1 | %90 / %87 (162/121) | %87 | 5.0 | %69 | %83 / %84 | %88 (282) | ilk %2 | Lig·1y(+0.13), L40EGDGT·4y(+0.08), L90EGDG·4y(+0.04), L20EGDG·6ay(+0.03)
| MSAU 3.5Ü | DN-L40EGDGT-MS3.5Ü.1 | %60 / %61 (47/120) | %52 | 2.9 | %31 | %53 / %53 | %60 (167) | ilk %0.5 | Lig·1y(+0.13), L40EGDGT·4y(+0.08), L90EGDG·4y(+0.04), L20EGDG·6ay(+0.03)
| MSAU 3.5Ü | DN-L40EGDGT-MS3.5Ü.2 | %52 / %60 (84/199) | %50 | 5.0 | %31 | %45 / %50 | %58 (283) | ilk %1 | Lig·1y(+0.13), L40EGDGT·4y(+0.08), L90EGDG·4y(+0.04), L20EGDG·6ay(+0.03)
| MSAU 2.5A | DA-L40EGDG-MS2.5A.1 | %60 / %59 (493/393) | %69 | 15.6 | %46 | %57 / %56 | %60 (884) | ilk %10 | ağaç; ana halka DN ile aynı
| MSAU 3.5A | DA-L40EGDGT-MS3.5A.1 | %86 / %87 (107/91) | %93 | 3.5 | %69 | %83 / %84 | %86 (197) | ilk %2 | ağaç; ana halka DN ile aynı
| IYskor 2-0 | DN-O40EGDG-IY2-0.1 | %21 / %22 (96/88) | %21 | 3.3 | %8 | %14 / %19 | %21 (184) | ilk %2 | O40EGDG·4y(+0.08), O40EGDGT·4y(+0.07), O90EGDGT·4y(+0.05), O20EGDGT·4y(+0.04)
| MSskor 0-1 | DN-O10EKDKT-MS0-1.1 | %17 / %16 (41/38) | %13 | 1.4 | %7 | %7 / %0 | %16 (79) | ilk %0.5 | O10EKDKT·4y(+0.07), L40EGDGT·4y(+0.07), Ş5EZDZT·10hf(+0.04), L20EZDZT·4y(+0.04)
| MSskor 2-0 | DN-Ş20EGDGT-MS2-0.1 | %14 / %19 (168/91) | %13 | 4.6 | %7 | %11 / %9 | %15 (259) | ilk %2 | Ş20EGDGT·6ay(+0.07), O20EGDGT·1y(+0.04), O40EGDGT·1y(+0.03), Ş40EGDK·4y(+0.03)
| MSskor 0-3 | DN-O20EGDGT-MS0-3.1 | %8 / %10 (39/21) | %19 | 1.1 | %2 | %0 / %4 | %8 (60) | ilk %0.5 | O20EGDGT·1y(+0.11), O40EGDGT·4y(+0.07), L40EZDZT·4y(+0.06), Ş10EGDG·1y(+0.06)

## Bulunamayanlar
MS X, İYS X, tüm 1/2-2/1 dönüşleri ve X'li İY/MS'ler, 0-0 (MS 0.5A), İY 0.5/1.5/2.5 Alt, MS 0.5/1.5/2.5Ü ve 0.5/1.5A, çoğu skor (İY'de sadece 2-0, MS'de 0-1, 2-0, 0-3 zayıf/az maç).

## Değerlendirme
- Kazanç küçük ama tutarlı: DN/DA, KR karmayı aynı hacimde genelde 2-8 puan geçiyor; en net: İYS 1 (%63-64 vs %57-58), İY/MS 1/1 (%58/53 vs 49/47), İYS 2 DA (%47-48 vs 40-41), MS 3.5A (%87-90 vs 83-84), İY 2.5Ü (%29-33 vs 15-21, az maç).
- Ağır halkalar hep uzun pencere + aynı turnuva: O40EGDGT·4y, O20EGDGT·4y; Ü/A'da Lig + L90EGDG·4y. Kısa dönem halkaları küçük katkı.
- Uyarı: İY 1.5Ü ve MS skor 0-3 yarılar arası oynak / eğitimden sapmalı, protokole şimdilik alma. MS 1 DN: UY ile büyük ölçüde aynı maçlar (UY-dışı %77, 133 maç).
- Öneri: DN yeni üreteç olarak eklenir (ağırlık+eşik JSON'dan, kodu kolay). DA isteğe bağlı (daha ağır kod, kazanç DN'ye yakın).

## Dosyalar
kesif_denklem.json (DN denklemleri: hücreler, ağırlık, ortalama/sd, boş değer medyanı, sabit, eşik) · kesif_build.py, kesif_dn.py, kesif_ozet.py (betikler; ara veri /home/user/mx, kalıcı değil).
