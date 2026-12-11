# STS (Skor Tahmin Sistemi) — DEVİR BELGESİ
**ÖNCE §10-§14'ü oku (en güncel). §1-§9 geçmiştir; çelişirse §10-§14 geçerli.**
Tarih: 2026-12-11. Kaynak: proje notları + repo. Doğrulanmayan yerler "(doğrulanmadı)" diye işaretli. Ayrıntı için repo: `README.md`, `scripts/`, proje notları (bekleyenler, protokoller, bulgular).

## 1. Kullanıcının istediği
**Amaç:** Futbol maçları için tutarlı tahmin üreten, tek dosya HTML/JS PWA. Türler: MS/İY skor, 1/2-2/1 dönüşler, 1/1, 2/2, MS 3.5Ü, İY 2.5Ü, 0.5 alt (0-0), MS 1X2, İYS. Hedef: tutarlı (ileri testte geçen) protokoller, her türde.
**KESİN kurallar:**
- Sadece kullanıcı kelimesi kelimesine **"yap"** yazınca iş/kod/test/GitHub başlar. Şikayet, soru, ekran görüntüsü, "beklemeye gerek yok" ONAY DEĞİL: sadece not al.
- "yap" gelince işin TAMAMI tek seferde, yeni KISA thread'de; ara tur/ara onay yok. Küçük notları thread'lere tek tek gönderme, biriktir. Uzun sohbeti sürdürme (token = önbellek okuma; haftalık hak bitiyor).
- Her zaman ucuz model (Sonnet; koordinatör de Sonnet).
- ÇOK kısa, sade Türkçe (2-3 satır). Uzun liste okuyamıyor. Uydurma yok, abartılı vaat yok, doğrulanmayanı söyle; kapsam/eksik konusunda açık ol (veri "tamam" denip eksik çıkınca çok kızdı).
- **Bahis oranları ASLA kullanılmaz.** **API-Football'a dokunma** (100 istek/gün sadece uygulamanın dün/bugün/yarın kullanımı; geçmiş çekimi YASAK). Ücretli API önerme.
- **Sadece mobil** kullanıcı: GitHub Actions "Run workflow" telefonda görünmüyor → doğrudan link ver, "Masaüstü sitesi" de; mümkünse thread kendisi tetiklesin/birleştirsin (PR'ı main'e aç, önce kendin birleştirmeyi dene, engellenirse tek link).
- Elle yapabileceği basit adımları kullanıcıya bırak. Baştan başlamayı teklif etme, mevcut kodu baz al.
- Yeni özel istemediği şeyi ekleme (ör. "Tam isabet bilgi satırı", tuttu/tutmadı ekranı İSTEMEDİ).
- Kod yazmadan önce: aynı adlı fonksiyon çakışması kontrolü (`grep -o 'function [A-Za-z0-9_]*' index.html | sort | uniq -d`); rapordan önce gerçek veriyle (data dalı) headless denetim.

## 2. Sistem
- **Uygulama:** https://ehgari.github.io/Sts-veri/ (PWA, çevrimdışı çalışır). **Repo:** https://github.com/ehgari/Sts-veri (public, main). Dosya: `index.html` (tek dosya), `sw.js`, `manifest.webmanifest`, `scripts/`.
- **Veri** `data` dalında (tek commit, force push): `sts-data.json` (tüm geçmiş), `sts-recent.json` (14 gün), `coverage.txt`, `pre/` (hazır sayımlar), `archive/`, `gen.json` (üretilmiş protokoller). Veri: 56.892 maç, 2022-08→2026-12.
- **Kaynaklar (ücretsiz):** football-data.co.uk (22 ana lig İY+MS; 16 ek lig sadece MS), openfootball (UEFA), ESPN açık skor servisi (anahtarsız, tek gün `soccer/all/scoreboard?dates=GÜN`, son 10 gün), API-Football (secret `APIFOOTBALL_KEY`, sadece dün 1 istek + uygulamada dün/bugün/yarın + canlı).
- **Workflow'lar** (https://github.com/ehgari/Sts-veri/actions):
  - "Gecmis veriyi guncelle" = `data.yml` — https://github.com/ehgari/Sts-veri/actions/workflows/data.yml (cron 04:00/16:00 UTC; veri + hazır hesap + gen.json).
  - "Ana uretec (dongu + kapsam)" = `ana.yml` — https://github.com/ehgari/Sts-veri/actions/workflows/ana.yml (ÖZ→AĞN döngüsü; elle çalıştır: tam=0, tur=6).
  - "Denklem kesfi" = `kesif.yml` — https://github.com/ehgari/Sts-veri/actions/workflows/kesif.yml
