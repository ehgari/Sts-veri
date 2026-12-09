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
