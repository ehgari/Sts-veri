# ESPN takım adı eşleşmesi (gerçek ölçüm, data dalı sts-data.json, 11/12/2026)

Ölçüt: maçın iki takımının da o maçtan ÖNCE en az 3 İY'li geçmiş maçı var mı (üreteç/protokol için gereken).

| Pencere | Önce | Sonra (ad birleştirme) |
|---|---|---|
| Dün (10/12), 52 maç | 16 | 21 |
| Geçen hafta (3-9/12), 568 maç | 249 | 254 |

## Bulgu (doğrulanmış)
- Ad uyuşmazlığı VAR ama küçük: 34 ad birleşti (Omonia Nicosia/Nikosia, FC København/Copenhagen, Sparta Prague/AC Sparta Praha, Ferencvaros, Jagiellonia, Sheffield Wednesday/Weds, Austria Wien/Vienna, Rapid Wien/SK Rapid vb.).
- Dünkü 31 maçın asıl eksiği ad değil VERİ: (a) MS-only ligler (İsveç, Finlandiya, İsviçre, Romanya: Mjällby, KuPS, Thun, Brann, Lillestrom, Univ. Craiova 140-180 maç var ama İY yok), (b) ESPN arşivinde yalnız 1-3 maçı olan takımlar (Kuzey Amerika/Orta Amerika kupası, Hindistan, Suudi, Ararat, Levski, Hajduk, Pafos, Jablonec...).
- Ayrı hata (düzeltilmedi, bildirildi): kadın ligi (mex.w.1) takımları erkek takımla aynı adı taşıyor (Guadalajara, Monterrey) → geçmiş karışır. U17/U21 ayrı kalıyor.
- Ayrı hata (düzeltildi): ESPN günlük çekimde lig adı "xxx https:" ekiyle kaydediliyordu; aynı lig ikiye bölünüyordu. Artık temizleniyor.

## Ne eklendi
- `scripts/isim_esle.py`: normalize + elle doğrulanmış alias tablosu (PAIRS) + aynı-ad/uyumlu-ülke birleştirme. Kelime-kapsama tahmini KAPALI (AEK Larnaca>AEK, Jong PSV>PSV, Al Hilal Omdurman>Al Hilal gibi yanlışlar verdi). Belirsiz eşleşme birleşmez, hesap günlüğüne yazılır.
- `build_data.py` (veri Action'ı) veriyi yazmadan önce çağırır. Aynı gün/aynı skor çift satırı tek kayda indirir; uygulamadaki çift maç (dedupe) kodu değişmedi.
- Doğrulanmayan: veri Action'ı henüz yeni kodla çalışmadı (ESPN bu ortamdan erişilemiyor); sonuç mevcut data dalı dosyasıyla yerelde ölçüldü.
