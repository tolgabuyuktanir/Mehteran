# İş akışı dosyası başvurusu

Bir iş akışı tek bir YAML dosyasıdır: çalıştırma formunun alanları, adımlar ve aralarındaki bağlantılar. Bu sayfa dosyada bulunabilecek bütün alanları listeler.

**Mimarideki yeri:** Orkestrasyon; bir adımın her model çağrısı bir İstek olur ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/schema.py` (denetim), `mehteran/nodes.py` (adım türleri), `mehteran/placeholders.py`. **Kullanımı:** [İş akışı dosyası](../build/workflow-file.md).

Dosya, neyin hangi sırayla yapılacağını söyler. Mehteran her adım için bir aracı ya da modeli başlatır, sonuçları sonraki adıma iletir ve saklar. Dosyada anahtar ya da parola bulunmaz.

## Eksiksiz bir örnek

```yaml
schema_version: 1
id: my-review
name: {tr: İnceleme, en: Review}
description: Bir makaleyi inceler ve incelemeyi kaydeder.
version: "1.0"
category: research
inputs:
  - {id: paper, type: file, label: {tr: Makale, en: Paper}, formats: [pdf, docx, epub, md, txt]}
  - {id: language, type: language}
  - {id: model, type: provider, default: auto}
  - {id: note, type: text, multiline: true, required: false, default: ""}
nodes:
  - id: extract
    type: document.extract
    config: {file: "{{inputs.paper}}"}
  - id: review
    type: ai.cli
    retries: 2
    timeout: 900
    config:
      provider: "{{inputs.model}}"
      prompt: |
        Bu makaleyi incele. {{inputs.language}} dilinde yaz.
        Okurun notu: {{inputs.note}}
        {{nodes.extract.text}}
  - id: save
    type: document.export
    config: {source: "{{nodes.review.text}}", title: İnceleme, lang: "{{inputs.language}}", formats: [md, docx, html]}
connections:
  - {from: extract.text, to: review}
  - {from: review.text, to: save}
outputs:
  - {id: report, from: save.docx, label: Rapor}
layout:
  extract: {x: 0, y: 0}
  review: {x: 324, y: 0}
  save: {x: 648, y: 0}
```

Bir dosyayı `./mehter validate my-review.yaml` ile denetleyebilirsiniz.

## Üst düzey alanlar

| Alan | Değerler | Gerekli mi? | Anlamı |
|---|---|---|---|
| `schema_version` | `1` | evet | Bu biçimin sürümü |
| `id` | bir kimlik | evet | Dosyanın kitaplığınızdaki adı. Bkz. [Kimlikler ve metinler](#kimlikler-ve-metinler) |
| `name` | bir metin ya da `{tr, en}` | evet | Kitaplıkta görünen ad |
| `description` | bir metin ya da `{tr, en}` | hayır | İş akışının ne yaptığı |
| `version`, `category` | en çok 80 karakter | hayır | Sizin sürüm numaranız; kitaplıktaki grup |
| `tier` | `core`, `experimental` | hayır | `core`: "Buradan başlayın" grubu. `experimental`: bir işaret ve bir uyarı |
| `privacy` | `local` | hayır | Çalıştırmanın bütün model çağrıları bu bilgisayarda kalır |
| `based_on`, `author` | en çok 80 karakter | hayır | Hangi şablondan yapıldığı; kimin paylaştığı. İkisini de "Paylaş" yazar |
| `inputs` | bir liste | hayır | Çalıştırma formunun alanları |
| `nodes` | bir liste | evet | Adımlar |
| `connections` | bir liste | hayır | Hangi sonucun hangi adıma gittiği |
| `outputs` | bir liste | hayır | Çalıştırma sayfasının adıyla gösterdiği sonuçlar |
| `layout` | bir eşleme | hayır | Düzenleyicinin her adımı nereye çizdiği |

### Kimlikler ve metinler

- **Kimlikler** küçük harfle başlar. Ardından küçük harf, rakam, `-` ve `_` gelebilir; en çok 64 karakterdir. Türkçe harfler kullanılamaz.
- **İnsanların okuduğu metinler** (`name`, `description`, `label`) tek bir metin ya da `{tr: Makale, en: Paper}` gibi bir eşlemedir; her dil için en çok 2.000 karakter. Başka bir arayüz dili İngilizce metni gösterir.

### outputs

Her kayıtta `id`, `from` (`<adım>.<çıktı>`) ve isteğe bağlı bir `label` bulunur. `outputs` yoksa çalıştırma sayfası adımların kaydettiği dosyaları gösterir. Bir `video.make` adımının videosunu her durumda gösterir.

### layout

`layout` alanını görsel düzenleyici yazar; motor onu yok sayar. Her kayıt bir adımın kimliğidir ve yalnızca `x` ile `y` içerir: −100000 ile 100000 arasında tam sayılar (tuval pikseli). `layout` yoksa düzenleyici kutuları akış sırasına göre yerleştirir; tek satır okunamayacak kadar küçülecekse birkaç satır kullanır.

## Girdiler

Her girdi, çalıştırma formunun bir alanıdır.

| Alan | Değerler | Varsayılan | Hangi tür | Anlamı |
|---|---|---|---|---|
| `id` | bir kimlik | gerekli | hepsi | `{{inputs.<id>}}` içindeki ad |
| `type` | aşağıya bakın | gerekli | hepsi | Alanın türü |
| `label`, `description` | bir metin ya da `{tr, en}` | yok | hepsi | Alanın metinleri |
| `required` | `true`, `false` | `true` | hepsi | Çalıştırma onsuz başlayabilir mi? `false` ise çalıştırma formu alanı "İsteğe bağlı" altında gösterir; metinlerinin bunu söylemesi gerekmez |
| `default` | türe bağlı | yok | `file` dışında hepsi | Başlangıçtaki değer |
| `formats` | dosya türlerinin listesi | hepsi | `file` | Alanın kabul ettiği dosyalar |
| `multiple` | `true`, `false` | `false` | `file`, `url` | Birden çok dosya ya da adres |
| `options` | metinlerin ya da `{value, label}` kayıtlarının listesi | gerekli | `choice` | Seçenekler, her biri en çok 200 karakter |
| `multiline` | `true`, `false` | `false` | `text` | Büyük bir metin kutusu |

### Girdi türleri

| Tür | Kişinin verdiği | `default` |
|---|---|---|
| `file` | Bir dosya ya da `multiple: true` ile 1–20 dosya, toplam 500 MB | yazılamaz |
| `text` | En çok 200.000 karakterlik bir metin | bir metin ya da `{tr, en}` eşlemesi |
| `choice` | `options` içinden biri | değerlerden biri |
| `provider` | Bir model, bkz. [Hangi model?](#hangi-model) | bir modelin adı |
| `language` | Bir dil, bkz. [çıktı dili](#çıktı-dili-şablon-yazarları-için) | bir dil kodu |
| `url` | Bir web adresi ya da `multiple: true` ile her satıra bir tane, en çok 30 adres | bir adres ya da birkaç satır |

- `{tr: "genel okur", en: "the general reader"}` gibi eşleme olan bir `text` varsayılanı arayüz dilini izler. O dil yoksa İngilizce metin, o da yoksa var olan metin kullanılır.
- `multiple: true` olan bir `url` girdisi boş satırları ve `#` ile başlayan satırları atlar.

