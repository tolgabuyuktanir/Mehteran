# Hazır şablonlar

Şablon, çalıştırılmaya hazır bir iş akışıdır. Mehteran'da 10 kategoride 78 şablon vardır. Bu sayfa onları listeler; bir iş akışını nasıl değiştireceğinizi, paylaşacağınızı ve içe aktaracağınızı anlatır.

**Mimarideki yeri:** Orkestrasyon; şablon bir dosyadır ve motor onu kendi iş akışlarınız gibi çalıştırır ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/templates/` (dosyalar), `mehteran/templates.py`, `mehteran/sharing.py`, `mehteran/urlfetch.py`. **Kullanımı:** [İş akışı çalıştırma](../use/run-a-workflow.md).

Uygulamada bir iş akışının sayfası ne yaptığını, girdilerini ve adımlarını gösterir.

## Gruplar

Dosyadaki `tier` alanı bir şablonu bir gruba koyar. Aşağıdaki tablolar grubu yazar.

| Grup | `tier` | Anlamı |
|---|---|---|
| **Buradan başlayın** | `core` | İlk seçim için uygun 20 şablon |
| **Deneysel** | `experimental` | Mehteran'ın dışındaki bir şeye bağlı 4 şablon. Kartında bir işaret, sayfasında bir uyarı görünür |
| Yok | Yazılmamış | Ötekilerin hepsi |

Bu dördü şu yüzden deneyseldir:

- `topic-video-series`, OpenAI ve ElevenLabs'in ücretli API anahtarlarını ister.
- `listing-search` ve `stay-search`, değişen web sitelerinde bir [tarayıcı ajanı](browser-agent.md) kullanır.
- `research-to-x-post`, X'te paylaşır.

## Liste

Sınav şablonlarının (SAT, AP, LGS, YKS) kendi kategorisi vardır. **Eğitim** genel çalışma ve öğretim içindir.

### Belgeler (`documents`)

| Kimlik | Ad | Grup |
|---|---|---|
| `ask-your-documents` | Belgelerinize soru sorun | Buradan başlayın |
| `document-comparison` | Belge karşılaştırma | Buradan başlayın |
| `document-consistency-check` | Belge içi tutarlılık denetimi |  |
| `document-explainer` | Belgeyi herkes için anlaşılır anlat | Buradan başlayın |
| `document-summary` | Belge özeti | Buradan başlayın |
| `meeting-minutes-actions` | Toplantı tutanağı ve aksiyonlar | Buradan başlayın |
| `pdf-to-slide-outline` | Uzun belgeden sunum taslağı | Buradan başlayın |
| `recording-to-notes` | Toplantı / ders kaydından not | Buradan başlayın |
| `requirements-review` | Gereksinim belgesi incelemesi |  |

### Yazı (`writing`)

| Kimlik | Ad | Grup |
|---|---|---|
| `cv-and-cover-letter` | Özgeçmiş ve ön yazı (ilana göre) | Buradan başlayın |
| `cv-job-fit` | Özgeçmiş ve iş ilanı uyumu |  |
| `document-translation-glossary` | Belge çevirisi (sözlük ve tutarlılık denetimiyle) |  |
| `email-reply-draft` | E-posta yanıt taslağı | Buradan başlayın |
| `official-letter-writer` | Dilekçe ve resmî mektup yazıcı | Buradan başlayın |
| `plain-language-rewrite` | Sade dille yazım | Buradan başlayın |
| `product-description-seo` | Ürün açıklaması ve SEO metni |  |
| `social-media-posts` | Makale ya da rapordan sosyal medya paylaşımları | Buradan başlayın |
| `style-guide-review` | Yazım kılavuzuna göre editoryal değerlendirme |  |
| `tone-audience-adaptation` | Ton ve okura uyarlama |  |
| `translation-quality-review` | Çeviri kalite değerlendirmesi |  |
| `writing-polish` | Metin düzeltme ve özet iyileştirme | Buradan başlayın |

### İş (`business`)

| Kimlik | Ad | Grup |
|---|---|---|
| `business-plan-critique` | İş planı ve sunum eleştirisi |  |
| `customer-feedback-insights` | Müşteri yorumlarından içgörü | Buradan başlayın |
| `expense-anomaly-review` | Fatura ve harcama tutarsızlık notları |  |
| `financial-period-comparison` | İki dönemin finansal karşılaştırması |  |
| `financial-report-analysis` | Finansal rapor analizi |  |
| `job-posting-writer` | İş ilanı yazıcı |  |
| `proposal-from-brief` | Müşteri brifinden teklif | Buradan başlayın |
| `receipts-to-expense-table` | Fiş ve faturalardan gider tablosu | Buradan başlayın |
| `request-triage` | Talep ve şikâyet önceliklendirme |  |
| `review-reply-drafts` | Müşteri yorumlarına yanıt |  |
| `rfp-compliance-matrix` | İhale şartnamesi uyum matrisi |  |
| `weekly-report-from-notes` | Notlardan haftalık rapor |  |

### Eğitim (`education`)

| Kimlik | Ad | Grup |
|---|---|---|
| `answer-key-verification` | Cevap anahtarı doğrulama |  |
| `differentiated-worksheet` | Üç düzeyli çalışma kâğıdı |  |
| `essay-rubric-grader` | Essay / kompozisyon değerlendirme (rubrikle) |  |
| `exam-from-lecture-notes` | Ders notundan A/B sınav |  |
| `flashcards` | Ezber kartları (Anki) | Buradan başlayın |
| `lesson-plan` | Ders planı |  |
| `mistake-explainer` | Yanlış yapılan soruların açıklaması |  |
| `parent-letter` | Veli mektubu |  |
| `question-variants-from-references` | Referans sorulardan yeni soru varyantları |  |
| `report-card-comments` | Karne yorumları |  |
| `scenario-generator` | Senaryo, vaka ve problem üretici |  |
| `study-guide-questions` | Ders notu ve sınav soruları |  |
| `topic-video-series` | Sosyal medya video serisi | Deneysel |
| `weekly-study-plan` | Haftalık çalışma planı |  |

### Sınavlar (`exams`)

| Kimlik | Ad | Grup |
|---|---|---|
| `ap-frq-grader` | AP FRQ değerlendirme (çift puanlama) |  |
| `ap-question-generator` | AP soru üretici (çoktan seçmeli ve serbest cevaplı) |  |
| `exam-practice-set` | Sınav alıştırma seti (SAT, LGS, YKS) |  |
| `sat-math-solver` | SAT Matematik: soru çözümü ve çift kontrol |  |
| `sat-practice-scoring` | SAT deneme sonucu: puanlama ve çalışma planı |  |

### Araştırma (`research`)

| Kimlik | Ad | Grup |
|---|---|---|
| `academic-paper-review` | Akademik makale değerlendirmesi |  |
| `grant-proposal-review` | Proje önerisi değerlendirmesi |  |
| `literature-synthesis` | Literatür sentezi |  |
| `research-question-critique` | Araştırma sorusu ve hipotez eleştirisi |  |
| `reviewer-response-letter` | Hakemlere cevap mektubu |  |
| `thesis-chapter-feedback` | Tez bölümü geri bildirimi |  |

### İnternetten araştırma (`web`)

| Kimlik | Ad | Grup |
|---|---|---|
| `ai-news-bulletin` | Yapay zekâ haber bülteni |  |
| `economy-news-bulletin` | Ekonomi haber bülteni |  |
| `listing-search` | Ev ya da araba ilanı bul | Deneysel |
| `research-to-x-post` | Araştır ve X paylaşımı hazırla | Deneysel |
| `stay-search` | Konaklama bul (otel) | Deneysel |

### Veri (`data`)

| Kimlik | Ad | Grup |
|---|---|---|
| `data-analysis-plan` | Veri analizi planı ve yorum |  |
| `dataset-documentation-review` | Veri seti belgelendirme incelemesi |  |
| `spreadsheet-analysis` | Tablo (CSV / Excel) analizi | Buradan başlayın |
| `sql-query-writer` | Sorudan SQL sorgusu |  |
| `survey-response-themes` | Anket açık uçlu yanıt temaları |  |

### Hukuk (`legal`)

| Kimlik | Ad | Grup |
|---|---|---|
| `contract-risk-review` | Sözleşme risk incelemesi | Buradan başlayın |
| `nda-review` | Gizlilik sözleşmesi (NDA) kontrolü |  |
| `regulatory-compliance-checklist` | Mevzuata uyum kontrol listesi |  |

### Yazılım (`developers`)

| Kimlik | Ad | Grup |
|---|---|---|
| `bug-report-triage` | Hata bildirimi sınıflandırma |  |
| `changelog-from-commits` | Commit'lerden değişiklik günlüğü |  |
| `code-review` | Kod incelemesi | Buradan başlayın |
| `log-or-stacktrace-explainer` | Günlük ve hata izi açıklayıcı |  |
| `pr-description` | Pull request açıklaması |  |
| `readme-from-code` | Koddan README |  |
| `test-cases-from-code` | Koddan test senaryoları |  |

## Eski kimlikler

Bazı eski şablonlar başkalarıyla birleştirildi. Kimlikleri çalıştırmalarda, favorilerde ve `mehter run` ile çalışmaya devam eder.

| Eski kimlik | Şimdiki şablon |
|---|---|
| `ap-mcq-from-notes`, `ap-frq-generator` | `ap-question-generator` |
| `multi-document-comparison` | `document-comparison` |
| `chapter-summaries`, `multi-length-summary` | `document-summary` |
| `client-follow-up-email` | `email-reply-draft` |
| `sat-math-practice-set`, `sat-reading-writing-practice`, `lgs-yks-practice` | `exam-practice-set` |
| `terms-plain-language` | `plain-language-rewrite` |
| `policy-gap-analysis` | `regulatory-compliance-checklist` |
| `proofreading-change-list`, `abstract-title-improvement` | `writing-polish` |

## Bir şablonu değiştirme

Hazır bir şablonu kimse değiştiremez. **Özelleştir**, veri klasöründeki `templates/<kimlik>.yaml` dosyasında kendi kopyanızı oluşturur. Mehteran'ın bir güncellemesi hazır şablonların yeni sürümlerini getirir, kopyanıza hiç dokunmaz.

Kopyadaki `based_on: builtin:<kimlik>@<sürüm>` alanı nereden geldiğini söyler. Adımları değiştirmek için [Uygulamada iş akışı kurma](building-workflows.md) sayfasına bakın.

## Bir iş akışını paylaşma

Bir iş akışının sayfasındaki **⋯** → **Paylaş**, `<kimlik>.mehteran.yaml` dosyasını indirir. Adınızı `author` olarak, en çok 80 karakterle ekleyebilirsiniz. Hazır bir şablonun dosyası `based_on` alanını da alır.

İş akışı dosyasında parola ve anahtar bulunmaz. Mehteran dosyayı hiçbir yere göndermez; başkalarına siz verirsiniz.

## Bir iş akışını içe aktarma

**İş akışları** sekmesinde **İçe aktar**'ı açın. Üç yol vardır:

- Bir dosya seçin ya da kütüphaneye bir `.yaml` dosyası bırakın.
- YAML metnini yapıştırın.
- **Bir web adresinden** alanına bir bağlantı yapıştırıp **Getir**'i seçin.

### Önizleme

Her içe aktarma önce bir önizleme gösterir. Siz **Akışlarıma ekle**'yi seçmeden hiçbir şey eklenmez ve çalışmaz. Önizlemede şunlar vardır:

- adımlar, istemleri ve girdiler
- gereken modeller, yerel araçlar, bağlantılar ve beceriler; ayrıca eksik olan kendi modelleriniz
- web sayfası okuyup okumadığı
- denetimin bulduğu sorunlar

Kimlik doluysa Mehteran başka bir kimlik önerir. İçe aktarma, bu kimlik için [bağlantılara](step-connections.md) daha önce verilmiş izni de unutur; ilk başlatma yeniden sorar.

### Bir web adresinden

Mehteran dosyayı doğrudan verdiğiniz adresten indirir.

| Kural | Değer |
|---|---|
| Adres | Yalnızca `https://`; bir yönlendirmeden sonra da |
| Reddedilen adresler | Bu bilgisayar ve yerel ağ; bir iş akışının [adres girdilerinde](workflow-file.md) olduğu gibi |
| Boyut | En çok 256 KB |
| İçerik türleri | `text/plain`, `text/yaml`, `application/yaml`, `application/x-yaml`, `application/octet-stream` |
| Reddedilen içerik | HTML sayfaları, ikili dosyalar ve UTF-8 olmayan metinler |

