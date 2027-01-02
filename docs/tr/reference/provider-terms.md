# Başında durulmayan çalıştırmaların kuralı

Mehteran, sağlayıcıların kendi değiştirilmemiş komut satırı araçlarını bilgisayarınızda, kendi hesabınızla açılmış oturumla başlatır. Oturum bilgilerinizi hiçbir zaman okumaz, saklamaz ya da başka bir yere iletmez. Bu sayfa, sağlayıcıların koşullarının otomatik kullanım için ne dediğini ve bir çalıştırmanın başında kimse yokken Mehteran'ın ne yaptığını anlatır.

**Mimarideki yeri:** Politika ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/policy.py`, `mehteran/engine.py`. **Kullanımı:** [Abonelikler ve sağlayıcı koşulları](../start/provider-terms.md).

## Sağlayıcılar ne diyor?

### Anthropic

- [Tüketici Koşulları](https://www.anthropic.com/legal/consumer-terms) (Consumer Terms), madde 3.7, hizmetlere "through automated or non-human means, whether through a bot, script, or otherwise" (otomatik ya da insan dışı yollarla; bot, betik ya da başka bir yolla) erişmeyi yasaklar. İstisnalar, Anthropic API anahtarı ve Anthropic'in açıkça izin verdiği kullanımlardır.
- Claude Code'un [hukuk sayfası](https://code.claude.com/docs/en/legal-and-compliance) şuna izin verir: "an end user [...] signing in to the unmodified Claude Code binary with their own Claude subscription" (bir son kullanıcının değiştirilmemiş Claude Code programında kendi Claude aboneliğiyle oturum açması).
- Aynı sayfa şunu da söyler: "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code" (Pro, Max ve Ultra planlarının duyurulan kullanım sınırları, Claude Code'un olağan, bireysel kullanımını varsayar). Ürün geliştirenler ise "should use API key authentication" (API anahtarıyla kimlik doğrulama kullanmalıdır).

### OpenAI

- OpenAI, `codex exec` komutunu "repeatable workflows and pipelines" (tekrarlanabilir iş akışları ve işlem hatları) için belgeler ([Codex CLI](https://developers.openai.com/codex/cli)).
- [ChatGPT planıyla Codex](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) makalesi otomasyondan söz etmez.

### Google

- [Gemini CLI koşullar sayfası](https://google-gemini.github.io/gemini-cli/docs/tos-privacy.html), her oturum açma türüne hangi koşulların uygulandığını söyler. Otomasyondan söz etmez.

## Bu sizin için ne demek?

Tüketici aboneliğiyle zamanlanmış, toplu ya da arka planda çalıştırmalara izin verilip verilmediği açıkça belli değildir. **Hesabınızın kullanımından siz sorumlusunuz.**

Yoğun ya da gözetimsiz kullanım için (zamanlamalar, toplu çalıştırmalar, arka plan) sağlayıcıların önerdiği yol API anahtarıdır. Kullanmak için Kurulum → **Sıra ve izinler** → **Araç başına ayarlar** altında o aracın **API anahtarına izin ver (ücretli)** seçeneğini açın ([Ücretlendirme koruması](providers.md#ücretlendirme-koruması)).

Yerel bir modelin (Ollama, LM Studio) böyle koşulları yoktur.

## Mehteran varsayılan olarak ne yapar?

Zamanlanmış ve toplu çalıştırmalar yalnızca yerel modelleri ve API anahtarlı araçları kullanır.

| Adım | Ne olur? |
|---|---|
| aboneliği ya da ücretsiz hesabı olan bir aracı adıyla istiyorsa | Zamanlama oluşturulurken ya da toplu çalıştırma başlarken, nedeni söylenerek reddedilir |
| `auto` modelini kullanıyorsa | Aboneliği, ücretsiz hesabı ya da API anahtarıyla ücretlenen araçlar atlanır. Başta yalnızca yerel modeller kalır. API anahtarınızı kullanmak için adımda aracı adıyla seçin |
| komutuyla verilen bir sağlayıcıyı istiyorsa | Ücretlendirmesi bilinmediği için reddedilmez |

Kendi başlattığınız bir çalıştırma bundan etkilenmez. Duran bir adıma elle verdiğiniz model de çalışır.

## Bu çalıştırmalarda aboneliklere izin verme

1. Kurulum → **Sıra ve izinler** → **Zamanlanmış ve toplu çalıştırmalar** bölümünü açın.
2. **Zamanlanmış ve toplu çalıştırmalarda aboneliklere ve ücretsiz hesaplara izin ver** seçeneğini açın.

Mehteran bu ayara her model çağrısından hemen önce yeniden bakar. Ayarı kapatırsanız süren bir zamanlanmış ya da toplu çalıştırma, böyle bir sonraki çağrıda durur.

| | |
|---|---|
| **Kuralın yeri** | `mehteran/policy.py` içinde `check()` |
| **Ayarın yeri** | `<veri>/configurations/providers.toml` içinde `unattended_subscriptions = true` |
| **API** | `PUT /api/providers {"unattended_subscriptions": bool}` |

## Hukuki tavsiye değildir

Bu bir hukuki tavsiye değildir. 24 Kasım 2026'da denetlendi; koşullar değişebilir.

## Ayrıca bakın

- [İstek ve politika](requests-and-policy.md): politikanın sorduğu bütün sorular
- [Zamanlama](schedules.md) ve [Zamanlanmış mesajlar](scheduled-messages.md)
- [Yapay zekâ araçları](providers.md): her aracın ücretlendirmesi
