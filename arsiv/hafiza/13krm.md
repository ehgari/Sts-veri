---
name: 13KRM final protokol formülü
description: 13KRM (final karma) tanımı, formülü, test sonuçları; 13KRM kodlanırken oku
---
# 13KRM = Poisson yığınlama (stacking) modeli (tasarım 2026-12-09, test edildi, KOD YOK, "yap" bekliyor)
Girdi z (standartlaştırılmış, eğitim ort/std ile): 9 protokol (1E..9EOD) × x∈{3,6,9} × {İY ev, İY dep, MS ev, MS dep} ortalamaları (eksikse aynı x'in 9EOD değeri) + 9 eksik-veri bayrağı + 17 durum özelliği (form farkı ev-dep puan son5; atılan/yenen gol; gol trendi son3-son9; son3 toplam gol; ev/dep İY önde bitirme; ev/dep galibiyet; ev/dep gol yememe; İY golsüz oranı; ev/dep geri dönüş; ev/dep önde iken kaybetme; karşılıklı maç gol farkı) + lig ortalamaları (MS gol, İY gol, ev gol, dep gol) + sabit 1.
Formül: λ_k = exp(w_k · z), k ∈ {İY ev, İY dep, MS ev, MS dep}. w_k: Poisson regresyonu, L2 ceza 10, Newton (IRLS) ~25 adım, geçmiş biten maçlarla.
İY skor olasılığı P(h,a)=Pois(h;λİYev)·Pois(a;λİYdep), Dixon-Coles düzeltmesi ρ=-0.05 (0-0,1-0,0-1,1-1). MS: Pois(λMSev)·Pois(λMSdep), ρ=0. 2. yarı λ = max(λMS-λİY, 0.05) → İY/MS (1/1, 2/1...) ortak olasılığı. Izgara 0..6.
Tahmin: her türde en olası sonuç; gösterilen başarı = modelin olasılığı (kalibre: 1/1 tahmin %57.5 gerçek %57.7; 3.5Ü %47 / %44.6).
Olay türleri (1/1, 2/2, İY2.5Ü, MS3.5Ü, 0.5A) sadece olasılık eşiğin üstündeyse (eşik doğrulama döneminde seçildi, ~en yüksek %1-6).
Telefonda: katsayılar (4×~140) bir kez hesaplanır/saklanır; her maç = 4 nokta çarpımı + 49 hücre → hafif. Yeniden eğitim (Newton, 30k maç) birkaç saniye; GitHub'da da yapılabilir.
# Test (eğitim 2022-25, test 2025/26; en iyi tek protokol → 13KRM)
İY skor 28.1→28.9 (en güvenli %20: 32.1); MS skor 11.9→12.1 (güvenli %20: 12.8); İYS 40.6→41.9 (45.7); MS 1X2 40.5→46.8 (güvenli %20: 60.0, ~40 maç/hf); 1/1 40.5 (11UYM 50)→57.7 ~2.3/hf; 2/2 36.4→38.2 ~2.2/hf; İY2.5Ü 17.6→21.1 ~2.9/hf; MS3.5Ü %44.6 ~8.6/hf (tek protokol %53.5 ama ~1.8/hf); 0.5A 6.1→8.9 ~13/hf. 1/2 ve 2/1: kazanç yok (~%3-4).
Python test betikleri: proje dosyaları sts/analiz/ (k12.py veri, f2.py durum özellikleri, pois.py model, pois_ev.py değerlendirme).
Alternatif (hücre-Bayes ağırlıklı oylama, k=30) denendi: Poisson'dan zayıf.
- 5=8 uyum testi (16:30, Skor Analiz gözlemi): genel (ev/dep ayrımsız son N) ve 71EO2D'de 5 ile 8 aynı skor → isabet ≤+1 puan, ~105-110 maç/hf; lig farkları gürültü. Genel yöntem 1/1'de iyi (%44-48 vs 38) → 13KRM'ye ek girdi adayı; MS1X2'de ev/dep ayrımlı daha iyi.
