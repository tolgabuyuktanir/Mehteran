# Abonelikler ve sağlayıcı koşulları

Mehteran, sağlayıcıların kendi değiştirilmemiş komut satırı araçlarını bilgisayarınızda, kendi hesabınızla açılmış oturumla başlatır. Oturum bilgilerinizi hiçbir zaman okumaz, saklamaz ya da başka bir yere iletmez. Bu sayfa, sağlayıcıların otomatik kullanım için ne yazdığını ve Mehteran'ın bu yüzden ne yaptığını gösterir.

> Bu bir hukuki tavsiye değildir. 24 Kasım 2026'da denetlendi; koşullar değişebilir.

## Sağlayıcılar ne yazıyor

- **Anthropic, [Tüketici Koşulları](https://www.anthropic.com/legal/consumer-terms)** (Consumer Terms), madde 3.7, hizmetlere "through automated or non-human means, whether through a bot, script, or otherwise" (otomatik ya da insan dışı yollarla; bot, betik ya da başka bir yolla) erişmeyi yasaklar. İstisnalar, Anthropic API anahtarı ve Anthropic'in açıkça izin verdiği kullanımlardır.
- **Claude Code, [hukuk sayfası](https://code.claude.com/docs/en/legal-and-compliance)**, şuna izin verir: "an end user [...] signing in to the unmodified Claude Code binary with their own Claude subscription" (bir son kullanıcının değiştirilmemiş Claude Code programında kendi Claude aboneliğiyle oturum açması). Ürün geliştirenler "should use API key authentication" (API anahtarıyla kimlik doğrulama kullanmalıdır).
- **Aynı sayfa, kullanım sınırları için:** "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code" (Pro, Max ve Ultra planlarının duyurulan kullanım sınırları, Claude Code'un olağan, bireysel kullanımını varsayar).
- **OpenAI**, `codex exec` komutunu "repeatable workflows and pipelines" (tekrarlanabilir iş akışları ve işlem hatları) için belgeler ([Codex CLI](https://developers.openai.com/codex/cli)). [ChatGPT planıyla Codex](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) makalesi otomasyondan söz etmez.
- **Google'ın** [Gemini CLI koşullar sayfası](https://google-gemini.github.io/gemini-cli/docs/tos-privacy.html), her oturum açma türüne hangi koşulların uygulandığını söyler. Otomasyondan söz etmez.

## Bu sizin için ne demek

Tüketici aboneliğiyle zamanlanmış, toplu ya da arka planda çalıştırmalara izin verilip verilmediği açıkça belli değildir. Hesabınızın kullanımından siz sorumlusunuz.

- **Yoğun ya da gözetimsiz kullanım için** (zamanlamalar, toplu çalıştırmalar, arka plan) sağlayıcıların önerdiği yol API anahtarıdır.
- **Yerel bir modelin** (Ollama, LM Studio) böyle koşulları yoktur.

## Mehteran'ın varsayılan davranışı

| Ne çalışıyor | Neyi kullanabilir |
|---|---|
| Kendi başlattığınız bir çalıştırma | Bağladığınız her modeli. Bu kural onu etkilemez. |
| Zamanlanmış ya da toplu bir çalıştırma | Yalnızca yerel modelleri ve API anahtarlı araçları |
| Zamanlanmış bir sohbet mesajı | Zamanlanmış çalıştırmayla aynı |

- **Abonelik ya da ücretsiz hesap kullanacak bir adım**, zamanlama oluşturulurken ya da toplu çalıştırma başlarken nedeni söylenerek reddedilir.
- **Model `auto` ise** bu araçlar atlanır.
- **Duran bir adıma elle verdiğiniz model** de çalışır, çünkü başında siz varsınız.

## API anahtarı kullanma

1. **Kurulum** → **Sıra ve izinler** → **Araç başına ayarlar** bölümünü açın.
2. Araç için **API anahtarına izin ver (ücretli)** seçeneğini açın.
3. İş akışında o aracı adıyla seçin. Otomatik seçim, API anahtarıyla ücretlendirilen bir aracı hiçbir zaman almaz.

## Bu çalıştırmalarda aboneliklere izin verme

1. **Kurulum** → **Sıra ve izinler** → **Zamanlanmış ve toplu çalıştırmalar** bölümünü açın.
2. **Zamanlanmış ve toplu çalıştırmalarda aboneliklere ve ücretsiz hesaplara izin ver** seçeneğini açın.

Mehteran bu ayara her model çağrısından hemen önce yeniden bakar. Ayarı kapatırsanız süren bir zamanlanmış ya da toplu çalıştırma, böyle bir sonraki çağrıda durur.

İşin teknik yanı [Başında durulmayan çalıştırmaların kuralı](../reference/provider-terms.md) sayfasındadır.
