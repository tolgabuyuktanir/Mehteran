# Yerel modeller ve yerel araçlar

İsteğe bağlıdırlar ve yalnızca siz isteyince kurulurlar (Kurulum sekmesi ya da aşağıdaki komutlar); arkalarından anlatılan Typst, Pandoc, konuşmayı metne çevirme (whisper.cpp ve ffmpeg) ve qpdf de öyle. Bilgisayarda zaten olan (PATH üzerindeki) her araç bulunur ve kullanılır; Mehteran'ın `.runtime` içindeki kendi kopyası önce gelir. Diğer araçlarla aynı `<kod klasörü>/.runtime` klasörüne gider; yönetici izni gerekmez.

**Ollama** modelleri bu bilgisayarda çalıştırır; hiçbir yere bir şey gönderilmez. Mehteran onu kendi `ollama` bağdaştırıcısıyla çağırır. Bir adım onu `ollama/<model>` olarak kullanır, örneğin `ollama/gemma3:4b`; çalıştırma formu kurulu modelleri sunar. Mehteran, Ollama'nın `127.0.0.1` (port 11434) üzerindeki HTTP arayüzünü kendi sistem istemiyle ve diğer modellerdeki veri etiketleriyle, aynı ayrı süreçte çağırır; iptal ve süre sınırı aynı çalışır.

