# Web arayüzü

Web arayüzü, tarayıcıda çalıştığınız sayfadır. Dört sekmesinin her birinin tek bir görevi vardır: **İş akışları** bir formla iş başlatır, **Çalıştırmalar** o işi gösterir, **Sohbet** bir mesajla iş başlatır, **Kurulum** hangi araçların çalabileceğine karar verir.

**Mimarideki yeri:** Giriş yollarından biri. Yaptığınız şeyi bir **İsteğe** çevirir ve **Sonucu** gösterir ([parçalar](architecture.md#parçalar)). Yapay zekâ işini kendisi yapmaz. **Kod:** `mehteran/web.py`, `mehteran/ui/`. **Kullanımı:** [Hızlı başlangıç](../start/quick-start.md).

Sayfa da sunucusu da bilgisayarınızda, `http://127.0.0.1:8766/` adresinde çalışır. Komut satırı ve zamanlamalar öteki giriş yollarıdır; hepsi aynı motoru ve aynı kuralları kullanır.

## Sekmelerin çevresi

Araçlar hazır değilken ilk ekran Kurulum'dur. Hazırsa en son kullandığınız sekme açılır. Sol üstteki Mehteran adı da oraya götürür.

| Yer | Ne var? |
|---|---|
| Sol üst | Yan paneli kapatıp açan düğme. Seçiminizi bu tarayıcı hatırlar. |
| Sağ üst | O anda süren çalıştırma ve sohbet yanıtlarının sayısı, örneğin "2 çalışıyor"; her birinin durdurma düğmesi (■) vardır. Süren bir iş yokken görünmez. Yanında [dil](languages.md) düğmesi durur. |
| Yan panel | Açık sekmeye ait olanlar (sonraki tablo) |
| Yan panelin altı | **Kalan** (her yapay zekâ aracının kalan kullanımı ve sıfırlanma saatleri), **Birlikte ilk çalıştırma**, **Kullanım kılavuzu** ve sürüm |
| Sürüm düğmesi | Web sitesi, GitHub, **Sorun bildir**, veri klasörünün yolu ve güncelleme durumu |

| Sekme | Yan paneli |
|---|---|
| İş akışları | **Yeni iş akışı**, arama (`/` tuşu oraya götürür), **Akışlarım**, **Şablonlar**, kategoriler ve favorileriniz |
| Çalıştırmalar | **Yeni çalıştırma** ve güne göre en yeni 40 çalıştırma |
| Sohbet | **Yeni sohbet**, arama, projeler ve sohbetler |
| Kurulum | Bölümleri, her biri durumuyla |

En çok 860 piksel genişliğindeki bir pencerede ve görsel düzenleyicide yan panel sayfanın üzerinde açılır. Eski adresler (`#templates`, `#workflow/…`, `#runs/new/…`) karşılık gelen ekranı açmayı sürdürür.

## İş akışları

Bu sekme iş akışlarının kitaplığıdır. Bir iş akışını burada bulur, ne yaptığını okur, değiştirir ve başlatırsınız. Nasıl kurulacağı [Uygulamada iş akışı kurma](building-workflows.md) sayfasındadır.

### Kitaplık

Kendi iş akışınız, favoriniz ya da çalıştırmanız olunca ilk görünüm **Akışlarım** olur. Son çalıştırmaları, favorileri, kendi iş akışlarınızı, taslaklarınızı ve altlarında başlangıç için birkaç şablonu gösterir. **Şablonlar** görünümünde önce **Buradan başlayın** grubu, sonra her kategori için bir grup vardır.

- Arama büyük-küçük harfe ve aksanlara bakmaz: "sozlesme", "Sözleşme"yi bulur.
- Kart, çalıştırmanın ne vereceğini söyler, örneğin "Sonuç: Riskli hükümler raporu · Word, HTML, Markdown"; neyle başladığını da: "1 belge" ya da "metin girişi". Sonuç iş akışının `outputs` alanından, yoksa dışa aktarma adımlarının biçimlerinden gelir.
- Yıldız favori yapar. "⋯" görsel düzenleyiciyi ya da talimatları açar. **Aç** ya da kartın kendisi iş akışının sayfasını açar.
- **Deneysel**, sık değişen web sitelerine ya da ücretli servislere bağlı bir şablonu gösterir (`tier: experimental`).

### Üstteki kutu

**Ne yapmak istiyorsunuz?** kutusuna işinizi anlatın (en çok 4000 karakter). Siz yazarken işe uyan iş akışları altında belirir. Uyan yoksa **İş akışını kur**, bir modele yenisini yazdırır. Geçerli sonuç kaydedilir ve sayfası "Şunu kurdum" başlığıyla açılır. Sorunlu sonuç, sorunları listeleyen görsel düzenleyicide açılır. Başlığın yanındaki **İçe aktar** bir [iş akışı dosyasını](run-history.md) okur.

Kutu boşken tek bir satır, yazmadan başlama yolları sunar. **Bir daha gösterme** bu satırı her tarayıcı için kapatır.

| Seçenek | Ne açar? |
|---|---|
| **Bir belgeyle çalış** | `document-explainer` şablonunun çalıştırma formunu |
| **Örnek belgeyle deneyin** (ilk çalıştırmanıza kadar) | Aynı formu, dosya alanında kısa ve uydurma bir kira sözleşmesiyle (Türkçe için `mehteran/ui/sample-tr.md`, öteki diller için `sample-en.md`) |
| **Yaz ya da yanıtla** | Kitaplığı, altı yazı iş akışıyla |
| **Veri ya da tablo incele**, **Eğitim ve sınav**, **Araştırma ve inceleme** | Kitaplığı, o kategoriyle |

`GET /api/welcome` yanıtı `{show, choices: [{id, action, category, templates}]}` olur; `PUT /api/welcome {"dismissed": true}` satırı kapatır. Sunucu bunu `<veri>/configurations/library.json` dosyasında (`welcome_closed`) tutar, çünkü bir tarayıcının deposu tek bir adrese ve porta aittir.

### İş akışının sayfası

Her iş akışının üç bölümlü bir sayfası vardır. Adresi `#workflows/<kaynak>/<kimlik>/<run|steps|runs>` biçimindedir.

| Bölüm | Ne gösterir? |
|---|---|
| **Çalıştır** | Çalıştırma formunu ([aşağıda](#çalıştırma-formu)) |
| **Talimatlar** | Adımları sade sözlerle. **Modele giden talimat** metnin tamamını açar; hazır şablonlarda İngilizcedir, yanıt ise seçtiğiniz dilde gelir. Kendi iş akışınızda **Talimatı düzenle** onu yerinde değiştirir. |
| **Çalıştırmalar** | Bu iş akışının zamanlamalarını, sonra çalıştırmalarını |

Talimatların altında **Değişikliği anlatın**, görsel düzenleyici ve katlı olarak **İş akışı çizimi** ile **YAML kaynağı** durur. Kendi iş akışınızda YAML'ı orada düzenleyebilirsiniz.

"⋯" menüsünde **Görsel düzenleyicide aç**, **Çoğalt**, **YAML olarak indir**, **Paylaş** ve kendi iş akışlarınız için **Sil** vardır. Hazır şablon hiç değişmez. Düzenleyici onu kaydedilmemiş kopyanız olarak açar; **Çoğalt** ise ilk boş `<kimlik>-copy` adıyla bir kopya yapar. Kopya, geldiği şablonu ve sürümü `based_on` alanında tutar.

### Değişikliği anlatın

1. Neyin değişeceğini kendi sözlerinizle yazın ve **Değişikliği hazırla** düğmesine basın. Kutu, yazacak modelin adını söyler: araçlarınızın otomatik seçimi.
2. Model, iş akışını bugünkü dosyasından ve cümlenizden yeniden yazar. İstemediğiniz hiçbir şey değişmez: her adımın modeli, talimatların dili ve sözleri, çizimin düzeni.
3. Sayfa adımları "Yeni" ya da "Değişti" diye işaretler, kaldırılanların adını yazar. Henüz bir şey kaydedilmemiştir. Denetimden geçmeyen bir sonuç önerilmez.
4. Karar sizindir. **Değişikliği kaydet** kendi iş akışınızı yerinde kaydeder. Hazır şablonda düğme **Kopyam olarak kaydet** olur. **Vazgeç** her şeyi olduğu gibi bırakır.

### Çalıştırma formu

Form tek sütundur; bir seçim ve bir dil gibi art arda gelen kısa girdiler yan yana durur. **Geçen seferki gibi**, son çalıştırmanızın değerlerini doldurur; bunları tarayıcı saklar, dosyaları ve parolaya ya da anahtara benzeyen değerleri saklamaz.

| Parça | Ne yapar? |
|---|---|
| Girdiler | Çalıştırmanın ihtiyaç duyduğu her girdi için bir alan. Dosya girdisi bir yükleme ya da üzerine bıraktığınız bir dosyayı alır. Başka türde bir dosyayı ve tek dosyalık bir alana bırakılan ikinci dosyayı reddeder. |
| **İsteğe bağlı** | `required: false` olan girdiler. Olduğu gibi bırakabilirsiniz. |
| **Seçenekler** (katlı) | **Tüm adımlar için model**, model girdileri, **Yalnızca bu bilgisayardaki modeller** ve **Sonuçları şu klasöre de kaydet** |
| **Şimdi değil, zamanlayarak çalıştır** | Bir saat ya da **Bir klasöre dosya geldiğinde** ([Zamanlama ve arka plan](schedules.md)). Dosya isteyen bir iş akışı yalnızca klasörü kullanabilir. |
| **Çalıştırmayı başlat** | Çalıştırmayı başlatır ve Çalıştırmalar sekmesinde açar. Yanındaki satır neyi çağıracağını söyler: "Çağrı sayısı: 4 · Claude Code". |
| **Ayrıntılar** | Tahminin tamamı |

İki bölüm de iş akışındaki sırayı korur (`mehteran/ui/app.js` içinde `runFormParts`). Bazı iş akışları hiçbir dosyayı, metni ya da adresi zorunlu tutmaz, çünkü metni yapıştırır ya da yüklersiniz. O zaman bu ikili ilk bölümde durur, iki alanın arasında "ya da" yazar. Böyle bir ikili yoksa baştaki uzun metinler ve dosyalar "isteğe bağlı" işaretiyle orada durur.

Siz seçenekleri açıp seçene kadar modeller kendiliğinden seçilir. **Yalnızca bu bilgisayardaki modeller**, `privacy: local` olan bir iş akışında hep açıktır. Tarayıcı ajanı olan bir iş akışında reddedilir, çünkü o adım Claude Code kullanır. Bir şey eksikse, çalıştırma başlamadan önce bir pencere neyin eksik olduğunu söyler ([Eksik araçlar](run-history.md)).

### Tahmin

**Ayrıntılar**, çalıştırmanın model çağrılarını başlamadan önce gösterir. Sayım iş akışından ve seçilen modellerden yapılır (`mehteran/estimate.py`). Hiçbir dosya okunmaz, hiçbir model çağrılmaz.

| Adım | Tek geçişteki çağrı |
|---|---|
| Yapay zekâ adımı (`ai.cli`), ajan adımı (`ai.agent`), çizim | 1 |
| Modele soran koşul (`operator: ai`) | 1 |
| Denetle ve düzelt (`ai.refine`) | 2: metin ve bir denetim |
| Döngü (`ai.map`) | Her parça için 1, en çok `max_items` parça (varsayılan 50, en çok 200) |

- **Üst sınır.** "Yeniden denemelerle en çok" bütün denemeleri sayar: `retries` + 1, yedek modeli ya da `auto` seçimi olan adımda bir fazlası. Döngüler bütün parçalarıyla, **Denetle ve düzelt** bütün denetimleriyle, koşul iki soruyla sayılır. Kullanım sınırından sonra yinelenen çağrılar buna dahil değildir.
- **Adımlar ve metnin gittiği yer**, her adımın metnini alan servisi ve bir adımın model yerine kullandığı ücretli servisleri adıyla yazar.
- Her modelin, çağrılarını ve aracının şu anki kullanımını gösteren bir satırı vardır.
- Koşula bağlı bir adım yalnızca kendi dalı seçilince çalışır; çalıştırma bu yüzden daha az çağrı yapabilir.

Tahmin, kullanım sınırının yüzdesini vermez, çünkü araçlar tek bir çağrının ne kadar harcadığını söylemez. Yolları `POST /api/templates/<kaynak>/<kimlik>/estimate {values}` ve `/api/runs/<çalıştırma>/estimate` olur.

## Çalıştırmalar

Bu sekme iş akışlarının işini gösterir: ne çalışıyor, ne sizi bekliyor, ne çıktı. Liste, adlar, silme, toplu çalıştırma ve paylaşma [Çalıştırma geçmişi](run-history.md) sayfasındadır.

Tek bir çalıştırmanın sayfası, iş sürerken 1,5 saniyede bir yenilenir. Şunları gösterir:

- okuyabileceğiniz, karşılaştırabileceğiniz, düzenleyip dışa aktarabileceğiniz sonuçları ([Sonuçları okuma ve düzenleme](reading-results.md));
- iş akışının çizimini, her adımın durumuyla; ve her adım için bir ilerleme satırı;
- seçilen adımın **Adım ayrıntıları** panelini: çıktıları, modelin aldığı talimat ve hatası;
- **Canlı günlük**, **Tüm dosyalar**, **Olay günlüğü** ve **Kullanılan girdiler** bölümlerini.

| Düğme | Ne yapar? |
|---|---|
| **İptal et** | Çalıştırmayı model çağrılarıyla birlikte durdurur |
| **Devam ettir** | Başarısız, iptal edilmiş, yarıda kalmış ya da sırada duran bir çalıştırmayı sürdürür. Biten adımlar kalır. |
| **Yeniden çalıştır** | Çalıştırma formunu aynı değerlerle açar, dosyalar hariç |
| **Onayla**, **Reddet** | Sizi bekleyen bir adımı yanıtlar; isterseniz bir yorumla |
| **Yeniden dene**, **Başka modelle devam et** | Başarısız bir adımı yineler. Metin yerel bir modelden buluttaki bir modele, yani bilgisayarın dışına gidecekse sayfa önce sorar. |

Motorun bu düğmeler arasında ne yaptığı [Bir çalıştırma nasıl işler](how-a-run-works.md) sayfasındadır.

## Sohbet

Bu sekmede bir mesaj yazarsınız; bir model araçlarıyla, tek başına ya da bir klasörünüzde çalışarak yanıtlar. Sohbet hemen başlar ya da bir projeye aittir; tek bir mesajın işini bir takım da paylaşabilir. [Sohbet](chat.md), [Projeler](projects.md), [Takım](team.md) ve [Bellek](memory.md) sayfalarını okuyun.

## Kurulum

Bu sekme hangi araçların, hangi kurallarla çalabileceğine karar verir. Buraya eklediğiniz bir şey, onu kullanabilen her modelde çalışır. İlk sayfa bir genel bakıştır. **Ne eklemek istiyorsunuz?** araması **Ekle** listesini açar; bir adres ya da kurulum komutu kendi penceresini hemen açar. Öteki bölümler yan panelde üç gruptadır: **Modeller**, **Yetenekler** ve **Bu bilgisayar**. Her birinin durumu yanında yazar, örneğin yerel araçlar için "5/8".

| Bölüm (`#setup/…`) | Ne var? | Ayrıntısı |
|---|---|---|
| **Yapay zekâ hesapları** (`accounts`) | Yapay zekâ araçları, oturumları ve kendi ajanlarınız | [aşağıda](#yapay-zekâ-hesapları) |
| **Yerel modeller** (`models`) | Ollama ve modelleri | [aşağıda](#yerel-modeller) |
| **Sıra ve izinler** (`workflows`) | Önce hangi modelin deneneceği ve neyin ücretlendirilebileceği | [aşağıda](#sıra-ve-izinler) |
| **Bağlantılar** (`connections`) | Servisler ve MCP sunucuları | [Bağlantılar](connections.md) |
| **Beceriler** (`skills`) | Bir iş türü için talimatlar | [Beceriler](skills.md) |
| **Eklentiler** (`plugins`) | Birbirine ait beceriler ve bağlantılar | [Eklentiler](plugins.md) |
| **Kancalar** (`hooks`) | Sohbetin belirli bir anında çalışan komutlar | [Kancalar](hooks.md) |
| **Yerel araçlar** (`tools`) | Dosya, ses ve kod için küçük programlar | [aşağıda](#yerel-araçlar) |
| **Arka planda çalışma** (`background`) | Bilgisayarda oturum açınca Mehteran'ı başlatır | [Zamanlama ve arka plan](schedules.md) |
| **Resim ve video servisleri** (`keys`) | Ücretli servislerin anahtarları ve ComfyUI modelleriniz | [aşağıda](#resim-ve-video-servisleri) |
| **Ekle** (`add`) | Eklenebilecek her şeyin tek listesi | [Ekleme](adding.md) |

### Yapay zekâ hesapları

Her yapay zekâ aracının bir kartı vardır. Kartta iki durum (kurulu ve oturum açık), kalan kullanım ve son kullanım sınırı yazar; aracı kullanan şablonların adı da oradadır. **Dene** gerçek bir çağrı yapar. **Eksikleri kur**, gerekli olanları `<kod klasörü>/.runtime` içine kurar.

- **Gerekli**, seçtiğiniz hesabın aracını gösterir. Hesap seçilmediyse şablonların kullandığı araçları gösterir.
- Hesabınızla oturum açarsınız. Codex ve Gemini bir API anahtarı da alır. "API anahtarı (ücretli)" etiketi, çağrıların para tutacağı konusunda uyarır.
- **Kendi ajanlarınız**, komutla eklediğiniz ajanları her birinin ne yapabildiğiyle listeler. **Ajan ekle**, denemeden önce komutun tamamını gösterir ([Kendi ajanlarınız](../use/own-agents.md)).

### Sıra ve izinler

| Sekme | Neye karar verirsiniz? |
|---|---|
| **Model sırası** | Otomatik seçimin yukarıdan aşağıya denediği modellere (↑ ↓ ✕, **Sıraya ekle**). **Hızlı, güçlü ve yalnızca yerel seçimler** sıranın altında katlı durur. Bir satır şu anki seçimi ve metni kimin alacağını söyler. |
| **Araç başına ayarlar** | **Aynı anda**: bir aracın aynı anda yapabileceği çağrı sayısı (1-8). **API anahtarına izin ver (ücretli)**: API anahtarıyla ücretlenen bir araç hiçbir zaman kendiliğinden seçilmez. |
| **Zamanlanmış ve toplu çalıştırmalar** | Başında kimse yokken aboneliklerin ve ücretsiz hesapların çalışıp çalışamayacağına ([Abonelikler ve sağlayıcı koşulları](provider-terms.md)) |
| **Yerel sunucu (OpenAI uyumlu)** | Kendi bilgisayarınızdaki bir model sunucusunun adresine |

**Model sırası** altındaki **Sohbette, modeli adıyla seçtiğimde de işi devret** kutusu, böyle bir sohbeti de kullanım sınırında sıradaki modele bırakır ([Devir](handover.md)). En sondaki **Yapılandırma ayrıntıları** ayar dosyasının yolunu gösterir. Alanlar [Yapay zekâ araçları](providers.md) sayfasındadır.

### Yerel modeller

Kart, Ollama'nın kurulu olup olmadığını gösterir. Ollama'yı kurmadan önce bir pencere sürümü, kaynağı ve klasörü söyler.

- **Kurulu modeller**, modellerinizi yeni sohbet ve silme düğmeleriyle listeler. "araçlar" işareti, modelin bir klasörde çalışabildiğini ve bağlantıları kullanabildiğini gösterir. Gömme (embedding) modelinde sohbet yoktur.
- **Ollama'dan indir**, bu bilgisayara uyan modelleri boyutu, belleği ve dilleriyle önerir. Ötekiler katlıdır.
- **Hugging Face'ten indir** bir bağlantı, bir ad ya da arama sözcükleri alır ([Yerel araçlar](local-tools.md)).

Aynı anda tek indirme yapılır ve iptal edilebilir. Yerel bir model, model seçilen her yerde "yerel" işaretini taşır.

### Yerel araçlar

Bu programlar bilgisayarınızda çalışır ve hesap istemez. Liste önce kurulu olmayanları gösterir. Kurulumdan önce bir pencere sürümü, boyutu, kaynağı ve klasörü söyler; kurulumu iptal edebilirsiniz. Ayrıntıları [Yerel araçlar](local-tools.md) sayfasındadır.

| Ne için? | Araçlar |
|---|---|
| Dosya okuma | PDF okuyucu (Poppler, kurulu değilken **Gerekli**), dilleriyle Tesseract OCR, modelleriyle konuşmayı metne çevirme |
| Dosya yazma | Typst (PDF), Pandoc (EPUB, formüller), qpdf |
| Ajan adımları ve resim | Ajan adımları için tarayıcı, bu bilgisayarda resim |
| Kodla çalışan modeller | Codex'in klasörlerinizde çalışması (Codex ACP), kodunuzun haritası (graphify), daha çok MCP sunucusu başlatan programlar (uv, Node.js), Python kodu (Deno ile Pyodide) |

### Resim ve video servisleri

OpenAI, Gemini ve ElevenLabs anahtarlarını ve ses kimliğini burada kaydedersiniz. Bunları resim adımı ve [sosyal medya video serisi](../use/video-series.md) kullanır; bu servisler sizden ücret alır. **Kendi modelleriniz (ComfyUI)**, eklediğiniz modelleri listeler ve her birinin bu bilgisayarda mı çalıştığını, yoksa ücretli bir bulut servisi mi kullandığını söyler ([Kendi modelleriniz](../use/own-models.md)).

### Kurulumun ilk sorusu

Hesap seçilmemişken ve hiçbir yapay zekâ aracında oturum açık değilken Kurulum **Hangi yapay zekâ hesabınız var?** diye sorar. Yanıtlar Claude, ChatGPT, Google ve **Aboneliğim yok** seçenekleridir; sonuncusu bu bilgisayarda çalışan ücretsiz bir modeldir. Mehteran yanıtınızın aracını model sırasının başına koyar. Ardından üç adım gelir:

1. **Araçları kurun.** Hesabın aracı ve PDF okuyucu kurulur; **Aboneliğim yok** için Ollama ve PDF okuyucu.
2. **Kullanılan araçlarda oturum açın.** Tarayıcıda bir giriş sayfası açılır ve Kurulum oturumu 10 dakika izler. Terminal yoksa onun yerine komutu gösterir. **Aboneliğim yok** için bu adım **Bir model indirin** olur: belleğin en çok %60'ını isteyen, varsa arayüz dilinizi bilen önerilen bir model.
3. **İlk çalıştırmayı başlatın.** Düğmeler iş akışlarına ya da yeni bir sohbete götürür.

Sonra kutuda **Kurulum tamamlandı** ve hesabın adı yazar; **Değiştir** soruyu yeniden sorar. Yanıt `<veri>/configurations/providers.toml` dosyasındaki `primary` değeridir (`claude`, `codex`, `antigravity` ya da `ollama`; `PUT /api/setup/primary`). Ollama model sırasına eklenmez, çünkü oradaki bir kayıt bir model ister. Bir aracın oturumu zaten açıksa soru sorulmaz.

## Sayfanın içindeki yardım

- **Birlikte ilk çalıştırma** uygulamayı örnek bir belgeyle gezdirir: dosya, başlatma, çalışma, sonuç, bir sohbet ve Mehteran hakkında bir soru. Gerçek düğmelere siz basarsınız, yanlarındaki kart onları anlatır. Yapay zekâ aracınıza birkaç çağrı yapar.
  - Bir araç hazırken ve henüz çalıştırma yokken kitaplık bunu önerir. Hiçbir zaman kendiliğinden başlamaz; **Şimdi değil** öneriyi kalıcı olarak kapatır.
  - Başka bir sayfada ve başarısız bir çalıştırmadan sonra bekler. Escape ya da × onu bitirir. Hazır bir yapay zekâ aracı yoksa Kurulum'u açar.
- **İpuçları**, bir çalıştırma, sohbet, düzenleyici ya da Kurulum ilk kez açılınca görünen kısa notlardır. **Anladım** birini, **İpucu gösterme** hepsini kapatır. Bunu bu tarayıcı hatırlar (yerel deposunda `mehteran.tips`).
- **Kullanım kılavuzu** bu sayfaları uygulamanın içinde açar; arayüz Türkçeyse Türkçe, başka bir dildeyse İngilizce.

## Sayfanın üstündeki mesajlar

| Mesaj | Ne zaman çıkar? | Ne yapmalı? |
|---|---|---|
| Mehteran'ın kodu değişti | Mehteran çalışırken bir güncelleme gelince. Sayfa 20 saniyede bir bakar. | **Yeniden başlat**, sunucuyu yeni kodla başlatır ve sayfayı yeniden yükler. Bir çalıştırma, sohbet yanıtı, taslak ya da deneme sürerken reddedilir. |
| Araçlar hazır değil | Yapay zekâ aracı kurulu değilken ya da oturumu açık değilken (İş akışları ve Çalıştırmalar sekmelerinde) | Mesaj Kurulum'a götürür |

## Ayrıca bakın

- [Çalıştırma geçmişi, toplu çalıştırma, paylaşma](run-history.md)
- [Sonuçları okuma ve düzenleme](reading-results.md)
- [Başlatma ve güncelleme](launch.md)
- [İstek ve politika](requests-and-policy.md)
