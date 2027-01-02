# Araç kullanan yerel modeller

Ollama'nın ve yerel bir sunucunun kendi dosya araçları yoktur. Araçları onların yerine Mehteran çalıştırır; böylece bu bilgisayardaki bir model de bir klasörde çalışabilir ve bağlantılarınızı kullanabilir.

**Mimarideki yeri:** Uyarlayıcı, İşçi ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/local_agent.py`, `mehteran/folder_tools.py`. **Kullanımı:** [Yerel modeller ve araçlar](../use/local-models.md).

## Bir tur nasıl işler?

1. Model mesajınızı, klasördeki dosyaların adlarını ve araçlarının listesini alır.
2. Bir araç ister.
3. Mehteran çağrıyı denetler, yapar ve sonucu geri verir.
4. Model araç istemeden yanıt verene kadar 2. ve 3. adımlar yinelenir.

Bunların hepsi işçide olur; bu yüzden "Durdur" öteki araçlardaki gibi çalışır.

## Model neler yapabilir?

| Sohbetin modu | Araçlar |
|---|---|
| **Klasörü okusun**, **Plan** | Dosyaları listeler, içlerinde metin arar ve okur: metin dosyaları, belgeler (PDF, Word, Excel, PowerPoint, EPUB, `.odt`, `.rtf`) ve resimlerdeki yazı |
| **Düzenlemeleri kabul et** | Bunlara ek olarak bir metin dosyasında tek bir yeri değiştirir ya da bir metin dosyasını baştan yazar |
| Bağlantılar açıkken | Bağlantılarınızın araçları, öteki araçlardaki sınırlarla |

Model dosya silemez, taşıyamaz ve bilgisayarınızda komut çalıştırmaz. Bazı belgeler için bir [yerel araç](local-tools.md) gerekir; örneğin taranmış sayfalar için Tesseract.

[Python kodunun](python-steps.md) korumalı alanı kuruluysa model orada Python kodu da çalıştırabilir. [Projenin](projects.md) araçlarını, becerileri, [takım](team.md) görevlerini ve [resimleri](chat.md#resimler) alıp almadığını, öteki modellerde olduğu gibi sohbet ve proje belirler.

## Hangi modeller araç kullanabilir?

Modelin araç çağırabilmesi gerekir. Kurulum → **Yerel modeller** böyle bir modeli "araçlar" ile işaretler; örneğin `qwen3` ya da `gpt-oss`. İşareti olmayan bir model, örneğin `gemma3`, yalnızca sohbet eder ve sayfa bunu söyler.

Yerel bir sunucunun modeli çağrıdan önce denetlenmez.

## Mehteran neyi denetler?

- **Yol.** Klasörün dışındaki bir yol, bir bağlantı (link) üzerinden de olsa reddedilir.
- **Geri alma.** `.git`, `node_modules`, sanal ortam ya da önbellek içindeki bir değişiklik reddedilir, çünkü geri alınamazdı.
- **Dosyanın tamamı.** Var olan bir dosya, ancak model onun tamamını okuduktan sonra baştan yazılır.

Bir yanıtın değişiklikleri altında **Geri al** ile listelenir.

## Bağlantılar ve gizlilik

Modelin bir bağlantıyla aradığı şey o servise gider. Bu yüzden model o zaman, bellekte yalnızca yerel modeller için saklanan bilgileri almaz. **Yalnızca bu bilgisayardaki modeller** bağlantıları kapatır.

## Sınırlar

| Ne | Sınır |
|---|---|
| Bir turda araçlı adımlar | 25. Aynı çağrının üçüncü kez yapılması da araçları bitirir; model o zaman elindekiyle yanıt verir |
| Ollama ile bağlam | Model ve bellek izin veriyorsa en az 16.384 token. Ayarlardaki `num_ctx` önceliklidir |
| Yerel sunucu ile bağlam | Mehteran 8.192 token varsayar |
| Araçların açıklamaları | Bağlamın dörtte biri. Bağlantıların araçları daha çoksa model, mesaja uyanları ve ötekileri bulan `find_tools` aracını alır |
| Bir aracın tek sonucu | Bağlamın beşte biri; gerisi atılır |
| Bir liste, bir arama | 300 dosya; 60 satır |
| Bir metin dosyası | 5 MB |

Bağlam dolunca önce en eski sonuçlar çıkarılır. Model aracı yeniden çağırabilir.

## Küçük bir modelin işini denetleyin

Küçük bir model hata yapar. Yalnızca yanıtın metnine değil, değişen dosyaların listesine de bakın.

27 Aralık 2026'daki denemede görevler dosya okumak, değiştirmek ve oluşturmak, üç de bağlantı kullanmaktı:

| Model | Sonuç |
|---|---|
| `qwen3:8b` | Yedi görevin hepsini yaptı |
| `qwen2.5:7b` | Dosyaları iyi okudu. İstenen değişikliği her zaman yapmadı ve bir kez uydurma içerik yazdı |

## Ayrıca bakın

- [Yerel modeller ve yerel araçlar](local-tools.md): Ollama'yı ve modelleri kurma
- [Yapay zekâ araçları](providers.md): Ollama'nın ve yerel sunucunun uyarlayıcıları
- [Bağlantılar](connections.md) ve [Geri alma](undo.md)
