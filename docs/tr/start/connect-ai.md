# Yapay zekâ araçlarını bağlama

Mehteran yönetir, işi yapay zekâ araçlarınız yapar. Mehteran, sağlayıcıların kendi programlarını (Claude Code, Codex, Antigravity CLI) sizin hesabınızla ya da bu bilgisayardaki bir modeli çalıştırır. Bu sayfa araçların nasıl bağlandığını, Mehteran'ın hangisini seçtiğini ve sürpriz faturayı nasıl önlediğini anlatır.

## İlk hesap

İlk açılışta **Kurulum** sekmesi **Hangi yapay zekâ hesabınız var?** diye sorar.

1. **Claude**, **ChatGPT**, **Google** ya da **Aboneliğim yok** (bu bilgisayarda ücretsiz bir model) seçeneğine tıklayın.
2. Mehteran o aracı model sırasının başına koyar. Aracı ve PDF okuyucuyu kurar; **Aboneliğim yok** için Ollama'yı ve PDF okuyucuyu.
3. Giriş düğmesine tıklayın, örneğin **Claude ile giriş yap**. Bir pencere ve tarayıcınızda bir giriş sayfası açılır; Kurulum sayfası kendiliğinden güncellenir. Abonelik yoksa **Önerilen modeli indir (…)** düğmesine tıklayın: bilgisayarın belleğine uyan bir modeldir.
4. Sayfa **Kurulum tamamlandı** ve "Hesap: … · **Değiştir**" gösterir. **Değiştir** soruyu yeniden sorar.

## Birden çok araç

**Kurulum** → **Yapay zekâ hesapları** bölümünü açın. Orada hazır olan her araç sohbetlerde, projelerde ve iş akışlarında kullanılabilir.

- **Hazır olmayan bir aracın** **Kur** düğmesi ya da giriş düğmesi vardır. **Eksikleri kur**, hesabınızın gerektirdiklerini PDF okuyucuyla birlikte kurar.
- **Hazır bir araç** adını, kullandığı hesabı ve kullanım sınırından ne kadar kaldığını gösterir. **Dene** kısa bir çağrı yapar. Gerisi **Ayrıntılar** altındadır.
- **"API anahtarı (ücretli)"**, çağrıları para tutan bir aracı işaretler.
- **Kendi ajanlarınız**, araçların altında, Agent Client Protocol konuşan başka bir aracı ekler (bkz. [Kendi ajanlarınız](../use/own-agents.md)).

## Ücreti kim alır, metniniz nereye gider

| Araç | Gösterilen ücretlendirme | Metin nereye gider |
|---|---|---|
| Claude Code | Abonelik (Claude Pro / Max) | Anthropic |
| Codex CLI | Abonelik (ücretli bir ChatGPT planı) | OpenAI |
| Antigravity CLI | Ücretsiz Google hesabı | Google |
| Gemini CLI | API anahtarı (ücretli). Kişisel Google hesapları artık Gemini CLI'da oturum açamıyor; ücretsiz Google yolu Antigravity CLI'dır. | Google |
| Ollama | Yerel | Bu bilgisayar |
| Yerel sunucu (LM Studio, llama.cpp, vLLM) | Yerel | Bu bilgisayar |

Bazı yerel sunucular metni internetteki bir hizmete iletir, örneğin bulut modeli kullanan LiteLLM. Böyle bir sunucunun adresini yazdığınız yerde **Bu sunucu metni internetteki bir hizmete iletiyor** kutusunu işaretleyin. Sunucu artık yerel sayılmaz. Ollama'nın bulut modelleri de yerel sayılmaz.

Sağlayıcı koşullarının otomatik kullanım için ne dediği [Abonelikler ve sağlayıcı koşulları](provider-terms.md) sayfasındadır.

## Sürpriz fatura yok

