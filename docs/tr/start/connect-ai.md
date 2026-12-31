# Yapay zekâ araçlarını bağlama

İlk açılışta **Kurulum** sekmesi **Hangi yapay zekâ hesabınız var?** diye sorar: **Claude**, **ChatGPT**, **Google** ya da **Aboneliğim yok** (bu bilgisayarda ücretsiz bir model). Mehteran o aracı model sırasının başına koyar ve gerekenleri kurar: aracı ve PDF okuyucuyu (**Aboneliğim yok** için Ollama'yı). Sonra tek bir düğme oturum açtırır (**Claude ile giriş yap**, **ChatGPT ile giriş yap** ya da **Google ile giriş yap**): bir pencere ve tarayıcıda bir giriş sayfası açılır, sayfa kendiliğinden güncellenir. Abonelik yoksa **Önerilen modeli indir (…)** bilgisayarın belleğine uyan bir model indirir. Sonunda sayfa **Kurulum tamamlandı** ve "Hesap: … · **Değiştir**" gösterir; **Değiştir** soruyu yeniden sorar.

**Yapay zekâ hesapları** bölümü her yapay zekâ aracı için bir satır gösterir. Satır aracın kurulu olup olmadığını, oturumunun açık olup olmadığını, kullandığı hesabı ve kullanım sınırından ne kadar kaldığını gösterir. Yalnızca "API anahtarı (ücretli)" uyarı olarak işaretlenir. Hazır bir araç adını, tek bir durum satırını ve **Dene** düğmesini gösterir; gerisi **Ayrıntılar** altındadır. Hazır olmayan bir aracın kurma düğmesi ve oturum açma düğmeleri vardır (örneğin **Claude ile giriş yap**). **Eksikleri kur**, hesabınızın aracını ve PDF okuyucuyu kurar. Satırların altındaki **Kendi ajanlarınız**, Agent Client Protocol konuşan başka bir aracı ekler (bkz. [Kendi ajanlarınız](../use/own-agents.md)).

Sekmenin ilk sayfası bir aramayla başlar: bağlantı, eklenti, beceri ya da yerel araç bulun; bir adres ya da kurulum komutu da yapıştırabilirsiniz. Altında bütün bölümler üç grupta durur: **Modeller**, **Yetenekler** ve **Bu bilgisayar**. Sayfa her bölümün durumunu adının altında gösterir, örneğin "5/8 kurulu".

- **Sıra ve izinler**: otomatik model seçiminin ayarları, dört bölümde. **Model sırası**, `auto` seçiminin modelleri hangi sırayla denediğini ve altında şu anki otomatik seçimi gösterir; **Hızlı, güçlü ve yalnızca yerel seçimler** öteki otomatik seçimleri gösterir. **Araç başına ayarlar** her araç için **Aynı anda** (aynı anda yapabileceği çağrı sayısı) ve **API anahtarına izin ver (ücretli)** seçeneğini içerir. **Zamanlanmış ve toplu çalıştırmalar** aboneliklere verilen izni içerir (bkz. [Abonelikler ve sağlayıcı koşulları](provider-terms.md)). **Yerel sunucu (OpenAI uyumlu)** dördüncü bölümdür.
- **Arka planda çalışma**: Mehteran bilgisayarda oturum açınca kendiliğinden başlar; zamanlanmış çalıştırmalar böylece vaktinde başlar.
- **Yerel araçlar**: bu bilgisayarın isteğe bağlı araçları (bkz. [Yerel modeller ve araçlar](../use/local-models.md)). PDF okuyucu ilk sıradadır ve kurulu değilken **Gerekli** olarak işaretlidir.
- **Yerel modeller**: Ollama ve modelleri (aynı bölüme bakın).
- **Resim ve video servisleri**: resim adımının (OpenAI, Gemini) ve [Sosyal medya video serisi](../use/video-series.md) şablonunun API anahtarları. [Kendi ComfyUI modellerinizi](../use/own-models.md) de buradan eklersiniz.

| Araç | Gösterilen ücretlendirme | Metin nereye gider |
|---|---|---|
| Claude Code | Abonelik (Claude Pro / Max) | Anthropic |
| Codex CLI | Abonelik (ücretli bir ChatGPT planı) | OpenAI |
| Antigravity CLI | Ücretsiz Google hesabı | Google |
| Gemini CLI | API anahtarı (ücretli). Kişisel Google hesapları artık Gemini CLI'da oturum açamıyor; ücretsiz Google yolu Antigravity CLI'dır. | Google |
| Ollama | Yerel | Bu bilgisayar |
| Yerel sunucu (LM Studio, llama.cpp, vLLM) | Yerel | Bu bilgisayar |

## Sürpriz fatura yok

Mehteran her model çağrısından API anahtarı değişkenlerini (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY` ve diğerleri) çıkarır. Böylece bir araç yanlışlıkla bir API hesabına ücret yazamaz. Bilerek API anahtarı kullanmak için Kurulum → **Sıra ve izinler** → **Araç başına ayarlar** altında o aracın **API anahtarına izin ver (ücretli)** seçeneğini açın. Aracın kendi sakladığı bir anahtar (örneğin Codex'te API anahtarıyla oturum) kartında "API anahtarı (ücretli)" olarak görünür.

## Otomatik model seçimi

Bir adımın modeli `auto` olabilir. Çalıştırma başlarken Mehteran, **Model sırası** listenizde kurulu, oturumu açık ve API anahtarıyla ücretlendirilmeyen ilk aracı seçer. Kendi sıranız yoksa sıra şudur: Claude Code, Codex, Antigravity, Ollama. Seçenekler:

- `auto:fast`: aracın hızlı modeli ya da düşük düşünme düzeyi.
- `auto:strong`: aracın güçlü modeli ya da yüksek düşünme düzeyi.
- `auto:local`: yalnızca bu bilgisayardaki bir model.

Kullanım sınırı henüz sıfırlanmamış bir araç sıranın sonuna gider. Seçim çalıştırmaya dondurulur; devam ettirilen bir çalıştırma aynı modelleri kullanır.

## Aynı anda çağrı

Her aracın, bütün çalıştırmalar için aynı anda yapılabilecek çağrı sınırı vardır (Claude Code ve Codex 2, Antigravity 1, Ollama 1). Kurulum → **Sıra ve izinler** → **Araç başına ayarlar** altındaki **Aynı anda** ile değiştirin. Tek bir çalıştırma aynı anda en fazla 4 model çağrısı yapar.
