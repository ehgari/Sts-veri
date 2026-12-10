# STS veri

- `index.html`: STS uygulaması (https://ehgari.github.io/Sts-veri/).
- Veri, GitHub Actions ("Gecmis veriyi guncelle", her gün) ile toplanır ve **`data` dalına** yazılır (her seferinde tek commit, depo şişmez):
  - `sts-data.json` (tüm geçmiş), `sts-recent.json` (son 14 gün), `coverage.txt` (hangi lig/kupada kaç maç, İY'li kaç maç, çalışma günlüğü)
  - `pre/`: telefonda hız için hazır başarı sayımları (sabit protokoller 1-9 × son 3-9 × 4 dönem)
  - `archive/`: kaynakların biriken arşivi (API-Football günlük maçlar, ESPN aylık parçalar)
- Kaynaklar (hepsi ücretsiz): football-data.co.uk (22 ana lig İY+MS; 16 ek lig sadece MS), openfootball (UEFA, İY+MS),
  API-Football (secret `APIFOOTBALL_KEY`; sadece dünün maçları, günde 1 istek),
  ESPN herkese açık skor servisi (tüm ESPN futbol ligleri, son 4 yıl, her çalışmada biraz).
- Elle çalıştırma: Actions > "Gecmis veriyi guncelle" > Run workflow.

## 15.1 (keşif ürünleri, L/Ş aileleri)
- Hesap aileleri: O (ortalama), X (çarpımsal), **L** (lig oranlı), **Ş** (eşleştirme √). Üreteçler: OEN/XEN/**LEN/ŞEN**, OFLT/XFLT/**LFLT/ŞFLT**.
- `scripts/kp_build.py`: `scripts/kp/` altındaki bulgulardan (DN/KŞ denklem ve kuralları, ZN zincirleri, UY uyum, KŞ 0-0) ürün listesini üretir, `index.html` içindeki `KPDATA` bölümüne yazar. Ürünler her maçta 40/90 maçlık hücrelerle hesaplanır (`kFire`).
- Eski standarttaki üretilmiş ürünler taşınmaz (standart 15): ilk açılışta/üretimde silinir, "Üret" yeniden üretir.
- Hâlâ eklenmeyenler: DA, DNDA, AĞ, AĞK (bulgu var ama model/eşik kaydı yok), kesif ZN satırları (kayıtlı model yok).