### Dosya türleri

| `formats` | `document.extract` nasıl okur? |
|---|---|
| `pdf`, `docx`, `epub`, `md`, `txt` | Metni alır. Taranmış PDF metin tanımadan (OCR) geçer |
| `pptx` | Her slaytın metnini, tablolarını ve konuşmacı notlarını alır |
| `csv`, `tsv`, `xlsx` | Markdown tablolarına çevirir |
| `png`, `jpg`, `jpeg`, `tif`, `tiff` | Tesseract ile metin tanır |
| `odt`, `rtf` | Pandoc ile okur |
| `mp3`, `wav`, `m4a`, `ogg`, `opus`, `flac`, `aac`, `mp4`, `webm`, `mov`, `mkv` | Konuşmayı whisper.cpp ile metne çevirir |

OCR, Pandoc ve konuşmayı metne çevirme, Kurulum'dan kurduğunuz [yerel araçlardır](local-tools.md).

## Çıktı dili (şablon yazarları için)

Bir iş akışının yazacağı dil için `language` türünde, kimliği `language` olan bir girdi kullanın:

```yaml
inputs:
  - {id: language, type: language, label: {tr: Rapor dili, en: Report language}}
```

- **Çalıştırma formu** bütün dilleri bayraklarıyla gösterir ve arayüz diliyle açılır. `default` yazmayın: `default: en` ile bir Türk kullanıcı, değiştirmedikçe İngilizce belge alır.
- **Değeri** dil kodudur (`tr`, `en`, `ar`, `uz`). Kaydetme adımına `lang: "{{inputs.language}}"` olarak verin.
- **Talimata dil cümlesi yazmak gerekmez.** Talimat `{{inputs.language}}` kullanmıyorsa Mehteran `Write the answer in <dil>.` satırını ekler.
- **Kodu kullanan bir talimatın** sonuna kodun anlamı eklenir, örneğin `The language code "sq" means Albanian.` Küçük bir model kodu bilmeyebilir.
- **Değer verilmezse** komut satırından ya da API'den başlatılan çalıştırma mesaj dilini kullanır (`--lang`, `X-Lang`).

Bu türde `options` kullanılamaz. Yalnızca bazı dilleri sunmak için kimliği `language`, seçenekleri dil kodu olan bir `choice` girdisi yazın: `options: [tr, en, ar]`. Form bunları bayraklarıyla gösterir; arayüz dili aralarındaysa onunla açılır.