Mehteran her model çağrısından API anahtarı değişkenlerini (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY` ve diğerleri) çıkarır. Böylece bir araç yanlışlıkla bir API hesabına ücret yazamaz.

Bilerek API anahtarı kullanmak için **Kurulum** → **Sıra ve izinler** → **Araç başına ayarlar** altında o aracın **API anahtarına izin ver (ücretli)** seçeneğini açın. Sonra aracı gereken yerde adıyla seçin: otomatik seçim, API anahtarıyla ücretlendirilen bir aracı hiçbir zaman almaz.

Bir araç anahtarı kendisi de saklayabilir, örneğin Codex'te API anahtarıyla giriş yaptıysanız. O zaman kartında "API anahtarı (ücretli)" yazar.

## Otomatik model seçimi

Bir sohbet ya da adım, model seçimini Mehteran'a bırakabilir. Listelerde bunun adı **Otomatik**, iş akışı dosyasında `auto`'dur. Mehteran **Model sırası** listenize baştan bakar ve işi yapabilen, kullanılmasına izin olan ilk modeli alır:

1. Aracı kuruludur ve oturumu açıktır.
2. API anahtarıyla ücretlendirilmez.
3. İsteğin sınırlarına uyar, örneğin **Yalnızca bu bilgisayardaki modeller** seçeneğine.
4. Kullanım sınırı dolmamıştır. Sıfırlanmayı bekleyen bir araç sıranın sonuna gider.

Sırayı **Kurulum** → **Sıra ve izinler** → **Model sırası** altında siz belirlersiniz. Kendi sıranız yoksa sıra şudur: Claude Code, Codex, Antigravity CLI, Ollama, yerel sunucu.

| Seçim | Dosyada | Neyi alır |
|---|---|---|
| **Otomatik** | `auto` | Sıradaki ilk uygun modeli |
| **Otomatik · hızlı** | `auto:fast` | Aracın hızlı modelini ya da düşük düşünme düzeyini |
| **Otomatik · güçlü** | `auto:strong` | Aracın güçlü modelini ya da yüksek düşünme düzeyini |
| **Otomatik · yalnızca yerel** | `auto:local` | Yalnızca bu bilgisayardaki bir modeli |

Çalıştırma, başlarken yapılan seçimi saklar; devam ettirilen bir çalıştırma aynı modelleri kullanır. Bir araç kullanım sınırına ulaşınca işi sıradaki model sürdürebilir. Adıyla seçtiğiniz bir model sessizce değiştirilmez: bkz. [Kullanım sınırları ve model değiştirme](../use/usage-limits.md).

## Aynı anda çağrı

Her aracın, bütün sohbetler ve çalıştırmalar için aynı anda yapabileceği çağrı sayısının bir sınırı vardır.

| Araç | Aynı anda |
|---|---|
| Claude Code, Codex CLI, Gemini CLI | 2 |
| Antigravity CLI, Ollama, yerel sunucu | 1 |

Sayıyı **Kurulum** → **Sıra ve izinler** → **Araç başına ayarlar** altındaki **Aynı anda** ile değiştirin (1 ile 8 arası). Tek bir çalıştırma aynı anda en fazla 4 model çağrısı yapar.

## Kurulum'un bölümleri

Sekmenin ilk sayfası bir aramayla başlar: bağlantı, eklenti, beceri ya da yerel araç bulun; bir adres ya da kurulum komutu da yapıştırabilirsiniz. Altında bütün bölümler durumlarıyla durur, örneğin "5/8 kurulu".

| Grup | Bölüm | Ne işe yarar |
|---|---|---|
| **Modeller** | **Yapay zekâ hesapları** | Yapay zekâ araçları ve kendi ajanlarınız |
| | **Yerel modeller** | Ollama ve modelleri ([Yerel modeller ve araçlar](../use/local-models.md)) |
| | **Sıra ve izinler** | Model sırası, araç başına ayarlar, zamanlanmış ve toplu çalıştırmaların izni, yerel sunucu |
| **Yetenekler** | **Bağlantılar**, **Beceriler**, **Eklentiler**, **Kancalar** | Her model için bir kez ekledikleriniz ([Araç kutusu](../use/toolbox.md)) |
| **Bu bilgisayar** | **Yerel araçlar** | PDF okuyucu (**Gerekli**) ve isteğe bağlı araçlar |
| | **Arka planda çalışma** | Bilgisayarda oturum açınca Mehteran kendiliğinden başlar; zamanlanmış çalıştırmalar böylece vaktinde başlar |
| | **Resim ve video servisleri** | Resim adımının ve [Sosyal medya video serisinin](../use/video-series.md) API anahtarları, [kendi ComfyUI modelleriniz](../use/own-models.md) |
