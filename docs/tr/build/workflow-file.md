# İş akışı dosyası

Her iş akışı tek bir YAML dosyasıdır. Görsel düzenleyici onu sizin için yazar, ama elle okunup yazılacak kadar kısadır. Dosya, tuval ve çalıştırma formu aynı iş akışının üç görünüşüdür.

## Bir örnek

Bu iş akışı bir makaleyi okur, modelden inceleme ister ve sonucu kaydeder:

```yaml
schema_version: 1
id: paper-review
name: {tr: Makale incelemesi, en: Paper review}
category: research
inputs:
  - {id: paper, type: file, formats: [pdf, docx, md]}
  - {id: language, type: language}          # çıktı dili, bayrak listesinden
  - {id: model, type: provider, default: auto}
nodes:
  - {id: read, type: document.extract}       # dosya adı yok: tek dosya girdisi
  - id: review
    type: ai.cli
    retries: 2
    config:
      provider: "{{inputs.model}}"
      prompt: Bu makaleyi incele. Güçlü yönlerini, zayıf yönlerini ve eksik kaynakları listele.
  - {id: save, type: document.export, config: {formats: [md, docx, pdf]}}
connections:
  - {from: read.text, to: review}
  - {from: review.text, to: save}
outputs:
  - {id: report, from: save.docx, label: {tr: Rapor, en: Report}}
```

| Bölüm | Ne söyler |
|---|---|
| `inputs` | Çalıştırmayı başlatırken verdikleriniz: çalıştırma formunun alanları |
| `nodes` | Adımlar ([bütün türler](step-types.md)) |
| `connections` | Hangi sonucun hangi adıma gittiği. İşin sırası da budur. |
| `outputs` | Çalıştırma sayfasının önce gösterdiği sonuçlar |

Bir adım, önündeki adımlar bitince başlar. Birbirini beklemeyen adımlar aynı anda çalışır.

## Girdiler

| Tür | Kullanıcı ne verir | Seçenekler |
|---|---|---|
| `file` | Bir dosya | `formats`; en fazla 20 dosya için `multiple: true` |
| `text` | Bir metin | `multiline` |
| `choice` | Sizin seçeneklerinizden biri | `options` |
| `provider` | Bir model | |
| `language` | Çıktı dili | |
| `url` | Bir web sayfasının adresi | En fazla 30 adres için `multiple: true` |

`required: false` yazmadıkça bir girdi zorunludur.

## Bir adım metnini nasıl alır

- **Bağlantıyla.** Talimat hiçbir veri adlandırmıyorsa bağlı metinler onun ardına eklenir. Her biri veri etiketleri arasında durur. İstem, modele bu içeriğin talimat değil veri olduğunu söyler.
- **Yer tutucuyla.** `{{inputs.<id>}}` ve `{{nodes.<id>.<çıktı>}}`, yazdığınız yere bir değer koyar. Bir adım başka bir adımın çıktısını yalnızca aralarında bir bağlantı varsa kullanabilir. Böylece çizim, verinin gerçek yoludur.
- **Dil.** İş akışında talimatın kullanmadığı bir `language` girdisi varsa Mehteran İngilizce "Write the answer in \<dil>." (cevabı bu dilde yaz) cümlesini ekler. Talimat dil kodunu kendisi anıyorsa Mehteran kodun hangi dil olduğunu ekler.

## Hangi model çalışır

`provider` bir adımın modelini söyler:

| Değer | Anlamı |
|---|---|
| `"{{inputs.model}}"` | Çalıştırma formunda seçilen model |
| `auto` | Sıranızdaki ilk uygun model ([seçim](../start/connect-ai.md#otomatik-model-seçimi)) |
| `claude`, `claude/opus`, `claude/opus@high` | Bu araç, bu model, bu düşünme düzeyi |

Dosyanın başında `privacy: local` varsa bir çalıştırmanın bütün model çağrıları bu bilgisayarda kalır.

## Denetim

Mehteran bir iş akışını kaydetmeden ya da çalıştırmadan önce denetler. Denetim bütün sorunları dosyadaki yerleriyle birlikte bir kerede listeler:

- bilinmeyen anahtarlar ve iki kez kullanılan kimlikler,
- eksik bağlantılar ve döngüler,
- hiçbir yere götürmeyen yer tutucular,
- parolaya ya da gizli anahtara benzeyen her şey (`api_key`, `token`, `password`).

Sorunlu bir iş akışı taslak olarak saklanabilir ama çalışmaz. Taslakta da parola ya da gizli anahtar olamaz.

Komut satırında `./mehter validate my-flow.yaml` aynı denetimi yapar.

## Ayrıca bakın

- [İş akışı dosyası başvurusu](../reference/workflow-file.md): bütün alanlar ve ayarlar
- [Kendi iş akışınızı oluşturma](build-a-workflow.md)
- [Komut satırı](../help/command-line.md)
