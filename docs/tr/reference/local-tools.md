# Yerel modeller ve yerel araçlar

Bunlar bilgisayarınızda çalışan isteğe bağlı programlardır: modeller için Ollama ve dosya okuyan, yazan, dönüştüren araçlar. Mehteran her birini yalnızca siz isteyince kurar.

**Mimarideki yeri:** Ollama'ya bir Uyarlayıcı ile ulaşılır; öteki araçları bir çalıştırmanın adımları ve bir sohbetin araçları kullanır ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/ollama.py`, `mehteran/localtools.py` ve her araç için bir modül. **Kullanımı:** [Yerel modeller ve araçlar](../use/local-models.md).

## Neler kurabilirsiniz?

| Araç | Ne işe yarar? | Sürüm | `.runtime` içindeki klasörü |
|---|---|---|---|
| Ollama | Bu bilgisayarda modeller | 0.40.16 | `ollama` |
| Tesseract OCR | Taranmış PDF'leri ve resimleri okur | 5.5.4 | `tesseract`, `tessdata` |
| Konuşmayı metne çevirme | Sesi ve videoyu yazıya döker | whisper.cpp 1.9.3, ffmpeg 9.0.2 | `speech`, `whisper-models` |
| qpdf | Bozuk PDF'leri onarır | 12.4.2 | `qpdf` |
| Typst | PDF yapar | 0.15.1 | `typst` |
| Pandoc | EPUB, `.odt`, `.rtf`, Word'de gerçek denklemler | 3.14 | `pandoc` |
| Resim aracı | Resim çizer (stable-diffusion.cpp, Z-Image Turbo) | `master-1280-e368242` | `image`, `image-models` |
| Tarayıcı | Ajan adımlarının tarayıcısı (Playwright MCP) | 0.0.84 | `browser-mcp` |
| Codex ACP | Codex'in bir klasörde çalışmasını sağlar | 2.18.0 | `codex-acp` |
| graphify | Bir projenin kodunun haritası | 0.9.137 | `code-map` |
| uv, Node.js | Birçok MCP sunucusunu başlatır | uv 0.14.0, Node.js'in en yeni LTS sürümü | `uv`, `node` |
| Python korumalı alanı | Python kodu adımlarını çalıştırır (Deno, Pyodide) | 2.9.10, 314.0.8 | `python` |

## Kurulum nasıl işler?

