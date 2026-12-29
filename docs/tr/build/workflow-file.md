# İş akışı dosyası

Her iş akışı bir YAML dosyasıdır (`schema_version: 1`). Düzenleyici onu sizin için yazar, ama elle okunup yazılacak kadar kısadır.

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

## Girdiler

`file` (`formats` ile; en fazla 20 dosya için isteğe bağlı `multiple: true`), `text` (`multiline`), `choice` (`options`), `provider` (bir model), `language` (çıktı dili) ve `url` (bir web sayfası). `required: false` yazılmadıkça girdiler zorunludur.

## Yer tutucular ve veri

- `{{inputs.<id>}}` ve `{{nodes.<id>.<çıktı>}}` değer ekler. Bir adım başka bir adımın çıktısını yalnızca aralarında bir bağlantı varsa kullanabilir. Böylece çizim, verinin gerçek yoludur.
- Hiçbir veri adlandırmayan bir talimatın ardına bağlı metinler eklenir, her biri veri etiketleri arasında. İstem, modele bu içeriğin talimat değil veri olduğunu söyler.
- İş akışında talimatın kullanmadığı bir `language` girdisi varsa Mehteran "Cevabı \<dil> dilinde yaz." cümlesini ekler. Talimat dil kodunu kendisi adlandırıyorsa Mehteran kodun hangi dil olduğunu ekler.

## Denetim

Bir iş akışı kaydedilmeden ya da çalıştırılmadan önce denetlenir. Denetim bütün sorunları dosyadaki yerleriyle birlikte bir kerede listeler: bilinmeyen anahtarlar, yinelenen kimlikler, eksik bağlantılar, döngüler, çözülemeyen yer tutucular ve kimlik bilgisine benzeyen her şey (`api_key`, `token`, `password` gibi anahtarlar). Komut satırında: `./mehter validate my-flow.yaml`.
