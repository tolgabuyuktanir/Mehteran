# Yapay zekâ araçları (sağlayıcılar)

Mehteran her yapay zekâ aracını bir **uyarlayıcı** ile çağırır. Uyarlayıcı aracın nasıl başlatıldığını, yanıtının nasıl okunduğunu ve neler yapabildiğini bilir. Bu sayfa her aracın uyarlayıcısını, eklediğiniz ajanların ve sunucuların yuvalarını ve `auto` seçiminin her araçtan neyi aldığını anlatır.

**Mimarideki yeri:** Uyarlayıcı ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/providers/`, `mehteran/sockets.py`, `mehteran/agents.py`. **Kullanımı:** [Yapay zekâ araçlarını bağlama](../start/connect-ai.md).

## Uyarlayıcı nedir?

Uyarlayıcı kullanıldığında çözümleyici ve politika kararını vermiştir: işi hangi modelin yapabileceğini onlar söyler. Uyarlayıcı çağrıyı tek bir aracın diline çevirir. Ardından işçi aracı başlatır ya da sunucusuna sorar. Aracın kendisi, değiştirilmemiş resmî program olarak kalır.

Her aracın `mehteran/providers/` içinde bir modülü vardır. Modül şunları bildirir:

| Ne | Örnek |
|---|---|
| Komut ve Mehteran'ın eklediği güvenli bayraklar | `codex exec --sandbox read-only …` |
| İstemin nasıl verildiği; araç alıyorsa tarafsız bir sistem istemiyle | standart girişten |
| Yanıtın ve kullanım sınırının nasıl okunduğu | Claude Code'un son `result` olayı |
| Metnin nereye gittiği | Anthropic |
| Ücretlendirme türü ve bir API hesabını ücretlendirecek ortam değişkenleri | abonelik; `ANTHROPIC_API_KEY` |
| Bir sohbette neler yapabildiği | klasör okuma, düzenleme, komut çalıştırma, bağlantı kullanma |
| Bağlam boyutu ve aynı anda çağrı sayısı | 200.000 token; 2 çağrı |

Bir araca özgü olan her şey yalnızca onun uyarlayıcısındadır. Politika gibi ortak modüller hiçbir ürünün adını anmaz.

## Araçlara toplu bakış

Bir sohbet ya da adım, aracı adıyla seçer; isterse modeli ve düşünme düzeyini de yazar: `claude/opus@high`.

| Araç | Adı | Metnin gittiği yer | Gösterilen ücretlendirme | Aynı anda çağrı |
|---|---|---|---|---|
| Claude Code | `claude` | Anthropic | abonelik | 2 |
| Codex CLI | `codex` (eski ad `chatgpt` de çalışır) | OpenAI | abonelik | 2 |
| Antigravity CLI | `antigravity` | Google | ücretsiz hesap | 1 |
| Gemini CLI | `gemini` | Google | API anahtarı (ücretli) | 2 |
| Ollama | `ollama` | bu bilgisayar | yerel | 1 |
| Yerel sunucu | `openai-local` | bu bilgisayar | yerel | 1 |
| Kendi ajanınız | kartının kimliği | bilinmiyor | bilinmiyor | 2 |

Bir iş akışı adımının çağrısı boş bir geçici klasörde çalışır ve hiçbir araç istemez. İki tür adım farklıdır: bağlantısı olan adım o araçları, tarayıcı ajanı adımı da tarayıcıyı alır.

## Claude Code

| | |
|---|---|
| **Nasıl başlatılır?** | `claude -p`; istem standart girişten verilir, çıktı JSON olaylarıdır. API anahtarı gerektiren `--bare` asla kullanılmaz |
| **Oturum ve ücretlendirme** | Claude aboneliğiniz. `claude auth status`, Mehteran'ın aktardığı bir `apiKeySource` gösterirse Kurulum "API anahtarı (ücretli)" yazar |
| **Modlar** | Hepsi ([Sohbetler](chat.md#modlar)). "Otomatik" modda komutları kendi güvenlik denetimi inceler |
| **Neler yapabilir?** | Komutlar, bağlantılar ve tarayıcı ajanı adımları. Tarayıcı ajanı adımlarını yapan ve yazarken mesajlarınızı alan tek araçtır. Düşünme düzeyleri: `low`, `medium`, `high`, `xhigh`, `max` |
| **Sınırlar** | Aynı anda 2 çağrı; 200.000 token bağlam varsayılır. Kullanım sınırlarını kendisi bildirir |

Bir iş akışı adımının bayrakları, `claude --help` (2.1.316) ile denetlendi:

```text
-p --safe-mode --tools "" --no-session-persistence --strict-mcp-config
--output-format stream-json --verbose --system-prompt …
```

Claude Code bir klasörde de kendi komut satırıyla çalışır, ACP kullanmaz. Dosya değişikliklerini ve komutlarını Mehteran'ın kancaları denetler ([Güvenlik tasarımı](security.md)).

## Codex CLI

| | |
|---|---|
| **Nasıl başlatılır?** | Bir adımda ve "Yalnızca sohbet" ile `codex exec`. Klasörde ve bağlantılarla [ACP](#klasörde-çalışan-sohbet-agent-client-protocol-acp) üzerinden |
| **Oturum ve ücretlendirme** | ChatGPT planınız. `codex login status` öyle derse Kurulum "API anahtarı (ücretli)" yazar |
| **Modlar** | "Yalnızca sohbet". "Codex klasörlerinizde çalışsın" kurulunca "Manuel" dışında hepsi: her dosya değişikliğinden önce bekleyemez |
| **Neler yapabilir?** | Bu parçayla komutlar ve bağlantılar da. Komutlar Codex'in kendi korumalı alanında çalışır. Düşünme düzeyleri: `low`, `medium`, `high`, `xhigh` |
| **Sınırlar** | Aynı anda 2 çağrı; 200.000 token bağlam varsayılır. Komutlara izin vermeyen bir projede yalnızca okuyabilir |

Bir iş akışı adımının bayrakları:

```text
exec --sandbox read-only --ephemeral --ignore-user-config
--skip-git-repo-check --color never -o <dosya>
```

Bu bayraklar Codex CLI başvurusundan alındı. `codex exec` burada gerçek bir çağrıyla denenmedi. Klasörde çalışan bir sohbet ise Codex CLI 0.167.0 ile denendi.

## Antigravity CLI

| | |
|---|---|
| **Nasıl başlatılır?** | `agy`; giriş de çıkış da JSON olaylarıdır. Klasörde ve bağlantılarla [ACP](#klasörde-çalışan-sohbet-agent-client-protocol-acp) üzerinden |
| **Oturum ve ücretlendirme** | Kişisel bir Google hesabı; sınırlarla ücretsiz |
| **Modlar** | Hepsi |
| **Neler yapabilir?** | Komutlar ve bağlantılar. Düşünme düzeyleri: `low`, `medium`, `high` |
| **Sınırlar** | Aynı anda 1 çağrı; 1.000.000 token bağlam varsayılır. Kalan kullanımı Mehteran'a bildirmez |

Bir iş akışı adımının bayrakları:

```text
--input-format stream-json --output-format stream-json --disable-slash-commands
```

- **Bir adıma verilmeyen bayraklar.** `--sandbox` ve `--mode plan` vardır. Düz bir yanıtı değiştirip değiştirmedikleri yalnızca gerçek bir model çağrısıyla denetlenebilir; plan kipi bir planla yanıt da verebilir.
- **"Yalnızca sohbet" iki bayrağı da alır**, çünkü araçta "araç kullanma" diyen bir anahtar yoktur. Bağlantılar açıkken sohbet ACP üzerinden gider.
- **Saklanan konuşmalar.** Araç her konuşmayı saklar. Mehteran bir iş akışı çağrısınınkini çağrıdan sonra siler.

## Gemini CLI

| | |
|---|---|
| **Nasıl başlatılır?** | `gemini -p … -o json --skip-trust` |
| **Oturum ve ücretlendirme** | Her zaman "API anahtarı (ücretli)" olarak gösterilir: kişisel Google hesapları bu aracın ücretsiz oturumunu kaybetti. Google'a ücretsiz yol Antigravity CLI'dır |
| **Modlar** | "Yalnızca sohbet" |
| **Neler yapabilir?** | Metne yanıt verir. Klasör, komut, bağlantı ve düşünme düzeyi yoktur |
| **Sınırlar** | Aynı anda 2 çağrı; 1.000.000 token bağlam varsayılır. `auto` onu hiç seçmez. Yanıt yalnızca sonda görünür |

## Ollama

| | |
|---|---|
| **Nasıl başlatılır?** | `127.0.0.1` üzerindeki Ollama HTTP API'si. Gerekince sunucuyu Mehteran başlatır |
| **Oturum ve ücretlendirme** | Yok; ücretsiz |
| **Modlar** | "Yalnızca sohbet". Araç çağırabilen bir modelde "Klasörü okusun", "Plan" ve "Düzenlemeleri kabul et" de |
| **Neler yapabilir?** | Klasördeki dosyalar ve bağlantılar: [araçları Mehteran çalıştırır](local-models-with-tools.md). Komut yoktur |
| **Sınırlar** | Aynı anda 1 çağrı. Bağlam her çağrı için boyutlandırılır ([Ollama](local-tools.md#ollama)) |

Adı `…:cloud` ya da `…-cloud` gibi olan bir model Ollama Cloud'da çalışır. Yerel sayılmaz: `auto:local` ve "Yalnızca bu bilgisayardaki modeller" onu reddeder.

## Yerel sunucu

Bu uyarlayıcı, bu bilgisayarda OpenAI uyumlu API sunan her sunucu içindir: örneğin LM Studio, llama.cpp'nin `llama-server` programı ya da vLLM.

| | |
|---|---|
| **Nasıl başlatılır?** | Sunucuyu siz başlatırsınız. Mehteran `stream: true` ile `POST <adres>/chat/completions` gönderir |
| **Oturum ve ücretlendirme** | Yok; ücretsiz |
| **Modlar** | Ollama'daki gibi. Mehteran modelin araç çağırıp çağıramadığını çağrıdan önce denetlemez |
| **Neler yapabilir?** | Klasördeki dosyalar ve bağlantılar; onları Mehteran çalıştırır. Komut yoktur |
| **Sınırlar** | Aynı anda 1 çağrı; 8.192 token bağlam varsayılır. Adında `/` olan bir model kullanılamaz |

Kurmak için Kurulum → **Sıra ve izinler** → **Yerel sunucu (OpenAI uyumlu)** bölümünü açın. Adresi ve isterseniz bir model yazın; model yazmazsanız `GET <adres>/models` listesindeki ilk model kullanılır. Sonra **Kaydet** ve **Dene** düğmelerine basın. Bir adım onu `openai-local/<model>` olarak kullanır.

### Bu bilgisayarda ne kalır?

Mehteran yalnızca bu bilgisayarın port içeren bir adresini kabul eder: `127.0.0.1`, `localhost` ya da `[::1]`. Vekil sunucu kullanmaz ve yönlendirme izlemez. Böylece Mehteran metni yalnızca bu bilgisayara gönderir.

Sunucu ise metni başka yere iletebilir. LiteLLM gibi bir ağ geçidi buluttaki bir modele sorabilir ve Mehteran bunu göremez. Böyle bir sunucu için **Bu sunucu metni internetteki bir hizmete iletiyor** seçeneğini işaretleyin (`forwards = true`). O zaman:

- sunucu yerel sayılmaz ve `privacy: local` taşıyan bir çalıştırma onu reddeder; başlamış bir çalıştırmada bu, her çağrıdan önce yeniden denetlenir;
- `auto` onu seçmez; adıyla yine seçebilirsiniz.

## Klasörde çalışan sohbet: Agent Client Protocol (ACP)

Bir klasörde çalışan sohbette ve projelerde Mehteran, Codex ve Antigravity CLI ile [ACP](https://agentclientprotocol.com) üzerinden konuşur. Mesajlar, aracın standart girişi ve çıkışı üzerinden giden JSON-RPC mesajlarıdır (`mehteran/providers/acp.py`). Yanıt yazıldıkça görünür, sonraki mesaj aracın kendi oturumunu sürdürür.

Araç izin istediğinde Mehteran yanıtlar:

| Aracın istediği | Yanıt |
|---|---|
| Klasörün içini okumak | evet |
| Klasörün içinde bir dosya değişikliği | Dosya değiştiren bir modda evet. "Manuel" modda size sorulur |
| Web | evet; zamanlanmış bir mesajda hayır |
| Bağlantılarınızın bir aracı | evet; çağrıyı Mehteran kendisi denetler |
| Komut çalıştırabilen bir sohbette bir komut | Komut kuralları karar verir: çalışır ya da bir kartta sizi bekler ([Sohbetler](chat.md)) |
| Geri kalan her şey ve öteki sohbetlerde her komut | hayır; araç onsuz devam eder |

Bağlantısı olan bir sohbet "Yalnızca sohbet" seçiliyken de bu yolu kullanır. Araç o zaman sohbetin kendi boş klasöründe, o araçlarla ve dosya değiştirmeden çalışır. Orada Codex'in komut satırı yoktur; kendi eklentileri ve MCP sunucuları kapalıdır.

### Komutlar ve korumalı alan

- **Codex** komutları kendi korumalı alanında çalıştırır. Komutlar yalnızca klasöre ve geçici klasörünüze (`$TMPDIR`) yazar, ağa çıkamaz. Codex yalnızca dışarıda çalışması gereken için izin ister.
- **Antigravity CLI**, zararsız saydığı bir komutu, örneğin `ls`, kendi korumalı alanında sormadan çalıştırabilir. Komut orada başarısız olursa onu dışarıda çalıştırmak için `BypassSandbox` ile yeniden ister.
- **Korumalı alanın dışındaki komuta sohbetin anahtarı karar verir.** "Komutları korumalı alanda çalıştır" açıkken Mehteran komutu kart göstermeden reddeder. Kapalıyken size bir kart gelir.

### Codex için ek parça

Codex'in bir klasörde çalışması için Codex ACP 2.18.0 gerekir. Kurulum → **Yerel araçlar** → **Codex klasörlerinizde çalışsın** altından ya da bir projenin mesaj kutusunun altındaki **Kur** ile kurun.

Onu `npm ci --ignore-scripts`, `mehteran/codex_acp_lock/package-lock.json` kilit dosyasından, tam sürümler ve sha512 özetleriyle `.runtime/codex-acp` içine kurar (yaklaşık 18 MB). Node.js gerekir; oturum açtığınız Codex kullanılır.

### Bir klasörün getirdiği ayarlar

İndirilen bir proje, program başlatan ayarlar içerebilir: `.codex/config.toml`, `.agents/hooks.json`, `.agents/mcp_config.json` ve `.agents/plugins/`. Mehteran araçların bunları yüklemesine izin vermez:

- Codex'e klasör "untrusted" olarak verilir; Codex'te o klasöre güvenmiş olsanız bile.
- Antigravity CLI sohbetin boş bir klasörünü açar ve klasörünüzdeki her dosyayı Mehteran'dan ister.

## Başka ajanlar ve sunucular için yuvalar

Yeni bir yapay zekâ bir **yuvaya** uyuyorsa yeni kod istemez. Ona nasıl ulaşılacağını söyleyen bir kart eklersiniz; Mehteran parçayı kullanılmadan önce dener. Bir kartın ne içerdiği [Model seçimi](choosing-a-model.md) sayfasındadır.

| Yuva | Ne uyar? | Nerede çalışır? |
|---|---|---|
| `acp` | Agent Client Protocol'ün 1. sürümünü konuşan bir ajan | Onu adıyla seçen bir sohbet ya da adım |
| `comfyui` | Resim ve video için bu bilgisayardaki bir ComfyUI sunucusu | Resim ve video adımları; ücretsiz, yerel ve denenmiş bir model sohbette de |
| `builtin` | Mehteran'ın kendi resim kaynakları: bu bilgisayardaki resim aracı, OpenAI ve Gemini | Resim adımları; sizin kartlarınız bu yuvayı kullanamaz |

Ajan, bir model gibi çalışır. Resim ve videonun tek girişi `sockets.py` dosyasıdır: işten hemen önce politikaya sorar, sonra yuvanın modülünü çağırır. Başka yerde çalıştığı bilinmeyen iş bu bilgisayarın belleğini kullanır; bu yüzden böyle işlerden aynı anda yalnızca biri çalışır.

### Sizin eklediğiniz ajan

Onu Kurulum → **Yapay zekâ hesapları** → **Kendi ajanlarınız** altında eklersiniz ([Kendi ajanlarınız](../use/own-agents.md)).

| | |
|---|---|
| **Nasıl başlatılır?** | Sizin komutunuzla; iş akışı adımları dahil her çağrıda ACP üzerinden |
| **Oturum ve ücretlendirme** | Oturumu aracın kendisinde açarsınız. Mehteran bir çağrının ücretini bilmez |
| **Modlar** | Denemenin bulduğu kadarı: yalnızca "Yalnızca sohbet" ya da bir klasör de ya da komutlar da |
| **Neler yapabilir?** | Ayarlı olduğu modeli kullanır. Bağlantı almaz; anahtar ya da parola gibi görünen hiçbir ortam değişkeni de verilmez |
| **Sınırlar** | Aynı anda 2 çağrı; 128.000 token bağlam varsayılır. `auto` ile, bir takım görevinde ya da yalnızca yerel işlerde kullanılmaz. Sohbetin korumalı alanı açıkken komutları reddedilir |

Deneme, komutu boş bir geçici klasörde başlatır ve her soruyu reddeder. Denemede görülmeyen sayılmaz:

1. **Klasör düzeyleri** için ajanın `edit` türünde, yolu yazan, "bir kez izin ver" ve "reddet" seçenekleri olan bir soru sorması ve sormadan dosya oluşturmaması gerekir.
2. **Komutlar** için aynı soruyu komuttan önce de sorması gerekir.
3. Mehteran sürümü (`agentInfo.version`), yeni bir oturumun modunu ve oturumun sürdürülüp sürdürülemediğini saklar.

Denemeden sonra:

- **Her oturumdan önce** Mehteran sürümü denenen sürümle karşılaştırır. Sürüm farklıysa çağrıyı reddeder, metin göndermez ve ajan denenmemiş sayılır.
- **Her çağrıdan hemen önce** kartı yeniden okur. Çalıştırma başladığından beri kapatılan, kaldırılan ya da değişen ajan reddedilir.
- **Modu olmayan bir ajan** için mod ayarlanmaz. Oturumu sürdüremeyen bir ajana her mesajda konuşma yeniden gönderilir.

### Komutuyla verilen bir sağlayıcı

Ayar dosyası `config.toml` içinde `command` taşıyan bir `[providers.*]` bölümü, uyarlayıcısı olmayan bir program ekler ([Veri klasörü](data.md)). Program `mehteran.common.calls.call_command` ile çalışır, istemi alır ve yanıtını sonunda verir. Yalnızca sohbet eder; hesabını ve ücretini yalnızca siz bilirsiniz.

## Ücretlendirme koruması

İşçinin ortamında bu değişkenlerin hiçbiri bulunmaz; böylece bir araç yanlışlıkla bir API hesabını ücretlendiremez:

```text
ANTHROPIC_API_KEY  ANTHROPIC_AUTH_TOKEN  CODEX_API_KEY  OPENAI_API_KEY  GEMINI_API_KEY  GOOGLE_API_KEY
```

- **Bir anahtara izin vermek için** Kurulum → **Sıra ve izinler** → **Araç başına ayarlar** altında o aracın **API anahtarına izin ver (ücretli)** seçeneğini açın. Araç o zaman yalnızca kendi değişkenlerini geri alır. Seçim her çalıştırmayla birlikte saklanır.
- **Aracın kendisinin sakladığı anahtar** bir ortam değişkeni değildir; örneğin Codex'te API anahtarıyla açılan oturum ya da `~/.gemini/.env`. Kurulum o zaman "API anahtarı (ücretli)" gösterir.

## `auto`

`auto` ile Mehteran modeli **sizin sıranıza** göre seçer. Şablonların varsayılanı budur. Sırayı Kurulum → **Sıra ve izinler** → **Model sırası** altında ↑, ↓ ve ✕ ile belirlersiniz.

| Seçim | Sıradaki bir araçtan neyi alır? |
|---|---|
| `auto` | Aracı, sırada durduğu gibi |
| `auto:fast` | Hızlı modelini (Claude: `haiku`) ya da düşük bir düşünme düzeyini |
| `auto:strong` | Güçlü modelini (Claude: `opus`) ya da yüksek bir düşünme düzeyini |
| `auto:local` | Yalnızca bu bilgisayardaki bir modeli |

Sıranızda modeli de yazılı olan bir satır, `auto:fast` ve `auto:strong` ile de o modeli korur.

1. Sıranız yoksa Mehteran kullanılabilen araçları şu sırayla alır: Claude Code, Codex, Antigravity, Ollama, yerel sunucu.
2. Kurulu olmayan ya da oturumu açılmamış araçlar dışarıda kalır. API anahtarıyla ücretlendirilecek her araç da öyle: böyle bir araç yalnızca adıyla seçtiğiniz yerde çalışır.
3. Kullanım sınırı henüz sıfırlanmamış bir araç sona gider.
4. İşi ilki yapar. Seçim ve öteki adaylar çalıştırmayla birlikte saklanır (`provider_cfg.auto`).

Çalıştırma formu "Otomatik: <model>" ile kalan kullanımını gösterir; bunun yerine bir araç seçebilirsiniz. Varsayılan aracı burada çalışamayan bir şablon `auto` ile açılır. Çözümleyicinin ve politikanın nasıl karar verdiği [Model seçimi](choosing-a-model.md) sayfasındadır.

## Çalıştırmalar arası kullanım sınırları

Mehteran bir kullanım sınırını yalnızca kendi çağrı kayıtlarından bilir: bütün çalıştırmaların ve sohbetlerin son iki gündeki çağrılarını tutan `calls` tablosundan. Son sınırı sıfırlanmamış bir araç hiç çağrılmaz.

- **`auto` kullanan bir adım** sonraki adaya geçer. Hepsi sınırındaysa en erken sıfırlanmayı bekler.
- **Sabit modelli bir adım** yedek modeline geçer ya da bekler.
- **Adımın kendi sınırı** burada sayılmaz: adım onu kendisi bekler ve "Devam ettir" yeniden dener.

Bir adımda ne olduğu [Kullanım, model değiştirme ve günlükler](usage-and-logs.md), sohbette ne olduğu [Kullanım sınırında devir](handover.md) sayfasındadır.

## Aynı anda çağrılar

Her aracın, bir Mehteran programının bütün çalıştırmaları boyunca aynı anda çağrı sınırı vardır. Varsayılanlar [yukarıdaki tablodadır](#araçlara-toplu-bakış). Kurulum → **Sıra ve izinler** → **Araç başına ayarlar** → **Aynı anda** ile 1 ile 8 arasında seçebilirsiniz. Bu sınır, her çalıştırmanın 4 çağrılık sınırına eklenir.

## Gizlilik: yerel

En üst düzeyde `privacy: local` taşıyan bir iş akışı ya da **Yalnızca bu bilgisayardaki modeller** ile başlatılan bir çalıştırma yalnızca yerel modelleri kabul eder. `auto`, `auto:local` olur; başka her model çalıştırma başlamadan reddedilir.

Çalıştırma formundaki tahmin her adım için metnin nereye gittiğini gösterir: "Gönderildiği yer: Anthropic" ya da "Bu bilgisayarda kalır (Ollama)". Bu seçimin reddedeceği adımları da işaretler.

## Tüm adımlar için model

Çalıştırma formundaki **Tüm adımlar için model**, iş akışının bütün model adımlarını tek bir araçla ya da "Otomatik" ile çalıştırır. Yapay zekâ araçlarından yalnızca birine sahip olan kişi içindir: Claude için yazılmış bir iş akışı o zaman yalnızca Codex ile çalışır.

- İş akışının modellerinin ve adımların yedek modellerinin yerine geçer. İş akışının kendi model alanları gizlenir ve tahmin seçilen modeli gösterir.
- Tarayıcı ajanı adımı, Claude Code ya da "Otomatik" seçmedikçe kendi modelini korur.
- `privacy: local` yine geçerlidir.
- Burada olmayan bir aracı isteyen çalıştırma bunu söyler ve bu seçeneği gösterir.

API'de adı `every_step` olur: `POST /api/runs` ve tahmin (`POST /api/templates/<kaynak>/<id>/estimate`) onu alır. Komut satırında: `mehter run <iş akışı> --every-step codex`.

## Ayar dosyası

Kurulum sekmesi `<veri>/configurations/providers.toml` dosyasını yazar. İçinde gizli bilgi yoktur.

```toml
order = ["claude", "codex/gpt-5.5@high", "ollama/qwen3:8b"]
primary = "claude"
[providers.claude]
api_key = false
concurrency = 2
[providers.ollama]
model = "gemma3:4b"
options = {num_ctx = 8192}
[providers.openai-local]
url = "http://127.0.0.1:1234/v1"
```

| Anahtar | Anlamı |
|---|---|
| `order` | `auto` için model sırası |
| `primary` | Kurulum'un ilk sorusundaki hesap: `claude`, `codex`, `antigravity` ya da `ollama`. Yoksa seçilmemiştir |
| `unattended_subscriptions` | Zamanlanmış ve toplu çalıştırmalar abonelik kullanabilir ([Başında durulmayan çalıştırmaların kuralı](provider-terms.md)) |
| `handover` | Modeli adıyla seçtiğinizde de sohbet devredilir ([Devir](handover.md)) |
| `benchmarks` | Mehterbaşı her modelin yayımlanmış testlerdeki başarısını görür (`mehteran/benchmarks.py`, `mehteran/benchmarks.json`). Kapalıdır ve Kurulum'da anahtarı yoktur: yapılan karşılaştırmada yanıtlar belirgin biçimde iyileşmedi |
| `api_key`, `concurrency` | Her araç için: API anahtarına izin var mı; aynı anda çağrı sayısı |
| `model`, `options` | Ollama'nın ya da yerel sunucunun varsayılan modeli; Ollama için `num_ctx`, `temperature`, `top_p`, `seed` |
| `url`, `forwards` | Yerel sunucunun adresi; metni iletip iletmediği |

## API

| Yol | Ne yapar? |
|---|---|
| `GET /api/providers` | `{providers, order, order_is_default, auto, unattended_subscriptions, handover}` |
| `PUT /api/providers` | Şunlardan verilenleri kaydeder: `order` (en çok 20 satır), `unattended_subscriptions`, `handover` ve `providers: {ad: {api_key?, concurrency?, url?, forwards?, model?}}`. Yanıtı `GET` ile aynıdır |
| `POST /api/runs` ve tahmin | `privacy: "local"` ve `every_step` alır |

- `providers` içindeki her kayıtta `name`, `label`, `vendor`, `local`, `forwards`, `adapter`, `context`, `installed`, `signed_in`, `billing`, `default_billing`, `api_key_allowed`, `key_dropped`, `problem`, `concurrency`, `in_use`, `blocked_until`, `models`, `url` ve `model` vardır.
- `key_dropped`, ortamda bir API anahtarı olduğunu ve Mehteran'ın onu aktarmadığını söyler. `problem`, `auto` seçiminin aracı neden dışarıda bıraktığını söyler.
- `auto` dört seçimin her biri için `{name, vendor, local}`, kullanılabilecek model yoksa `null` verir.

## Ayrıca bakın

- [Model seçimi](choosing-a-model.md): kartlar, çözümleyici ve sıra
- [Yerel modeller ve yerel araçlar](local-tools.md): Ollama'yı ve öteki programları kurma
- [Kullanım, model değiştirme ve günlükler](usage-and-logs.md): ne kadar kaldığı ve sınırda ne olduğu
- [Güvenlik tasarımı](security.md): dosyaların ve komutların korumaları
