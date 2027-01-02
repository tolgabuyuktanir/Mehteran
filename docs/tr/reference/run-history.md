# Çalıştırma geçmişi, toplu çalıştırma, paylaşma

Mehteran her çalıştırmayı girdileri, adımları ve sonuçlarıyla bilgisayarınızda saklar. Bu sayfa çalıştırma listesini, birçok çalıştırmanın birden nasıl başlatıldığını, sonuçların nereye gidebileceğini ve bir iş akışının başka birine nasıl ulaştığını anlatır.

**Mimarideki yeri:** **Orkestrasyon** ve **Sonuç**tan geriye kalanlar ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/history.py`, `mehteran/history_routes.py`, `mehteran/store.py`, `mehteran/needs.py`, `mehteran/sharing.py`. **Kullanımı:** [Sonuçlar ve geçmiş](../use/results.md).

## Liste

Çalıştırmalar sekmesi en yeni 200 çalıştırmayı gösterir; **Eski çalıştırmaları göster** sonrakileri ekler. Arama bütün çalıştırmalara bakar: iş akışının adına, çalıştırmanın adına ve notuna, ana girdisine, kimliğine ve durumuna. Büyük-küçük harf ve aksan fark etmez.

| Satır | Ne zaman? |
|---|---|
| En üstteki **Zamanlanmış** grubu | Bir [zamanlamanın](schedules.md) başlattığı çalıştırmalar |
| İş akışının adını taşıyan grup | O iş akışının iki ya da daha çok çalıştırması varsa. Başlığa tıklayınca grup katlanır; bunu bu tarayıcı hatırlar. |
| Toplu çalıştırma için tek satır | Birlikte başlatılan çalıştırmalar, ilerlemesiyle ("2/5 bitti") |
| Tek satır | Bir iş akışının tek çalıştırması, iş akışının adıyla |

Satır, çalıştırmanın ana girdisini gösterir: ilk dosyasının adını, yoksa ilk metin ya da adres girdisinin ilk 40 karakterini. Süren bir çalıştırmanın durdurma düğmesi (■) vardır.

Çalıştırmanın sayfasındaki **✎ Adlandır** ona bir ad (en çok 120 karakter) ve bir not (en çok 2000) verir. Ad, iş akışı adının yerine geçer. Not başlığın altında ve satırın ipucunda durur. Boş metin onu kaldırır.

## Biten bir çalıştırmanın sayfası

- **Başarıyla biten çalıştırma** çizimini, adımlarını ve günlüğünü tek satıra katlar: "4/4 adım · 1 dk · akışı göster". Yer sonuçlara kalır.
- **Başarısız çalıştırma** açık kalır. En üstte hangi adımda durduğunu, nedenini ve ne yapılacağını söyler. Nedene göre sürdürebilir, başka bir modelle devam edebilir, eksik bir aracı kurabilir ya da oturum açmak için Kurulum'a gidebilirsiniz.
- **Yeniden çalıştır**, iş akışını o çalıştırmada kaydedildiği hâliyle kullanır. Dosyaları yeniden seçersiniz. "Yalnızca bu bilgisayardaki modeller" seçimi korunur.

Sürdürmenin ve yeniden denemenin neyi koruduğu [Bir çalıştırma nasıl işler](how-a-run-works.md) sayfasındadır.

## Silme ve geri yükleme

| İstediğiniz | Yapacağınız | Ne olur? |
|---|---|---|
| Tek bir çalıştırmayı kaldırmak | Biten çalıştırmanın sayfasında **Sil** | Çalıştırma **Çöp kutusu**na taşınır. Verisi diskte kalır. |
| Geri almak | **Çöp kutusu** içinde **Geri yükle** | Çalıştırma yeniden listededir. Eski çalıştırmalar silinene kadar yapılabilir. |
| Diskte yer açmak | Aramanın altında **Eski çalıştırmaları sil…** | 30, 90 ya da 365 günden eski, bitmiş çalıştırmalar kalıcı olarak silinir; Çöp kutusundakiler de |

**Eski çalıştırmaları sil…** penceresi önce kaç çalıştırmanın ve kaç baytın gideceğini, verinin ve boş alanın boyutunu söyler. **Seçilen süreden eski kullanım kayıtlarını da sil** kutusunu işaretlemezseniz kullanım kayıtları kalır.

Sizi koruyan kurallar:

- Sırada bekleyen, çalışan ya da onay bekleyen bir çalıştırma silinmez. Kilidini (`executions/<çalıştırma>/.lock`) başka bir sürecin tuttuğu çalıştırma da silinmez. Önce durdurun.
- Yalnızca veri klasörünün içindeki yollar silinir. Çalıştırma klasöründeki bir bağlantının (link) yalnızca kendisi silinir, gösterdiği yere gidilmez.

### Koyabileceğiniz sınırlar

Varsayılan olarak Mehteran kendiliğinden hiçbir şey silmez. Sınırları `<veri>/configurations/engine.toml` dosyasında koyabilirsiniz:

| Alan | Anlamı |
|---|---|
| `retain_runs_days` | Bu kadar günden (1-3650) eski, bitmiş çalıştırmaları siler |
| `retain_usage_days` | Aynısı, kullanım kayıtları için |
| `max_run_storage_gib` | Çalıştırma klasörlerinin toplamı bu boyuta ulaşınca yeni çalıştırma başlamaz |

Dosyaları diskteki boş alandan büyük olan bir çalıştırma da başlamaz.

## Eksik araçlar

**Çalıştırmayı başlat** düğmesine basınca ya da bir zamanlama kaydedince Mehteran adımlara ve dosya adlarına bakar, bunları kurulu olanlarla karşılaştırır. İş akışı dosyasına bir şey yazmak gerekmez.

Yerel bir araç eksikse **Bu iş akışının ihtiyaç duyduğu araçlar** penceresi onu boyutu, kaynağı ve ona ihtiyaç duyan adımlarla gösterir:

- **Kur ve başlat** araçları sırayla kurar, sonra çalıştırmayı başlatır.
- **Kurmadan başlat** hemen başlatır.
- **Vazgeç** süren kurulumu durdurur. Yalnızca PDF okuyucu kendi kurulumunu tamamlar.

Liste şunları tanır: PDF okuma, metin tanıma, konuşmayı yazıya çevirme, Pandoc, Typst, FFmpeg, ajan adımlarının tarayıcısı, bu bilgisayarda resim ve bir adımın paketleriyle Python. Yapay zekâ araçları listede yoktur. Eksik bir bağlantı, beceri ya da kendi modeliniz ve bir adımın istediği izin, bundan önceki bir pencerede sorulur ([Yapay zekâ adımlarında bağlantılar ve beceriler](step-connections.md)).

Kimi eksikler ancak iş sırasında anlaşılır, örneğin bir PDF'in taranmış olduğu. O zaman adım başarısız olur ve çalıştırmanın sayfası **Kur ve sürdür** düğmesini gösterir. Kod: `mehteran/needs.py`, `mehteran/ui/needs.js`; `POST /api/needs`, `POST /api/needs/allow`.

## Her dosya için ayrı çalıştırma

**Her dosya için ayrı çalıştır**, tek dosya alan bir girdinin altındadır. En çok 50 dosya seçin. Her biri, öteki girdiler aynı kalarak kendi çalıştırması olur; tahmin çağrıları dosya sayısıyla çarpar.

- Bir toplu çalıştırmanın aynı anda en çok 2 çalıştırması çalışır. Ötekiler "sırada" bekler. Her araç kendi **Aynı anda** sınırına da uyar ([Yapay zekâ araçları](providers.md)).
- Toplu çalıştırma, başında kimsenin durmadığı bir iş sayılır. **Kurulum** → **Sıra ve izinler** altında izin vermediyseniz yalnızca yerel modelleri ve API anahtarıyla ücretlenen araçları kullanır ([Abonelikler ve sağlayıcı koşulları](provider-terms.md)).
- Mehteran yeniden başlayınca sıradaki çalıştırmaları sürdürür.

`POST /api/runs`, `"batch": {"input": "<dosya girdisi>", "files": [<yükleme kimlikleri>]}` ile `{batch, ids, id}` döndürür.

## Sonuçlar sizin klasörünüzde

**Sonuçları şu klasöre de kaydet**, çalıştırma başarıyla bitince sonuçları kopyalar; toplu ve zamanlanmış çalıştırmalarda da. Bunlar iş akışının sonuçlarıdır; tanımlı sonuç yoksa adımlarının kaydettiği dosyalar.

1. Bir klasör seçersiniz (seçiciyi [Projeler](projects.md) sayfası anlatır).
2. Sunucu klasörü denetler. Var olan ve Mehteran'ın yazabildiği bir klasörün mutlak yolu olmalıdır. Sistem klasörleri (`/`, `/etc`, `/usr`, `/System`, `/Library`, `~/Library`, `C:\Windows`, `Program Files` ve başkaları), Mehteran'ın kendi klasörü ve veri klasörü reddedilir.
3. İlk seferde bir pencere klasörü onaylamanızı ister. Mehteran onu bu iş akışı için `<veri>/configurations/output_folders.json` dosyasında hatırlar.
4. Çalıştırma bitince sayfası, dosyaların nereye gittiğini ya da neden kaydedilemediğini söyler.

Hiçbir dosyanın üzerine yazılmaz: var olan bir ada " (2)", " (3)" gibi bir ek gelir. Toplu çalıştırmada dosyanın adı başa yazılır, örneğin "fatura-3 - rapor.docx".

## İş akışı paylaşma ve içe aktarma

İş akışının sayfasındaki **⋯** → **Paylaş**, `<kimlik>.mehteran.yaml` dosyasını indirir. Dosyada iş akışı, yazdıysanız adınız (`author`, en çok 80 karakter) ve geldiği şablon (`based_on`) vardır. Anahtar ya da parola yoktur.

**İçe aktar** böyle bir dosyayı, yapıştırılan bir metni ya da bir `https` adresini okur (**Bir web adresinden**, **Getir**, en çok 256 KB). Kitaplığın üzerine bir `.yaml` dosyası da bırakabilirsiniz. Siz önizlemeyi görmeden hiçbir şey kaydedilmez:

- açıklama, yazar, çizim, girdiler ve sorunlar;
- iş akışının burada neye ihtiyaç duyduğu: modeller, yerel araçlar, bağlantılar, beceriler, kendi modelleriniz ve web sayfaları;
- bir modele göndereceği bütün talimatlar.

**Akışlarıma ekle** onu kaydeder. Kimliği kullanılıyorsa sayfa yeni bir kimlik ister. İçinde anahtar ya da parola olan bir dosya reddedilir. Ayrıntısı [Hazır şablonlar](templates.md) sayfasındadır.

## Yollar

| Yol | Ne yapar? |
|---|---|
| `GET /api/runs?q=&before=` | Liste, 200'er çalıştırma |
| `PUT /api/runs/<çalıştırma>/label {label, note}` | Ad ve not |
| `DELETE /api/runs/<çalıştırma> {"trash": true}` | Çalıştırmayı Çöp kutusuna taşır. `trash` yoksa satırları ve `executions/<çalıştırma>` klasörünü kalıcı olarak siler; `{"dry_run": true}` ile yalnızca `{size, deletable}` döner. |
| `GET /api/runs/trash`, `POST /api/runs/<çalıştırma>/restore` | Çöp kutusu |
| `GET /api/storage` | Verinin boyutu ve boş alan |
| `POST /api/runs/cleanup {days, dry_run, prune_usage}` | Eski çalıştırmaları siler (1-3650 gün) |
| `GET /api/output-folders/<kaynak>/<kimlik>`, `POST /api/output-folders/check {path}` | İş akışının klasörü; denetim `{path, problem, confirmed}` döndürür |
| `POST /api/runs {output_dir, output_confirmed, …}` | Sonuçlarını bir klasöre de kaydeden bir çalıştırma başlatır |
| `GET /api/templates/<kaynak>/<kimlik>/share?author=<ad>` | Paylaşılacak dosya |
| `POST /api/templates/fetch {url}`, `/preview {yaml}`, `/import {yaml, id}` | İçe aktarma |

## Ayrıca bakın

- [Sonuçları okuma ve düzenleme](reading-results.md)
- [Veri klasörü](data.md)
- [Kullanım, model değiştirme ve günlükler](usage-and-logs.md)