- Zaten çalışan bir Ollama olduğu gibi kullanılır. Yoksa sistemdeki `ollama` (PATH, macOS uygulaması, Windows kurulumu), o da yoksa Mehteran'ın kurduğu. Bir çalıştırma ya da indirme gerektirince Mehteran `ollama serve` komutunu 127.0.0.1 üzerinde başlatır; Mehteran kapanınca, yalnızca onu Mehteran başlattıysa durdurur (günlüğü: `<veri>/jobs/ollama-serve.log`).
- Kurulum: Ollama 0.40.16, GitHub sürümünün resmî arşivi (`ollama-darwin.tgz`, `ollama-linux-amd64.tar.zst` / `-arm64`, `ollama-windows-amd64.zip` / `-arm64`); `mehteran/ollama.py` içinde yazılı SHA-256 özetleriyle denetlenir (sürümün `sha256sum.txt` dosyasından; GitHub'ın kendi özetleriyle aynı). Hiçbir kurulum betiği çalıştırılmaz. Linux'ta arşivi açmak için Python 3.14 ya da `zstd` programı gerekir.
- Modeller: kurulu olanlar (ad, boyut, tarih), önerilenler listesi (diskteki boyut, gereken bellek, diller, not; etiketler Ollama kayıt deposunda denetlendi), ilerlemesi görünen ve iptal edilebilen indirme (bir seferde bir tane), silme. İndirmeden önce bellek azsa uyarır, disk yetmiyorsa (zorlanmadıkça) reddeder. Modeller Ollama'nın kendi klasöründe kalır (`~/.ollama/models` ya da `OLLAMA_MODELS`).
- Hugging Face modelleri: Ollama bir GGUF modelini `hf.co/<kullanıcı>/<depo>:<etiket>` adıyla kendisi indirir; bir adım onu `ollama/hf.co/<kullanıcı>/<depo>:<etiket>` olarak kullanır. Adı Mehteran bulur (`mehteran/huggingface.py`): bir bağlantı ya da ad için deponun GGUF dosyalarını boyutları ve yaklaşık bellek gereksinimiyle listeler ve birini öne koyar (varsa ve bellek yetiyorsa Q4_K_M); arama sözcükleri ya da GGUF dosyası olmayan bir depo için en çok indirilen GGUF depolarını listeler. Kendi sayfasında izin isteyen bir modeli (Hugging Face hesabı kullanılmaz) ve birkaç dosyaya bölünmüş bir modeli (Ollama desteklemez) indiremez. Yazdığınız metin yalnızca "Bul"a basınca huggingface.co'ya gider; indirme de önce oradan boyutu sorar. Orada herkes model yayımlayabilir: bildiğiniz bir yayıncıyı seçin. `auto:local` önce Ollama'nın kendi kitaplığından bir model alır.
- Ayarlar: `<veri>/configurations/providers.toml` dosyasında `[providers.ollama]` altında `model` (varsayılan model) ve `options` (`num_ctx`, `temperature`, `top_p`, `seed`). Mehteran her çağrının bağlamını (`num_ctx`) kendisi boyutlandırır: istem artı cevap payı, en az 8192 jeton, en çok modelin üst sınırı (`/api/show`) ve belleğin izin verdiği değer (GB başına 1024 jeton, 4096 ile 131072 arası). `options` içindeki `num_ctx` önceliklidir. İstem yine de tüm bağlamı doldurursa (`prompt_eval_count`, `num_ctx` değerinin altında değilse), adım kesilmiş metinle cevap vermek yerine "belge bu model için çok uzun" hatasıyla durur: bir döngü adımı ya da daha büyük bağlamlı bir model kullanın.

**Tesseract OCR** taranmış PDF'leri ve resimleri okur. Bir PDF sayfası Poppler'ın `pdftoppm` programıyla resme çevrilir (300 dpi), sonra Tesseract okur.

- Kurulum: eksikse Poppler (ve micromamba) Mehteran'ın araç kurucusuyla (`mehteran/common/runtime.py`); Tesseract 5.5.4 conda-forge'dan (micromamba her paketi denetler) `.runtime/tesseract` içine (yaklaşık 460 MB: paket, aralarında `tur`, `eng`, `ara`, `fas` olan 125 dilin verisini kendisi getirir); yalnızca hâlâ eksik bir dil varsa `eng`, `tur`, `ara`, `fas` dil verileri `tesseract-ocr/tessdata_fast` deposunun 4.1.0 etiketinden, her biri `mehteran/ocr.py` içinde yazılı SHA-256 özetiyle denetlenerek, `.runtime/tessdata` içine. Kurulu bir Tesseract (örneğin Homebrew'unki) da kendi dilleriyle kullanılır. Osmanlıca için Tesseract modeli yoktur (`ota` bulunmuyor); Arap harfleri için `ara` ya da `fas` kullanın.
- Daha fazla dil, Kurulum sekmesinde sunulur ve yalnızca seçilince indirilir: `deu`, `fra`, `spa`, `ita`, `por`, `nld`, `rus`, `ell`, `aze`, `kmr` (Kurmancî), `urd`, `heb`, `hin`, `chi_sim`, `jpn`, `kor` (tessdata_fast 4.1.0, her biri SHA-256 özetiyle denetlenir; özetler etiketin git blob özetleriyle de karşılaştırıldı). conda-forge'un Tesseract'ı bunların çoğunu zaten getirir; yalnızca eksik olanlar indirilir. Seçim yapılmazsa `ocr-languages` eskisi gibi `eng tur ara fas` kurar.
- `document.extract`, `ocr` alır: `auto` (varsayılan: yalnızca bir PDF'in metin katmanı neredeyse olmayan sayfaları ve resimler), `always`, `never`; ve `ocr_languages` (`tur+eng`; boşsa kurulu olduğu ölçüde Türkçe ve İngilizce). Dosya girdileri resim de alır: `png`, `jpg`, `jpeg`, `tif`, `tiff`. Sınırlar: dosya başına 500 sayfa, sayfa başına 180 saniye; iptal çalışan programı durdurur. Tesseract yoksa, bazı sayfalarında metin katmanı olan bir PDF eskisi gibi okunur; tamamen taranmış olan, neyin kurulacağını söyleyen bir mesajla başarısız olur.

**Typst**, `document.export` adımının PDF'ini yapar (`formats: [pdf]`). Bir belgedeki diyagramları ve şekilleri de SVG gösteremeyen Word ve PowerPoint için PNG resim olarak çizer.

- Kurulum: Typst 0.15.1, GitHub'daki resmî sürüm arşivi (macOS arm64/x64, Linux x64/arm64, Windows x64/arm64; 14–22 MB) `.runtime/typst` içine; Arap harfleri için Amiri 1.003 yazı tipi (SIL Open Font License, 1 MB, `aliftype/amiri`) `.runtime/typst/fonts` içine. Her arşiv `mehteran/typst.py` içinde yazılı SHA-256 özetiyle denetlenir (özetler indirilen dosyalardan hesaplandı; GitHub'ın kendi özetleriyle aynı).
- Markdown, Typst biçimine çevrilir: başlıklar, paragraflar (Word ve HTML dışa aktarımındaki gibi satır sonu korunur), madde ve numaralı listeler (iç içe), alıntılar, kod blokları, tablolar (sütun hizalarıyla), yatay çizgiler, kalın, italik, üstü çizili, satır içi kod, `http(s)`/`mailto` bağlantıları ve dipnotlar (`[^n]` ve `[^n]: metin` satırı). Metnin her parçası Typst dosyasına bir dize olarak yazılır; metindeki hiçbir karakter Typst biçimlendirmesi ya da kodu gibi çalışamaz. Sayfa A4'tür, sayfa numaralıdır. Yazı tipleri: Libertinus Serif (Typst'in içinde; Türkçeyi karşılar) ve Arap harfleri için Amiri; soldan sağa bir belgedeki çoğunlukla Arapça bir paragraf sağdan sola dizilir; `lang` dili belirler (sağdan sola bir dil bütün belgeyi sağdan sola yapar). Başka yazılar (Çince, Japonca, İbranice...) bilgisayarda varsa onun yazı tipleriyle çıkar. LaTeX formülleri PDF'te metin olarak kalır (denklem için Pandoc ile Word kullanın).
- Typst yoksa `pdf` biçimli bir iş akışı hiçbir şey yazmadan "PDF için Typst gerekli. Kurulum sekmesinden Typst'i kurun." mesajıyla durur.

**Pandoc** (isteğe bağlı) belgeleri dönüştürür. Mehteran'ın kendi Word dönüştürücüsü varsayılan olarak kalır.

- Kurulum: Pandoc 3.14, GitHub'daki resmî sürüm arşivi (macOS arm64/x64, Linux x64/arm64, Windows x64; 27–44 MB, açılınca yaklaşık 190 MB; ARM Windows x64 sürümünü kullanır), `mehteran/pandoc.py` içindeki SHA-256 özetleriyle denetlenerek `.runtime/pandoc` içine. Pandoc her zaman `--sandbox` ile çalışır: bir belge ona başka dosya okutamaz, ağdan bir şey indirtemez.
- `document.export`: `formats: [epub]` Pandoc ister. `converter`: `auto` (varsayılan: Mehteran'ın kendi Word dosyası; Pandoc kuruluysa ve metinde LaTeX formülü, `$...$` ya da `$$...$$`, varsa Pandoc'unki: formüller gerçek Word denklemi olur), `builtin`, `pandoc` (her Word dosyası Pandoc ile). Tek başına `$5` formül sayılmaz.
- `document.extract`, `.odt` ve `.rtf` dosyalarını Pandoc ile okur (Markdown olarak; tablolar Markdown tablosu olur). EPUB ve Word girdisi eskisi gibi Pandoc'suz okunur.

**Konuşmayı metne çevirme** (whisper.cpp ve ffmpeg), ses ve video dosyalarındaki konuşmayı bu bilgisayarda yazıya döker.

- Kurulum: sabit sürümlü conda-forge paketleri `whisper.cpp=1.9.3` (yaklaşık 13 MB indirme) ve yalnızca bilgisayarda ffmpeg yoksa `ffmpeg=9.0.2` (sisteme göre kütüphaneleriyle yaklaşık 80–170 MB), `.runtime/speech` içine; micromamba her paketi denetler. conda-forge ikisini de macOS (arm64, x64), Linux (x64, arm64) ve Windows x64 için yapar; ARM Windows için yoktur. Ardından `base` modeli.
- Modeller: Hugging Face'teki resmî `ggerganov/whisper.cpp` deposunun çok dilli ggml modelleri, sabit `5359861c` sürümünden, her biri `mehteran/speech.py` içindeki SHA-256 özetiyle denetlenerek (özetler indirilen dosyalardan hesaplandı; deponun LFS özetleriyle aynı) `.runtime/whisper-models` içine: `tiny` (78 MB), `base` (148 MB), `small` (488 MB), `large-v3-turbo-q5_0` (574 MB, en doğrusu), `medium` (1,5 GB).
- `document.extract` şunları okur: `mp3`, `wav`, `m4a`, `ogg`, `opus`, `flac`, `aac`, `mp4`, `webm`, `mov`, `mkv`; ffmpeg 16 kHz tek kanallı WAV yapar, whisper.cpp metni yazar. Gelişmiş ayarlar: `speech_model` (`auto`: base, small, large-v3-turbo-q5_0, medium, tiny sırasıyla ilk kurulu olan; ya da bunlardan biri) ve `speech_language` (`auto` dili kendisi bulur; `tr`, `en`, `ar`, `fa`, `ur`, `de`, `fr`, `es`, `it`, `ru`, `az`, `nl`, `pt`, `zh`, `ja`). İptal çalışan programı durdurur. Araçlar ya da model yoksa adım neyin kurulacağını söyleyen bir mesajla başarısız olur.

**qpdf** bozuk PDF'leri onarır, parolasız açılan PDF'lerin şifrelemesini kaldırır. `document.extract` bir PDF'i okuyamazsa (pdftotext başarısız olursa) qpdf'e onarılmış bir kopya yazdırır ve onu okur; qpdf yoksa ilk hata geçerlidir. Kurulum: sabit sürümlü conda-forge paketi `qpdf=12.4.2` (yaklaşık 6 MB indirme) `.runtime/qpdf` içine.

**graphify** bir projenin kodunun haritasını çıkarır ("Kodunuzun haritası", [Projeler](projects.md) bölümüne bakın). PyPI'den, `mehteran/code_map_lock.txt` dosyasındaki sürümler ve SHA-256 sağlamalarıyla `.runtime/code-map` içindeki kendi Python ortamına kurulur (yaklaşık 170 MB). Yalnızca hazır paketler alınır; hiçbir kurulum betiği çalışmaz. Python 3.11.5 ya da daha yenisi gerekir.

**uv ve Node.js** çoğu MCP sunucusunu başlatır (`uvx`, `npx`; [Bağlantılar](connections.md) bölümüne bakın). Yalnızca eksik olan kurulur: uv 0.14.0, GitHub'daki sürümünden, `mehteran/programs.py` içindeki SHA-256 toplamıyla denetlenerek `.runtime/uv` klasörüne; Node.js'in en yeni LTS sürümü nodejs.org'dan, yayımlanan toplamlarla denetlenerek `.runtime/node` klasörüne. 20'den eski bir Node.js eksik sayılır. Bunları yalnızca Mehteran ve onun başlattıkları kullanır. İkisi de indirdiği paketleri ev klasörünüzdeki her zamanki önbelleklerinde tutar.

conda-forge kurulumları (konuşmayı metne çevirme, qpdf) micromamba ister; yoksa Mehteran'ın araç kurucusu onu önce Poppler ile birlikte kurar (onay penceresi bunu söyler).

**Önerilen Ollama modelleri** arasında bir resim okuyan model (`qwen2.5vl:7b`, 6,0 GB) ve bir gömme (embedding) modeli (`bge-m3:567m`, 1,2 GB) de vardır, öyle etiketlidir. Mehteran'ın adımları henüz modele resim göndermez; gömme modeli de bir adımın modeli olamaz. Gömme modeli bir projenin belgelerinde arama için kullanılır; resim okuyan model ileride kullanılmak üzere listelenir.

```bash
./mehter install-local ollama                     Ollama'yı kurar (sabit sürüm, denetlenmiş)
./mehter install-local ocr [tur eng ara fas]      Tesseract OCR ve dil verilerini kurar
./mehter install-local ocr-languages tur ara jpn  dil verisi ekler
./mehter install-local typst                      Typst'i ve Amiri yazı tipini kurar
./mehter install-local pandoc                     Pandoc'u kurar
./mehter install-local speech [base]              whisper.cpp'yi (gerekirse ffmpeg'i) ve modelleri kurar
./mehter install-local speech-models small tiny   konuşma modeli ekler
./mehter install-local qpdf                       qpdf'i kurar
./mehter install-local browser                    ajan adımlarının tarayıcısını kurar (Playwright MCP)
./mehter install-local codex-acp                  Codex'in bir sohbetin klasöründe çalışmasını sağlar (Codex ACP)
./mehter install-local code-map                   bir projenin kodunun haritasını çıkaran aracı kurar (graphify)
./mehter install-local programs                   birçok MCP sunucusunu başlatan uv ve Node.js'i kurar
./mehter install-local python                     Python kodu adımlarının korumalı alanını kurar
./mehter browser-signin [url]                     oturum açmak için Chrome'u ajan adımlarının profiliyle açar
```

Kurulum sekmesinin API'si:

| Yol | Cevap |
|---|---|
| `GET /api/tools` | `{tools: [{id, name, provider, installed, signed_in, sign_in_info, templates, required, configured, billing, job, quota, …}], terminal, all_job, runs, primary}`; `required`, `primary` hesabının aracı ve PDF okuyucudur; `primary` yoksa bir şablonun kullandığı her araç ve PDF okuyucu |
| `POST /api/tools/install-missing` | PDF okuyucuyu ve `primary` hesabının aracını kurar (`primary` yoksa şablonların kullandığı araçları); `{message}` |
| `PUT /api/setup/primary` `{primary}` | `claude`, `codex`, `antigravity`, `ollama` ya da `""`: kaydeder, o aracı `order` başına koyar (`ollama` değil), eksiklerin kurulumunu başlatır (`ollama` için Ollama kurulum işini de); `""` seçimi temizler. `{primary, message?}`; başka bir değer için 400 |
| `GET /api/local-tools` | `{tools: [ollama, ocr, typst, pandoc, speech, qpdf], pull}` (aşağıda) |
| `POST /api/needs` `{template \| run, files: {girdi: [adlar]}}` ya da `{tools: [..]}` | `{tools, connections, skills, allow}`: bir çalıştırmanın eksik araçları, her biri `steps` ve kurulum işi `job` ile; yapay zekâ adımlarının kullandığı ve burada olmayan bağlantılar ve beceriler; henüz izin vermediğiniz bağlantılar |
| `POST /api/needs/allow` `{template \| run, allow: [adlar]}` | kullanıcı, bu iş akışının bağlantılarından okumasına izin verir |
| `GET /api/step-tools` | bir yapay zekâ adımının kullanabileceği `{connections, skills}` |
| `POST /api/python-packages` `{packages}` | `{ready}`: korumalı alanda bu paketler var mı |
| `POST /api/local-tools/(ollama\|ocr\|typst\|pandoc\|speech\|qpdf\|browser\|image\|codex-acp\|code-map\|programs\|python)/install` | kurulum işini başlatır; `{message}` |
| `POST /api/local-tools/ocr-languages/install` `{languages: [..]}` | dil verisi ekler |
| `POST /api/local-tools/speech-models/install` `{models: [..]}` | konuşma modeli ekler; bilinmeyen bir ad için 400 |
| `POST /api/local-tools/(ollama\|ocr\|ocr-languages\|typst\|pandoc\|speech\|speech-models\|qpdf\|browser\|image\|codex-acp\|code-map\|programs\|python)/cancel` | o işi durdurur; `{cancelled}` |
| `GET /api/ollama/models` | `{running, installed: [{name, size, modified}], recommended: [{name, size, ram, languages, notes: {tr, en}, installed}], memory, disk_free}` (kuruluysa Ollama'yı başlatır) |
| `POST /api/ollama/pull` `{name, force?}` | `{started, warnings}`; disk çok doluysa ya da bir indirme sürüyorsa `problems` ile 409 |
| `GET /api/ollama/pull` | `{name, status, completed, total, percent, done, error, cancelled, started}` |
| `POST /api/ollama/pull/cancel` | `{cancelled}` |
| `POST /api/ollama/delete` `{name}` | `{ok}` |
| `POST /api/huggingface/find` `{query}` | bağlantı ya da ad: `{model: {repo, gated, files: [{name, file, tag, size, ram}], split}}` (`name`: `/api/ollama/pull` için); arama sözcükleri ya da GGUF dosyası olmayan bir depo: `{results: [{repo, downloads}], repo}`; boş sorgu için 400, Hugging Face cevap vermezse 502 |

`ollama`: `{id, name, installed, source ("system" | "mehteran" | null), path, version, running, started_by_mehteran, url, pinned_version, size, install_dir, models_dir, disk_free, memory, job}`. `ocr`: `{id, name, installed, source, path, version, pinned_version, pdftoppm, size, languages, available_languages: [{code, size, installed}], job, languages_job}`. `typst`, `pandoc`, `speech`, `qpdf`: `{id, name, installed, source, path, version, pinned_version, size, download_size, install_dir, disk_free, job}`; `typst` ayrıca `arabic_font` ekler; `speech` ayrıca `ffmpeg` (yolu ya da null), `ffmpeg_source`, `ffmpeg_version`, `poppler_first`, `models`, `available_models: [{name, size, installed}]`, `models_job` ekler; `qpdf` ayrıca `poppler_first` ekler (true: önce micromamba ve Poppler gelir). Önerilen bir modelin `kind` alanı olabilir: `"vision"` ya da `"embedding"`. Bir `job` ya `null` ya da `/api/tools` içindeki gibi `{running, code, log}` olur. Boyutlar bayt cinsindendir.