## Her adımın alanları

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `id` | bir kimlik | gerekli | Bağlantılarda ve `{{nodes.<id>.<çıktı>}}` içinde geçen ad |
| `type` | bir [adım türü](#adım-türleri) | gerekli | Adımın ne yaptığı |
| `label` | bir metin ya da `{tr, en}` | kimlik | Adımın başlığı |
| `description` | bir metin ya da `{tr, en}` | yok | Adımın ne yaptığı, tek cümleyle. Motor onu yok sayar |
| `config` | bir eşleme | boş | Türün ayarları |
| `retries` | 0–10 | türe göre | Başarısızlıktan sonra kaç kez daha denenir |
| `timeout` | 1–86400 saniye | türe göre | Bir denemenin süre sınırı |
| `fallback_provider` | bir model | yok | Adımın modeli kullanım sınırına gelince ya da başarısız olunca işi sürdüren model |

- `approval` adımı `retries` ve `timeout` almaz: bir kişiyi bekler.
- `fallback_provider` yalnızca `provider` ayarı olan türlerde yazılabilir. Modeli `auto` olan bir adım önce sıranızdaki sonraki modelleri dener. Başarısızlıktan sonra öteki model tek bir deneme yapar; tarayıcı ajanı adımı başarısızlıktan sonra model değiştirmez.
- **Talimatlar** sekmesi ve düzenleyici `description` metnini talimatın üstünde gösterir. Talimat değişir ve onunla birlikte yeni bir açıklama yazılmazsa bu metin silinir.

### Hangi model?

`provider`, `review_provider`, `fallback_provider` ve bir `provider` girdisinin değeri modeli aynı biçimde adlandırır:

| Değer | Anlamı |
|---|---|
| `auto` | Sıranızda bu işi şimdi yapabilecek ilk model |
| `auto:strong`, `auto:fast` | Aynı sıra, her aracın güçlü ya da hızlı modeliyle |
| `auto:local` | Bu bilgisayardaki ilk model |
| `claude`, `codex`, `ollama` | Bir araç, her zamanki modeliyle |
| `claude/opus` | Bir araç ve bir model |
| `claude/opus@high` | Ayrıca bir düşünme düzeyi |
| `my-agent` | [Kendi ajanınız](../use/own-agents.md), kartının kimliğiyle; ardından model ya da düzey yazılmaz |
| `{{inputs.model}}` | Kişinin bir `provider` girdisinde seçtiği. Yanında başka bir şey bulunamaz |

Çalıştırma başlarken Çözümleyici `auto` yerine bir model koyar. Adıyla seçilen bir model hiçbir zaman sessizce değiştirilmez. Politikaya hem başlangıçta hem her çağrıdan hemen önce sorulur ([Yapay zekâ araçları](providers.md)).

## Adım türleri

"Deneme / süre" sütunu varsayılanları gösterir. "Çağrı süresi", [ayar dosyasındaki](data.md) `timeout` değeridir; değiştirmediyseniz 1200 saniyedir. Adımın bir `provider` ayarı varsa geçerlidir.

| Tür | Uygulamadaki adı | Çıktılar | Deneme / süre |
|---|---|---|---|
| `document.extract` | Belge metni çıkar | `text` | 0 / 3600 sn |
| `ai.cli` | Yapay zekâ adımı | `text` | 2 / çağrı süresi |
| `ai.map` | Her parça için yapay zekâ (döngü) | `text` | 2 / her çağrı için çağrı süresi |
| `ai.refine` | Denetle ve düzelt | `text`, `issues` | 2 / her çağrı için çağrı süresi |
| `ai.agent` | Tarayıcı ajanı | `text` | 0 / 1800 sn ya da daha uzunsa çağrı süresi |
| `condition` | Koşul | `true`, `false` | 0 / 60 sn, modelle: çağrı süresi |
| `approval` | İnsan onayı | `text`, `comment` | yok |
| `text.merge` | Metinleri birleştir | `text` | 0 / 60 sn |
| `document.export` | Belge olarak kaydet | her biçim için bir dosya | 0 / 300 sn |
| `code.python` | Python kodu çalıştır | `text`, `file`, `image` | 0 / 300 sn |
| `image.generate` | Resim oluştur | `image` | 1 / 600 sn, diyagram: çağrı süresi |
| `video.generate` | Video üret | `video` | 0 / 3600 sn |
| `video.make` | Video oluştur | `video`, `subtitles` | 0 / 1800 sn |
| `share.x` | X'te paylaş | `text`, `url` | 0 / 60 sn |
| `expense.validate` | Masraf tablolarını doğrula | `text` | 0 / 600 sn |
| `video.check` | Video araçlarını kontrol et | `text` | 0 / 600 sn |
| `video.preview` | Ses önizlemesi | `audio` | 0 / 600 sn |
| `video.series` | Video serisi oluştur | `zip` | 0 / 600 sn |

Aşağıdaki tablolarda "gerekli", alan yoksa denetimin adımı reddettiği anlamına gelir. Tablo aksini söylemedikçe, metin alan ayarlarda [yer tutucular](#yer-tutucular) kullanılabilir.

### document.extract

Bir dosyayı ya da web sayfasını metne çevirir. Model çağrılmaz.

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `file` | tek bir yer tutucu: bir `file` ya da `url` girdisi veya bir adımın dosya çıktısı | tek `file` ya da `url` girdisi | Ne okunacağı |
| `max_chars` | bir tam sayı | sınır yok | Her dosyayı bu kadar karakterden sonra keser |
| `max_age_days` | 1–3650 ya da bir yer tutucu | bütün öğeler | Akışlar: yalnızca son günlerin öğeleri |
| `ocr` | `auto`, `always`, `never` | `auto` | Metin tanıma; `auto`: yalnızca metin katmanı olmayan sayfalar |
| `ocr_languages` | `+` ile birleştirilmiş Tesseract kodları, örneğin `tur+eng` | kurulu olanlardan `tur+eng` | Sayfanın dilleri. Osmanlıca için `ara` ya da `fas` |
| `speech_model` | `auto`, `tiny`, `base`, `small`, `medium`, `large-v3-turbo-q5_0` | `auto` | Ses ve video için whisper.cpp modeli |
| `speech_language` | `auto`, `tr`, `en`, `ar`, `fa`, `ur`, `de`, `fr`, `es`, `it`, `ru`, `az`, `nl`, `pt`, `zh`, `ja` | `auto` | Konuşulan dil |

- Birden çok dosya ya da adreste her metin `<document name="<ad>" index="<n>">` ile `</document>` arasında durur. `split: files` ayarlı bir `ai.map` adımı onları yeniden ayırır.
- İsteğe bağlı bir girdi boş bırakıldıysa `text` boştur.

**Tablolar.** İlk satır başlıktır. CSV ayırıcısı virgül, noktalı virgül, sekme ya da dikey çizgi olabilir; Mehteran hangisi olduğunu bulur. Metin UTF-8 olarak, olmazsa Windows Türkçe (cp1254) olarak okunur. Bir `.xlsx` dosyasının görünen her sayfası `## <sayfa adı>` altında bir tablo olur; tarihler `2024-01-31` biçimine girer.

Şu sınırlardan biri metni keserse metindeki bir not bunu söyler: tablo başına 1.000 satır ve 40 sütun, hücre başına 300 karakter, 20 sayfa, dosya başına 500.000 karakter.

### Web sayfaları ve akışlar

`url` girdisi okuyan bir `document.extract` adımı sayfayı bu bilgisayardan indirir (`mehteran/urlfetch.py`).

| Kural | Değer |
|---|---|
| Adresler | `http` ve `https`, en çok 2.000 karakter, kullanıcı adı ve parola olmadan |
| Reddedilen sunucular | Bu bilgisayarın, yerel ağın, bağlantı-yerel, çoklu yayın ya da ayrılmış bir adresine çözülen her ad |
| Yönlendirme | En çok 3, her biri aynı biçimde denetlenir |
| Süre ve boyut | 10 saniye, 5 MB, vekil sunucu (proxy) yok |
| JavaScript | Çalıştırılmaz: metnini tarayıcıda kuran bir sayfa az metin verir ya da hiç vermez |

Bağlantı, denetlenen adrese kurulur. Bir HTML sayfasından başlık, ara başlıklar, paragraflar ve listeler alınır; betik, stil, gezinme ve formlar atılır. Düz metin olduğu gibi kalır. PDF, yüklenmiş bir PDF gibi okunur.

**Akışlar.** Bir RSS (0.9x, 1.0, 2.0) ya da Atom akışı, en yenisi önce olmak üzere en çok 50 öğelik bir liste olur: başlık, UTC olarak tarih, bağlantı ve en çok 600 karakterlik özet. `max_age_days` yazılıysa tarihi olmayan öğe tutulur. Öğelerden önceki bir satır kaç öğenin tutulduğunu söyler. DTD (`<!DOCTYPE>`, `<!ENTITY>`) içeren bir akış reddedilir.

**Birden çok adres.** Okunamayan adres kendi yerinde not edilir. Adım yalnızca hiçbir adres okunamazsa başarısız olur.

### ai.cli

Tek bir modele sorar. Talimat; bağlı metinler ve [belleğinizle](memory.md) birlikte seçtiğiniz araca gider.

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `provider` | bir [model](#hangi-model) | gerekli | Kimin cevap vereceği |
| `prompt` | bir metin | gerekli | Talimat |
| `output` | `text`, `json` | `text` | `json`: cevap JSON olmalıdır; `text` o zaman girintili JSON'dur |
| `json_schema` | metin olarak bir JSON Schema nesnesi, yer tutucusuz | yok | `json` ile: cevabın uyması gereken biçim |
| `must_match` | bir düzenli ifade (Python, büyük/küçük harf ayrımı yok) | yok | `text` ile: cevabın içermesi gereken |
| `connections` | en çok 10 kimlik | yok | [Modelin okuyabileceği servisler](step-connections.md) |
| `skills` | en çok 10 ad | yok | Modelin uyduğu [beceriler](step-connections.md) |

**JSON.** Mehteran şu anahtar kelimeleri denetler: `type`, `enum`, `const`, `required`, `properties`, `additionalProperties: false`, `items`, `minItems`, `maxItems`, `minLength`, `maxLength`, `minimum`, `maximum`. Kod bloğu içindeki JSON da kabul edilir. Bir Ollama modeli şemayı ayrıca cevap biçimi olarak alır.

**must_match.** Bir koşulun okuduğu satır için kullanın, örneğin `Uyuşmazlık: \d+`. Böylece hiçbir koşul, satır eksik diye bir dal seçmez.

İki denetimde de yanlış cevap, nedeniyle birlikte bir kez daha sorulur. İkinci yanlış cevap denemeyi başarısız kılar. Bu yüzden tahmin, her deneme için 2 çağrı sayar.

### ai.map

Bir döngü: metni parçalara böler ve modele her parça için bir kez sorar, aynı anda en çok 4 parça.

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `source` | bir metin | bağlı metinler | Bölünecek metin |
| `split` | `headings`, `paragraphs`, `chunks`, `files` | `chunks` | Nasıl bölüneceği |
| `chunk_chars` | 500–200000 | 12000 | `chunks` ile: bir parçanın uzunluğu |
| `max_items` | 1–200 | 50 | Daha çok parça çıkarsa adım başarısız olur |
| `provider` | bir model | gerekli | Kimin cevap vereceği |
| `prompt` | bir metin | gerekli | Her parça için talimat. [Parça yer tutucuları](#yer-tutucular) kullanılabilir |
| `heading` | `true`, `false` | `true` | Her cevabın üstüne `## <parçanın başlığı>` koyar |

- `headings`: metindeki en üst başlık düzeyinden böler. İlk başlıktan önceki metin de bir parçadır.
- `paragraphs`: her paragraf bir parçadır.
- `chunks`: bütün paragrafları yaklaşık `chunk_chars` karakterlik parçalarda toplar.
- `files`: birden çok dosya okuyan bir adımın her dosyası bir parçadır. Başlık, dosyanın adıdır.

`text` cevapları sırayla içerir. Biten parçalar saklanır; yeni bir deneme yalnızca ötekileri sorar.

```yaml
  - id: chapters
    type: ai.map
    config:
      source: "{{nodes.extract.text}}"
      split: headings
      max_items: 150
      provider: "{{inputs.model}}"
      prompt: "{{item.count}} bölümün {{item.index}}. bölümünü özetle: {{item.title}} {{item.text}}"
```

### ai.refine

Bir model metni yazar, ikincisi denetler, birincisi düzeltir.

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `provider` | bir model | gerekli | Yazar ve düzeltir |
| `prompt` | bir metin | gerekli | Talimat |
| `criteria` | bir metin | yok | Denetlenecek ek noktalar. Talimata ve kaynağa uygunluk her zaman denetlenir |
| `review_provider` | bir model | `provider` | Metni denetler |
| `max_checks` | 2, 3 | 3 | En çok kaç denetim yapılacağı |

Adım, bir denetim sorun bulmayınca ya da son denetimde biter. `issues`, son denetimin hâlâ bulduğu sorunları içerir; sorun yoksa boştur. Bkz. [Bir çalıştırma nasıl işler](how-a-run-works.md).

### ai.agent

Bir model Chrome'da siteleri açar ve okur ([Tarayıcı ajanı adımları](browser-agent.md)).

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `provider` | Claude Code ya da `auto` | gerekli | Tarayıcıyı kimin kullandığı |
| `prompt` | bir metin | gerekli | Görev |
| `sites` | her satıra bir alan adı | gerekli | Adımın açabileceği siteler. Başka bir site adımı durdurur |
| `mode` | `read`, `act` | `read` | `act` yazar ve gönderir de; öncesinde bir `approval` adımı olmalıdır |
| `headless` | `true`, `false` | `false` | Pencere göstermeden |

`text`, modelin raporudur. "Yalnızca bu bilgisayardaki modeller" seçili bir çalıştırma bu adımı reddeder.

### condition

Bir metni sınar ve iki daldan birini seçer.

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `value` | bir metin | bağlı metin | Sınanacak metin |
| `operator` | aşağıya bakın | `contains` | Sınama. Düzenleyicide eklenen yeni koşul `ai` ile başlar |
| `question`, `provider` | bir metin, bir model | `ai` için gerekli | Soru ve kimin cevaplayacağı |
| `match` | bir metin | gerekli; `ai`, `is_yes`, `empty` için değil | Neyle karşılaştırılacağı |
| `case_sensitive` | `true`, `false` | `false` | `A` ile `a` farklı mı? |
| `pass` | bir metin | `value` | Dalın taşıdığı metin |

| `operator` | Ne zaman `true`? |
|---|---|
| `ai` | model, metin hakkındaki soruya evet derse |
| `contains`, `not_contains` | metinde `match` varsa ya da yoksa |
| `equals` | uçlardaki boşluklar dışında ikisi aynıysa |
| `regex` | `match` düzenli ifadesi (Python) bulunursa |
| `is_yes` | metnin ilk kelimesi evet ise |
| `empty` | metinde boşluktan başka bir şey yoksa |

`ai` ve `is_yes` ilk kelimeye bakar ve biçimlendirmeyi yok sayar. Yes, y, true, evet, e ve doğru `true` demektir. No, n, false, hayır, h, yanlış ve değil `false` demektir. `ai` başka bir cevabı bir kez daha sorar; sonra adım başarısız olur. `is_yes` hemen başarısız olur: belirsiz bir cevap hiçbir dalı seçmez. Modelin cevabı adımın klasöründe kalır (`answer.md`).

İşlecin adı `is_yes`tir, çünkü YAML yalın bir `yes` kelimesini true olarak okur. Bağlantılar için [Dallar](#dallar) bölümüne bakın.

### approval

Bir kişi onaylayana ya da reddedene kadar dalını durdurur.

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `show` | bir metin | bağlı metinler | Kişinin gördüğü |
| `instructions` | bir metin ya da `{tr, en}`, yer tutucusuz | yok | Neyin kontrol edileceği |

`text` onaylanan metindir. `comment` kişinin yazdığıdır.

### text.merge

Metinleri model olmadan birleştirir. `template`, yer tutucuları olan bir metindir; yoksa bağlı metinler sırayla birleştirilir, birden çoksa her biri adımının başlığı altında durur. Bu adım [dalları da birleştirir](#dallar).

### document.export

Markdown metnini dosya olarak kaydeder. Bu adım da [dalları birleştirir](#dallar).

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `source` | Markdown metni | bağlı metinler ve resimler | Ne kaydedileceği |
| `title` | bir metin | adımın kimliği | Belgenin başlığı; e-postanın konusu |
| `lang` | bir dil kodu | `en` | Belgenin dili |
| `formats` | bir liste, aşağıya bakın | `[md]` | Her biri için bir dosya. Her biçim bir çıktıdır, örneğin `save.docx` |
| `filename` | bir kimlik | adımın kimliği | Uzantısı olmadan dosya adı |
| `converter` | `auto`, `builtin`, `pandoc` | `auto` | Word dosyasını kimin yazdığı. `auto`: kuruluysa ve metinde formül varsa Pandoc |

| Biçim | Ne elde edersiniz? |
|---|---|
| `md` | Markdown metni |
| `docx`, `html`, `pdf` | Markdown tabloları gerçek tablo olur. `pdf` Typst ister |
| `epub` | Bir e-kitap. Pandoc ister |
| `xlsx` | Her Markdown tablosu için, adını üstündeki başlıktan alan bir sayfa. Başlık satırı sabittir ve süzgeci vardır. Metnin dilinde yazılmış sayılar (Türkçede `1.234,56`) sayı olur |
| `pptx` | 16:9 bir sunum: bir kapak, sonra her başlık için ve her `---` ardından bir slayt. `> ` ile başlayan satırlar konuşmacı notu olur. Uzun metin küçük yazıyla ya da ikinci bir slaytta durur |
| `eml` | Göndereni ve alıcısı olmayan bir e-posta taslağı. E-posta programınız açar; Mehteran hiçbir zaman e-posta göndermez |
| `json` | Metindeki JSON ya da ilk tablo, nesne listesi olarak |
| `csv` | İlk tablo ya da liste olan bir JSON. Excel için işaretli UTF-8. Formül olarak çalışabilecek bir hücrenin başına `'` konur |

Bağlantılar HTML, PDF ve e-postada bağlantı olarak kalır; Word "metin (adres)" gösterir. Metinde JSON da tablo da yoksa `json`, `csv` ve `xlsx`, hiçbir şey yazılmadan adımı başarısız kılar.

### Belgede resim

Bir resim ya da Python adımını kaydetme adımına bağlayın. Resmi, bağlantısının listedeki yerine girer: bir metin, resim, ikinci bir metin. Adımın başlığı resim yazısı olur.

| Biçim | Resim |
|---|---|
| `docx`, `html` | Metnin içinde. HTML sayfası tek dosya olarak kalır |
| `pdf` | Numaralı bir şekil |
| `pptx` | Başlığının adını taşıyan, kendine ait bir slayt |
| `epub` ve Pandoc'un yazdığı `docx` | Metnin içinde |
| `md`, `eml` | Yalnızca resim yazısı, italik |

- Word ve PowerPoint bir SVG çizimini göstermek için Typst ister. Typst yoksa çizimin açıklamasını gösterirler.
- Yalnızca bağlı adımların dosyaları okunur. Başka bir dosya ya da adres içeren resim satırı metin olarak kalır (`mehteran/pictures.py`).
- Elle yazılmış bir `source`, resmi kendine ait bir satırla yerleştirir:

```markdown
![Resim yazısı]({{nodes.drawing.image}})
```

### code.python

Python kodunu model olmadan korumalı alanda çalıştırır ([Python kodu adımları](python-steps.md)).

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `code` | Python kodu, yer tutucusuz | gerekli | `text`, `texts`, `inputs` ve `files` adlarını bulur |
| `packages` | her satıra bir paket, en çok 30, yer tutucusuz | yok | Siz kabul ettikten sonra kurulur |

`text` kodun yazdırdığı, `image` kaydettiği ilk PNG ya da JPEG, `file` öteki dosyadır; birden çok dosya tek bir `.zip` olarak gelir.

### image.generate

Bir tariften tek bir resim yapar.

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `source` | aşağıya bakın | `openai` | Kimin çizdiği |
| `prompt` | bir metin | gerekli | Tarif. Bağlı metinler arkasına eklenir |
| `shape` | `square` 1:1, `landscape` 3:2, `portrait` 2:3, `wide` 16:9, `tall` 9:16 | `square` | Biçim |
| `provider` | bir model | `diagram` için gerekli | Diyagramı kimin çizdiği |

| `source` | Kim çizer? | Bu bilgisayardan ne çıkar? |
|---|---|---|
| `openai` | GPT Image 2.6, her resim ücretli | Tarif, OpenAI'a |
| `gemini` | Nano Banana 3, her resim ücretli | Tarif, Google'a |
| `diagram` | Adımın modeli bir SVG çizimi yazar: bir model çağrısı | Tarif, o modele |
| `local` | stable-diffusion.cpp ile Z-Image Turbo, ücretsiz | Hiçbir şey |
| `card:<id>` | [Kendi modeliniz](../use/own-models.md) | Bkz. [Kendi parçalarınızın dosyaları](#kendi-parçalarınızın-dosyaları) |

- **Bulut servisleri** **Kurulum → Resim ve video servisleri** altında bir anahtar ya da başlatma ortamında `OPENAI_API_KEY` ve `GEMINI_API_KEY` ister. Yalnızca bu bilgisayardaki modelleri kabul eden bir çalıştırma onları reddeder.
- **`local`** Kurulum'daki "Bu bilgisayarda resim" aracını ya da `mehter install-local image` komutunu ister (yaklaşık 6,7 GB). Apple işlemcili bir Mac'te bir resim yaklaşık bir dakika sürer. Linux ve Windows işlemciyi kullanır ve çok daha yavaştır.
- **Bir diyagram** kaydedilmeden önce temizlenir: yalnızca şekiller, metin, renk geçişleri ve stiller kalır.

`image`, diyagramda `image.svg`, ötekilerde `image.png` gibi bir resim dosyasıdır.

### video.generate

[Kendi video modelinizle](../use/own-models.md) kısa bir video yapar.

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `card` | `card:<id>` | gerekli | Eklediğiniz model |
| `prompt` | bir metin | gerekli | Tarif. Bağlı metinler arkasına eklenir |
| `shape` | `wide` 16:9, `tall` 9:16, `square` 1:1 | `wide` | Biçim |

`video` bir `.mp4`, `.webm` ya da `.mov` dosyasıdır. Çalıştırma sayfası ilk ikisini oynatır.

Modelin iş akışı tam olarak bir resim yüklüyorsa tam olarak bir resim adımı bağlayın: başlangıç resmini o verir. Öteki iş akışları kendi dosyalarında adı geçen resimleri kullanır.

### video.make

Bağlı adımların resimlerinden ve bir anlatımdan tek bir MP4 yapar (`mehteran/movie.py`).

| Alan | Değerler | Varsayılan | Anlamı |
|---|---|---|---|
| `script` | bir metin | bağlı metinler | Anlatım |
| `voice` | `local`, `elevenlabs`, `none` | `local` | Bu bilgisayarın sesi (macOS `say` ya da eSpeak NG), bulut servisi ya da sessiz |
| `shape` | `wide` 1280×720, `tall` 720×1280, `square` 1080×1080 | `wide` | Boyut |
| `lang` | bir dil kodu | `language` girdisi, yoksa arayüz dili | Anlatımın dili |
| `subtitles` | `true`, `false` | `true` | Altyazıyı videoya yazar. `video.srt` her durumda yazılır; çalıştırma sayfasının oynatıcısı için `video.vtt` de yazılır |

1. Her resim, bağlantıların sırasıyla bir sahnedir. Paragraflar sahnelere sırayla dağılır. Resim yoksa her paragraf koyu bir zemin üzerinde bir sahnedir.
2. Bir başlık kendinden sonraki paragrafa aittir. Ayırma çizgisi (`---`) okunmaz.
3. Biçimi videonunkine yakın bir resim kareyi doldurur. Ötekiler bütün olarak gösterilir.
4. Kareleri Typst çizer, ses her sahneyi okur, MP4'ü FFmpeg yazar. `none` ile bir sahne, metninin okunması kadar sürer.

Sınırlar 40 sahne, 20.000 karakter ve bir sahnede 2.500 karakterdir; bir altyazı en çok 84 karakterdir. Typst ve FFmpeg kurulu olmalıdır; FFmpeg'i Kurulum'daki "Konuşmayı metne çevirme" getirir.

`elevenlabs` anlatımı ElevenLabs'e gönderir, anahtarını (`ELEVENLABS_API_KEY`) ister ve yalnızca yerel modellere izin verildiğinde reddedilir. Yeni bir deneme, daha önce seslendirilmiş sahneler için yeniden ödeme yapmaz.

### share.x

`text` paylaşım metnidir (boşsa bağlı metin), en çok 4.000 karakter. `url`, X'in paylaşım penceresini metin doldurulmuş olarak açar. "Gönder"e siz basarsınız; Mehteran hiçbir şey göndermez.

### Tek bir şablona ait adımlar

Bu adımların her biri tek bir şablon için yapıldı. Başka iş akışlarında da çalışırlar, ama tam olarak aşağıdaki biçimi beklerler.

| Tür | Alanlar (`premium` dışında hepsi gerekli) | Ne yapar? |
|---|---|---|
| `expense.validate` | `source` | Metindeki tabloları denetler: 9 sütun, en az bir satır, 4. sütunda para birimi kodu ya da `?`, 5–7. sütunlarda düz tutar ya da `?`. Metni aynen iletir |
| `video.check` | `topics` (1–8 satır), `lang`, `premium` | Model çağrılmadan önce konuları, FFmpeg'i, ffprobe'u, Pango'yu ve sesi denetler. Konuları iletir |
| `video.preview` | `source` (JSON olarak sahne planı), `lang`, `premium` | İlk sahneyi `preview.wav` dosyasına seslendirir. FFmpeg ister |
| `video.series` | `source`, `topics`, `lang`, `platform`, `mode`, `premium` | Her konu için bir MP4 yapar ve `videos.zip` içine koyar |

- `premium` (varsayılan `false`) sizin anahtarlarınızla resimler için OpenAI'ı, ses için ElevenLabs'i kullanır. Kapalıyken ses bu bilgisayarındır.
- `platform`: `instagram`, `youtube`, `tiktok` ya da `whatsapp`. `mode`: `short` (yaklaşık 20 saniye) ya da `standard` (yaklaşık 40 saniye).
- `expense.validate`, `receipts-to-expense-table` şablonuna; video adımları [Sosyal medya video serisi](../use/video-series.md) şablonuna aittir.

## Yer tutucular

| Yer tutucu | Değeri | Nerede? |
|---|---|---|
| `{{inputs.<id>}}` | Bir girdinin değeri. Dosya girdisi yolunu verir; birden çok dosyada her satırda bir yol vardır | Metin alan ayarlar |
| `{{nodes.<id>.<çıktı>}}` | Bir adımın çıktısı; dosyaysa yolu | Aynı yerler, iki adımı bir bağlantı birleştiriyorsa |
| `{{item.text}}`, `{{item.title}}` | Parçanın metni ve başlığı | `ai.map` adımının `prompt` ayarı |
| `{{item.index}}`, `{{item.count}}` | Parçanın numarası ve kaç parça olduğu | `ai.map` adımının `prompt` ayarı |

- **Tek geçiş.** Bir yer tutucunun eklediği metinde yeniden yer tutucu aranmaz. Böylece bir belge, isteme başka değerler çekemez.
- **Veri, talimat değil.** Bir istemde adımların her çıktısı `<data source="...">` ile `</data>` arasında durur; `{{item.text}}` ve `{{item.title}}` de öyle. İstem, bu etiketlerin içeriğinin veri olduğunu söyleyen bir notla başlar. Metnin içindeki bir `</data>` bölünür.

## Bağlantılar

```yaml
connections:
  - {from: extract.text, to: review}   # tek bir çıktı
  - {from: extract, to: review}        # bütün adım: metni
```

- `from` `<adım>.<çıktı>` ya da `<adım>`, `to` bir adımdır. Bütün bir adımdan gelen bağlantı onun `text` çıktısını getirir; bir kaydetme adımına ya da `video.make` adımına resmini de getirir.
- Bir adım, kendisine bağlı bütün adımlar bitince başlar. Birbirine bağlı olmayan adımlar aynı anda çalışır.
- Bir adım başka bir adımın çıktısını yalnızca bir bağlantı onları birleştiriyorsa kullanabilir. Böylece çizim, verinin gerçek akışıdır.
- Listenin sırası önemlidir: metinler ve resimler bu sırayla gelir.
- Bağlantılar bir çember oluşturamaz. Döngü için `ai.map` kullanın.

### Yalnızca talimat verilen adımlar

Bir adım yalnızca bir talimat ve bir modelden oluşabilir. Ne üzerinde çalışacağını bağlantılar söyler.

```yaml
schema_version: 1
id: minimal
name: Özet
inputs:
  - {id: doc, type: file}
nodes:
  - {id: read, type: document.extract}
  - {id: summary, type: ai.cli, config: {provider: claude, prompt: "Bu belgeyi beş maddede özetle."}}
  - {id: urgent, type: condition, config: {operator: ai, provider: claude, question: "Acil bir şey istiyor mu?"}}
  - {id: alert, type: ai.cli, config: {provider: claude, prompt: "Yönetici için kısa bir uyarı yaz."}}
  - {id: save, type: document.export, config: {formats: [md, docx]}}
connections:
  - {from: read.text, to: summary}
  - {from: summary.text, to: urgent}
  - {from: urgent.true, to: alert}
  - {from: summary.text, to: save}
  - {from: alert.text, to: save}
```

| Adım | Verisini adlandırmadığında | Ne alır? |
|---|---|---|
| `ai.cli`, `ai.refine`, `ai.agent`, bir diyagram | Talimatta `{{nodes.*}}` ve dosya girdisi yok | Talimatın arkasında bağlı metinler, her biri adımının başlığı altında ve veri etiketleri arasında; ayrıca dil satırı |
| `ai.map` | `source` yok; `{{item.text}}` yok | Bölünecek metin olarak bağlı metinler; talimatın arkasında her parça ve dil satırı |
| `text.merge`, `document.export` | `template` yok, `source` yok | Sırayla bağlı metinler, birden çoksa her biri `## <başlık>` altında |
| `condition`, `approval`, `share.x` | `value` yok, `show` yok, `text` yok | Bağlı metin |
| `document.extract` | `file` yok | İş akışının tek dosya ya da adres girdisi |

Talimatta girdinin ne olduğunu, ne yapılacağını ve sonucun nasıl görüneceğini söyleyin. Eksik bir şey olduğunda ne yazılacağını da belirtin, örneğin: "Notlarda tarih yoksa 'Belirtilmemiş' yaz." Düzenleyicideki **Bu adımı dene**, modelin bundan ne çıkardığını gösterir.

### Dallar

Bir koşuldan çıkan bağlantı dalını yazmalıdır, `true` ya da `false`:

```yaml
nodes:
  - id: gate
    type: condition
    config: {value: "{{nodes.assess.text}}", operator: is_yes}
  - id: escalate
    type: ai.cli
    config: {provider: claude, prompt: "Üst birime ilet: {{nodes.gate.true}}"}
  - id: reply
    type: ai.cli
    config: {provider: claude, prompt: "Yanıtla: {{nodes.gate.false}}"}
  - id: report
    type: text.merge
    config: {template: "{{nodes.escalate.text}}{{nodes.reply.text}}"}
connections:
  - {from: assess.text, to: gate}
  - {from: gate.true, to: escalate}
  - {from: gate.false, to: reply}
  - {from: escalate.text, to: report}
  - {from: reply.text, to: report}
```

- Öteki daldaki adımlar atlanır. Bu, çalıştırmayı başarısız kılmaz.
- `text.merge` ve `document.export` dalları birleştirir: en az bir bağlantı seçilen daldan geliyorsa çalışırlar. Atlanan bir adımın çıktısı orada boştur.
- Öteki her adım yalnızca bütün bağlantıları seçildiyse çalışır.

## Denetim

Mehteran bir dosyayı bitmiş olarak kaydetmeden, içe aktarmadan ve çalıştırmadan önce denetler. Denetim bütün sorunları, dosyadaki yerleriyle birlikte bir kerede listeler. Şunları reddeder:

- herhangi bir düzeyde bilinmeyen alanlar, iki kez yazılmış bir alan ya da kimlik;
- bilinmeyen adım türleri ve bir alanın kabul etmediği değerler;
- talimatı ya da modeli olmayan bir yapay zekâ adımı, sorusu ya da modeli olmayan bir `ai` koşulu, dosyasını bilemeyen bir okuma adımı;
- olmayan bir adıma ya da çıktıya bağlantılar ve çemberler;
- hiçbir yere çıkmayan ya da bağlantısı olmayan bir adımı gösteren yer tutucular;
- `mode: act` olan ve öncesinde onay bulunmayan bir tarayıcı ajanı;
- yer tutucu içermediği hâlde okunamayan düzenli ifadeler ve JSON Schema metinleri;
- kimlik bilgisine benzeyen her şey: `api_key`, `token`, `password` gibi alanlar ve API anahtarına benzeyen değerler.

| Ne | En çok |
|---|---|
| Dosya | 1.000.000 karakter |
| `nodes` | 100 |
| `inputs`, `outputs` | her biri 30 |
| `connections` | 400 |
| `config` içinde bir metin | 200.000 karakter |

**Uyarılar** çalıştırmayı engellemez. Girdisi olmayan bir adımı, sonucunu kimsenin kullanmadığı bir adımı ve hiçbir şey kaydetmeyen bir iş akışını bildirirler. Düzenleyici sorunlu bir dosyayı taslak olarak saklayabilir; taslak çalışmaz.

## Kendi parçalarınızın dosyaları

Bir iş akışı kendi ajanlarınızı ve modellerinizi kartlarının kimliğiyle adlandırır. Onları sayfada eklersiniz; Mehteran `<veri>/configurations/cards/` içinde dosya olarak saklar. Kimlikte küçük harf, rakam ve `-` bulunur; en çok 40 karakterdir ve addan üretilir.

| Parça | İş akışında | Dosyalar |
|---|---|---|
| Bir ajan (`mehteran/agents.py`) | `provider: my-agent` | `<id>.json` |
| ComfyUI'da bir model (`mehteran/cards.py`, `mehteran/comfyui.py`) | `source: "card:<id>"`, `card: "card:<id>"` | `<id>.json` ve ComfyUI'ın **Export (API)** komutundan `<id>.workflow.json` |

```json
{"name": "Ajanım", "kind": "agent", "socket": "acp", "connect": {"command": ["opencode", "acp"]}}
```

```json
{"name": "Resimlerim", "provides": "image.generate", "socket": "comfyui",
 "connect": {"url": "http://127.0.0.1:8188", "inputs": {"prompt": [["6", "text"]], "seed": [["3", "seed"]]}}}
```

- `inputs`, ComfyUI iş akışının hangi girdilerinin `prompt`, `width`, `height`, `seed` ve videoda `picture` değerini aldığını söyler.
- Bilinmeyen bir alanı ya da yanlış bir değeri olan dosya listede bir ileti verir. Öteki parçalar çalışmaya devam eder.
- Kart, bir parçanın nerede çalıştığını ve ne kadar tuttuğunu söylemez. Bunu deneme bulur ve `<veri>/configurations/card-states.json` içinde saklar.

### Bir çalıştırma onlarla ne yapabilir?

- **Bir ajan** yalnızca denemesinden sonra çalışır. `auto` onu hiç seçmez; yalnızca bu bilgisayardaki modelleri kabul eden bir çalıştırma onu reddeder.
- **ComfyUI'ın kendisine ait olmayan bir düğümü olan model** "bilinmiyor" olarak kalır. Onu yalnızca adıyla seçen bir adım kullanabilir; yalnızca bu bilgisayardaki modelleri kabul eden bir çalıştırma kullanamaz.
- **Ücretli bir model ya da bilinmeyen düğümleri olan bir model**, bir adım onu kullanmadan önce Kurulum'da denenmelidir: kabulünüzü orada verirsiniz.
- **Zamanlanmış ya da toplu bir çalıştırma** yalnızca denenmiş bir modeli kullanır.
- **Denemeden sonra ComfyUI'da değişen bir düğüm**: adım hiçbir iş yapılmadan reddedilir ve model denenmemiş sayılır.
- **Burada olmayan bir parça** çalıştırma başlamadan önce (`POST /api/needs` yanıtında `cards`) ve içe aktarma önizlemesinde bildirilir.

ComfyUI sonucu kendi çıktı klasöründe, tarifiyle birlikte işi geçmişinde, başlangıç resmini de geçici klasöründe tutar.

## Ayrıca bakın

- [Uygulamada iş akışı kurma](building-workflows.md)
- [Bir çalıştırma nasıl işler](how-a-run-works.md)
- [Yapay zekâ adımlarında bağlantılar ve beceriler](step-connections.md)
- [Hazır şablonlar](templates.md)
