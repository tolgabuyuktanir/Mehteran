# Mehter takımı: her adımın bir çalanı

Mehteran, yapay zekâ araçlarınızı bir mehter takımı gibi yönetir: kendisi çalmaz, işareti verir. Bu yüzden iş akışındaki her adım türünün bir çalanı vardır ve çalanın takımdaki işi, adımın ne yaptığını anlatır.

**Mimarideki yeri:** sayfa; bir isteğin geçtiği parçalardan biri değildir. Çalan, işte hiçbir şeyi değiştirmez ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/ui/band.js`, `scripts/band_svg.js`. **Kullanımı:** [Adım türleri](../build/step-types.md).

## Çalanı nerede görürsünüz?

- Düzenleyicide, **Talimatlar** sekmesinde ve çalıştırma sayfasında adımın üzerinde.
- Seçili adımın panelinde, çalanın adı ve işiyle birlikte.
- O anda çalışan adımın çalanı hareket eder. Sisteminizde hareketi azaltma açıksa durur.

## Adımların çalanları

| | Çalan | Çalgısı ya da taşıdığı | Adım | Neden |
|:-:|---|---|---|---|
| <img src="../../assets/band/sancaktar.svg" width="56" alt=""> | **Sancaktar** | Sancak: takımın önünde taşınan bayrak | Belge metni çıkar | Takımın önünde yürür: metin bu adımla gelir. |
| <img src="../../assets/band/zurnaci.svg" width="56" alt=""> | **Zurnacı** | Zurna: çift kamışlı, tiz sesli üflemeli çalgı | Yapay zekâ adımı | Ezgiyi zurna çalar: metni model yazar. |
| <img src="../../assets/band/davulcu.svg" width="56" alt=""> | **Davulcu** | Davul: bir yanına tokmak, öteki yanına ince çubuk vurulan iki yüzlü davul | Her parça için yapay zekâ (döngü) | Aynı vuruş yeniden ve yeniden: her parça için aynı talimat. |
| <img src="../../assets/band/nakkareci.svg" width="56" alt=""> | **Nakkareci** | Nakkare: iki çubukla çalınan bir çift küçük davul | Denetle ve düzelt; Masraf tablolarını doğrula; Python kodu çalıştır | Nakkare bir çift küçük davuldur: biri yazar, öteki denetler. |
| <img src="../../assets/band/zilci.svg" width="56" alt=""> | **Zilci** | Zil: birbirine vurulan iki pirinç tabak | Metinleri birleştir | İki zil tek ses çıkarır: birkaç metin tek metin olur. |
| <img src="../../assets/band/cevgenci.svg" width="56" alt=""> | **Çevgenci** | Çevgen: tepesinde hilal, kollarında küçük çanlar olan asa | Koşul | Çevgenin iki yanda birer kolu vardır: akış bir yola ya da ötekine gider. |
| <img src="../../assets/band/mehterbasi.svg" width="56" alt=""> | **Mehterbaşı, şef** | Asa: takımı onunla yönetir | İnsan onayı | Takım işareti bekler. Onayda işareti siz verirsiniz. |
| <img src="../../assets/band/borucu.svg" width="56" alt=""> | **Borucu** | Boru: uzağa duyuru yapan pirinç üflemeli çalgı | Belge olarak kaydet; X'te paylaş | Boru duyurur: sonuç iş akışından çıkar. |
| <img src="../../assets/band/koscu.svg" width="56" alt=""> | **Köscü** | Kös: takımın en büyük davulu, bakır gövdeli | Resim oluştur; Video oluştur; Video üret; video serisi adımları | Kös en büyük davuldur: resim, ses ve video. |
| <img src="../../assets/band/tugcu.svg" width="56" alt=""> | **Tuğcu** | Tuğ: at kılından yapılmış sancak direği | Tarayıcı ajanı | Takımdan önce gider: ajan web sitelerine çıkar. |

## Sohbetteki çalgılar

**Sohbet** sekmesinde bir yanıtın yanındaki çalgı bir adım türünü değil, yanıtı yazan aracı gösterir. Kurulum'da araçların yanında da aynı çalgılar durur. Sizin eklediğiniz bir ajanda çalgı yerine adının ilk harfi görünür.

Sohbette Mehterbaşı, [takımı](team.md) yöneten modeldir: öteki modellere görev verir.

| | Çalgı | Araç |
|:-:|---|---|
| <img src="../../assets/band/davulcu.svg" width="56" alt=""> | **Davul** | Claude (Claude Code) |
| <img src="../../assets/band/zurnaci.svg" width="56" alt=""> | **Zurna** | ChatGPT (Codex) |
| <img src="../../assets/band/borucu.svg" width="56" alt=""> | **Boru** | Gemini (Antigravity ya da Gemini CLI) |
| <img src="../../assets/band/koscu.svg" width="56" alt=""> | **Kös** | Bu bilgisayardaki modeller (Ollama ya da yerel sunucu) |

## Çizimler

Her çalan, kalem kâğıttan hiç kalkmamış gibi, logonun kobalt mavisiyle tek bir çizgidir. Çizimler `mehteran/ui/band.js` dosyasındadır:

| Ad | Ne tutar? |
|---|---|
| `BAND` | Her çalan için kalemin geçtiği noktalar |
| `PLAYERS` | Her adım türünün çalanı |

Orada bir değişiklikten sonra `node scripts/band_svg.js` çalıştırın. Boş sayfaların takımını ve yukarıdaki tabloların resimlerini yeniden çizer. `--check` ile yalnızca güncel olup olmadıklarını söyler.
