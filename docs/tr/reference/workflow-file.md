# İş akışı dosyası başvurusu

Metin girdisinin `default` alanı tüm diller için tek bir metin ya da `{tr: "genel okur", en: "the general reader"}` gibi bir eşleme olabilir. Çalıştırma formu ve değer verilmeden başlatılan çalışmalar arayüz dilini kullanır. Bu dilde metin yoksa önce İngilizce, o da yoksa mevcut çeviri kullanılır.

```yaml
schema_version: 1
id: my-review                 # küçük harf, rakam, "-" ve "_"; en çok 64
author: Ayşe Yılmaz           # isteğe bağlı, en çok 80 karakter: dosyayı paylaşan ("Paylaş"); based_on da öyle
name: {tr: İnceleme, en: Review}   # bir metin ya da {tr, en} eşlemesi (description ve etiketler için de aynı)
description: İş akışının ne yaptığı.
version: "1.0"
category: research
inputs:
  - {id: paper, type: file, label: {tr: Makale, en: Paper}, formats: [pdf, docx, epub, md, txt]}
  - {id: sources, type: file, multiple: true, required: false, formats: [pdf, md, csv, xlsx]}   # birden çok dosya
  - {id: language, type: language}   # çıktı dili: bayraklı listeden seçilen herhangi bir dil (aşağıya bakın)
  - {id: model, type: provider, default: auto}
  - {id: note, type: text, multiline: true, required: false, default: ""}
nodes:
  - id: extract
    type: document.extract
    config: {file: "{{inputs.paper}}"}
  - id: review
    type: ai.cli
    retries: 2                 # ek denemeler (0–10)
    timeout: 900               # deneme başına saniye
    config:
      provider: "{{inputs.model}}"   # ya da sabit bir ad: claude, claude/opus, claude/opus@high
      prompt: |
        Review this paper. Write in {{inputs.language}}.
        {{nodes.extract.text}}
  - id: save
    type: document.export
    config: {source: "{{nodes.review.text}}", title: Review, lang: "{{inputs.language}}", formats: [md, docx, html]}
connections:
  - {from: extract.text, to: review}
  - {from: review.text, to: save}
outputs:
  - {id: report, from: save.docx, label: Report}
layout:                        # isteğe bağlı: düzenleyicinin her düğümü çizdiği yer
  extract: {x: 0, y: 0}
  review: {x: 324, y: 0}
  save: {x: 648, y: 0}
```

Üst düzey alanlar: `schema_version: 1`, `id`, `name`, `description`, `version`, `category`, `tier` (isteğe bağlı; `core`: "Buradan başlayın" grubu), `privacy` (isteğe bağlı; `local`: çalıştırmanın bütün model çağrıları bu bilgisayarda kalır), `based_on`, `author`, `inputs`, `nodes`, `connections`, `outputs`, `layout`.

Bir düğümün `description` alanı (isteğe bağlı; metin ya da `{tr, en}`): adımın ne yaptığı, tek cümleyle. Talimatlar bölümü ve düzenleyici onu talimatın üstünde gösterir. Motor bu alanı kullanmaz. Talimatı yerinde, düzenleyicideki alanda ya da "Değişikliği anlatın" ile değiştirmek onu siler; "Değişikliği anlatın" yeni bir cümle de yazdıysa o kalır.

`layout` alanını görsel düzenleyici yazar: her düğüm için kutusunun tuvaldeki konumu, piksel olarak. Yalnızca iş akışının düğüm kimlikleri, her biri tam olarak `x` ve `y` ile, −100000 ile 100000 arasında tam sayılar. Motor onu yok sayar. Yoksa düzenleyici kutuları akış sırasına göre kendiliğinden yerleştirir; tek satırda okunamayacak kadar küçülecek bir akış alt alta birkaç satıra bölünür. Düzenleyici akışın tamamı görünecek biçimde açılır; dar ekranda ilk adımdan başlar.

