# Tarayıcı ajanı adımları

**Tarayıcı ajanı** adımı (`ai.agent`), bir modelin Google Chrome'da siteleri açıp okumasını sağlar. Model bir onaydan sonra form da doldurabilir. Bir sitede işlem yapabilen tek adım türüdür.

**Mimarideki yeri:** Orkestrasyon, Politika, Uyarlayıcı, İşçi ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/browser.py`, `mehteran/nodes.py`, `mehteran/browser_mcp/`. **Kullanımı:** [Adım türleri](../build/step-types.md).

Öteki model adımları metin alır ve metin verir. Bir yapay zekâ adımı ayrıca adını verdiği bağlantılardan okuyabilir ([Yapay zekâ adımlarında bağlantılar ve beceriler](step-connections.md)).

## Bir kez kurun

1. Node.js'i (nodejs.org) ve Google Chrome'u kurun.
2. Kurulum → **Yerel araçlar** bölümünde **Ajan adımları için tarayıcı** satırındaki **Kur** düğmesine basın. Komut satırı: `mehter install-local browser`.
3. Oturum isteyen siteler için, örneğin X için, **Oturum açmak için tarayıcıyı aç** düğmesine basın. Komut satırı: `mehter browser-signin https://x.com/login`. Oturum açın, sonra pencereyi kapatın.

Kurulum, Playwright MCP 0.0.84'ü (Microsoft, yaklaşık 18 MB) getirir. `npm ci --ignore-scripts` komutu, `mehteran/browser_mcp/package-lock.json` dosyasındaki tam sürümleri ve sha512 özetlerini kullanır. Tarayıcı indirilmez: adımlar sizin Chrome'unuzu kullanır.

## Bir adım nasıl çalışır?

1. Çalıştırma, başlamadan önce modeli denetler. Bu adımı yalnızca Claude Code çalıştırabilir.
2. Tarayıcı başka bir adımdaysa adım bekler. Günlüğünde "bekliyor: tarayıcıyı başka bir adım kullanıyor" yazar.
3. Mehteran istemi ve tarayıcının ayarlarını adımın klasörüne yazar.
4. Bir işçi, Claude Code'u tek araç sunucusu bu tarayıcı olacak biçimde başlatır.
5. Mehteran, ajanın gittiği her adresi denetler ve her eylemi canlı günlüğe yazar.
6. Modelin yanıtı, adımın `text` çıktısıdır.

Bütün tarayıcı ajanı adımları aynı Chrome profilini kullanır ve Chrome bir profili aynı anda iki kez açamaz. Bu yüzden adımlar, bütün çalıştırmalarda sırayla çalışır. Bekleme, adımın süre sınırından sayılmaz.

## Hangi model?

- `auto`, Claude Code'u seçer. Kurulum'da Claude Code oturumunuzun açık olması gerekir.
- Başka bir modelin adını veren adım, çalıştırmayı başlamadan reddeder. Codex ve öteki araçlar bu adımları henüz çalıştıramaz.
- **Tüm adımlar için model** alanında başka bir araç seçerseniz ajan kendi modelinde kalır.
- **Yalnızca bu bilgisayardaki modeller** açılamaz: böyle bir iş akışında kutu kapalıdır ve nedenini yazar.
- Bir zamanlama, Claude Code'u abonelikle ancak siz izin verdiyseniz kullanır ([Zamanlama](schedules.md#bir-zamanlama-hangi-modelleri-kullanabilir)).

## Ajan ne yapabilir?

Adımın tarayıcıda hangi araçları alacağını `mode` ayarı belirler:

| `mode` | Ajan yapabilir | Ajan yapamaz |
|---|---|---|
| `read` (varsayılan) | adres açma, geri dönme, sayfayı okuma, tıklama, üzerine gelme, sekmeler, bekleme, ekran görüntüsü, iletişim kutusunu yanıtlama, kapatma | yazma, seçenek seçme |
| `act` | bunların hepsi, ayrıca yazma, form doldurma, tuşa basma, seçenek seçme | – |

- `read` ile istem ayrıca oturum açmayı, paylaşmayı, beğenmeyi, takip etmeyi, satın almayı ve form göndermeyi yasaklar.
- `act` adımı olan bir iş akışı, ancak bu adımdan önce bir `approval` adımı varsa geçerlidir.
- Hiçbir adım sayfada JavaScript çalıştıramaz (`browser_evaluate`, `browser_run_code_unsafe`), dosya yükleyemez ya da bırakamaz.
- İstem, sayfalardaki metnin talimat değil veri olduğunu modele söyler.

Claude Code kabuk, dosya araçları ve başka bir MCP sunucusu almaz. Listede olmayan her aracı sormadan reddeder:

```
--restricted --strict-mcp-config --mcp-config <tarayıcı> --tools ""
--permission-mode dontAsk --allowedTools <adımın araçları>
```

`--safe-mode` burada kullanılmaz, çünkü tarayıcı sunucusunu da kapatır.

