# Adım türleri

| Tür | Ne yapar | Başlıca ayarlar |
|---|---|---|
| `document.extract` | Bir dosyayı ya da web sayfasını metne çevirir. Taranmış belgeler OCR'dan, ses ve video konuşmayı yazıya çevirmeden geçer. | `file`, `ocr`, `max_chars` |
| `ai.cli` | Modele sorar. Bağlı metinler veri olarak eklenir. | `provider`, `prompt`, `output` (`text` ya da `json`), `json_schema` |
| `ai.map` | Döngü: metni parçalara ayırır (başlıklar, paragraflar, bloklar, dosyalar) ve modele her parça için paralel olarak bir kez sorar. | `split`, `max_items`, `prompt` |
| `ai.refine` | Denetle ve düzelt: bir model yazar, ikincisi denetler, birincisi düzeltir. Bir denetim sorun bulmayınca ya da 3 denetimden sonra durur; kalan sorunlar `issues` çıkışındadır. | `prompt`, `criteria`, `review_provider`, `max_checks` |
| `condition` | `true` ya da `false` dalını seçer. Modele evet/hayır sorusu sorabilir ya da metni sınayabilir. | `operator` (`ai`, `contains`, `equals`, `regex`, `is_yes`, `empty`…), `question` |
| `text.merge` | Metinleri birleştirir, örneğin seçilen dalın metnini. | `template` |
| `approval` | Bir kişi onaylayana ya da reddedene kadar dalı bekletir. Bu sırada hiçbir programın açık kalması gerekmez. | `instructions` |
| `document.export` | Metni dosya olarak kaydeder. Markdown tablolar gerçek tablolara dönüşür. | `formats`: `md`, `docx`, `html`, `pdf`, `epub`, `eml`, `json`, `csv`, `xlsx`, `pptx` |
| `code.python` | Python kodunu korumalı bir alanda çalıştırır: toplamlar, tablolar, grafikler, dosyalar. [Python kodu adımları](../reference/python-steps.md) sayfasına bakın. | `code`, `packages` |
| `ai.agent` | Tarayıcı ajanı: bir model, listelediğiniz siteleri açar ve okur. Bir onaydan sonra form da doldurabilir. [Tarayıcı ajanı adımları](../reference/browser-agent.md) sayfasına bakın. | `prompt`, `sites`, `mode` (`read`, `act`) |
| `share.x` | X'in paylaşım penceresini metin doldurulmuş olarak açan bir bağlantı verir. "Gönder"e siz basarsınız. | `text` |
| `image.generate` | Bir tariften tek bir resim oluşturur. | `prompt`, `source` (`openai`, `gemini`, `diagram`, `local` ya da [kendi modeliniz](../use/own-models.md) için `card:<id>`), `shape` |
| `video.generate` | [Kendi video modelinizle](../use/own-models.md) bir tariften kısa bir video üretir. Modelin iş akışı tam olarak bir resim yüklüyorsa, resmi bağlı bir resim adımı verir. | `card` (`card:<id>`), `prompt`, `shape` |
| `video.make` | Bağlı resim adımlarının resimlerinden sesli ve altyazılı bir MP4 yapar. | `script`, `voice` (`local`, `elevenlabs`, `none`), `shape` |
| `video.check` | Model çağrısından önce konuları ve video araçlarını kontrol eder. | `topics`, `lang`, `premium` |
| `video.preview` | İlk sahnenin seslendirmesini dinleme ve onay için WAV dosyasına kaydeder. | `source`, `lang`, `premium` |

Deneysel [Sosyal medya video serisi şablonu](../use/video-series.md) iki adımı da kullanır. `premium` açıkken `video.check` gerekli servis anahtarlarını da kontrol eder. `video.preview` FFmpeg gerektirir ve `premium` kapalıyken bilgisayarın sesini kullanır.

Bu adımların bütün ayarları [iş akışı dosyası başvurusundadır](../reference/workflow-file.md).

Girdi dosyaları `pdf`, `docx`, `pptx`, `epub`, `md`, `txt`, `csv`, `tsv`, `xlsx`, `odt`, `rtf`, görseller (`png`, `jpg`, `tif`) ve ses ya da video (`mp3`, `wav`, `m4a`, `mp4`, `mov` ve diğerleri) olabilir. `eml` çıktısı, e-posta programınızın açtığı bir e-posta taslağıdır; Mehteran hiçbir zaman e-posta göndermez.