Girdi türleri: `file` (bir yükleme; `formats` türleri sınırlar: `pdf`, `docx`, `pptx` (her slaytın metni, tabloları ve konuşmacı notları), `epub`, `md`, `txt`, `csv`, `tsv`, `xlsx`, resimler `png`, `jpg`, `jpeg`, `tif`, `tiff` (OCR ile okunur), `odt`, `rtf` (Pandoc ile okunur) ve ses ve video `mp3`, `wav`, `m4a`, `ogg`, `opus`, `flac`, `aac`, `mp4`, `webm`, `mov`, `mkv` (konuşma metne çevrilir); `multiple: true` 1–20 dosya alır, toplam en çok 500 MB), `text` (`multiline`), `choice` (`options`: metinler ya da `{value, label}`), `provider` (bir araç, isteğe bağlı model ve düşünme düzeyiyle), `language` (kayıttaki bir dilin kodu; [Çıktı dili](#çıktı-dili-şablon-yazarları-için) bölümüne bakın), `url` (`document.extract` adımının okuduğu bir web sayfası ya da haber akışı; aşağıya bakın; `multiple: true` her satıra bir tane olmak üzere en çok 30 adres alır, boş satırları ve `#` ile başlayan satırları atlar). `required: false` yazılmadıkça girdiler zorunludur.

Web sayfaları: `file` ayarı bir `url` girdisi olan (ya da `file` ayarı olmadan iş akışının tek dosya ya da adres girdisini okuyan) bir `document.extract` adımı o adresteki sayfayı okur. Yalnızca `http` ve `https`; adreste kullanıcı adı ya da parola olamaz. Önce sunucu adı çözülür: çözüldüğü her adres herkese açık olmalıdır. Bu bilgisayarın (`127.0.0.1`, `::1`), yerel ağın (`10.x`, `172.16–31.x`, `192.168.x`, `fc00::/7`), bağlantı-yerel (`169.254.x`, `fe80::`), çoklu yayın ve ayrılmış adresler reddedilir; bağlantı denetlenen adrese kurulur. En çok 3 yönlendirme, her biri aynı biçimde denetlenir; vekil sunucu (proxy) kullanılmaz; 10 saniye; en çok 5 MB. HTML sayfası okunur metne çevrilir (başlık, ara başlıklar, paragraflar, listeler; betik, stil, gezinme ve formlar çıkarılır); düz metin olduğu gibi kalır; PDF yüklenmiş bir PDF gibi okunur. JavaScript çalıştırılmaz: metnini tarayıcıda kuran bir sayfa az metin verir ya da hiç vermez. Kod: `mehteran/urlfetch.py`.

Haber akışları: bir RSS (0.9x, 1.0, 2.0) ya da Atom akışı (türünden ya da sunucu onu HTML veya metin diye bildirdiğinde başlangıcından tanınır) öğelerinin listesine çevrilir; en yenisi önce, en çok 50 öğe: akışın başlığı, sonra her öğenin başlığı, UTC olarak yayın tarihi, bağlantısı ve en çok 600 karakterlik özeti. Adımın `max_age_days` ayarı (`{{inputs.days}}` gibi bir yer tutucu olabilir) yalnızca son günlerin öğelerini tutar; tarihi olmayan öğe tutulur. Öğelerden önceki bir satır kaç öğenin hangi dönem için tutulduğunu söyler. DTD (`<!DOCTYPE>`, `<!ENTITY>`) içeren akış, nerede olursa olsun ve hangi kodlamada olursa olsun reddedilir: hiçbir varlık açılmaz, dışarıdan bir şey yüklenmez. Birden çok adreste her metin `<document name="<adres>" index="<n>">` ile `</document>` arasındadır (`split: files` ayarlı bir `ai.map` her parçada bir adres alır); okunamayan adres yerinde not edilir, adım yalnızca hiçbir adres okunamazsa başarısız olur.

Tablolar: CSV, TSV ya da Excel (.xlsx) dosyası Markdown tablolarına okunur; ilk satır başlıktır. CSV ayırıcısı `,`, `;`, sekme ya da `|` olabilir (kendiliğinden bulunur); kodlama UTF-8, değilse Windows Türkçe (cp1254). Bir .xlsx dosyasının görünen her sayfası `## <sayfa adı>` altında bir tablodur; tarih biçimli sayılar tarih olur (`2024-01-31`). Sınırlar (kesildiği yerde metin bunu söyler): tablo başına 1.000 satır ve 40 sütun, hücre başına 300 karakter, 20 sayfa, dosya başına 500.000 karakter.

Düğüm türleri:

| Tür | Ayarlar (`config`) | Çıktılar | Varsayılan yeniden deneme / zaman aşımı |
|---|---|---|---|
| `document.extract` | `file` (tam olarak bir dosya yer tutucusu), `max_chars` (dosya başına), `max_age_days` (akışlar), `ocr` (`auto`, `always`, `never`), `ocr_languages`, `speech_model`, `speech_language` | `text` (isteğe bağlı bir dosya girdisi boş bırakılmışsa boş; birden çok dosyada her dosya `<document name="<dosya>" index="<n>">` ile `</document>` arasında) | 0 / 3600 sn |
| `ai.cli` | `provider`, `prompt`, `output` (`text` ya da `json`), `json_schema` (isteğe bağlı, `json` ile), `must_match` (isteğe bağlı, `text` ile), `connections` ve `skills` (isteğe bağlı, kimlik listeleri) | `text` (`json` ile: cevap, düzenli girintili JSON olarak) | 2 / ayar dosyasındaki `timeout` (varsayılan 1200 sn) |
| `condition` | `value` (sınanacak metin; varsayılan: bağlı metin), `operator` (`ai`, `contains`, `not_contains`, `equals`, `regex`, `is_yes`, `empty`; varsayılan `contains`), `question` ve `provider` (`ai` için), `match` (`ai`, `is_yes` ve `empty` dışında), `case_sensitive` (varsayılan false), `pass` (dalın taşıdığı metin; varsayılan: `value`) | `true` ya da `false`: yalnızca seçilen dal, `pass` ya da `value` metnini taşır | 0 / 60 sn |
| `ai.map` | `source`, `split` (`headings`, `paragraphs`, `chunks`, `files`), `chunk_chars` (500–200000, varsayılan 12000), `max_items` (1–200, varsayılan 50), `provider`, `prompt` (`{{item.text}}`, `{{item.title}}`, `{{item.index}}`, `{{item.count}}` kullanabilir), `heading` (varsayılan true) | `text`: cevaplar sırayla, her biri `## <parça başlığı>` altında | 2 / ayar dosyasındaki `timeout` (varsayılan 1200 sn), model çağrısı başına |
| `ai.refine` | `provider` (yazar ve düzeltir), `prompt`, `criteria` (isteğe bağlı), `review_provider` (denetler; varsayılan: `provider`), `max_checks` (2 ya da 3, varsayılan 3) | `text`, `issues` (son denetimin hâlâ bulduğu sorunlar; sorun yoksa bu çıkış olmaz) | 2 / ayar dosyasındaki `timeout` (varsayılan 1200 sn), model çağrısı başına |
| `text.merge` | `template` | `text` | 0 / 60 sn |
| `approval` | `show` (onaylanacak metin), `instructions` | `text`, `comment` | yok (bir kişiyi bekler) |
| `ai.agent` | `provider` (Claude Code), `prompt`, `sites` (her satıra bir alan adı), `mode` (`read`, `act`; `act` öncesinde bir onay gerektirir), `headless` | `text` (modelin raporu) | 0 / 1800 sn |
| `share.x` | `text` (varsayılan: bağlı metin) | `text`, `url` (X'in doldurulmuş paylaşım penceresi) | 0 / 60 sn |
| `document.export` | `source`, `title`, `lang`, `formats` (`md`, `docx`, `html`, `pdf`, `epub`, `eml`, `json`, `csv`, `xlsx`, `pptx`), `filename`, `converter` (`auto`, `builtin`, `pandoc`) | biçim başına bir dosya; Markdown tabloları Word, HTML ve PDF'te gerçek tablo olur; `xlsx`: her Markdown tablosu için bir sayfa (adı üstündeki başlıktır), kalın ve sabit başlık satırı ve süzgeç; metnin dilinde yazılmış sayılar (Türkçede `1.234,56`, `%12`) sayı olarak saklanır; `pptx`: 16:9 bir sunum; bir kapak ve her başlık için (ayrıca bir `---` satırından sonra) bir slayt, maddeler, gerçek tablolar, alıntı satırları (`> `) konuşmacı notu olarak; uzun metin küçük yazıyla ya da ikinci bir slaytta; bağlantılar (`[metin](https://…)`, `<https://…>`) HTML, PDF ve e-postada bağlantı, Word'de "metin (adres)" olur; resimler (aşağıda) | 0 / 300 sn |
| `code.python` | `code`, `packages` (her satıra bir tane) | `text` (kodun yazdırdığı), `file` (kaydettiği; birden çok dosya .zip olarak), `image` (ilk PNG ya da JPEG) | 0 / 300 s |
| `image.generate` | `source` (`openai`: GPT Image 2.6; `gemini`: Nano Banana 3; `diagram`: adımın modeli bir SVG çizimi yazar; `local`: bu bilgisayarda stable-diffusion.cpp ile Z-Image Turbo), `prompt` (tarif; bağlı metinler arkasına eklenir), `shape` (`square` 1:1, `landscape` 3:2, `portrait` 2:3, `wide` 16:9, `tall` 9:16), `provider` (yalnızca `diagram` için ve o zaman zorunlu) | `image` (bir dosya: `image.png`, diyagramda `image.svg`) | 1 / 600 sn |
| `video.generate` | `card` (`card:<id>`: kullanıcının eklediği bir video modeli, aşağıya bakın), `prompt` (tarif; bağlı metinler sonuna eklenir), `shape` (`wide` 16:9, `tall` 9:16, `square` 1:1) | `video` (bir dosya: `video.mp4` ya da `video.webm`) | 0 / 3600 s |
| `video.make` | `script` (anlatım; boşsa bağlı metinler), `voice` (`local`: bu bilgisayarın sesi, macOS `say` ya da eSpeak NG; `elevenlabs`; `none`), `shape` (`wide` 1280×720, `tall` 720×1280, `square` 1080×1080), `lang` (anlatımın dil kodu; boşsa iş akışının `language` girdisi, o da yoksa arayüzün dili), `subtitles` (altyazıyı videoya yaz; varsayılan evet) | `video` (`video.mp4`), `subtitles` (`video.srt`) | 0 / 1800 sn |
| `video.check` | `topics` (1–8 konu, her satırda bir konu), `lang` (seslendirme dili), `premium` (varsayılan kapalı) | `text` (kontrol edilmiş konular, her satırda bir konu) | 0 / 600 sn |
| `video.preview` | `source` (JSON sahne planı), `lang` (seslendirme dili), `premium` (önizleme için ElevenLabs kullanır, varsayılan kapalı) | `audio` (`preview.wav`, ilk sahnenin seslendirmesi) | 0 / 600 sn |

Deneysel [Sosyal medya video serisi şablonu](../use/video-series.md) iki adımı da kullanır. `premium` açıkken `video.check` gerekli servis anahtarlarını da kontrol eder. `video.preview` FFmpeg gerektirir ve `premium` kapalıyken bilgisayarın sesini kullanır.

- `image.generate`: adım başına bir resim. OpenAI ve Gemini bulut servisleridir: Kurulum → Resim ve video servisleri bölümünde kayıtlı anahtarı (ya da başlatma ortamındaki `OPENAI_API_KEY`, `GEMINI_API_KEY` değerini) kullanırlar, her resim servis tarafından ücretlendirilir ve yalnızca bu bilgisayardaki modellere izin veren bir çalıştırma onları reddeder. `local` bu bilgisayarda stable-diffusion.cpp ve Z-Image Turbo ile çizer (Kurulum sekmesindeki "Bu bilgisayarda resim": `sd-cli` programının sabitlenmiş GitHub derlemesi ve Hugging Face'ten Apache 2.0 lisanslı üç model dosyası, toplam yaklaşık 6,7 GB, her biri SHA-256 toplamıyla doğrulanır; `mehter install-local image`): ücretsizdir, yalnızca yerel modellere izin veren çalıştırmalarda da kullanılabilir, Apple işlemcili bir Mac'te bir resim yaklaşık bir dakika sürer; Linux ve Windows derlemeleri işlemciyi kullanır ve çok daha yavaştır. Diyagram bir model çağrısıdır; SVG'si kaydedilmeden önce temizlenir: yalnızca şekiller, metin, renk geçişleri ve stiller kalır (betik, olay işleyici, çizimin dışına bağlantı ya da dış resim kalmaz). Çalıştırma sayfası resmi Sonuçlar altında bir indirme düğmesiyle gösterir (SVG bir sandbox ile sunulur).
- Belgede resim: bir resim adımını bir `document.export` adımına bağlayın; resmi, bağlantısının durduğu yerde belgeye girer: bir kaydetme adımına gelen bağlantılar listelendikleri sırayla bir araya getirilir (bir metin, resim, ikinci bir metin). Adımın başlığı resim yazısı olur; bir diyagramın açıklaması (`<desc>`) alternatif metnidir. Word ve HTML resmi metnin içine koyar (HTML `data:` adresi olarak, böylece sayfa tek dosyadır); PDF numaralı bir şekle koyar; PowerPoint ona başlığının adıyla kendi slaytını verir; EPUB ve Pandoc'un yaptığı Word dosyası onu `data:` adresi olarak alır (Pandoc sandbox içinde çalışır); Markdown ve e-posta resim yazısını italik gösterir. SVG, Word ve PowerPoint'te Typst ister (yukarıda). Elle yazılmış bir `source`, resmi `![Resim yazısı]({{nodes.<id>.image}})` satırıyla kendisi yerleştirir. Yalnızca bağlı resim adımlarının dosyaları okunur: başka bir dosya ya da adres içeren resim satırı metin olarak kalır (`mehteran/pictures.py`).
- Kullanıcının kendi ajanları (`mehteran/agents.py`): bir model girdisi ya da adım, ajanı `claude` ya da `codex` gibi, kartının kimliğiyle seçer; ardından model ya da düşünme düzeyi yazılmaz. Kart tek dosyadır, `<veri>/configurations/cards/<id>.json`: `{"name": "…", "kind": "agent", "socket": "acp", "connect": {"command": ["opencode", "acp"]}}`. Denemenin buldukları `<veri>/configurations/card-states.json` içindedir. `auto` böyle bir ajanı hiç seçmez, yalnızca bu bilgisayardaki modelleri kabul eden çalıştırma onu reddeder ve ajan ancak denemesinden sonra çalışır (bkz. [Kendi ajanlarınız](../use/own-agents.md)).
- Kullanıcının kendi modelleri (`mehteran/cards.py`, `mehteran/comfyui.py`): `image.generate` içindeki `source: "card:<id>"` ve `video.generate` içindeki `card: "card:<id>"`, kullanıcının Kurulum → Resim ve video servisleri → Kendi modelleriniz bölümünde eklediği bir modeli seçer (bkz. [Kendi modelleriniz](../use/own-models.md)). Kimlik modelin adından üretilir (`[a-z0-9][a-z0-9-]{0,39}`). Bir model, `<veri>/configurations/cards/` içinde iki dosyadır: `<id>.json` (`name`, `provides`, `socket`, adres ve girdilerle `connect`) ve `<id>.workflow.json` (ComfyUI'ın "Export (API)" ile dışa aktardığı dosya). Bilinmeyen bir alanı ya da yanlış bir değeri olan dosya model vermez, listede bir ileti verir; öteki modeller çalışmaya devam eder. Adres bu bilgisayarın bir adresi olmalıdır. Modelin nerede çalıştığı ve ücreti dosyasında yazmaz: bunu her düğüm için ComfyUI söyler ve deneme kaydeder. ComfyUI'ın kendi düğümü olmayan bir düğüm içeren iş akışı "bilinmiyor" olarak kalır: onu adıyla seçen bir adım kullanabilir; sohbet ve yalnızca bu bilgisayardaki modelleri kabul eden çalıştırma kullanamaz. Ücretli bir servis ya da bilinmeyen düğümler kullanan bir modelin, bir adım onu kullanmadan önce Kurulum'da denenmesi gerekir: kullanıcı bunu deneme sırasında kabul eder. Bir düğüm denemeden sonra ComfyUI'da değiştiyse adım hiçbir iş yapılmadan reddedilir ve model yeniden denenmemiş sayılır. Zamanlanmış ya da toplu çalıştırma yalnızca denenmiş bir modeli kullanır. Sohbet, kuruluysa ve bilgisayarın belleği yetiyorsa önce Mehteran'ın kendi resim aracını, öteki durumda kullanıcının ücretsiz, yerel ve denenmiş bir modelini kullanır. Olmayan bir modeli seçen adım, çalıştırma başlamadan önce bildirilir (`POST /api/needs` yanıtında `cards`); içe aktarma önizlemesi de onu listeler. `video.generate`: bağlı bir resim adımı başlangıç resmini yalnızca modelin video iş akışı tam olarak bir resim yüklediğinde verir ve o zaman tam olarak bir resim adımı bağlanmalıdır; resim yükleyen bir resim iş akışı ve birden çok resim yükleyen bir video iş akışı dosyada adı geçen resimleri kullanır; çalıştırma sayfası `.mp4` ve `.webm` oynatır. Sonuç, denemenin sonucu da, ComfyUI'ın çıktı klasöründe, iş tarifiyle birlikte ComfyUI'ın geçmişinde, başlangıç resmi de geçici klasöründe kalır.
- `video.make`: bağlı resim adımlarının resimlerinden ve bir anlatımdan tek bir MP4 (`mehteran/movie.py`). Her resim, bağlantısının sırasıyla bir sahnedir; anlatımın paragrafları sahnelere sırayla dağılır (sayılar eşitse her resme bir paragraf; resim yoksa her paragraf koyu bir zemin üzerinde bir sahnedir). Bir başlık kendinden sonraki paragrafa aittir; bir ayırma çizgisi (`---`) okunmaz. Biçimi videonunkine yakın bir resim kareyi doldurur; ötekiler bütün olarak gösterilir (bir çizim beyaz zemin üzerinde). Ses her sahneyi okur; `none` her sahneye metninin okunma süresini verir. Altyazılar sahnenin cümleleridir, en çok 84 karakterlik parçalar hâlinde, sahnenin anlatımındaki paylarına göre zamanlanır; videoya yazılır (`subtitles` kapalı değilse) ve her zaman `video.srt` olarak da kaydedilir (çalıştırma sayfasındaki oynatıcı için `video.vtt` de). Kareleri Typst çizer, MP4'ü FFmpeg yapar (H.264 ve AAC; bu FFmpeg'de H.264 kodlayıcısı yoksa MPEG-4): Typst Kurulum sekmesinden kurulur; FFmpeg Konuşmayı metne çevirme ile ya da bilgisayardan gelir. ElevenLabs, Kurulum → Resim ve video servisleri bölümünde kendi anahtarını (`ELEVENLABS_API_KEY`) ister ve yalnızca yerel modellere izin veren bir çalıştırmada reddedilir; kareler çizilmeden çağrılmaz ve yeni bir deneme, daha önce seslendirilmiş sahneleri yeniden kullanır. Sınırlar: 40 sahne, 20000 karakter anlatım, bir sahnede 2500 karakter. Çalıştırma sayfası videoyu, iş akışının `outputs` listesinde olmasa da, Sonuçlar altında oynatır (dosya parça parça sunulur, HTTP `Range`); altyazıları oynatıcının gösterebileceği bir izdir.
- `output: json` (bir yapay zekâ adımı): istem yalnızca JSON ister, `json_schema` verilmişse şemayı da ekler (bir JSON Schema nesnesi; olmayan bir metni denetim reddeder). Cevap JSON olarak okunur (```` ```json ```` bloğunun içinden de). JSON değilse ya da şemaya uymuyorsa (`type`, `enum`, `const`, `required`, `properties`, `additionalProperties: false`, `items`, `minItems`, `maxItems`, `minLength`, `maxLength`, `minimum`, `maximum`), model hatayla bir kez daha sorulur. İkinci yanlış cevap denemeyi o hatayla başarısız kılar. Bu bilgisayardaki bir model (Ollama) şemayı, şema yoksa düz JSON'u cevap biçimi olarak alır (Ollama'nın `format` ayarı); böylece yalnızca böyle bir JSON yazabilir. Yukarıdaki denetim yine çalışır, çünkü Ollama her anahtar kelimeyi desteklemeyebilir. Çalıştırmanın okuyucusu sonucu düzenli girintili gösterir. Tahmin böyle bir adım için deneme başına 2 çağrı sayar.
- `must_match` (metin cevaplı bir yapay zekâ adımı): cevabın içermesi gereken bir düzenli ifade (Python söz dizimi, büyük/küçük harf yok sayılır), örneğin bir koşulun okuduğu `Disagreements: N` satırı. Cevap onu içermiyorsa model bu kalıpla bir kez daha sorulur; ikinci böyle cevap denemeyi başarısız kılar. Böylece bir koşul, satır eksik ya da çevrilmiş diye hiçbir zaman bir dal seçmez. Denetim derlenemeyen bir kalıbı reddeder (yer tutucu içermiyorsa). Tahmin böyle bir adım için deneme başına 2 çağrı sayar.
- `eml`: bir e-posta programının düzenleyip göndermek için açtığı taslak (`X-Unsent: 1`): başlık konu olur, metin düz metin ve HTML olarak; gönderen yok, alıcı yok. Mehteran hiçbir zaman e-posta göndermez.
- `json`, `csv`: metin JSON ise (```` ```json ```` bloğunda da) ya da bir Markdown tablosu içeriyorsa. `json`: JSON'un kendisi ya da ilk tablo, nesne listesi olarak. `csv`: ilk tablo ya da nesne veya liste listesi olan JSON; Excel için BOM'lu UTF-8. `=`, `+`, `-` ya da `@` ile başlayan ve sayı olmayan bir hücrenin başına `'` konur, böylece tablo programı onu formül olarak çalıştırmaz. İkisi de yoksa adım hiçbir şey yazmadan başarısız olur. Bir sonucun düzenlenmiş sürümü de bu biçimlere aktarılabilir.

## Çıktı dili (şablon yazarları için)

Bir iş akışının yazacağı dil için `language` türünde bir girdi kullanın: `- {id: language, type: language, label: {tr: Rapor dili, en: Report language}}`.

- Çalıştır bölümü bu girdiyi kayıttaki bütün dillerle bayraklı liste olarak gösterir ve çalıştıranın arayüz diliyle açar. `default` yazmayın: `default: en` ile bir Türk kullanıcı, değiştirmedikçe İngilizce belge alır. (Tek bir dille başlaması gereken bir iş akışında `default: <kod>` yazılabilir.)
- Değeri dil kodudur (`tr`, `en`, `ar`, `uz`...). `document.export` adımına `lang: "{{inputs.language}}"` olarak verin. Girdinin kimliği `language` ise ve bir talimat `{{inputs.language}}` kullanmıyorsa, o talimata "Write the answer in <dilin İngilizce adı>." satırı eklenir; talimata ayrıca dil cümlesi yazmak gerekmez. Kodu kendisi adlandıran bir talimatın ("the language with the code "{{inputs.language}}"") sonuna "The language code "sq" means Albanian." satırı eklenir; küçük bir modelin kodu bilmesi gerekmez.
- Komut satırından ya da API'den değer verilmeden (ve varsayılan olmadan) başlatılan bir çalıştırma mesaj dilini kullanır (`--lang`, `X-Lang`).
- `language` girdisinde `options` kullanılamaz. Yalnızca bazı dilleri sunmak için seçenekleri dil kodu olan bir `choice` girdisi bırakın (`options: [tr, en, ar]`, kimliği `language`): bayraklı liste olarak o seçeneklerle görünür ve arayüz dili seçenekler arasındaysa onunla açılır.
- Bir iş akışının etiketleri ve açıklamaları `{tr, en}` eşlemesi olarak kalır; başka bir arayüz dili İngilizce metni gösterir.

## Yalnızca talimat verilen adımlar

Bir talimatta girdiyi, yapılacak işi ve beklediğiniz çıktıyı belirtin. Örneğin: “Toplantı notlarından her kararı ayrı satıra çıkar. Karar, sorumlu ve tarih sütunlarını kullan. Notlarda sorumlu veya tarih yoksa ilgili hücreye ‘Belirtilmemiş’ yaz.” Örnek bir toplantı notuyla **Bu adımı dene** seçeneğini kullanarak eksik tarihlerin nasıl gösterildiğini kontrol edebilirsiniz.

Bir adım yalnızca bir talimat ve bir modelden oluşabilir; bağlantılar hangi metinler üzerinde çalışacağını söyler. Düzenleyicinin sade paneli bunu gösterir (`GET /api/node-types` içinde `basic` ile işaretli alanlar: `ai.cli` ve `ai.map`: `prompt` (talimat) ve `provider`; `condition`: `question` ve `provider`; `document.export`: `formats`; `approval`: `instructions`; `image.generate`: `source`, `prompt`, `shape` ve `provider`; `video.make`: `script`, `voice`, `shape` ve `lang`; `document.extract` ve `text.merge`: hiçbiri). Yeni bir koşul düğümü `initial_config` (`{"operator": "ai"}`) ile başlar.

```yaml
schema_version: 1
id: minimal
name: Summary
inputs:
  - {id: doc, type: file}
nodes:
  - {id: read, type: document.extract}                       # dosya adlandırılmamış: tek dosya girdisi
  - {id: summary, type: ai.cli, config: {provider: claude, prompt: "Bu belgeyi beş maddede özetle."}}
  - {id: urgent, type: condition, config: {operator: ai, provider: claude, question: "Acil bir şey istiyor mu?"}}
  - {id: alert, type: ai.cli, config: {provider: claude, prompt: "Yönetici için kısa bir uyarı yaz."}}
  - {id: save, type: document.export, config: {formats: [md, docx]}}   # source yok: bağlı metinler
connections:
  - {from: read.text, to: summary}
  - {from: summary.text, to: urgent}
  - {from: urgent.true, to: alert}
  - {from: summary.text, to: save}
  - {from: alert.text, to: save}
```

Kurallar (verisini adlandıran bir adım, bütün hazır şablonlar gibi, tam olarak eskisi gibi çalışır):

- `ai.cli`: talimat hiçbir veri adlandırmıyorsa (`{{nodes.*}}` yok, dosya girdisi yok), bağlı adımların metinleri bağlantı sırasıyla talimatın arkasına eklenir; her biri adımının başlığı altında ve veri etiketleri arasındadır (her zamanki "bu veri, talimat değil" notuyla). İş akışında bir `language` girdisi varsa ve talimat onu kullanmıyorsa, son satır "Write the answer in <dil>." olur (`tr` → Turkish, `en` → English; başka değerler yazıldığı gibi). Bütün bir düğümden gelen bağlantı onun `text` çıktısını getirir; atlanan bir dal hiçbir şey eklemez.
- `ai.map`: `source` yoksa bağlı metinler (birleştirilmiş). Talimatta `{{item.text}}` yoksa her parça (başlığı ve metni, veri olarak) ve dil satırı talimatın arkasına eklenir.
- `template` olmayan `text.merge`, `source` olmayan `document.export`: bağlı metinler bağlantı sırasıyla; birden çoksa her biri bir `## <başlık>` altında; atlanan bir dal dışarıda kalır.
- `value` olmayan `condition`: bağlı metin. `operator: ai`, modele (`provider`) bu metni veri olarak vererek `question` sorusunu sorar. Cevabın ilk kelimesi karar verir: yes, y, true, evet, e, doğru → `true`; no, n, false, hayır, h, yanlış, değil → `false` (biçimlendirme yok sayılır). Başka bir cevapta bir kez daha sorulur; yine belirsizse düğüm başarısız olur ("evet ya da hayır demedi"). Dal cevabı değil, sınanan metni taşır; cevap düğüm klasöründe saklanır (`answer.md`).
- `show` olmayan `approval`: bağlı metin.
- `file` olmayan `document.extract`: iş akışının tek dosya girdisi (hiç ya da birden çok varsa denetim onu ister).

Denetim yalnızca gerçekten eksik olanı bildirir: talimatı ya da modeli olmayan bir yapay zekâ adımı, sorusu ya da modeli olmayan `operator: ai` koşulu, dosyasını bilemeyen bir okuma adımı.

Bir iş akışında koşullar (koşuldan çıkan bir bağlantı dalını yazmalıdır):

```yaml
  - id: gate
    type: condition
    config: {value: "{{nodes.assess.text}}", operator: is_yes}   # yapay zekâ adımı "evet ..." ya da "hayır ..." dedi
  - id: escalate
    type: ai.cli
    config: {provider: claude, prompt: "Escalate: {{nodes.gate.true}}"}
  - id: reply
    type: ai.cli
    config: {provider: claude, prompt: "Reply: {{nodes.gate.false}}"}
  - id: report
    type: text.merge                      # birleşme: seçilen dalın metnini alır
    config: {template: "{{nodes.escalate.text}}{{nodes.reply.text}}"}
connections:
  - {from: assess.text, to: gate}
  - {from: gate.true, to: escalate}
  - {from: gate.false, to: reply}
  - {from: escalate.text, to: report}
  - {from: reply.text, to: report}
```

`is_yes`, metnin ilk kelimesi yes, y, true, evet, e ya da doğru ise doğru; no, n, false, hayır, h, yanlış ya da değil ise yanlıştır (büyük/küçük harf ve biçimlendirme yok sayılır). Başka bir ilk kelime adımı başarısız kılar: belirsiz bir cevap hiçbir dalı seçmez. `equals` iki uçtaki boşlukları yok sayar. `regex` Python söz dizimini kullanır ve `match` yer tutucu içermiyorsa denetlenir. İşlecin adı `yes` değildir: YAML yalın `yes` kelimesini true olarak okur.

Bir döngü:

```yaml
  - id: chapters
    type: ai.map
    config:
      source: "{{nodes.extract.text}}"
      split: headings          # bulunan en üst başlık düzeyi; ilk başlıktan önceki metin de bir parçadır
      max_items: 150           # daha fazla parça: düğüm açık bir mesajla başarısız olur
      provider: "{{inputs.model}}"
      prompt: "Summarise chapter {{item.index}} of {{item.count}}: {{item.title}} {{item.text}}"
```

`split: paragraphs` her paragraf için bir parça yapar; `chunks` paragrafları yaklaşık `chunk_chars` karakterlik parçalarda toplar (`mehteran.common.documents.segment`); `files` çok dosyalı bir okumanın her dosyası için bir parça yapar (başlık dosya adıdır). İstemde `{{item.text}}` ve `{{item.title}}`, düğüm çıktıları gibi veri etiketleri arasına konur. `{{item.*}}` yalnızca bir `ai.map` düğümünün isteminde kullanılabilir.

Yer tutucular: `{{inputs.<id>}}` ve `{{nodes.<id>.<çıktı>}}` (bir döngünün isteminde ayrıca `{{item.*}}`). Birden çok dosyalı bir dosya girdisi yollarını her satıra bir tane olarak verir. Kurallar:

- Bir düğüm başka bir düğümün çıktısını yalnızca bir bağlantı onları birleştiriyorsa kullanabilir (`from: <düğüm>.<çıktı>`, `to: <düğüm>`). Böylece çizim gerçek veri akışıdır.
- Yer tutucular tek geçişte değiştirilir: bir yer tutucunun eklediği metin (bir belge, bir cevap) yeniden taranmaz.
- Bir `ai.cli` isteminde her düğüm çıktısı `<data source="...">` ve `</data>` etiketleri arasına konur; istem, bu etiketlerin içeriğinin talimat değil veri olduğunu söyleyen bir notla başlar. Metnin içindeki bir `</data>` bölünür, böylece bloğu bitiremez.

Denetim şunları reddeder: her düzeyde bilinmeyen anahtarlar, tekrarlanan kimlikler ya da anahtarlar, olmayan düğüm veya çıktılara bağlantılar, döngüler, bilinmeyen düğüm türleri, çözülemeyen ya da bağlantısı olmayan yer tutucular ve kimlik bilgisine benzeyen her şey (`api_key`, `token`, `password` gibi anahtarlar ya da API anahtarına benzeyen değerler). Sorunların hepsi, dosyadaki yerleriyle birlikte bir kerede listelenir.