Mehteran iki tür paylaşım bağlantısını dosyanın kendi adresine çevirir:

| Bağlantı | Okuduğu adres |
|---|---|
| `github.com/<sahip>/<depo>/blob/<dal>/<yol>` | `raw.githubusercontent.com/<sahip>/<depo>/<dal>/<yol>` |
| `gist.github.com/<kullanıcı>/<kimlik>` | `gist.githubusercontent.com/<kullanıcı>/<kimlik>/raw` |

Birden çok dosyadan birini gösteren `#file-…` parçalı Gist bağlantısını reddeder. O dosyanın Raw bağlantısını kullanın.

## Yollar

| Yol | Ne yapar |
|---|---|
| `GET /api/templates/<kaynak>/<kimlik>/share?author=<ad>` | Paylaşılacak dosyayı verir |
| `POST /api/templates/fetch {url}` | Bir dosyayı indirir ve `{yaml}` verir; hiçbir şey eklemez |
| `POST /api/templates/preview {yaml}` | Önizlemeyi hazırlar |
| `POST /api/templates/import {yaml, id}` | İş akışını ekler |

## Ayrıca bakın

- [Uygulamada iş akışı kurma](building-workflows.md)
- [İş akışı dosyası başvurusu](workflow-file.md)
- [Yapay zekâ adımlarında bağlantılar ve beceriler](step-connections.md)
