# 10 · Yeni üreteç sistemi (uygulama görevi)
Kullanıcı tüm onayları verdi: her adım ayrı küçük PR, sormadan birleştir, her PR sonrası tek satır bildir.
Ağır hesap yerelde/telefonda DEĞİL: GitHub Actions'ta. DEVIR.md okunmaz; yalnız bu dosya.

## Sıra (önem sırasıyla)
1. **Başarı matematiği** — kendi ve toplam başarı = Wilson %95 alt sınırı (maç sayısı dahil). Puan = alt sınır / türün taban oranı (türler kıyaslanır). Sıralama her yerde TOPLAM başarıya göre. Elle maç sınırı yok.
2. **Hesap harfleri** — O ortalama, X çapraz, L grup (maçın organizasyonu: lig/kupa/uluslararası) ortalamasına oran, Ş geometrik, P Poisson, Y yakınlık ağırlıklı, M medyan, H harmonik, C Dixon-Coles, B negatif binom, R Elo, İ iki değişkenli Poisson. Her harf 18 veri alanına eşit (16 + AZ, AZT: aralarında zıt konum). n=1..10, iki tarafta n eşit (yetersizse ortak en küçük).
3. **Üreteçler** — her biri her hesap harfi için ayrı ana protokol üretir (örn. UYO, UYX…). Ana protokol: geniş, yüksek toplam başarı. Alt protokol: spesifik, yüksek kendi başarı, sayı sınırı yok; başarıyı artıran her ek etken ayrı alt protokol.
   FLT filtre odaklı · EN protokol odaklı · UY uyum (UY-DA dahil) · KRM karma (diğerlerinin düzenlerini kapsar) · DN (DA, DNDA içinde) · AĞ (AĞK, AĞN içinde) · KŞ (KOMB dar taraması içinde) · ZN zincir (ana 3 halka: uzun, kısa, grup) · TİT tüm türlerde ileri sınama · YİT (eski DÖN) tüm türlerde yürüyen ileri test · ALT lig/dönem koşullu · ÖZ hepsini girdi alıp tür×sonuç kalibre.
4. **Ana üreteç (en üstte)** — üreteç çıktılarını etken alır, KOMB yöntemiyle kapsamlı tarama, en iyileri ÖZ'e verir. Bulunan ana protokoller sabit kalır; üreteçler alt protokol üretmeye devam eder.
5. **Günlük Action** — yalnız yeni maçlar artımlı işlenir; sonuçlar `data` dalına hazır dosya. Telefon yalnız bu dosyaları okur, telefonda tarama yok.
6. **Bilgi penceresi** — azdan çoğa ağaç, sade: harfler → birleşimler → veri → hesap → ana üreteç → üreteçler → ana → alt.

## Kod yazımı
`ÜRETEÇ-HarfNAlan-Tür` (örn. `KRM-O7EKDK-İY0:0`). Kod kısa açıklamayla; detay dokununca.

## Durum
- [x] 1 · [x] 2 (scripts/hesap/hesap.js → data dalı hesap/ozet.json; uygulamaya bağlanması 3-5 ile) · [ ] 3 · [ ] 4 · [ ] 5 · [ ] 6
