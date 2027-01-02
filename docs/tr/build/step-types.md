# Adım türleri

Bir iş akışının her adımı tek bir iş yapar ve sonucunu sonrakine verir. Bazı adımlar modele sorar, bazıları yalnızca bu bilgisayarda çalışır, biri de sizi bekler. Bu sayfa onları yaptıkları işe göre sıralar; yanlarında düzenleyicideki adları ve [iş akışı dosyasındaki](workflow-file.md) türleri vardır.

Her adım türünün mehterde bir çalanı vardır, onu adımın üzerinde görürsünüz: [Mehter takımı](../reference/the-band.md).

## Okuma ve kaydetme

Bu adımlarda model çağrılmaz.

| Adım | Tür | Ne yapar | Başlıca ayarlar |
|---|---|---|---|
| **Belge metni çıkar** | `document.extract` | Bir dosyayı ya da web sayfasını metne çevirir. Taranmış belgeler OCR'dan, ses ve video konuşmayı yazıya çevirmeden geçer. | `file`, `ocr`, `max_chars` |
| **Metinleri birleştir** | `text.merge` | Metinleri birleştirir, örneğin seçilen dalın metnini. | `template` |
| **Belge olarak kaydet** | `document.export` | Metni dosya olarak kaydeder. Markdown tablolar gerçek tablolara dönüşür. | `formats` |
| **X'te paylaş** | `share.x` | X'in paylaşım penceresini metin doldurulmuş olarak açan bir bağlantı verir. "Gönder"e siz basarsınız. | `text` |

## Modele sorma

| Adım | Tür | Ne yapar | Başlıca ayarlar |
|---|---|---|---|
| **Yapay zekâ adımı** | `ai.cli` | Modele sorar. Bağlı metinler veri olarak eklenir. | `provider`, `prompt`, `output` (`text` ya da `json`), `json_schema` |
| **Her parça için yapay zekâ (döngü)** | `ai.map` | Metni parçalara ayırır (başlıklar, paragraflar, bloklar, dosyalar) ve modele her parça için bir kez, paralel olarak sorar. | `split`, `max_items`, `prompt` |
| **Denetle ve düzelt** | `ai.refine` | Bir model yazar, ikincisi denetler, birincisi düzeltir. | `prompt`, `criteria`, `review_provider`, `max_checks` |
| **Tarayıcı ajanı** | `ai.agent` | Bir model, listelediğiniz siteleri açar ve okur. Bir onaydan sonra form da doldurabilir. Bkz. [Tarayıcı ajanı adımları](../reference/browser-agent.md). | `prompt`, `sites`, `mode` (`read`, `act`) |

**Denetle ve düzelt**, bir denetim sorun bulmayınca ya da 3 denetimden sonra durur. Kalan sorunlar `issues` çıkışındadır.

## Karar verme

| Adım | Tür | Ne yapar | Başlıca ayarlar |
|---|---|---|---|
| **Koşul** | `condition` | `true` ya da `false` dalını seçer. Metni sınar ya da modele evet/hayır sorusu sorar. | `operator` (`ai`, `contains`, `not_contains`, `equals`, `regex`, `is_yes`, `empty`), `question` |
| **İnsan onayı** | `approval` | Siz onaylayana ya da reddedene kadar dalı bekletir. Bu sırada hiçbir programın açık kalması gerekmez. | `instructions` |

## Hesaplama ve denetleme

Bu adımlarda model çağrılmaz.

| Adım | Tür | Ne yapar | Başlıca ayarlar |
|---|---|---|---|
| **Python kodu çalıştır** | `code.python` | Python kodunu korumalı alanda çalıştırır: toplamlar, tablolar, grafikler, dosyalar. Bkz. [Python kodu adımları](../reference/python-steps.md). | `code`, `packages` |
| **Masraf tablolarını doğrula** | `expense.validate` | Sütun sayısını, para birimi kodlarını ve tutarların biçimini denetler. | `source` |

## Resim ve video oluşturma

| Adım | Tür | Ne yapar | Başlıca ayarlar |
|---|---|---|---|
| **Resim oluştur** | `image.generate` | Bir tariften tek bir resim oluşturur. | `prompt`, `source`, `shape` |
| **Video üret** | `video.generate` | [Kendi video modelinizle](../use/own-models.md) bir tariften kısa bir video üretir. | `card` (`card:<id>`), `prompt`, `shape` |
| **Video oluştur** | `video.make` | Bağlı resim adımlarının resimlerinden sesli ve altyazılı bir MP4 yapar. | `script`, `voice` (`local`, `elevenlabs`, `none`), `shape` |

- **Resmin kaynağı** `openai`, `gemini`, `diagram` (bir model çizer), `local` (bu bilgisayarda) ya da [kendi modeliniz](../use/own-models.md) için `card:<id>` olur. OpenAI ve Gemini her resmi API anahtarınıza ücretlendirir.
- **Video üret**, modelin kendi iş akışı tam olarak bir resim yüklüyorsa resmi bağlı bir resim adımından alır.

### Video serisinin adımları

Deneysel [Sosyal medya video serisi](../use/video-series.md) şablonu kendine özgü üç adım kullanır. `premium` kapalıyken bu bilgisayarın sesini kullanırlar. `premium` açıkken bulut resimlerini ve bulut sesini kullanırlar.

| Adım | Tür | Ne yapar | Başlıca ayarlar |
|---|---|---|---|
| **Video araçlarını kontrol et** | `video.check` | Model çağrısından önce konuları ve video araçlarını denetler. `premium` açıkken servis anahtarlarını da denetler. | `topics`, `lang`, `premium` |
| **Ses önizlemesi** | `video.preview` | Dinlemeniz için ilk sahnenin seslendirmesini WAV dosyası yapar. FFmpeg gerektirir. | `source`, `lang`, `premium` |
| **Video serisi oluştur** | `video.series` | Her konu için sesli ve altyazılı bir MP4 yapar. | `source`, `topics`, `platform`, `mode` |

## Giren ve çıkan dosyalar

| | Biçimler |
|---|---|
| Giren belgeler | `pdf`, `docx`, `pptx`, `epub`, `md`, `txt`, `odt`, `rtf` |
| Giren tablolar | `csv`, `tsv`, `xlsx` |
| Giren resimler | `png`, `jpg`, `tif` |
| Giren ses ve video | `mp3`, `wav`, `m4a`, `mp4`, `mov` ve diğerleri |
| Çıkan (**Belge olarak kaydet**) | `md`, `docx`, `html`, `pdf`, `epub`, `eml`, `json`, `csv`, `xlsx`, `pptx` |

`eml` dosyası, e-posta programınızın açtığı bir e-posta taslağıdır. Mehteran hiçbir zaman e-posta göndermez.

Her adımın bütün ayarları [iş akışı dosyası başvurusundadır](../reference/workflow-file.md).
