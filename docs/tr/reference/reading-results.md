# Sonuçları okuma ve düzenleme

Sonuç, bir çalıştırmanın size bıraktığı metin ya da dosyadır. Onu sayfada okuyabilir, öncekiyle karşılaştırabilir, değiştirebilir ve başka bir biçimde kaydedebilirsiniz. Özgün çıktı hiç değişmez.

**Mimarideki yeri:** **Sonuç**, yolun son parçası ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/ui/app.js`, `mehteran/ui/markdown.js`, `mehteran/common/figure.py`, `mehteran/nodes.py`. **Kullanımı:** [Sonuçlar ve geçmiş](../use/results.md).

Buradaki her şey bilgisayarınızda olur. Okuma, karşılaştırma, düzenleme ve dışa aktarma hiçbir modeli çağırmaz.

## Okuma

Çalıştırma bitince sonuçlar kutusu ilk metin sonucunu biçimli gösterir. **Tamamını aç** okuyucuyu açar. Metnin üstünde, iş akışının kaydettiği her dosya için bir indirme vardır, örneğin "↓ Word". Öteki Markdown sonuçlarının her birinin kendi düğmesi vardır; bir adımın çıktıları da aynı okuyucuda açılır. Resimler görünür, videolar altyazılarıyla oynar, JSON satırlara ayrılır.

**Biçimli** ve **Düz metin** görünümü değiştirir. Seçiminizi bu tarayıcı hatırlar.

Gösterici olan `mehteran/ui/markdown.js` şu kurallara uyar:

| Metinde | Gördüğünüz |
|---|---|
| Başlık, liste, alıntı, kod, GFM tablosu, kalın, italik, üstü çizili, yatay çizgi | Biçimli |
| Paragraf içinde satır sonu | Dışa aktarılan belgelerdeki gibi korunur |
| İngilizcenin yanında Arapça | Arayüz dili ne olursa olsun her blok kendi yönünü bulur (`dir="auto"`). Liste, alıntı ve tablo, metnindeki ilk harfin yönünü alır. |
| Bağlantı | `http` ya da `https` adresiyse yeni sekmede açılır (`rel="noopener noreferrer"`). Başka bir adresin yalnızca metni kalır. |
| Ham HTML | Metin olarak kalır. Sayfa DOM çağrıları ve metin düğümleriyle kurulur, hiçbir zaman bir HTML dizesiyle değil. |
| `figure` işaretli kod bloğu | Bir çizim ([aşağıda](#şekiller)) |

## Karşılaştırma

Sonuçlar kutusundaki **⇄ Karşılaştır**, sonucu bitmiş başka bir çalıştırmanın aynı sonucuyla yan yana koyar. Aynı şablonun çalıştırmalarını sunar; önce daha eski olan seçili gelir. Şablonsuz bir çalıştırma, aynı iş akışı kimliğini taşıyanlarla karşılaştırılır.

Öteki çalıştırmayı, birden çok sonuç varsa sonucu da seçin. **Farklı paragrafları vurgula** biçimli görünümde çalışır. Fark yoksa sayfa "İki sonuç aynı" der. Dar pencerede sonuçlar alt alta durur.

## Düzenleme

Okuyucudaki **✎ Düzenle**, solda metni, sağda biçimli önizlemesini gösterir. Dar pencerede yalnızca metin vardır. **Kaydet**, sizin sürümünüzü özgününün yanına `<çalıştırma>/edited/<düğüm>.<ad>.md` olarak yazar.

Okuyucu bundan sonra önce düzenlenmişi göstererek **Özgün** ve **Düzenlenmiş** sürümleri, bir de son değişikliğin saatini sunar. Kaydedilmemiş değişiklikler kaybolmadan önce sayfa sorar.

Bir adımın Markdown çıktılarını (`nodes/<düğüm>/<ad>.md`) düzenleyebilirsiniz, en çok 1 MB.

## Dışa aktarma

Düzenlenmiş bir sürüm oluşunca okuyucu, iki sürümden birini on biçimden birinde kaydedip indirebilir. Önce sürümü, sonra biçimi seçin ve **Dışa aktar** düğmesine basın. Tarayıcı son biçimi hatırlar.

| Biçim | Nasıl yapılır? |
|---|---|
| Markdown, HTML | Mehteran yapar |
| Word | Mehteran yapar. Pandoc kuruluysa ve metinde formül varsa Pandoc ile. |
| PowerPoint | Mehteran yapar |
| PDF | Typst ile |
| EPUB | Pandoc ile |
| E-posta (`.eml`) | E-posta programınızın açtığı bir taslak. Mehteran onu göndermez. |
| CSV, Excel, JSON | Yalnızca metinde bir Markdown tablosu ya da JSON varsa. CSV ve Excel, JSON'da bir liste ister. |

Başlık iş akışının adıdır. Dil, çalıştırmanın ilk `language` girdisidir; yoksa İngilizcedir. Dışa aktarma adımının kodu kullanılır (`nodes.export_document`), bu yüzden belge iki yerde de aynı görünür. Aracı eksik olan bir biçim neyin kurulacağını söyler: "PDF için Typst gerekli. Kurulum sekmesinden Typst'i kurun."

Dosya `<çalıştırma>/edited/<düğüm>.<ad>.<biçim>` olarak, özgün sürümde `<düğüm>.<ad>.original.<biçim>` olarak kaydedilir. Markdown için yeni bir dosya gerekmez.

## Şekiller

Bir model yanıtına şekil koyabilir. Yalnızca veri yazar: `figure` işaretli bir kod bloğunda tek bir JSON nesnesi. Mehteran onu SVG olarak çizer. Geçerli bir şekil olmayan blok kod bloğu olarak kalır. **Sınav alıştırma seti** şablonu şekil kullanır.

```json
{"type": "plot", "alt": "Bir parabol", "x": [-6, 6], "y": [-4, 8], "grid": 1,
 "items": [{"fn": "0.5(x - 2)^2 - 3"}, {"points": [[2, -3, "A"]]}]}