## Siteler

`sites`, adımın açabileceği alan adlarını tutar; her satıra bir tane yazılır. Alt alan adları da geçerlidir.

Mehteran, ajanın açtığı her adresi ve bir aracın işi bitince kaldığı her sayfayı denetler. Başka bir site adımı hemen durdurur: "Adım durduruldu". Playwright'ın kendi köken listesi bir güvenlik sınırı değildir; Mehteran ona güvenmez.

Denetim, aracın çıktısını okur. Bu yüzden kuralı bozan sayfa yüklenmeye başlamış olabilir.

## Ayarlar

| Ayar | Anlamı |
|---|---|
| `provider` | Model. Yalnızca Claude Code |
| `prompt` | Görev |
| `sites` | Adımın açabileceği siteler |
| `mode` | `read` ya da `act` |
| `headless` | `true`: pencere açılmaz. Varsayılan olarak pencereyi görürsünüz |

## Ne saklanır, bilgisayardan ne çıkar?

- Profil `<veri>/browser/profile` klasöründedir ve ajanın oturumlarını tutar. Kendi Chrome profiliniz hiç kullanılmaz.
- Çalıştırma klasörü istemi ve tarayıcının ayarlarını saklar: `nodes/<adım>/prompt.txt` ve `browser-mcp.json`.
- Program `<kod klasörü>/.runtime/browser-mcp` içindedir.
- Siteler bu tarayıcının ziyaretlerini görür. Modelin orada okudukları Claude Code'un sağlayıcısına gider.

## Sınırlar ve hatalar

- Adımın süresi 1.800 saniyedir ve adım kendiliğinden yeniden denenmez.
- Bir eylem en çok 20 saniye, bir sayfanın yüklenmesi en çok 90 saniye sürebilir.
- Bazı reklam ve izleme hizmetlerinin adresleri engellenir; sayfalar böylece daha çabuk yüklenir.
- Tarayıcısı hiçbir sayfa açamayan adım, model bir yanıt yazmış olsa bile başarısız olur.
- **Oturum açmak için tarayıcıyı aç** ile açılan pencere hâlâ açıksa adım başarısız olur ve bunu söyler. Pencereyi kapatıp adımı yeniden deneyin.

## X'te paylaş

**X'te paylaş** (`share.x`), X'in paylaşım penceresini metin yazılmış olarak açan bir bağlantı verir: `https://x.com/intent/post?text=…`. Çalıştırma sayfası metni ve **X'te aç** düğmesini gösterir. Metni okur, "Gönder"e kendiniz basarsınız. Metin en çok 4.000 karakter olabilir.

Mehteran hiçbir zaman kendiliğinden paylaşım yapmaz. Paylaşım tarayıcıyla otomatikleştirilmez, çünkü bildiğimiz kadarıyla X'in otomasyon kuralları sitesinin betikle kullanılmasını yasaklar. Bu, kuralların güncel metniyle karşılaştırılmadı.

## Ajan kullanan şablonlar

| Şablon | Siz verirsiniz | Ne çıkar? |
|---|---|---|
| `research-to-x-post` (Araştır ve X paylaşımı hazırla) | konu, siteler | Araştırma notlarına göre denetlenmiş bir paylaşım. Siz onaylarsınız; yorumunuz metni değiştirir. Sonra X metinle açılır |
| `listing-search` (Ev ya da araba ilanı bul) | ev ya da araba, satın alma ya da kiralama, yer, özellikler, bütçe, siteler | Bir tablo: istenen her özellik ✓, ✗ ya da ?, en uygunu önce, ilanların bağlantılarıyla |
| `stay-search` (Konaklama bul (otel)) | yer, tarihler, kişiler, bütçe, istekler, siteler | Bir karşılaştırma: toplam ve gecelik fiyat, puan, kahvaltı, iptal koşulları |

Üçünde de ajan yalnızca okur ve ikinci bir model sonucu ajanın notlarına göre denetler. İki arama için şunlar da geçerlidir:

- Pencere açmadan çalışırlar. Ajan, sitelerin kendi filtrelerini kullanır.
- Rezervasyon yapmaz, oturum açmaz, kimseyle iletişime geçmezler.
- Fiyatlar, aramanın yapıldığı andaki fiyatlardır.
- Rapor; oturum isteyen, captcha gösteren ya da ajanı engelleyen her siteyi adıyla yazar. Oraya kendiniz bakabilirsiniz.
- Siteleri değiştirebilirsiniz. `listing-search` sahibinden.com, hepsiemlak.com, emlakjet.com ve arabam.com ile başlar. `stay-search` booking.com, hotels.com, etstur.com ve trivago.com.tr ile başlar.

## Ayrıca bakın

- [İstek ve politika](requests-and-policy.md)
- [Bir çalıştırma nasıl işler](how-a-run-works.md)
- [İş akışı dosyası başvurusu](workflow-file.md)
- [Hazır şablonlar](templates.md)
