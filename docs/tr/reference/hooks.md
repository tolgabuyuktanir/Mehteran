# Kancalar

Kanca, sohbetin belirli bir anında kendiliğinden çalışan bir komuttur; örneğin bir biçimlendirici ya da testler. Onu modelin aracı değil Mehteran çalıştırır. Bu yüzden Claude, ChatGPT, Antigravity ve yerel modellerde aynı çalışır.

**Mimarideki yeri:** Orkestrasyon ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/hooks.py`, `mehteran/chat.py`. **Kullanımı:** [Araç kutusu](../use/toolbox.md).

## Kanca ne zaman çalışır?

| An | Ne zaman? | Çıktıya ne olur? |
|---|---|---|
| **Her mesajdan önce** | Model mesajınızı almadan önce | Mesajınızla birlikte modele veri olarak gider |
| **Dosyalar değişince** | Model, modu dosya değiştirmeye izin veren bir sohbette dosya değiştirince: Manuel, Düzenlemeleri kabul et ya da Otomatik | Komut başarısız olursa ve siz bunu seçtiyseniz modele geri gider |
| **Her yanıttan sonra** | Yanıt hazır olunca | Aynısı |

Kancalar zamanlanmış mesajlarda ve planlı takımda çalışmaz. Eklenti kancası, metni dışarı gönderebileceği için "Yalnızca bu bilgisayardaki modeller" seçili bir sohbette çalışmaz.

## Kanca yapmak

**Kurulum** → **Kancalar** bölümünü açın. Kendiniz yazın ya da Mehteran'ın on hazır kancasından biriyle başlayın: kodu biçimlendirme (Prettier, Ruff, gofmt, rustfmt), denetleme (Ruff, TypeScript), testleri çalıştırma (npm, pytest) ve modele Git durumunu ya da son commit'leri verme.

| Alan | Anlamı |
|---|---|
| **Ad** | Listede ve yanıtta görünür |
| **Ne zaman** | Üç andan biri |
| **Komut** | Tek satır. `{files}` değişen dosyaların yerine geçer, yalnızca "Dosyalar değişince" ile. Tek başına ve tırnak dışında durmalıdır |
| **Yalnızca bu dosyalar için** | `*.py *.pyi` gibi kalıplar, yalnızca "Dosyalar değişince" ile. Boşsa bütün dosyalar |
| **Nerede** | Bütün sohbetler ya da tek bir proje |
| **Komut başarısız olursa model işini düzeltsin** | Testler ve denetimler için. "Her mesajdan önce" ile olmaz |

Sohbette de isteyebilirsiniz: "Python dosyalarımı biçimlendiren bir kanca yap". Model bir taslak yazar; yanıtın altındaki kartla okur, değiştirir, kaydeder ve izin verirsiniz.

## Siz izin verene kadar kapalı

Yeni bir kanca kapalıdır. Açılmadan önce bir pencere komutun tamamını, ne zaman çalıştığını ve neler yapabileceğini gösterir. **İzin ver ve aç** ile tam olarak bu komuta izin verirsiniz.

Mehteran neye izin verdiğinizi hatırlar. Komut, an, dosyalar ya da eklentinin programı değişirse kanca yeniden kapanır ve yeniden sorar. **Kendiliğinden çalışır** kutusu kancayı kapatır.

## Bir kanca neler yapabilir?

Kanca sizin yetkilerinizle çalışan bir programdır. Dosyalarınızı okuyabilir, değiştirebilir, silebilir ve dışarı gönderebilir. Korumalı alan yoktur.

Projenin dosyalarını kullanan bir kanca, bir modelin ya da başkasının oraya yazdığını da çalıştırabilir: testleri, ama program adı verebilen Git ya da Prettier ayarlarını da. Güvenmediğiniz klasörleri de açıyorsanız kancayı **Nerede** alanında tek bir projeyle sınırlayın.

### Kancaya ne verilir?

- **Klasörü:** sohbetin klasörü. Klasörü olmayan bir sohbette, Mehteran'ın veri klasöründeki boş bir klasör.
- **Ortamı:** Mehteran'ın ortamındaki API anahtarları verilmez.
- **Standart girdisi:** tek bir JSON nesnesi.

| Alan | Değeri |
|---|---|
| `session_id`, `cwd` | Sohbetin kimliği ve klasör |
| `hook_event_name` | `UserPromptSubmit`, `PostToolUse` ya da `Stop`; eklentide `SessionStart` da |
| `prompt` | Modele gitmeden önceki mesajınız |
| `files` | "Dosyalar değişince" ile, değişen dosyalar |
| `last_assistant_message` | "Her yanıttan sonra" ile, yanıtın metni |

## Model işini düzeltir

**Komut başarısız olursa model işini düzeltsin** seçiliyse başarısız bir denetim modele geri gider:

1. Komut hatayla biter ya da çok uzun sürer.
2. Model komutu, çıktısını ve çıkış kodunu alır.
3. Kendi işinden gelen hatayı düzeltir ya da sizin ne yapmanız gerektiğini söyler.
4. Kancalar yeniden çalışır.

Bu, bir yanıtta en çok üç kez olur. Her biri bir model çağrısı daha kullanır. Model, örneğin bir sınır yüzünden devam edemezse yanıt kalır ve bunu söyler.

## Ne görürsünüz?

Yanıtın altında **Kancalar**; çalışanları, sonucu ve çıktıyı listeler. **Durdur** bir kancayı da bitirir. **Geri al**, bir kancanın klasördeki dosyalarda değiştirdiklerini de geri alır.

## Eklentinin kancaları

Bir Claude Code ya da Codex eklentisi kanca getirebilir. Eklentinin penceresi bunları gösterir. Kurulumdan sonra kapalı kalırlar. Her birine **Kurulum** → **Kancalar** bölümünde izin verirsiniz; kullandığı dosyaları da orada okuyabilirsiniz.

| Eklentinin olayı | Mehteran'daki an |
|---|---|
| `SessionStart` | Bir sohbetin ilk mesajından önce |
| `UserPromptSubmit` | Her mesajdan önce |
| `PostToolUse` | Dosyalar değişince; değişen her dosya için bir kez, en çok 20 |
| `Stop` | Her yanıttan sonra |

Öteki olaylar yalnızca tek bir aracın adımlarına aittir. Sayfa bunları alınmayanlar olarak söyler.

Kendi kancanızın yazdığı, model için yalnızca veridir. Eklenti kancasının söylediği ise modellerin uyduğu bir talimattır, eklentinin becerileri gibi. Eklenti kancası bir mesajı geri de çevirebilir.

## Sınırlar

| Ne? | Sınır |
|---|---|
| Kendinize ait kanca | 50 |
| Komut | 2.000 karakterlik tek satır, gizli karakter olmadan |
| Tek bir çalışma | 5 dakika; eklenti kendi süresini belirler, en çok 10 dakika |
| Modele giden çıktı | 10.000 karakter: başı ve sonu |
| Yanıtın altındaki çıktı | 4.000 karakter |

Komut macOS ve Linux'ta `bash` ile çalışır; çalışır bıraktığı programlar bitirilir. Windows'ta `cmd` ile çalışır; arka planda bıraktığı bir program orada sürebilir.

Kancalar ve verdiğiniz izinler, veri klasöründeki `configurations/hooks.json` dosyasındadır.

## Ayrıca bakın

- [Eklentiler](plugins.md)
- [Dosya değişikliklerini geri alma](undo.md)
- [Güvenlik tasarımı](security.md)