```

| Alan | Anlamı |
|---|---|
| `type` | `plot` (koordinat düzlemi, varsayılan) ya da `bar` (sütun grafiği) |
| `alt` | Zorunlu: ekran okuyucular için açıklama, en çok 600 karakter |
| `caption`, `xlabel`, `ylabel` | İsteğe bağlı metinler, en çok 200, 60 ve 60 karakter |
| `x`, `y`, `grid` | Her eksenin aralığı ve kılavuz çizgilerinin arası |
| `"axes": false` | Eksensiz, eşit ölçekli bir geometri şekli |
| `items` | Düzlemin gösterdikleri, en çok 40 öğe |
| `bars` | Sütun grafiğinin sütunları, en çok 24: `[["Pzt", 12], …]` |

| Düzlemin öğesi | Ne çizer? |
|---|---|
| `{"fn": "0.5(x - 2)^2 - 3"}` | `x`'in bir fonksiyonu, en çok 160 karakter: sayılar, `+ - * / ^`, parantez, `pi`, `e` ve `sqrt abs sin cos tan exp ln log`. Elle ayrıştırılır, hiçbir zaman kod olarak çalıştırılmaz. |
| `{"line": [[x, y], …], "closed": true, "fill": true}` | Bir çizgi ya da içi dolu bir şekil |
| `{"points": [[x, y, "A"], …]}` | En çok 32 karakterlik etiketleriyle noktalar |
| `{"circle": [x, y, r]}` | Bir çember |
| `{"text": "8 cm", "at": [x, y]}` | Belirli bir yerde bir metin |

Bir şekilde en çok 2000 nokta olur; `color` 0 ile 3 arasında bir değer alır. Kurallar dışa aktarma için `mehteran/common/figure.py`, okuyucu için `mehteran/ui/markdown.js` dosyasındadır. `tests/test_mehteran_figure.py` ikisinin aynı şekli çizdiğini denetler.

| Dışa aktarılan biçim | Şekil ne olur? |
|---|---|
| HTML | Aynı SVG. Tek paragraftaki "A) …" ile "F) …" arası yanıt seçenekleri bir kutu ızgarası olur. |
| PDF, EPUB | Bir resim |
| Word, PowerPoint | Typst'in çizdiği bir resim. Typst yoksa italik yazılmış açıklama. |
| E-posta | Açıklama |

## Yollar

Her çalıştırma yolu gibi oturum anahtarı isterler. `<çıktı>`, özgün çıktının çalıştırma klasöründeki yoludur, örneğin `nodes/report/text.md`.

| Yol | Yanıt |
|---|---|
| `GET /api/runs/<çalıştırma>/edits/<çıktı>` | `{path, exists, text, modified, limit}` |
| `PUT /api/runs/<çalıştırma>/edits/<çıktı>` `{text}` | `{path, exists, size, modified}`. UTF-8 olarak 1 MB'tan büyük metin: 413. |
| `POST /api/runs/<çalıştırma>/edits/<çıktı>` `{format, version}` | `{path, size}`. `version`, `edited` (varsayılan) ya da `original` olur. Bilinmeyen biçim ya da eksik araç: 400. Düzenlenmiş sürüm henüz yoksa: 404. |

Bir adımın Markdown çıktısı olmayan ya da çalıştırma klasöründen çıkan bir yol ile başka bir yere bağlantı olan bir `edited` klasörü 404 alır. Düzenlenmiş dosyalar çalıştırmaya aittir: **Tüm dosyalar** onları listeler.

## Ayrıca bakın

- [Çalıştırma geçmişi, toplu çalıştırma, paylaşma](run-history.md)
- [Yerel modeller ve yerel araçlar](local-tools.md)
- [İş akışı dosyası](workflow-file.md)
