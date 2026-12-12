# STS veri

- `index.html`: STS uygulaması (https://ehgari.github.io/Sts-veri/).
- Veri, GitHub Actions ("Gecmis veriyi guncelle", her gün) ile toplanır ve **`data` dalına** yazılır (her seferinde tek commit, depo şişmez):
  - `sts-data.json` (tüm geçmiş), `sts-recent.json` (son 14 gün), `coverage.txt` (hangi lig/kupada kaç maç, İY'li kaç maç, çalışma günlüğü)
  - `pre/`: telefonda hız için hazır başarı sayımları (hesap kartları, Son 1–10 ve Dönemsiz paket dahil)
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

## 16.0
- Performans: sekme değişince yeniden hesap yok (ayar aynıysa), sadece açık sekme çizilir, diğer pencere tabloları arka planda gelir, ağ beklemesi yerel yüklemeyle paralel.
- Ayarlar sekmesi: 4 tema (Antrasit, Gece, Gün, Krem), yazı boyutu, filtre aç/gizle ve varsayılan, kart alanları, En iyi N, varsayılan tür/son N/dönem, canlı yenileme, seçim yedekle/geri yükle, link paylaş.
- ⚡ Güçlendir = "Seçilen protokoller" listesi (tür bazlı, kendi adıyla kaydedilir); ★ favori; Maç Havuzu'nda "Sadece seçilen / favori" ve kendi "iki pencere uyumu" kuralları.
- Tam isabet: biten maçta tutan herhangi bir protokol; bekleyen/canlıda "tam isabet ihtimali".
- Üretim/Tara: onay sorusu + ■ Durdur. Veri: Canlı getir (sadece canlı maçlar, API-Football geçmişe dokunmaz).
- Yeni üreteç TİT / TİTD (Tam isabet takibi, `titDiscover`, sadece Action'da çalışır) ve genişletilmiş KRM uyumu (L/Ş aileleri, O/X kart uyumu).
- Testler: `scripts/uyum_test.js` (5=8, 4=6 vb.), `scripts/tit_test.js`; çıktılar `scripts/sonuc/`.

[Güncel hesap protokolleri ve tanımları](docs/PROTOKOLLER.md)
