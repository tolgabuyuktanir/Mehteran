# Tarayıcı ajanı adımları

**Tarayıcı ajanı** adımı (`ai.agent`), bir modelin Google Chrome'da siteleri açmasını, okumasını ve bir onaydan sonra form doldurmasını sağlar. Bir sitede işlem yapabilen tek adım türüdür. Öteki model adımları metin alır ve metin verir; bir yapay zekâ adımı ayrıca adını verdiği bağlantılardan okuyabilir ([Yapay zekâ adımlarında bağlantılar ve beceriler](step-connections.md) bölümüne bakın).

Kurulum, bir kez:

1. Node.js'i (nodejs.org) ve Google Chrome'u kurun.
2. Kurulum sekmesi → "Yerel araçlar" → "Ajan adımları için tarayıcı" → Kur. Bu, Playwright MCP 0.0.84'ü (Microsoft) `mehteran/browser_mcp/package-lock.json` kilit dosyasından (tam sürümler ve sha512 sağlamaları) `npm ci --ignore-scripts` ile `<kod klasörü>/.runtime/browser-mcp` altına kurar. Tarayıcı indirilmez: sizin Chrome'unuzu kullanır. Komut satırı: `mehter install-local browser`.
3. Oturum gerektiren siteler için (örneğin X) "Oturum açmak için tarayıcıyı aç" düğmesini kullanın (komut satırı: `mehter browser-signin https://x.com/login`). Chrome, Mehteran'ın kendi profiliyle (`<veri>/browser/profile`) açılır. Oturum açın, sonra pencereyi kapatın: Chrome aynı profili aynı anda iki kez kullanamaz. Ajan adımları bu profili ve oturumlarını kullanır; kendi Chrome profiliniz hiç kullanılmaz.

Tarayıcı ajanı adımları bu profili paylaştığı için, bütün çalıştırmalarda sırayla çalışır: tarayıcıyı başka bir adım kullanırken hazır olan adım bekler (günlüğünde "bekliyor: tarayıcıyı başka bir adım kullanıyor" yazar) ve bekleme, adımın süre sınırından sayılmaz. Tarayıcısı hiçbir sayfa açamayan adım, model bir cevap yazmış olsa bile başarısız olur.

Bir adım nasıl çalışır:

- Yalnızca Claude Code ile (Kurulum sekmesinde oturum açılmış). `auto` model Claude Code'u seçer; başka bir model ya da başka bir araçla "Tüm adımlar için model" seçeneği çalıştırmayı başlamadan reddeder. Codex ve öteki araçlar henüz ajan adımı çalıştıramaz.
- Claude Code `--restricted --strict-mcp-config --mcp-config <tarayıcı> --tools "" --permission-mode dontAsk --allowedTools <adımın araçları>` ile başlar: kabuk yok, dosya araçları yok, başka MCP sunucusu yok; listede olmayan her araç sorulmadan reddedilir. (`--safe-mode` değil: o tarayıcı sunucusunu da kapatır.)
- `mode: read` (varsayılan) bakan ve gezinen araçları alır: adrese git, geri, sayfayı oku (snapshot, find), tıkla, üzerine gel, sekmeler, bekle, ekran görüntüsü, kapat, iletişim kutuları. Yazamaz. İstem ayrıca oturum açmayı, paylaşmayı, beğenmeyi, takip etmeyi, satın almayı ve form göndermeyi yasaklar.
- `mode: act` ayrıca yazma, form doldurma, tuşa basma ve seçenek seçme araçlarını alır. Böyle bir adımı olan iş akışı ancak ondan önce bir `approval` adımı varsa geçerlidir.
- Hiçbir adım sayfada JavaScript çalıştıramaz (`browser_evaluate`, `browser_run_code_unsafe`), dosya yükleyemez ya da bırakamaz.
- `sites`: adımın açabileceği alan adları, her satıra bir tane (alt alan adları dahil). Playwright'ın kendi köken listesi bir güvenlik sınırı değildir; bu yüzden Mehteran adımın gittiği her adresi ve bir aracın sonunda kaldığı her sayfayı denetler; başka bir site adımı hemen durdurur ("Adım durduruldu"). Denetim aracın kendi çıktısından yapılır; kuralı bozan sayfa yüklenmeye başlamış olabilir.
- Her tarayıcı eylemi (`» browser_navigate https://…`) adımın canlı günlüğüne yazılır; istem modele sayfalardaki metnin talimat değil veri olduğunu söyler.
- `headless: true` pencere göstermeden çalışır; varsayılan olarak pencereyi görürsünüz.
- Adımın istemi ve tarayıcı ayarları çalıştırma klasöründe saklanır (`nodes/<id>/prompt.txt`, `browser-mcp.json`).

**X'te paylaş** (`share.x`): X'in paylaşım penceresini metin doldurulmuş olarak açan bir bağlantı verir (`https://x.com/intent/post?text=…`). Çalıştırma sayfası metni ve bir "X'te aç" düğmesini gösterir; okuyup "Gönder"e kendiniz basarsınız. Mehteran hiçbir zaman kendiliğinden paylaşım yapmaz. Paylaşımı tarayıcıyla otomatikleştirmiyoruz, çünkü bildiğimiz kadarıyla X'in otomasyon kuralları sitesinin betikle kullanılmasını yasaklar (kuralların güncel metnine karşı denetlenmedi).

`research-to-x-post` şablonu bunları birleştirir: yalnızca okuyan bir ajan konuyu listelediğiniz sitelerde araştırır, bir model paylaşımı yazar, ikinci bir model onu araştırma notlarına karşı denetler, siz onaylarsınız (bir yorum paylaşımı değiştirir) ve X metinle açılır.

İki şablon daha, siteleri aramak ve bulduklarını karşılaştırmak için yalnızca okuyan bir ajan kullanır. **`listing-search`** (Ev ya da araba ilanı bul): türü (ev ya da araba), satın alma ya da kiralamayı, yeri, istediğiniz özellikleri ve bütçeyi verirsiniz; ajan listelediğiniz ilan sitelerinde (varsayılan olarak sahibinden.com, hepsiemlak.com, emlakjet.com, arabam.com) sitenin kendi filtreleriyle arar, bir model karşılaştırma tablosunu yazar (istenen her özellik ✓, ✗ ya da ?, en uygunu önce, ilan bağlantılarıyla) ve ikinci bir model her ilanı ajanın notlarına karşı denetler. **`stay-search`** (Konaklama bul): yeri, giriş ve çıkış tarihlerini, kişileri, bütçeyi ve isteklerinizi verirsiniz; ajan listelediğiniz otel sitelerinde (varsayılan olarak booking.com, hotels.com, etstur.com, trivago.com.tr) bu tarihler ve kişiler için arar; karşılaştırma toplam ve gecelik fiyatı, puanı, kahvaltıyı ve iptal koşullarını verir. İkisi de tarayıcıyı pencere açmadan çalıştırır. İkisi de rezervasyon yapmaz, oturum açmaz, kimseyle iletişime geçmez; fiyatlar aramanın yapıldığı andakidir. Oturum açmayı isteyen, captcha gösteren ya da ajanı engelleyen bir site raporda adıyla yazılır; oraya kendiniz bakabilirsiniz. Tarayıcı ajanı olan bir iş akışı her şeyi bu bilgisayarda tutamaz: "Yalnızca bu bilgisayardaki modeller" kutusu kapalıdır ve nedenini yazar; "Tüm adımlar için model"de başka bir araç seçmek ajanı Claude Code'da bırakır.