- **Siz başlatırsınız**; Kurulum sekmesinden ya da [komut satırından](#komut-satırı). Yönetici izni gerekmez.
- **Var olan kullanılır.** Araçların çoğu PATH üzerinde de aranır. Mehteran'ın kendi kopyası önce gelir. Ollama'da sıra tersinedir: [Hangi Ollama kullanılır?](#hangi-ollama-kullanılır)
- **Yeri** `<kod klasörü>/.runtime` olur; yapay zekâ araçlarıyla aynı klasör.
- **İndirilen denetlenir**: Mehteran'ın getirdiği bir SHA-256 ya da sha512 özetiyle; conda-forge paketlerinde micromamba tarafından; Node.js'te nodejs.org'un yayımladığı özetlerle.
- **micromamba**; Tesseract, konuşmayı metne çevirme ve qpdf için gerekir. Yoksa önce o, Poppler ile birlikte kurulur. Onay penceresi bunu söyler.

Kurulum, aşağıda her araç için yazılı kaynaktan indirir. Ondan sonra araçlar bu bilgisayarda çalışır ve dosyalarınızı hiçbir yere göndermez. İstisnalar web sitelerini açan tarayıcı, Codex'in parçası olan Codex ACP ve uv ile Node.js'in başlattığı MCP sunucularıdır.

## Ollama

Ollama modelleri bu bilgisayarda çalıştırır; metniniz hiçbir yere gönderilmez. İstisnası bulut modelidir (`…:cloud`, `…-cloud`).

Bir adım modeli `ollama/<model>` olarak kullanır, örneğin `ollama/gemma3:4b`; çalıştırma formu kurulu modelleri sunar. Mehteran, `127.0.0.1` üzerinde 11434 numaralı porttaki HTTP API'sini bir işçide, kendi sistem istemiyle ve her modeldeki veri etiketleriyle çağırır. Bu yüzden iptal ve süre sınırı aynı çalışır.

### Hangi Ollama kullanılır?

1. Zaten çalışan bir Ollama olduğu gibi kullanılır.
2. Yoksa sistemdeki `ollama` başlatılır: PATH üzerindeki, macOS uygulaması ya da Windows kurulumu.
3. O da yoksa Mehteran'ın kurduğu başlatılır.

Bir çalıştırma ya da indirme gerektirince Mehteran `ollama serve` komutunu `127.0.0.1` üzerinde çalıştırır. Mehteran kapanınca bu sunucuyu, yalnızca kendisi başlattıysa durdurur. Günlüğü `<veri>/jobs/ollama-serve.log` dosyasıdır.

Mehteran, GitHub sürümünün resmî arşivini kurar ve hiçbir kurulum betiği çalıştırmaz. Özetler `mehteran/ollama.py` içindedir. Sürümün `sha256sum.txt` dosyasından gelirler ve GitHub'ın kendi özetleriyle aynıdırlar. Linux'ta arşivi açmak için Python 3.14 ya da `zstd` programı gerekir.

### Modeller

Kurulum → **Yerel modeller**, kurulu modelleri boyut ve tarihleriyle gösterir. Önerilenleri de diskteki boyutları, bellekleri, dilleri ve bir notla listeler.

- **İndirme.** Bir seferde bir tane; ilerlemesi görünür ve iptal edilebilir. Bilgisayarın belleği azsa Mehteran uyarır. Disk çok doluysa, siz zorlamadıkça reddeder.
- **Yeri.** Modeller Ollama'nın kendi klasöründe kalır: `~/.ollama/models` ya da `OLLAMA_MODELS`.
- **Görüntü modeli** `qwen2.5vl:7b` (6,0 GB). Mehteran'ın adımları henüz bir modele resim göndermez; bu yüzden şimdilik metin modeli olarak çalışır.
- **Gömme (embedding) modeli** `bge-m3:567m` (1,2 GB). Bir adımın modeli olamaz. Bir projenin belgelerindeki aramaya hizmet eder.

### Hugging Face modelleri

Ollama bir GGUF modelini kendisi indirir. Modelin adı `hf.co/<kullanıcı>/<depo>:<etiket>` olur; bir adım onu `ollama/hf.co/<kullanıcı>/<depo>:<etiket>` olarak kullanır. Adı Mehteran bulur (`mehteran/huggingface.py`):

- **Bir bağlantı ya da ad için** deponun GGUF dosyalarını boyutları ve yaklaşık bellek gereksinimiyle listeler. Birini öne koyar: varsa ve bellek yetiyorsa Q4_K_M.
- **Arama sözcükleri** ya da GGUF dosyası olmayan bir depo için en çok indirilen GGUF depolarını listeler.
- **Şunları indiremez:** sayfasında izin isteyen bir modeli, çünkü Hugging Face hesabı kullanılmaz; birkaç dosyaya bölünmüş bir modeli, çünkü Ollama desteklemez.

Yazdığınız metin yalnızca **Bul** düğmesine basınca huggingface.co'ya gider. İndirme de önce oradan boyutu sorar. Orada herkes model yayımlayabilir; bildiğiniz bir yayıncıyı seçin. `auto:local` önce Ollama'nın kendi kitaplığından bir model alır.

### Bağlam ve ayarlar

Mehteran her çağrının bağlamını (`num_ctx`) kendisi boyutlandırır: istem ve yanıt için yer.

| Sınır | Değer |
|---|---|
| En az | 8.192 token; araçlı bir turda, model ve bellek izin veriyorsa 16.384 |
| Modele göre en çok | `/api/show` ile öğrenilen üst sınırı |
| Belleğe göre en çok | Her GB için 1.024 token; 4.096 ile 131.072 arasında |

İstem yine de bağlamın tamamını doldurursa adım, kesilmiş bir metinle yanıt vermek yerine belgenin bu model için çok uzun olduğunu söyleyen bir hatayla durur. Bir döngü adımı ya da bağlamı daha büyük bir model kullanın.

`<veri>/configurations/providers.toml` içinde `[providers.ollama]` altına `model` (varsayılan model) ve `options` yazılabilir: `num_ctx`, `temperature`, `top_p`, `seed`. Oradaki `num_ctx`, hesaplanan değerin önüne geçer.

## Dosya okuyan araçlar

`document.extract` adımı bu araçları kendiliğinden kullanır. Biri eksikse adım, neyin kurulacağını söyleyen bir mesajla başarısız olur.

### Tesseract OCR

Tesseract taranmış PDF'leri ve resimleri okur. Bir PDF sayfasını önce Poppler'ın `pdftoppm` programı resme çevirir (300 dpi).

| Adımın ayarı | Değerleri |
|---|---|
| `ocr` | `auto` (varsayılan: resimler ve bir PDF'in neredeyse hiç metni olmayan sayfaları), `always`, `never` |
| `ocr_languages` | Örneğin `tur+eng`. Boşsa: kurulu olduğu ölçüde Türkçe ve İngilizce |

- **Dosyalar:** PDF, `png`, `jpg`, `jpeg`, `tif`, `tiff`.
- **Sınırlar:** her dosya için 500 sayfa, her sayfa için 180 saniye. İptal, çalışan programı durdurur.
- **Tesseract yoksa** bazı sayfalarında metin olan bir PDF yine okunur. Tamamen taranmış olan başarısız olur.
- **Kurulum:** eksikse Poppler, sonra conda-forge'dan Tesseract; yaklaşık 460 MB. Bu paket, aralarında `tur`, `eng`, `ara` ve `fas` olan 125 dilin verisini getirir.
- **Kendi Tesseract'ınız**, örneğin Homebrew'dan kurulan, kendi dilleriyle kullanılır.

Hâlâ eksik olan bir dil, `tesseract-ocr/tessdata_fast` deposunun 4.1.0 etiketinden gelir ve `mehteran/ocr.py` içindeki özetlerle denetlenir. Yukarıdaki dört dilin yanında Kurulum şunları sunar: `deu`, `fra`, `spa`, `ita`, `por`, `nld`, `rus`, `ell`, `aze`, `kmr` (Kurmancî), `urd`, `heb`, `hin`, `chi_sim`, `jpn` ve `kor`.

Osmanlıca için bir Tesseract modeli yoktur. Arap harfleri için `ara` ya da `fas` kullanın.

### Konuşmayı metne çevirme

ffmpeg bir ses ya da video dosyasından 16 kHz tek kanallı WAV yapar; whisper.cpp metni bu bilgisayarda yazar.

| Adımın ayarı | Değerleri |
|---|---|
| `speech_model` | `auto` (`base`, `small`, `large-v3-turbo-q5_0`, `medium`, `tiny` sırasıyla kurulu olan ilki) ya da bunlardan biri |
| `speech_language` | `auto` dili kendisi bulur; ya da `tr`, `en`, `ar`, `fa`, `ur`, `de`, `fr`, `es`, `it`, `ru`, `az`, `nl`, `pt`, `zh`, `ja` |

- **Dosyalar:** `mp3`, `wav`, `m4a`, `ogg`, `opus`, `flac`, `aac`, `mp4`, `webm`, `mov`, `mkv`. İptal, çalışan programı durdurur.
- **Kurulum:** conda-forge'dan whisper.cpp (yaklaşık 13 MB), yalnızca bilgisayarda yoksa ffmpeg (yaklaşık 80–170 MB), sonra `base` modeli.
- **Sistemler:** macOS ve Linux (x64, arm64) ve Windows x64. ARM Windows için yapılmış bir sürümü yoktur.
- **Modeller:** `tiny` (78 MB), `base` (148 MB), `small` (488 MB), `large-v3-turbo-q5_0` (574 MB, en doğrusu), `medium` (1,5 GB). Hepsi çok dillidir.

Modeller Hugging Face'teki `ggerganov/whisper.cpp` deposunun sabit `5359861c` sürümünden gelir. Her biri `mehteran/speech.py` içindeki özetle denetlenir.

### qpdf

qpdf bozuk PDF'leri onarır ve parolasız açılan PDF'lerin şifrelemesini kaldırır. Bir PDF okunamazsa `document.extract`, qpdf'e onarılmış bir kopya yazdırır ve onu okur. qpdf yoksa ilk hata geçerli kalır. conda-forge'dan gelir, yaklaşık 6 MB'tır.

## Dosya yazan araçlar

### Typst

Typst, `document.export` adımının PDF'ini yapar (`formats: [pdf]`). Bir belgenin diyagramlarını ve şekillerini de SVG gösteremeyen Word ve PowerPoint için PNG resim olarak çizer. Typst yoksa `pdf` isteyen bir iş akışı hiçbir şey yazmadan başarısız olur.

- **Neler dönüştürülür?** Başlıklar, satır sonlarıyla paragraflar, iç içe listeler, alıntılar, kod blokları, hizalarıyla tablolar, yatay çizgiler, kalın, italik, üstü çizili, satır içi kod, `http(s)` ve `mailto` bağlantıları ve dipnotlar (`[^n]` ile bir `[^n]: metin` satırı).
- **Neler dönüştürülmez?** LaTeX formülleri metin olarak kalır. Denklemler için Pandoc ile Word kullanın.
- **Güvenlik:** metnin her parçası Typst dosyasına bir dize olarak yazılır. Böylece hiçbir karakteri Typst biçimlendirmesi ya da kodu gibi çalışamaz.
- **Sayfa:** A4, sayfa numaralı.
- **Diller:** `lang` dili belirler; sağdan sola yazılan bir dil bütün belgeyi çevirir. Öteki belgelerde çoğunlukla Arapça olan bir paragraf sağdan sola dizilir.
- **Yazı tipleri:** Türkçeyi karşılayan Libertinus Serif ve Arap harfleri için Amiri. Çince, Japonca ya da İbranice gibi başka yazılar bilgisayarın yazı tiplerini kullanır.

Typst kendi GitHub sürümünden gelir (14–22 MB); macOS, Linux ve Windows için, her birinde x64 ve arm64. Amiri 1.003 (1 MB, SIL Open Font License) `aliftype/amiri` deposundan gelir. Özetler `mehteran/typst.py` içindedir.

### Pandoc

Pandoc belgeleri dönüştürür. Varsayılan, Mehteran'ın kendi Word dışa aktarımı olarak kalır.

| `document.export` adımının `converter` değeri | Word dosyasını kim yapar? |
|---|---|
| `auto` (varsayılan) | Mehteran. Pandoc kuruluysa ve metinde LaTeX formülü (`$...$` ya da `$$...$$`) varsa Pandoc; formüller gerçek Word denklemi olur. Tek başına `$5` formül sayılmaz |
| `builtin` | Mehteran |
| `pandoc` | Her Word dosyasını Pandoc |

- `formats: [epub]` Pandoc ister.
- `document.extract`, `.odt` ve `.rtf` dosyalarını Pandoc ile, tablolarıyla birlikte Markdown olarak okur. EPUB ve Word dosyaları onsuz okunur.
- Pandoc her zaman `--sandbox` ile çalışır: bir belge ona başka dosya okutamaz, ağdan bir şey indirtemez.

Kendi GitHub sürümünden gelir (27–44 MB, açılınca yaklaşık 190 MB). ARM Windows x64 sürümünü kullanır. Özetler `mehteran/pandoc.py` içindedir.

## Sohbetler, ajanlar ve kod için araçlar

| Araç | Bilmeniz gereken |
|---|---|
| Resim aracı | Apple silicon macOS, x64 Linux ve x64 Windows için; son ikisinde işlemciyi kullanır ve çok daha yavaştır. Modeller yaklaşık 6,7 GB'tır; 12 GB bellek gerekir. Ücreti yoktur |
| Tarayıcı | Node.js ve Google Chrome gerekir. Yaklaşık 18 MB. Bkz. [Tarayıcı ajanı](browser-agent.md) |
| Codex ACP | Node.js gerekir. Yaklaşık 18 MB. Bkz. [Yapay zekâ araçları](providers.md) |
| graphify | Python 3.11.5 ya da daha yenisi gerekir. Kendi Python ortamında yaklaşık 170 MB. Bkz. [Projeler](projects.md) |
| uv, Node.js | Yalnızca eksik olan kurulur. Bkz. [Bağlantılar](connections.md) |
| Python korumalı alanı | İndirme yaklaşık 52 MB'tır. Kod ağa çıkamaz ve vermediğiniz hiçbir dosyanızı göremez. Bkz. [Python adımları](python-steps.md) |

- **graphify** PyPI'den, `mehteran/code_map_lock.txt` dosyasındaki sürümler ve özetlerle gelir. Yalnızca hazır paketler alınır; hiçbir kurulum betiği çalışmaz.
- **uv** kendi GitHub sürümünden gelir; özeti `mehteran/programs.py` içindedir. **Node.js** nodejs.org'dan gelir. 20'den eski bir Node.js eksik sayılır.
- Bu iki programı yalnızca Mehteran ve onun başlattıkları kullanır. İndirdikleri paketleri ev klasörünüzdeki her zamanki önbelleklerinde tutarlar.

## Komut satırı

```bash
./mehter install-local ollama                     Ollama'yı kurar (sabit sürüm, denetlenmiş)
./mehter install-local ocr [tur eng ara fas]      Tesseract OCR ve dil verilerini kurar
./mehter install-local ocr-languages tur ara jpn  dil verisi ekler (yazılmazsa: eng tur ara fas)
./mehter install-local typst                      Typst'i ve Amiri yazı tipini kurar
./mehter install-local pandoc                     Pandoc'u kurar
./mehter install-local speech [base]              whisper.cpp'yi (gerekirse ffmpeg'i) ve modelleri kurar
./mehter install-local speech-models small tiny   konuşma modeli ekler
./mehter install-local qpdf                       qpdf'i kurar
./mehter install-local image                      resim aracını ve modellerini kurar
./mehter install-local browser                    ajan adımlarının tarayıcısını kurar (Playwright MCP)
./mehter install-local codex-acp                  Codex'in bir sohbetin klasöründe çalışmasını sağlar (Codex ACP)
./mehter install-local code-map                   bir projenin kodunun haritasını çıkaran aracı kurar (graphify)
./mehter install-local programs                   birçok MCP sunucusunu başlatan uv ve Node.js'i kurar
./mehter install-local python                     Python kodu adımlarının korumalı alanını kurar
./mehter browser-signin [url]                     oturum açmak için Chrome'u ajan adımlarının profiliyle açar
```

## API

`<araç>` şunlardan biridir: `ollama`, `ocr`, `typst`, `pandoc`, `speech`, `qpdf`, `browser`, `image`, `codex-acp`, `code-map`, `programs`, `python`. Boyutlar bayttır.

### Yapay zekâ araçları ve Kurulum'un ilk sorusu

| Yol | Yanıt |
|---|---|
| `GET /api/tools` | `{tools, terminal, all_job, runs, primary}`. Her araçta `id`, `name`, `provider`, `installed`, `signed_in`, `sign_in_info`, `templates`, `required`, `configured`, `billing`, `job`, `quota` ve başka alanlar vardır |
| `POST /api/tools/install-missing` | PDF okuyucuyu ve `primary` hesabının aracını kurar; `primary` yoksa şablonların kullandığı araçları. `{message}` |
| `PUT /api/setup/primary` `{primary}` | `{primary, message?}`; aşağıdakiler dışında bir değer için 400 |

- `required`, PDF okuyucu ve `primary` hesabının aracı için doğrudur. `primary` yoksa PDF okuyucu ve bir şablonun kullandığı her araç için doğrudur.
- `primary`; `claude`, `codex`, `antigravity`, `ollama` ya da `""` olur. Yol onu kaydeder, o aracı `order` başına koyar (`ollama` değil) ve eksikleri kurmaya başlar; `ollama` için Ollama'yı da. `""` seçimi temizler.

### Yerel araçlar

| Yol | Yanıt |
|---|---|
| `GET /api/local-tools` | `{tools, pull}`: on iki aracın hepsinin ve model indirmesinin durumu |
| `POST /api/local-tools/<araç>/install` | Kurulumu başlatır; `{message}` |
| `POST /api/local-tools/ocr-languages/install` `{languages: [..]}` | Dil verisi ekler |
| `POST /api/local-tools/speech-models/install` `{models: [..]}` | Konuşma modeli ekler; bilinmeyen bir ad için 400 |
| `POST /api/local-tools/<araç>/cancel` | O kurulumu durdurur; `ocr-languages` ve `speech-models` ile de çalışır; `{cancelled}` |

### Bir çalıştırmanın gerekleri

| Yol | Yanıt |
|---|---|
| `POST /api/needs` `{template \| run, files: {girdi: [adlar]}}` ya da `{tools: [..]}` | `{tools, cards, connections, skills, allow}`; `{tools}` ile yalnızca `tools` |
| `POST /api/needs/allow` `{template \| run, allow: [adlar]}` | Bu iş akışının bağlantılarından okumasına izin verirsiniz |
| `GET /api/step-tools` | Bir yapay zekâ adımının kullanabileceği `{connections, skills}` |
| `POST /api/python-packages` `{packages}` | `{ready}`: korumalı alanda bu paketler var mı |

`/api/needs` yanıtında `tools` eksik araçlardır; her birinde `steps` ve kurulum işi `job` vardır. `cards`, `connections` ve `skills`, bir adımın istediği ama burada kullanılamayan ya da bulunmayanlardır. `allow`, henüz izin vermediğiniz bağlantılardır.

### Modeller

| Yol | Yanıt |
|---|---|
| `GET /api/ollama/models` | `{running, installed, recommended, memory, disk_free}`. Kuruluysa Ollama'yı başlatır |
| `POST /api/ollama/pull` `{name, force?}` | `{started, warnings}`; disk çok doluysa ya da bir indirme sürüyorsa `problems` ile 409 |
| `GET /api/ollama/pull` | `{name, status, completed, total, percent, done, error, cancelled, started}` |
| `POST /api/ollama/pull/cancel` | `{cancelled}` |
| `POST /api/ollama/delete` `{name}` | `{ok}` |
| `POST /api/huggingface/find` `{query}` | Bağlantı ya da ad için `{model}`; arama sözcükleri ya da GGUF dosyası olmayan bir depo için `{results, repo}`. Boş sorgu için 400, Hugging Face yanıt vermezse 502 |

- `installed`: `[{name, size, modified}]`.
- `recommended`: `[{name, size, ram, languages, notes: {tr, en}, installed}]`. Bir modelde `kind` olabilir: `"vision"` ya da `"embedding"`.
- `model`: `{repo, gated, files: [{name, file, tag, size, ram}], split}`. `name`, `/api/ollama/pull` için olan addır.
- `results`: `[{repo, downloads}]`.

### Bir aracın durumu

Çoğu araçta `id`, `name`, `installed`, `source` (`"system"`, `"mehteran"` ya da `null`), `path`, `version`, `pinned_version`, `size`, `download_size`, `install_dir`, `disk_free` ve `job` vardır. `job`, `null` ya da `{running, code, log}` olur. Bazı araçların kendi alanları da vardır:

| Araç | Alanlar |
|---|---|
| `ollama` | `running`, `started_by_mehteran`, `url`, `models_dir`, `memory`; `download_size` yoktur |
| `ocr` | `pdftoppm`, `languages`, `available_languages: [{code, size, installed}]`, `languages_job`; `download_size`, `install_dir` ve `disk_free` yoktur |
| `typst` | `arabic_font` |
| `speech` | `ffmpeg` (yolu ya da `null`), `ffmpeg_source`, `ffmpeg_version`, `poppler_first`, `models`, `available_models: [{name, size, installed}]`, `models_job` |
| `qpdf` | `poppler_first`: önce micromamba ve Poppler gelir |
| `browser` | `node`, `chrome`: yolları ya da `null`; `profile` |
| `image` | `model`, `models_ready`, `low_memory` |

## Ayrıca bakın

- [Araç kullanan yerel modeller](local-models-with-tools.md): klasörünüzde bu bilgisayardaki bir model
- [Yapay zekâ araçları](providers.md): Ollama'nın ve yerel sunucunun uyarlayıcıları
- [Güvenlik tasarımı](security.md): araçların neler yapabildiği