- **PR geçmişi (hepsi birleşti, #1-#31):** #1 UEFA+günlük arşiv · #2 12.3 tek filtre, 14ZİNCİR · #3 13.0 yeni protokol seti+üreteçler · #4 14.0 tüm lig geçmişi+hazır hesap · #5-#7 sızıntı düzeltme, tek yüzde, ortak filtre · #8 14.4 M seti+sürekli üretim · #9 14.5 X seti, 11ENO6/X6, 12UYO/X · #10-#13 Seçimlerim (çok seçim, tam ekran pencere) · #14 denklem keşfi Actions · #15 15.0 yeni kod standardı · #17 15.2 AĞ/DA/DNDA/AĞK + KŞ 0-0 · #18 ZN · #19 15.4 Maç Havuzu veri, tema, hız, bölümler · #20 çift maç (bulanık eşleştirme) · #21 16.0 Ayarlar, performans, TİT · #22-#24 16.1 ana/alt protokol kuralı, UY destek, ekran düzeltmeleri · #25 ileri test + sistem başarısı + AĞN/ana üreteç · #26 ÖZ üreteci + kalibrasyon · #27-#28 ana.yml düzeltmeleri · #29 protokol kartı tür gizleme · #30 açılış takılması (ağır hesap telefondan çıktı) · #31 hesap telefonda kalıcı + Hesapla/Yenile.
- **Ekranlar:** Genel, Maç Havuzu (filtreler, tarih, canlı), Seçimlerim (ana kart + tam ekran "Seçimler" penceresi, aktif/pasif), Protokol (bölümler: Üreteçler → Protokoller → Alt protokoller → Hesaplama kartları → Veriler; sıralanabilir), Veri/API (Canlı getir), Ayarlar (4 tema, yazı boyutu, filtre aç/gizle ve varsayılan, kart alanları, En iyi N, canlı yenileme, yedekle/geri yükle, Hesapla/Yenile).
- **Ekran kuralları:** filtre paneli sabit açık, her sekme kendi filtresini tutar (Ayarlar'da varsayılan); kartta TEK yüzde = o protokolün ileri test başarısı; kart sağ üst = bu maçta aynı sonucu veren tüm protokollerin birlikte isabeti; tür=Tümü sıralaması lift (türün ortalamasına oran); zayıflar silik/"zayıf" (silinmez); "Tam isabet" filtresi Protokol + Maç Havuzu'nda (Seçimlerim'de yok); tür paneli: Üst/Alt tek grup, İY'ler bir arada, MS'ler bir arada, listede olmayan türler sönük; varsayılan filtre: Bekleyen, Tüm ligler, Başarıya göre, Bugün, Tür Tümü, Son 9, 2 yıl, Genel, Eksik gizle.

## 3. Protokol standardı
**4 kat:** (1) **Veri** (EK, DK, EZ, DZ, EG, DG, AK, AG; sonuna T = aynı turnuva → 16 veri; E ev, D dep, A karşılıklı; K kendi konumu, Z zıt, G genel; son 10 maç) · (2) **Ana protokol** = hesap + pencere sayısı + veri, bitişik: `O7EKDK`, `X7EKDK`, `L7EKDK`, `Ş7EKDK` (hesap harfini asla atlama) · (3) **Protokol** = üretecin bulduğu sistem: `ZN-O7EKDK`, `OEN10`, `XFLT` · (4) **Alt protokol**: `ZN-O7EKDK-MS1.3` (ad = ÜRETEÇ-PROTOKOL-ALT).
**Hesap harfleri:** O ortalama · X çarpımsal/Maher (hücum×rakip savunma/lig ort., çapraz) · L lig oranlı · Ş eşleştirme (√). Pencere min 3, max 9 (kartlar 9). İki takımdan birinin uygun maçı N ise sadece x≤N hesaplanır (eksik veriyle bölme yok). Ev takımı EVDE, dep DEPTE. Yuvarlama: skor için "ikisi aşağı (floor)", MS1X2/3.5Ü için baz yukarı.
**Sabit ana protokoller (1-9 kaynak):** 1E ev evde son N ort · 2D dep depte · 3ET (1E + aynı turnuva) · 4TD · 5ED karşılıklı · 6ETD (5ED+turnuva) · 71EO2D (1E ve 2D ort) · 83TO4D (3ET ve 4TD ort) · 9EOD (1-8 ort; mevcut olanların ortalaması). X seti: X1E..X6ETD, X71EX2D, X83TX4D (çapraz), X9EOD, X9EXD. Karşılık adları: 9EOD→HEP, X9EOD→HEPO, X9EXD→HEP (kullanıcı teyit etmedi).
**Üreteçler (kendi yönteminde sürekli tarar, ürünleri sisteme ayrı protokol olarak girer; kartta yakalanan maç listesi yok):**
- **EN** (OEN/XEN/LEN/ŞEN): en iyi en fazla N (≤10) protokolün düz ortalaması, kendi hesap ailesinden. (Eski 11EN6: en iyi ≤6.)
- **FLT** (OFLT/XFLT/LFLT/ŞFLT): her tür için en yüksek başarılı sistemi seçer, kendi ailesinden.
- **UY** (uyum): protokoller aynı sonucu verince; kademeli (skor→İY/MS→MS/İYS→Ü/A); skor = uyuşanların ortalaması; UYO düz, UYX çapraz. Alt protokollerden de destek alır.
- **KRM** (13KRM, karma): Poisson yığınlama (9 protokol×x∈{3,6,9}×4 değer + 17 durum özelliği + lig ort.; Dixon-Coles ρ=-0.05; L2=10). Her maçta her tür; olay türleri eşikle.
- **DN** (ağırlıklı protokol denklemi, seyrek lojistik), **DA** (ağaç), **DNDA** (ikisi): keşif testinden; KRM'yi 2-8 puan geçti.
- **AĞ / AĞK / AĞN**: kullanıcının UZAY/AĞ fikri: her şey düğüm; birlikte doğru sonuç veren maçlarda bağ güçlenir; merkez=%100; en az etkenle tutan tercih; ortak halka = ana protokol, varyantlar = alt protokol. AĞN = etken sayısı sınırsız, çıktılar sonraki turda girdi, ileri testte iyileşme bitince durur.
- **KŞ** (koşul, eski 16 / 0-0): 0-0 koşul kuralları (lig eşiği kalibre: alt %5 → 10hf 2.10, 6ay 2.21, 1y 2.19, 4y 2.18).
- **ZN** (zincir, eski 15): dönem kesişimi/zincirler (MS1X2, 3.5Ü, İYS1, 1/1…).
- **ÖZ** (özellik): her tür×sonuç için TÜM pozitif maçlardan lojistik denklem; zayıfsa "zayıf" işaretli ama ÜRETİLİR ("bulunamadı" kabul değil); kalibrasyon `ozellik/kalibrasyon.json` (k).
- **TİT / TİTD** (tam isabet takibi): yakın dönemde tam tutan protokolleri izler, sızıntısız; sadece Action'da (HEADLESS). Dönemsel kural ayrı alt protokol.
- **Ana üreteç** (`scripts/ana_uretec.js`, `ana.yml`): hangi üretecin hangi türe çalışacağını yönetir, ÖZ→AĞN çıktılarını besler, zayıf türe daha çok tur verir, iyileşme bitince tür durur.
**Kural (20:24):** tüm veride başarılı = ana protokol; bir filtre/grup/dönemde (4.5Ü, son 1 yıl…) başarılı = alt protokol. Başarılı alt protokoller UY ile yeni ana protokol üretimine destek verir. Döngü: üreteç → UY birleştirme → ana/alt protokol → girdi → tekrar (çok etkenli büyüme). İlk tarama tam, sonra sadece yeni veri artımlı.
**[ESKİ — §11'e bak: ileri dönem/"Sistem başarısı" satırı kullanıcı istemedi, kaldırıldı] Sistem başarısı (eski ölçü):** uygulamanın her maçta İLK önerisini oynasaydın isabet; seçili tür/filtre/dönem, sızıntısız ileri test (kural bulunduktan sonraki maçlar). Tüm testler bununla raporlanır. Kalibrasyon: kart % in-sample iyimser → ileri test % gösterilir; geçemeyen protokol elenmez, sırada geriye düşer.
**Doğrulama standardı:** eski %75 kur, yeni %25 iki yarıda (ikisinde de) geçmeli + karıştırma (şans) kontrolü; yarı başına min 15 maç; 40/90 maçlık hücreler.

## 4. Test bulguları (sayılarla)
- Tam skor doğal tavan ~%10-20 (MS skor ~10-12, İY skor ~28); %70-80 gerçekçi değil.
- Pencere 3-9 ≈ 5-10; min 3 maç; max 9. 13BEST/EN6 ≈ 9EOD (±0.4). 9EOD 1-6 ≈ 1-8. Eşleştirme/ortalama: ortalama kalsın.
- 12 pencereli/8100'lü eşleştirme testleri overfit; aynı pencere kalsın.
- 13KRM (test 2025/26): İY skor 28.1→28.9; MS skor 11.9→12.1; İYS 40.6→41.9; MS1X2 40.5→46.8 (güvenli %20: 60, ~40/hf); 1/1 →57.7 (~2.3/hf); 2/2 →38.2; İY2.5Ü →21.1; MS3.5Ü %44.6; 0.5A 6.1→8.9. 1/2 ve 2/1: kazanç yok (~%3-4).
- M/X (Maher) seti vs düz: İY skor 19.7/26.8, MS skor 9.5/9.9, İYS 37.9/39.7, MS 41.0/38.9, 1/1 35.3/34.3. Düz EN6 çaprazdan iyi (İY skor 28.4 vs 16.8).
- Zincirler: MS1X2 2D3=5ED3+uzlaşı %47; 1/1 %50 (~2/hf); 3.5Ü %49.5; İYS %42.3.
- Tutarlılık testi (609 maç): gerçek isabet filtreden bağımsız (MS/Tümü 45-47, İYS 35-39, İY skor 23-27, MS skor 10-12.5, 3.5Ü 36); kart yüzdesi iyimser (Tümü 54-63; Grup/10 hafta en çok şişer); aynı maç filtreler arası ort. 11 puan oynar.
- Matris (56.892 maç): MS1X2 dönem kesişimi %86-89 (~0.4/hf, favori %62-72); MS3.5Ü gollü lig %58-59 (~1.8/hf, taban 31). Skor/İYS/İY-MS favoriyi geçmiyor. Uyum ≥%95: MS ev %64-65 (~12/hf). Zincir: İYS1 81-83, MS ev 78-80, MS dep 74, 3.5Ü 65-77, 1/1 65-80. Yok: İY skor, X, dönüşler.
- 0-0: taban %6.5; tutan tavan %20-30 (az maçta %33-50); daraltma ezber (yeni veride %5). 16-1..16-9 tanımları `sts/tutarlilik/matris/sifir4.md`.
- Keşif (1013 hücre): DN/DA: İYS1 %63-64, 1/1 %53-58, İYS2 %47-48, MS3.5A %87-90 (KR'den +2-8); şans kontrolü 0. Bulunamayan: X'ler, dönüşler, 0-0, çoğu skor.
- 14ÖZEL form kuralı: MS1 %73 (taban 43, ~1/hf), MS2 %56, MS3.5Ü %46, MS2.5Ü %61; fark yok: İY2.5Ü, 0.5A, dönüşler, tam skor.
- İki pencere uyumu (5=8, 4=6, 3=6, 6=9): tam skor ~%10 ≈ kendi tabanı (9EOD 5=8: %10.9/11.4/10.9, taban 10.8/10.6); X3ET/X4TD +1-1.5 puan; kullanıcı "5=8 iyi çalışıyor" diyor, veri gerçek üstünlük göstermiyor.
- TİT: 1512 kombinasyon; İY skor tam isabet taban %27 → %29-30 (+2-3); MS skor 1 kural (+1); TİTD 3 adet, şans olasılığı yüksek.
- Kapsam/dürüst not (PR #25-#26): 0-0 (u05) ve 1/2-2/1 türlerinde yerel 2 turda pozitif ürün yok/az; sistem başarısı tüm türlerde taban civarı. Gerçek Action sonuçları `ozellik/rapor.md`, `kapsam/kapsam.md` (doğrulanmadı).
- Performans: açılış 77 sn (4x yavaş CPU, hazır dosya güncelse 37 sn) — PR #30/#31 sonrası ölçülmedi.

## 5. Açık / bekleyen işler ve bilinen hatalar
(İPTAL: "tuttu/tutmadı" ekranı. YAPILDI olanlar §2 PR listesinde.)
1. **Performans (öncelik):** açılışta telefonda sıfır ağır hesap; hesap Action'da hazır, küçük parça dosyalar; sonuçlar telefonda kalıcı (IndexedDB), Ayarlar'da Hesapla/Yenile + "Son hesap"; günde 1 yenileme (#31'de kısmen kodlandı, telefonda doğrulanmadı).
2. **Kapsam raporu + zayıf türlere hedefli üretim:** 2/1, 1/2, tam skorlar, 0-0, İY/MS 0/0, 0.5A için yeterli protokol yok. İstenen yöntem: o türün gerçekleştiği TÜM maçları topla, ortak özellikleri (etken, lig, form, gol ort.) çıkar → kural adayı → ileri test; zayıfsa "zayıf" işaretle ama üret (ÖZ yapıyor; sonuçlar Actions'ta doğrulanmalı).
3. **Ana üreteç tam çalıştırma:** "Gecmis veriyi guncelle" (PRE_VER p16a) sonra "Ana uretec" (tam=0, tur=6); ÖZ→AĞN şu an tek yönlü; sadece etken kümesi A/B/C seçimi var.
4. **TİT/TİTD** Action'a bağlı değil ("yap" bekliyor).
5. Yapılmayanlar: LFLT/ŞFLT/LEN/ŞEN (uygulamada L/Ş hesabı kısmen), yeni türler MS2.5A/İY1.5Ü silik filtre, "X çapraz = konum bakmadan son N" ailesi, 40/90 hücre motoru tam, eski üreteç ürünleri silme, 55 tekrar kaydı (kullanıcı "dursun").
6. Ad teyidi bekleyen: 9EOD→HEP, X9EOD→HEPO, X9EXD→HEP.
7. 5=8 testi yıl yıl ayrı sonuç isteği (#22'de yapıldı; sonuç `scripts/sonuc/`).
8. Kart başına olasılıkların n'si belirgin olsun; min örnek AYARI istenmiyor. Maç Havuzu yüzde eşiği seçimi (#25'te yapıldı; telefonda doğrulanmadı).
9. **Bilinen hatalar/riskler:** ESPN adları fd adlarıyla farklıysa çift maç (düzeltme sentetik ölçüldü: 20→1, gerçek veriyle doğrulanmadı); telefonda gerçek süre ölçülmedi; Canlı getir API anahtarıyla denenmedi; OS ana ekran ikonu rengi yeniden eklemeyle güncellenir; GitHub'da Claude erişimi "Suspend" olabilir (kullanıcı Unsuspend yapmalı); aynı adlı iki fonksiyon biri ezer (uyarı §1); takım adı eşleşme (AEK 3 ev maçı) kontrolü.

## 6. Yeni projede ilk talimat (kopyala-yapıştır)
```
STS (Skor Tahmin Sistemi) devri. Önce docs/DEVIR.md'yi (repo ehgari/Sts-veri) oku, başka eski sohbeti okuma.
Kurallar: sadece "yap" yazınca iş başlar; şikayet/soru onay değil, not al. "yap" gelince tüm işi tek seferde, kısa Sonnet thread'inde yap.
Çok kısa, sade Türkçe yaz; uydurma ve abartı yok; doğrulanmayanı söyle. Bahis oranı yok, API-Football'a dokunma.
Kullanıcı yalnız telefon: doğrudan link ver. PR'ı main'e aç, birleştirmeyi önce kendin dene.
Bekleyenler: DEVIR.md §5 (öncelik: telefonda sıfır ağır hesap, zayıf türlere üretim).
```

## Arşiv (proje silinse de kaybolmasın)
- `arsiv/proje-dosyalari/` — eski proje klasörü (analiz betikleri, tutarlılık/matris test çıktıları, taslaklar, eski github betikleri). Kök dizindeki canlı kodla aynı olmayan her şey burada.
- `arsiv/hafiza/` — proje hafıza notlarının birebir kopyası (MEMORY.md dizin; kurallar, protokol tanımları, bulgular, bekleyenler, veri kaynakları). Yeni oturum önce `arsiv/hafiza/MEMORY.md` ve `bekleyenler.md` sonunu okumalı.

## 7. Güncelleme (2026-12-11, PR: #35-#38 birleşik + zayıf dönüşüm ürünleri)
- **2/1, 1/2, İY/MS 0/0, İY 0.5 Alt ürünleri EKLENDİ** (kullanıcı önceliği; "taban üstü değil" diye elenmez). Kaynak `scripts/kp/zayif_*` (kesif.py `KESIF_ZAYIF` + `KESIF_CLS`), `kp_build.py` bunları KPDATA'ya katar; kodda "ZAYIF" yazar, uygulamada "zayıf" görünür. Veri sayısı (35.882 İY'li maç): 2/1 = 1012, 1/2 = 826, 0/0 = 5319 ("veri yok" iddiası yanlıştı).
- Geriye dönük test: `node scripts/geriye_test.js sts-data.json "IYMS:2/1,IYMS:1/2,IYMS:X/X,IYAU:0.5A" cikti.md hepsi`. Sızıntısız (KP_CUT 2025-11-06 sonrası).
- Filtre denetimi: `node scripts/filtre_denetim.js sts-data.json` (25 tür, 0 hata).
- Çoklu Tür filtresi: Tür penceresi → "Çoklu seçim…"; hepsi tam renk, bir kısmı silik (.mtp), hiçbiri gizli. Maç Havuzu'nda.
- Kadın ligi: `isim_esle.tag_women` takım adına " (K)" ekler (Guadalajara/Monterrey karışmaz); veri Action'ı çalışınca geçerli.
- İY verisi olmayan ligler (İsveç, Finlandiya, İsviçre, Romanya): bu ligler için İY verisi veride YOK (doğrulandı); yeni ücretsiz İY kaynağı ARANMADI, eksik duruyor. Bu liglerde İY/MS ve İY türleri üretilemez.

## 8. Güncelleme (tür kapsamı, PR: bu dal)
- Keşif artık HER sınıf için ürün verir: `KESIF_ZAYIF=ALL` (taban üstü olmasa da dönemsel en iyi; "zayıf" etiketi). Yeni tür: **İY+MS skor** (`IYMSskor`, 20 sınıf, örn. 0-0/0-0). Ürün sayısı 154 → 284; tüm 75 sınıfın en az 1 ürünü var (MS skor 0-0 hariç hepsi 1+ keşif ürünü).
- Tür/sınıf başına sızıntısız tablo: `docs/TUR_KAPSAM.md` (n, isabet, taban). KP_CUT 2025-11-09 (eğitim sonu).
- Çalıştırma: `.github/workflows/tur.yml` (main'e birleşince Actions'tan elle; yerelde `python3 scripts/kesif.py build/run/rapor`, scikit-learn==1.5.2). Sonra `python3 scripts/kp_build.py`.
- Yapılmayanlar: toplam başarı formülü karşılaştırması, ana üreteç sürekli tarama/artımlı, yeni etken kombinasyonu üreten üreteç. %90 MS/İY: sızıntısız testte yalnız belirli alt kümelerde çıktı (tabloya bak), genel olarak çıkmadı.

## 9. Güncelleme (toplam başarı formülü + KOMB üreteci)
- **Toplam başarı formülü:** zaman sıralı (walk-forward), sızıntısız 19 formül karşılaştırıldı: tüm geçmiş (+büzme/ham/Wilson), kayan 1-2 yıl, üstel azalan ağırlık (yarı ömür 4-52 hafta), lig bazlı, ortalamalar. Rapor `docs/BASARI_FORMUL.md`; betikler `scripts/basari/kayit.js` + `formul_test.js` (50.429 maç, 11,2 milyon tahmin kaydı; test 2025-12 sonrası, ikinci dönem 2026-06 sonrası).
  Sonuç: **son haftalara azalan ağırlık daha iyi çıkmadı** (sonraki dönemde tabana göre artı 1,4-1,7 puan, şimdikinin 2,5'inin altında; bu yüzden kalmadı). **Lig bazlı (Grup) kestirim** her iki dönemde en iyi: tabana göre artı 3,2 / 4,1 puan, şimdikinde 1,2 / 2,5. Uygulandı: `shr()` Grup modunda lig sayımını genel kestirime 30 örnekle büzer; sıralama ve kartta gösterilen yüzde aynı kestirimden gelir. Varsayılan mod Grup oldu (tek seferlik geçiş `v164`). Genel modda formül aynı kaldı.
  Dürüst not: kestirim ≥%70 olan seçimlerin gerçek tutması %82, ama bunlar çoğunlukla Alt/Üst çizgileri (0.5Ü %93, 4.5A %84); skor/MS1X2'de %70 yok. Formüller arası fark 1-3 puan; hiçbiri skor türlerini %70'e taşımıyor.
- **KOMB üreteci** (`scripts/komb_uretec.js`, `.github/workflows/komb.yml`, `ana.yml`'e bağlı): 781 etken hücresini eşik koşullarına çevirir, her tür×sınıf için 1→2→3 etkenli kesişimlere genişletir (1 etken = ana, 2-3 = alt protokol), eğitim dışı doğrulama (n≥25, iki yarıda taban üstü, %95 Wilson alt sınır > taban) geçenleri `gen.json`'a `g:"KOMB"` ürünü yapar; kendi kesim tarihinden sonrası ölçülür. Aynı arama karıştırılmış etiketle de koşar, şansla geçen sayısı raporda yazar. Artımlı: `komb/durum.json` (data dalı) son işlenen günü tutar; 7 günden az yeni veri varsa çıkar; eski ürünler kalır, aynı kural tekrar eklenmez. Cron 06:30/18:30 UTC.
  Kısmi yerel sonuç (7 sınıf, ~2,6 milyon aday): doğrulamayı geçen / şansla geçen: MS1 158/1, İYS1 100/0, MS X 15/1, İYS X 19/0, MS2 116/3, İYS2 67/15, İY/MS 1/1 98/3. Küçük örnekli sınıflarda (2/1, 1/2) geçen azdı (3 gerçek / 1 şans). Tam tarama (tüm 75 sınıf, ~2,5 saat) Action'da.
- **Tür kapsamı Action** çalıştı (tur.yml, 8 tür başarılı), çıktı `scripts/kp` içine alındı, `kp_build.py` ile 286 ürün KPDATA'ya girdi.

## 10. Güncel yapı (2026-12-11, devir anı)
**Kök:** repo ehgari/Sts-veri, dal `main` (Pages: https://ehgari.github.io/Sts-veri/). Kökte: `index.html` (tek dosya uygulama), `sw.js` (servis worker; önbellek adı `sts-app-v164`, her uygulama değişikliğinde artır), `manifest.webmanifest`, ikonlar, `sts-data.json` + `sts-recent.json` (main'dekiler ESKİ/küçük: 33.978 maç; asıl veri `data` dalında; uygulamanın hangisini yüklediği doğrulanmadı), `scripts/`, `docs/`, `donusum/`, `arsiv/`, `archive/`.
**Veri dalı `data`:** `sts-data.json` (57.343 maç, 2022-05→2026-12), `sts-recent.json`, `coverage.txt`, `pre/`, `gen.json` (üreteç ürünleri), `komb/durum.json` (KOMB artımlı durum).
**Action'lar** (`.github/workflows/`): `data.yml` (cron 04:00/16:00 UTC; veri+hazır hesap) · `ana.yml` (ana üreteç ÖZ→AĞN) · `kesif.yml` (denklem keşfi) · `tur.yml` (tür kapsamı) · `zayif.yml` (zayıf türlere hedefli) · `donusum.yml` (DÖN: 2/1, 1/2, 0/0, İY0.5A) · `komb.yml` (KOMB; cron 06:30/18:30 UTC, yeni veri <7 gün ise çıkar). Tam KOMB taraması (~2,5 sa) çalışıyor: https://github.com/ehgari/Sts-veri/actions/runs/48802887043 (devir anında "in_progress"; çıktı doğrulanmadı).
**Önemli betikler:** `scripts/generate.js`, `precompute.js`, `ana_uretec.js`, `komb_uretec.js`, `donusum_uretec.js`, `ozellik_uretec.js`, `kesif.py`, `kp_build.py` (kesif ürünlerini KPDATA'ya katar), `build_data.py`, `isim_esle.py`, `geriye_test.js` (sızıntısız geriye dönük test), `filtre_denetim.js` (25 tür, 0 hata), `basari/` (formül testi). Çakışma kontrolü: `grep -o 'function [A-Za-z0-9_]*' index.html | sort | uniq -d`.
**Merge:** bazı oturumlarda merge izni engelli; repo projeye eklenince yeni thread birleştirebildi. Engelliyse: https://claude.ai/connect-github

## 11. PR'lar #35-#46
- #35 filtre/arayüz: tür filtresi gerçek sonuç, Tam isabet filtresi (tam isabet yoksa maç gösterme), sıralama, istenmeyen not/silik kaldırıldı, Grup/Genel mod etiketi, kart tekrarı. · #36 toplam başarı düzeltmesi (ileri dönem/500 sınırı kalktı: filtredeki tüm biten maçlarda kart protokolünün tutma oranı) + Protokol (i) bilgi ekranı (harf kodları). · #37 DÖN üreteci (dönüşüm 2/1, 1/2, İY/MS 0/0 testi) + Action. · #38 takım adı birleştirme (alias+normalize, ESPN "https:" lig adı düzeltmesi).
- #39 birleşik: #35-#38 + zayıf ürünler (2/1, 1/2, 0/0, İY0.5A; kullanıcı kararı: "taban üstü değil" diye ELENMEZ) + çoklu Tür filtresi (hepsi tam renk, kısmı silik) + kadın ligi " (K)" etiketi (veri Action'ı çalışınca geçerli).
- #40 eksik İY: openfootball ülke ligleri (İsveç, Finlandiya, İsviçre, Romanya, MLS, Brezilya vb.) + maç skoruyla ad eşleme. · #41 Sistem başarısı satırı kaldırıldı, kartta tek yüzde (açık sarı; aynı olasılık aynı ton), sw v162. · #42 tüm türler için ürün: İY+MS skor (20 sınıf), 27 eksik sınıf; 75 sınıfın hepsinde ürün var. · #43 "En iyi 5 yaklaşan maç" sıralaması kartta görünen yüzdeye göre (v163). · #44 açılış koruması: splash 3 sn'de kapanır, init hata yakalama (v164; telefonda doğrulanmadı). · #45 toplam başarı formülü (Grup/lig bazlı varsayılan, `shr()` 30 örnek büzme), KOMB ana üreteci, tür kapsamı çıktısı (`docs/BASARI_FORMUL.md`, `docs/TUR_KAPSAM.md`).
- **#46 AÇIK (birleşmedi):** `docs/VERI_DENETIM.md` (yalnız rapor; kod/veri yok). https://github.com/ehgari/Sts-veri/pull/46
**Toplam başarı (güncel):** kullanıcı ileri dönem/ileri test hesabı İSTEMİYOR. Ölçü: filtreden seçilen biten maçlarda kartın protokolünün tutma oranı; kestirim Grup (lig bazlı, genele büzmeli). Eski ileri-dönem kodu kaldırıldı (doğrulanmadı: telefonda).

## 12. Tür, harf, protokol, üreteç özeti
Ayrıntı §3 geçerli. Ana protokol = geniş görev (1 etken); alt protokol = daha spesifik koşullu (2-3 etken). Alt protokol genel başarıdan bağımsız: DÖNEMSEL sonuç veriyorsa eklenir. **KOMB ana üreteç:** 781 etken hücresi → eşik koşulları → 1→2→3 etkenli kesişim, eğitim dışı doğrulama (n≥25, iki yarıda taban üstü, %95 Wilson alt sınır>taban), karıştırılmış etiketle şans kontrolü; geçenler `gen.json`'a `g:"KOMB"`. Kısmi yerel sonuç: MS1 158/1 şans, İYS1 100/0, MS2 116/3, İYS2 67/15, 1/1 98/3. **Harf anlamları:** E ev, D dep, A karşılıklı, K kendi konum, Z zıt, G genel, T aynı turnuva; O/X/L/Ş hesap (ortalama/Maher/lig oranlı/eşleştirme); EN, FLT, UY, KRM, DN, DA, AĞ, KŞ, ZN, ÖZ, TİT, DÖN, KOMB üreteç adları (§3). Uygulamada Protokol → (i) ekranı.

## 13. KULLANICI KURALLARI (kesin; §1 ile birlikte)
- Başlangıçta bu dosyayı oku; eski sohbeti okuma. İş yalnız kullanıcı "yap" yazınca başlar (şikayet/soru onay değil, not al). "Geldiğimde bitmiş olsun / token harcama" gibi açık çalışma izni de onaydır.
- ÇOK kısa, sade Türkçe. Tablo, uzun yazı, bahane yok. Uydurma/abartı yok; doğrulanmayanı söyle. Kullanıcı kızgın: karar onun (örn. 2/1, 1/2 gibi türleri "taban üstü değil" diye ELEME; "veri yok" iddiasını sayıyla kanıtla: 2/1=947-1012, 1/2=764-826, 0/0=4968-5319).
- Bahis oranı yok; API-Football'a dokunma. İleri dönem hesabı istenmiyor. İstenmeyen not, silik düğme, "Sistem başarısı" satırı ekleme (çoklu Tür filtresindeki silik İSTENDİ).
- Token az: yönetici sohbet ince, iş küçük ucuz (Sonnet) thread'lerde, sırayla (index.html çakışmasın); ağır dosya/önbelleği tekrar okutma.
- Kullanıcı yalnız telefon: doğrudan link ver. PR main'e açılır; birleştirmeyi önce kendin dene (repo projeye ekli yeni thread dene), olmazsa tek link.

## 14. Kullanıcı hedefleri, bilinen sorunlar, yapılacaklar
**Hedefler:** tam isabet; en yüksek doğrulanmış başarıya göre sıralama; filtre değişince tam isabete uygun sonuç; her tür için binlerce doğrulanmış ana/alt protokol; üreteçler yeni bağlamları otomatik üretsin, yalnız yeni veri geldikçe çalışsın; her tahmine uygun protokol; ana hedef: bugün/yarın maçlarına yüksek başarılı tahmin, yüksek yüzdeli seçimlerin ~%70'i tutsun (dün/geçen hafta geriye dönük, sızıntısız). **Durum (doğrulanmış):** skor türlerinde %70 yok; %90 hiçbir yerde görülmedi; ≥%70 kestirimli seçimlerin tutması %82 ama çoğu Alt/Üst çizgisi (0.5Ü %93, 4.5A %84). #39 testi: açıklanan %70+ protokoller son 7 günde %77.9, 90 günde %83.3 (bu ölçü skor türleri değil).
**Bilinen sorunlar (rakamlar #46 denetiminden):** 57.343 maç; İY eksik %37,4 (21.461; 17 lig %100 İY'siz: MLS, Arjantin, Brezilya A, Meksika, Romanya, Japonya, Polonya, Çin, İsveç, Norveç, Rusya, İsviçre, Danimarka, Avusturya, İrlanda, Finlandiya) — #40 ile kısmen eklendi, etkisi ölçülmedi; 8 takım adı çifti + UEFA yazım farkları; 484 takımın <10 maçı (çoğu kupa/tek seferlik); kadın/erkek ad karışıklığı gerçek (Barcelona, Real Madrid, Sevilla, Valencia… esp.w.1; Guadalajara, Monterrey mex.w.1); Inter/Internacional gibi benzer adlar tam eşleşmede sorun değil, kısaltmalı ESPN adları risk; dünkü 51 maçtan yalnız 16-21'i skorlanabildi (asıl neden veri eksikliği). Doğrulanmadı: telefonda açılış (#43/#44 sonrası), sıralama, Canlı getir, veri Action'ının yeni ad eşleme koduyla çalışması.
**Yapılacak sıra ("yap" bekliyor):** 1) ad eşleme + kadın/erkek ayrımı (tam alias tablosu) 2) İY verisi etkisini ölç 3) KOMB tam tarama çıktısını doğrula (run 48802887043), gen.json'a girişi ve şans sayısını kontrol et 4) 2/1 ve 1/2 zayıf ürünleri güçlendir 5) açılış ve sıralamayı telefonda doğrula 6) #46'yı birleştir. Eski bekleyenler: §5 (TİT Action'a bağlı değil, LFLT/ŞFLT/LEN/ŞEN, ad teyidi 9EOD→HEP vb.).
**Yeni proje ilk talimat:** §6 geçerli; ek olarak "§10-§14'ü oku".
