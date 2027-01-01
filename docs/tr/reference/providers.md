# Yapay zekâ araçları (sağlayıcılar)

Mehteran yapay zekâ araçlarını kendi bağdaştırıcılarıyla çağırır; her araç için `mehteran/providers/` içinde bir modül vardır: `claude` (Claude Code), `codex` (Codex CLI; eski ad `chatgpt` de çalışır), `antigravity` (Antigravity CLI), `gemini` (Gemini CLI) ve `ollama` (yerel modeller). Her bağdaştırıcı aracın komutunu ve Mehteran'ın kendi güvenli bayraklarını, tarafsız sistem istemini, cevabın ve kullanım sınırının nasıl okunduğunu, metnin nereye gittiğini, ücretlendirme türünü, bağlam boyutunu ve varsayılan aynı anda çağrı sayısını bilir. Komutuyla verilen bir sağlayıcı (ayar dosyasının bir `[providers.*]` bölümü, [Veriler nerede](data.md) bölümüne bakın) `mehteran.common.calls.call_command` ile çalışır.

| Araç | Gösterilen ücretlendirme | Metnin gittiği yer | Mehteran'ın eklediği bayraklar |
|---|---|---|---|
| Claude Code | abonelik (`claude auth status` Mehteran'ın aktardığı bir `apiKeySource` gösterirse API anahtarı) | Anthropic | `-p --safe-mode --tools "" --no-session-persistence --strict-mcp-config --output-format stream-json --verbose --system-prompt …`; asla `--bare` (API anahtarı gerektirir) |
| Codex CLI | abonelik (`codex login status` öyle derse API anahtarı) | OpenAI | `exec --sandbox read-only --ephemeral --ignore-user-config --skip-git-repo-check --color never -o <dosya>` |
| Antigravity CLI | ücretsiz hesap | Google | `--input-format stream-json --output-format stream-json --disable-slash-commands` |
| Gemini CLI | API anahtarı (ücretli): kişisel Google hesapları ücretsiz CLI oturumunu kaybetti; ücretsiz Google yolu Antigravity CLI'dır | Google | `-p … -o json --skip-trust` |
| Ollama | yerel (`…:cloud` / `…-cloud` model: Ollama Cloud, yerel değil) | bu bilgisayar | 127.0.0.1 üzerindeki Ollama HTTP arayüzü |
| Yerel sunucu (`openai-local`) | yerel | bu bilgisayar | `stream: true` ile `POST <adres>/chat/completions` (LM Studio, llama.cpp'nin llama-server'ı, vLLM) |

## Yerel sunucu

Kurulum → "Sıra ve izinler" → "Yerel sunucu (OpenAI uyumlu)": sunucunun adresi (yalnızca `http(s)://127.0.0.1|localhost|[::1]:<port>/…`), bir model (ya da sunucunun `GET <adres>/models` listesindeki ilki), "Kaydet" ve "Dene". Mehteran onu standart kitaplıkla (`urllib`), vekil sunucu kullanmadan ve yönlendirme izlemeden çağırır; böylece Mehteran metni yalnızca bu bilgisayara gönderir. Cevap canlı günlüğe akar. Yerel sayılır (`auto:local`, gizlilik: yerel). Sunucunun kendisi metni başka yere iletebilir: LiteLLM gibi bir ağ geçidi bir bulut modeline sorabilir ve Mehteran bunu göremez. Böyle bir sunucu için "Bu sunucu metni internetteki bir hizmete iletiyor" seçeneğini işaretleyin (`forwards = true`): sunucu o zaman yerel sayılmaz, "gizlilik: yerel" bir çalıştırma onu reddeder ve `auto` onu seçmez. Başlamış bir "gizlilik: yerel" çalıştırma bunu her model çağrısından önce yeniden denetler. Onu adıyla yine seçebilirsiniz. Bir adım onu `openai-local/<model>` olarak kullanır; içinde `/` olan bir model adı yazılamaz. Ayarlar: `[providers.openai-local] url = "http://127.0.0.1:1234/v1"`, `model = "…"`.

Claude bayrakları `claude --help` (2.1.316) ile denetlendi. Codex bayrakları Codex CLI başvurusundan alındı; `codex exec` burada gerçek bir çağrıyla denenmedi, klasörde çalışan bir sohbet ise denendi (Codex CLI 0.167.0). Antigravity CLI'da `--sandbox` ve `--mode plan` var; Mehteran onları eklemez: düz bir cevabı değiştirmediklerini denetlemek gerçek bir model çağrısı ister, plan kipi de istenen metin yerine bir planla cevap verebilir. Her çağrı boş bir geçici klasörde çalışır ve hiçbir araç istemez.

## Klasörde çalışan sohbet: Agent Client Protocol (ACP)

"Bir klasörü okusun" ya da "Bir klasörü düzenlesin" seçili bir sohbette ve projelerde Mehteran, Codex ve Antigravity CLI ile [ACP](https://agentclientprotocol.com) üzerinden konuşur (`mehteran/providers/acp.py`): aracın standart girişi ve çıkışı üzerinden JSON-RPC mesajları. Yanıt yazıldıkça görünür, sonraki mesaj aracın kendi oturumunu sürdürür. Araç izin istediğinde Mehteran yanıtlar. Klasörün içindeki dosya değişikliğine (yalnızca "Bir klasörü düzenlesin" ile), klasörün içini okumaya ve web'e (zamanlanmış bir turda değil) izin verir. Komut çalıştırabilen bir sohbette komut, komut kurallarına gider: çalışır ya da bir kartta kullanıcıyı bekler ([Sohbetler](chat.md) sayfasına bakın). Mehteran geri kalan her şeyi reddeder ve araç onsuz devam eder; komut çalıştırmayan bir sohbette buna bütün komutlar dahildir. Claude Code kendi komut satırıyla çalışmayı sürdürür. Bağlantılarınızın araçlarına da izin verir; onları Mehteran kendisi denetler. "Yalnızca sohbet" seçili bir sohbet de bağlantısı varsa bu yolu kullanır: kendi boş klasöründe, o araçlarla ve dosya değişikliği olmadan. Orada Codex'in komut satırı yoktur, kendi eklentileri ve MCP sunucuları da kapalıdır. Antigravity CLI, zararsız saydığı bir komutu (örneğin `ls`) kendi korumalı alanında sormadan çalıştırabilir. Orada başarısız olan bir komutu dışarıda çalıştırmak için `BypassSandbox` ile yeniden ister: sohbetin korumalı alanı açıkken Mehteran bunu kart göstermeden reddeder; kapalıyken kullanıcıya bir kart gelir.
- Codex için bir parça daha gerekir: Codex ACP 2.18.0. Kurulum → "Codex klasörlerinizde çalışsın" → Kur ya da bir projenin mesaj kutusunun altındaki "Kur". `npm ci --ignore-scripts`, onu `mehteran/codex_acp_lock/package-lock.json` kilit dosyasından (tam sürümler ve sha512 sağlamaları) `.runtime/codex-acp` içine kurar; yaklaşık 18 MB. Node.js gerekir ve giriş yaptığınız Codex'i kullanır. Codex komutları kendi korumalı alanında çalıştırır: komutlar yalnızca klasöre ve geçici klasörünüze (`$TMPDIR`) yazar, ağa çıkamaz.
- Bir klasör, program başlatan ayarlar getirebilir (`.codex/config.toml`, `.agents/hooks.json`, `.agents/mcp_config.json`, `.agents/plugins/`). Mehteran araçların bunları yüklemesine izin vermez: Codex'e klasör "untrusted" olarak verilir, Codex'te o klasöre güvenmiş olsanız bile. Antigravity CLI sohbetin boş bir klasörünü açar ve klasörünüzdeki her dosyayı Mehteran'a sorar.

### Kullanıcının eklediği ajan

Kurulum → "Yapay zekâ hesapları" → "Kendi ajanlarınız", ACP'nin 1. sürümünü konuşan her programı ekler (`mehteran/agents.py`, `mehteran/providers/agent_card.py`; bkz. [Kendi ajanlarınız](../use/own-agents.md)). Bütün çağrıları, bir iş akışı adımınınkiler de, ACP üzerinden gider.
- Deneme (`acp.probe`) komutu boş bir geçici klasörde başlatır, her soruyu reddeder ve şunları saklar: sürüm (`agentInfo.version`), yeni bir oturumun modu, oturumun sürdürülüp sürdürülemediği ve düzeyler. Klasör düzeyleri için ajanın `edit` türünde, yolu yazan, "bir kez izin ver" ve "reddet" seçenekleri olan bir soru sorması ve sormadan dosya oluşturmaması gerekir. Komutlar için aynı soruyu komuttan önce de sorması gerekir. Denemede görülmeyen sayılmaz.
- Mehteran her oturumdan önce sürümü denenen sürümle karşılaştırır. Sürüm farklıysa çağrıyı reddeder, metin göndermez ve ajan denenmemiş sayılır.
- Modu olmayan bir ajan için mod ayarlanmaz. Oturumu sürdüremeyen bir ajana Mehteran her mesajda konuşmayı yeniden gönderir.
- Bir çalıştırmanın ayarları ajanı başlangıçtaki hâliyle tutar. Mehteran ajanın kartını her çağrıdan hemen önce yeniden okur: o zamandan beri kapatılan, kaldırılan ya da değişen ajan reddedilir.

## Ücretlendirme koruması

İşçi sürecin ortamında `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `CODEX_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY` bulunmaz; böylece bir araç yanlışlıkla bir API hesabını ücretlendiremez. Bir araç için "API anahtarına izin ver (ücretli)" (Kurulum → "Sıra ve izinler" → "Araç başına ayarlar") o araca kendi değişkenlerini geri verir. Seçim her çalıştırmayla saklanır. Bir aracın kendisinin sakladığı anahtar (Codex'te API anahtarıyla oturum, `~/.gemini/.env`) bir ortam değişkeni değildir: Kurulum sekmesi o zaman "API anahtarı (ücretli)" gösterir.

## `auto`

Model `auto`, `auto:fast`, `auto:strong` ya da `auto:local` olabilir (şablonların varsayılanı `auto`). Bir çalıştırma başlarken Mehteran kullanıcının model sırasını alır (Kurulum: "Model sırası", ↑ ↓ ve ✕ ile; sıra yoksa kurulu ve oturum açılmış araçlar Claude Code, Codex, Antigravity, Ollama sırasıyla) ve yalnızca kurulu, oturum açılmış ve API anahtarıyla ücretlendirmeyen araçları tutar. `auto` ilkini alır; `auto:fast` aracın hızlı modelini (Claude: `haiku`) ya da düşük düşünme düzeyini; `auto:strong` güçlü modelini (Claude: `opus`) ya da yüksek düzeyi; `auto:local` yalnızca bu bilgisayardaki bir modeli. Kullanım sınırı henüz kalkmamış bir sağlayıcı sona gider. Seçim ve öteki adaylar çalıştırmayla saklanır (`provider_cfg.auto`). Çalıştırma formu "Otomatik: <model> · <kullanım>" gösterir ve bunun yerine bir araç seçmenize izin verir; varsayılan aracı burada çalışamayan bir şablon `auto` ile açılır.

## Çalıştırmalar arası kullanım sınırları

Her çağrıdan önce, son kullanım sınırı henüz kalkmamış bir sağlayıcı (yalnızca Mehteran'ın kendi çağrı kayıtlarından bilinir: tüm çalıştırmaların `calls` tablosu) çağrı yapılmadan engelli sayılır. Bir `auto` adımı o zaman adaylarındaki sıradaki modele geçer; hepsi engelliyse en erken kalkan sınıra kadar bekler. Sabit modelli bir adım eskisi gibi bekler. Bir adım kendi sınırını bu yolla saymaz (onu kendisi bekler; devam ettirme yeniden dener).

## Aynı anda çağrılar

Her aracın, bir Mehteran programının tüm çalıştırmaları boyunca aynı anda çağrı sınırı vardır (varsayılanlar: Claude Code ve Codex 2, Antigravity 1, Ollama 1; Kurulum → "Sıra ve izinler" → "Araç başına ayarlar" → "Aynı anda"). Bu, çalıştırma başına 4 çağrı sınırına eklenir.

## Gizlilik: yerel

`privacy: local` (en üst düzey anahtar) içeren bir iş akışı ya da "Yalnızca bu bilgisayardaki modeller" ile başlatılan bir çalıştırma yalnızca yerel modelleri kabul eder: `auto`, `auto:local` olur, başka her model çalıştırma başlamadan reddedilir. Çalıştırma formundaki tahmin her adımı metninin gittiği yerle listeler ("Gönderildiği yer: Anthropic", "Bu bilgisayarda kalır (Ollama)") ve gizlilik: yerel seçeneğinin reddedeceği adımları işaretler.

## Tüm adımlar için model

Çalıştır bölümündeki "Tüm adımlar için model" seçeneği, iş akışı ve model alanları ne derse desin, iş akışının tüm model adımlarını tek bir araçla (ya da "Otomatik" ile: model sırası) çalıştırır; adımların yedek modelleri de onu kullanır ve iş akışının kendi model alanları gizlenir. Yapay zekâ araçlarından yalnızca birine sahip olan kişi içindir: Claude için yazılmış bir iş akışı yalnızca Codex ile çalışır. Tahmin seçilen modeli gösterir. Gizlilik: yerel yine geçerlidir. Bulunmayan bir aracı adlandıran çalıştırma bunu söyler ve bu seçeneği gösterir. API: `POST /api/runs` ve tahminde (`POST /api/templates/<kaynak>/<id>/estimate`) `every_step`; komut satırı: `mehter run <iş akışı> --every-step codex`.

**Ayar dosyası** `<veri>/configurations/providers.toml` (Kurulum sekmesi yazar; gizli bilgi yok):

```toml
order = ["claude", "codex/gpt-5.5@high", "ollama/qwen3:8b"]
primary = "claude"
[providers.claude]
api_key = false
concurrency = 2
[providers.ollama]
model = "gemma3:4b"
options = {num_ctx = 8192}
```

`primary`, Kurulumun ilk sorusundaki hesaptır (`claude`, `codex`, `antigravity`, `ollama`; yoksa seçilmemiş). `benchmarks = true`, takımın Mehterbaşı'sına her modelin yayımlanmış testlerdeki başarısını gösterir (`mehteran/benchmarks.py`, `mehteran/benchmarks.json`). Kapalıdır ve Kurulum sekmesinde anahtarı yoktur: yapılan karşılaştırmada yanıtlar belirgin biçimde iyileşmedi. API: `GET /api/providers` → `{providers: [{name, label, vendor, local, adapter, installed, signed_in, billing, default_billing, api_key_allowed, key_dropped, problem, concurrency, in_use, blocked_until, models}], order, order_is_default, auto: {auto|auto:fast|auto:strong|auto:local: {name, vendor, local}|null}}`; `PUT /api/providers {order?: [model], providers?: {ad: {api_key?, concurrency?}}}`. `POST /api/runs` ve tahmin `privacy: "local"` alır.
