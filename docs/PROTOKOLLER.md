# Hesap protokolleri

Kod sırası hesap harfi, N ve veri kapsamıdır. Örnek O7EKDK. İY ve MS ayrı hesaplanır. X ve L, atak × rakip savunması çarpımını kendi lig golü ortalamasına böler. X ailesinde rakibe göre düzeltme ilgili bileşende uygulanır. Ş ailesi çarpımın karekökünü kullanır.

Hesap kartlarında N 1–10 arasındadır. Seçilen N kadar uygun maç yoksa kart, yeterli geçmiş bulunduğunda daha küçük bir N kullanabilir. Bir tarafın uygun ev veya deplasman maç sayısı seçilen N ile 3’ün küçüğünden azsa kart tahmin üretmez.

Ev golü, ev atağı × deplasman savunması ÷ ligdeki ev golü ortalamasıdır. Deplasman golü, deplasman atağı × ev savunması ÷ ligdeki deplasman golü ortalamasıdır.

`n`, seçilen maç sayısını gösterir.

| Kod | Hesap |
| --- | --- |
| `OnEK` | Ev sahibinin evindeki son n maçının İY ve MS skor ortalamaları. |
| `OnDK` | Deplasman takımının deplasmandaki son n maçının İY ve MS skor ortalamaları. |
| `OnEKT` | Ev sahibinin aynı lig veya turnuvada evinde oynadığı son n maçın İY ve MS skor ortalamaları. |
| `OnDKT` | Deplasman takımının aynı lig veya turnuvada deplasmanda oynadığı son n maçın İY ve MS skor ortalamaları. |
| `OnAK` | İki takımın aynı ev sahibi ve deplasman düzenindeki son n karşılaşmasının İY ve MS skor ortalamaları. |
| `OnAKT` | OnAK kapsamı, yalnızca tahmin edilen maçla aynı lig veya turnuvadaki son n karşılaşma. |
| `OnEKDK` | OnEK ve OnDK skor tahminlerinin aynı penceredeki aritmetik ortalaması. İki bileşen de gerekir. |
| `OnEKTDKT` | OnEKT ve OnDKT skor tahminlerinin aynı penceredeki aritmetik ortalaması. İki bileşen de gerekir. |
| `OnHEP` | OnEK, OnDK, OnEKT, OnDKT, OnAK ve OnAKT arasından aynı pencerede hesabı olanların skor tahminlerini ortalar. İY ve MS ayrı ortalanır. |
| `XnEK` | OnEK kapsamındaki ev sahibinin atak ve savunması, geçmiş maçlardaki rakiplerin deplasman gücüne göre düzeltilir. Güncel deplasman takımının ham deplasman ortalamalarıyla Maher hesabı yapılır. Her gol tahmininde atak ve karşı savunmanın çarpımı ilgili lig gol ortalamasına bölünür. |
| `XnDK` | OnDK kapsamındaki deplasman takımının atak ve savunması, geçmiş maçlardaki ev sahibi rakiplerin ev gücüne göre düzeltilir. Güncel ev sahibinin ham ev ortalamalarıyla Maher hesabı yapılır. Her gol tahmininde atak ve karşı savunmanın çarpımı ilgili lig gol ortalamasına bölünür. |
| `XnEKT` | XnEK hesabı, ev sahibinin ve deplasman takımının aynı lig veya turnuvadaki uygun maçlarıyla yapılır. |
| `XnDKT` | XnDK hesabı, ev sahibinin ve deplasman takımının aynı lig veya turnuvadaki uygun maçlarıyla yapılır. |
| `XnAK` | OnAK kapsamındaki karşılıklı maçların gol ortalamalarıyla Maher hesabı yapılır. |
| `XnAKT` | OnAKT kapsamındaki aynı lig veya turnuva karşılaşmalarının gol ortalamalarıyla Maher hesabı yapılır. |
| `XnEKDK` | XnEK ve XnDK bileşenlerinin ev ve deplasman atak ve savunma değerleri ayrı ayrı ortalanır, ardından Maher hesabı yapılır. İki bileşen de gerekir. |
| `XnEKTDKT` | XnEKT ve XnDKT bileşenlerinin ev ve deplasman atak ve savunma değerleri ayrı ayrı ortalanır, ardından Maher hesabı yapılır. İki bileşen de gerekir. |
| `XnHEPO` | XnEK, XnDK, XnEKT, XnDKT, XnAK ve XnAKT arasından aynı pencerede hesabı olanların skor tahminlerini ortalar. |
| `XnHEP` | XnEK, XnDK, XnEKT, XnDKT, XnAK ve XnAKT arasından hesabı olanların ev ve deplasman atak ve savunma değerlerini ayrı ayrı ortalar, ardından Maher hesabı yapar. |
| `LnEKDK` | Ev sahibinin ev ve deplasman takımının deplasman ham gol ortalamalarıyla lig oranlı hesap. |
| `LnEKTDKT` | LnEKDK hesabı, aynı lig veya turnuvada oynanan ev ve deplasman maçlarıyla yapılır. |
| `LnAK` | OnAK kapsamındaki karşılıklı maçların ham gol ortalamalarıyla lig oranlı hesap. |
| `LnAKT` | OnAKT kapsamındaki karşılıklı maçların ham gol ortalamalarıyla lig oranlı hesap. |
| `LnHEP` | LnEKDK, LnEKTDKT, LnAK ve LnAKT arasından aynı pencerede hesabı olanların skor tahminlerini ortalar. |
| `ŞnEKDK` | Ev ve deplasman için ilgili atak ve karşı tarafın savunma ortalamalarının çarpımının karekökünü alır. Ev sahibinin ev, deplasman takımının deplasman maçları kullanılır. |
| `ŞnEKTDKT` | ŞnEKDK hesabı, aynı lig veya turnuvada oynanan ev ve deplasman maçlarıyla yapılır. |
| `ŞnHEP` | ŞnEKDK ve ŞnEKTDKT arasından aynı pencerede hesabı olanların skor tahminlerini ortalar. |
