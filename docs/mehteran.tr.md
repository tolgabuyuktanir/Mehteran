# Mehteran: kullanım kılavuzu

[English](mehteran.md) · [README'ye dön](../README.tr.md)

Mehteran, yapay zekâ iş akışlarını bu bilgisayarda çalıştırır. Bir iş akışı bir YAML dosyasıdır: düğümlerden oluşan bir çizge (belge oku, modele sor, metinleri birleştir, bir kişiye onaylat, rapor kaydet). Modeller, sağlayıcıların kendi komut satırı araçlarıyla (Claude Code, Codex, Antigravity CLI, Gemini CLI) ya da yerel modellerle çağrılır. Mehteran'ın kendi anahtarı ya da hesabı yoktur. Bir aboneliği bu yolla kullanmak sağlayıcının koşullarına bağlıdır: "Abonelikler ve sağlayıcı koşulları" bölümüne bakın.

Kitap çevirisi uygulaması artık Mehteran'ın bir parçası değildir: "Kitap çevirisi" bölümüne bakın.

## Başlatma

| | macOS / Linux | Windows |
|---|---|---|
| Web arayüzü (çift tıklama) | `Open Mehteran.command` | `Open Mehteran.bat` |
| Web arayüzü | `./mehter ui` | `mehter ui` |
| Komut satırı | `./mehter <komut>` | `mehter <komut>` |
| npm ile (Node.js 18+): ilk çalıştırmada `~/Mehteran` klasörüne (ya da `MEHTERAN_DIR`) kurar | `npx mehteran [<komut>]` | `npx mehteran [<komut>]` |

Arayüz `http://127.0.0.1:8766/` adresinde açılır. Arayüz çalışırken kod değişirse (bir güncelleme) sayfa bunu bir uyarıyla söyler: sunucunun terminal penceresini kapatıp yeniden başlatın. Port doluyken `mehter ui` ikinci kez başlatılırsa, çalışan sunucu eskiyse aynı şeyi söyler. Terminal penceresi açık kaldıkça çalışır. `Open Mehteran.bat` zip dosyasının içinden başlatılırsa (Gezgin yalnızca bu dosyayı geçici bir klasöre kopyalar, `scripts\mehter.cmd` eksik kalır) zip dosyasının önce açılması gerektiğini ("Tümünü Ayıkla...") Türkçe ve İngilizce yazar, bir tuşa basılmasını bekler ve durur. Başlatıcı (`scripts/mehter.sh`, `scripts/mehter.cmd`) Python 3.11 veya üstünü kullanır; bilgisayarda yoksa ayrı bir Python (uv) kurar. `ui` öncesinde `mehter update` komutunu çalıştırır (`python -m mehteran update`, "Güncellemeler" bölümüne bakın).

### Güncellemeler

`mehter update` (`mehteran/update.py`), kod klasörünün git kopyasını günceller: `git fetch`, sonra dalın üst akışından (upstream) ileri sarma (fast-forward) birleştirmesi. Hiçbir zaman kullanıcı adı ya da parola sormaz. Ağ ya da oturum yoksa, ya da kod bu bilgisayarda değiştirildiyse (ileri sarma olanaksızsa) güncellemeyi bir mesajla atlar; Mehteran o zaman olduğu gibi açılır. Çıkış kodu her zaman 0'dır. git'i olmayan bir kopya (zip dosyası, npm paketi) güncellenmez.

Dil düğmesi (bir bayrak ve dilin adı) sağ üsttedir: 18 arayüz dili vardır, "Diller" bölümüne bakın. Komut satırında komuttan önce `--lang <kod>` (`tr`, `en`, `de`, `ar`...) yazın.

## Web arayüzü

Arayüzün dört sekmesi vardır: İş akışları, Çalıştırmalar, Sohbet, Kurulum (Sohbet için "Sohbet, bellek ve zamanlanmış mesajlar" bölümüne bakın). Önceki sürümlerin adresleri (`#templates`, `#workflow/...`, `#runs/new/...`) karşılık gelen ekranı açmayı sürdürür. Araçlar hazır değilken ilk ekran Kurulum'dur, hazırsa en son kullanılan sekme; sol üstteki Mehteran adı da oraya götürür.

- **İş akışları**: kitaplık ve görsel düzenleyici. Kitaplığın iki görünümü vardır. "Akışlarım" (kendi iş akışınız, favoriniz ya da çalıştırmanız olduktan sonra ilk görünüm) kendi iş akışlarınızı, taslakları, favorileri, son çalıştırdıklarınızı gösterir. "Şablonlar" bir "Buradan başlayın" grubu (yaklaşık 20 genel şablon) ve sonra kategori başına bir grup gösterir. Deneysel bir şablonun (`tier: experimental`) kartında "Deneysel" işareti, sayfasında bir uyarı vardır. Her kart bir çalıştırmanın ne vereceğini söyler, örneğin "Sonuç: Riskli hükümler raporu · Word, HTML, Markdown" (iş akışının `outputs` alanından; yoksa kaydetme adımlarının biçimlerinden) ve neyle başladığını ("1 belge" ya da "metin girişi"); model çağrıları Çalıştır bölümündeki tahmindedir. Büyük-küçük harfe ve aksanlara (Türkçe olanlar da: "sozlesme", "Sözleşme"yi bulur) bakmayan bir arama ve kategori süzgeci vardır. Her kartta yıldız (favori), "⋯" ("Görsel düzenleyicide aç": hazır bir şablon kaydedilmemiş kendi kopyanız olarak açılır; ve "Talimatları gör") ve "Aç" düğmeleri vardır. "Aç" ya da kartın kendisi, iş akışının sayfasını açar (`#workflows/<kaynak>/<kimlik>/<run|steps|runs>`; önceki sürümlerin `about` adresi `steps` bölümünü açar). Sayfada şunlar vardır: "← İş akışları", iş akışının simgesi ve adı ve üç bölüm. **Çalıştır**, sayfanın içindeki çalıştırma formudur (aşağıya bakın). **Çalıştırmalar** bu iş akışının çalıştırmalarını listeler. **Talimatlar** adımları sade sözlerle ve numaralı listeler; hazır bir şablonun yapay zekâ adımı ne yaptığını tek cümleyle söyler, altındaki "Modele giden talimat" talimatı açar (bunlar İngilizcedir; cevap seçtiğiniz dilde gelir). Böyle bir cümlesi olmayan adım talimatını gösterir (üç satır, sonra "devamı"). Kendi iş akışınızda "Talimatı düzenle" talimatı yerinde değiştirip kaydeder; cümle o zaman silinir, çünkü yeni talimat için yanlış olabilir. Adımların altında **"Değişikliği anlatın"** kutusu vardır: neyin değişmesi gerektiğini kendi sözlerinizle yazın ve "Değişikliği hazırla"yı seçin. Bir model (kurulu araçlarınızın otomatik seçimi; kutu adını söyler) iş akışını mevcut dosyasından ve cümlenizden yeniden yazar; döküm "Anlat, oluşturayım"daki gibi görünür. Önce değişen adımlar gösterilir: yeniler "Yeni", değişenler "Değişti" olarak işaretlenir, kaldırılan adımların adı yazılır; henüz hiçbir şey kaydedilmez. "Değişikliği kaydet" kendi iş akışınızı yerinde kaydeder; hazır bir şablonda düğme "Kopyam olarak kaydet"tir: sonuç ilk boş `<kimlik>-copy` adıyla, `based_on` belirtilerek kendi iş akışınız olur ve hazır şablon hiç değişmez. "Vazgeç" iş akışını olduğu gibi bırakır. Bir değişiklik istemediğiniz şeyleri korur: her adım kendi modelini tutar (ilkini denetleyen ikinci bir model de), mevcut talimatlar dillerini ve ifadelerini, tuval de düzenini korur. Denetimi geçmeyen bir sonuç önerilmez. Kutunun altında: "Görsel düzenleyicide aç" ve katlı olarak çizim ile YAML (sizin iş akışlarınızda orada bir YAML düzenleyicisi vardır). Bölümlerin yanında favori yıldızı ve "⋯" bulunur: "Görsel düzenleyicide aç" (hazır bir şablon kaydedilmemiş kendi kopyanız olarak açılır), "Çoğalt" (ilk boş `<kimlik>-copy` adıyla kendi kopyanız; geldiği şablonu ve sürümü `based_on` içinde kaydeder; hazır şablonun sonraki bir güncellemesi onu hiç değiştirmez), "YAML olarak indir", "Paylaş" ve "Sil" (yalnızca sizin iş akışlarınız). "Yeni iş akışı" (boş bir tane) ve "İçe aktar" (bir iş akışı dosyası) "Ne yapmak istiyorsunuz?" kutusunun altındadır.
- **Çalıştırmalar**: geçmişte bir kaydı arayıp seçtiğinizde ayrıntısı açılır. Çalıştırmalar bağlantısıyla listeye dönebilirsiniz. Ayrıntıda akışı canlı (düzenleyicinin tuvali, salt okunur; her kutu durumunun rengiyle), her düğüm için bir ilerleme satırı, sonuçlar (biçimli okuyun, başka bir çalıştırmayla karşılaştırın, düzenleyip dışa aktarın: aşağıda "Bir çalıştırmanın sonuçları") ve seçili düğümün paneli: çıktıları (okuyucuda okuyun ya da indirin), modele gönderilen istem, onayla ya da reddet, yeniden dene. Çalışan her şeyin listede bir durdurma düğmesi (■) vardır. "Devam ettir" başarısız, iptal edilmiş ya da yarıda kalmış bir çalıştırmayı sürdürür; "İptal et" durdurur; "Yeniden çalıştır" aynı iş akışının Çalıştır bölümünü açar.
- **Kurulum**: beş bölüm; her seferinde biri görünür. Menü, bölümlerin üstünde yan yana duran kartlardır. Her bölümün adresi vardır (`#setup`, `#setup/models`, `#setup/tools`, `#setup/workflows`, `#setup/keys`); her kart bölümün durumunu adının altında gösterir, örneğin "4 hazır" ya da "5/8 kurulu". İlk bölüm **"Yapay zekâ hesapları"**, "Hangi yapay zekâ hesabınız var?" sorusu ve bir başlangıç kutusuyla başlar (aşağıdaki "Kurulumun ilk sorusu" bölümüne bakın). Soru cevaplanınca her yapay zekâ aracı için bir kart gelir, satırda iki tane (`mehteran.common.tools`, `mehteran.common.runtime`): kurulu ve oturum durumu, "Eksikleri kur" (PDF okuyucu ve seçilen hesabın aracı; hesap seçilmediyse şablonların kullandığı araçlar), her araç için kurma düğmesi, oturum açma yolları (hesap; Codex ve Gemini için API anahtarı da), "Dene" ve son kullanım sınırı. Her kart aracı kullanan şablonları adlarıyla söyler. Araçlar `<kod klasörü>/.runtime` içine kurulur. Yalnızca "Oturum açık" ve "Kurulu" başarı etiketidir (`badge good`). Hesap bunların altında düz metindir (örneğin "Claude aboneliği"; Codex'in satırı, aracın kendi İngilizce çıktısı değil, arayüz dilinde "ChatGPT hesabı" ya da "API anahtarı"dır). Yalnızca "API anahtarı (ücretli)" bir uyarı etiketi olarak kalır (aşağıdaki "İş akışlarının yapay zekâ araçları" bölümüne bakın). Yapılandırma dosyasının yolu "İş akışı ayarları" bölümünün sonunda "Yapılandırma ayrıntıları" altında katlıdır. Her kart "Gerekli" (seçilen hesabın aracı ve PDF okuyucu; hesap seçilmediyse bir şablonun kullandığı araçlar ve PDF okuyucu) ya da "İsteğe bağlı" olarak işaretlidir. Hazır bir araç yalnızca adını, tek bir durum satırını, kalan kullanımını ve "Dene"yi gösterir; gerisi "Ayrıntılar" altındadır. Öteki bölümler:
  - **"İş akışı ayarları"**: dört parça hâlinde iş akışlarının yapay zekâ araçları (`app.js` `drawProviders`), sonra "Arka planda çalıştır" (aşağıya bakın). (1) "Model sırası": `auto` seçiminin sırayla denediği modeller, ↑ ↓ ✕ ve "Sıraya ekle" ile; altında şu anki otomatik seçimin satırı ("Otomatik: <araç> · Gönderildiği yer: <sağlayıcı>") ve katlı olarak "Hızlı, güçlü ve yalnızca yerel seçimler" (`auto:fast`, `auto:strong` ve `auto:local` için şu anki seçim ve anlamları). (2) "Araç başına ayarlar": her araç için bir satırlık tablo: "Sağlayıcı", "Durum", "Aynı anda" (aynı anda yapılacak çağrı sayısı) ve "API anahtarı" ("API anahtarına izin ver (ücretli)"). (3) "Zamanlanmış ve toplu çalıştırmalar": "Zamanlanmış ve toplu çalıştırmalarda aboneliklere ve ücretsiz hesaplara izin ver" (bkz. "Abonelikler ve sağlayıcı koşulları"). (4) "Yerel sunucu (OpenAI uyumlu)", ayrıca katlı. Panel kalan kullanımı göstermez: o, araç kartlarında ve üst çubuktaki göstergededir.
  - **"Yerel modeller"**: Ollama kartı: durum; sürümü, kaynağı ve klasörü söyleyen bir onaydan sonra kurulum; İptal düğmesiyle kurulum günlüğü; modelleri açılıp kapanan üç bölümde. Bir bölüm bıraktığınız gibi açık ya da kapalı kalır.
    - "Kurulu modeller (N)" (açık), her biri "Sohbet" (bu modelle yeni bir sohbet; gömme modelinde yoktur) ve Sil düğmesiyle.
    - "Ollama'dan indir" (hiç model kurulu değilken açık gelir): bu bilgisayarın iyi çalıştırdığı önerilen modeller, boyutu, belleği ve dilleriyle; bu bilgisayar için büyük olanlar ya da sohbet için olmayanlar (gömme modelleri) "Diğer modeller (N)" altında katlı; Ollama'nın tüm kitaplığına bağlantı; adıyla başka bir model.
    - "Hugging Face'ten indir": bir bağlantı, ad ya da arama sözcüğü (bkz. "Hugging Face modelleri").
    - Aynı anda bir indirme yapılır, İptal düğmesiyle; ilerlemesi bölümlerin üstünde ve tıkladığınız satırda görünür. Bitince "Sohbet" yeni modelle bir sohbet açar.
  - **"Yerel araçlar"**: küçük araçlar bir listede. Her satırın başlığı aracın ne işe yaradığını söyler (örneğin "Taranmış PDF ve resimleri okuma"); altında aracın adı ve sürümü, yanında "Kurulu" ya da kurma düğmesi vardır. Kurulu bir aracın açıklaması ve ayarları "Ayrıntılar" altındadır. Önce PDF okuyucu (Poppler) gelir; kurulu değilken "Gerekli" işaretlidir (hesabı ve sınırı yoktur). Sonra hepsi isteğe bağlı olarak Tesseract OCR (onaydan sonra kurulum; kurulu dilleri tek satırda, "Diller: …", ötekiler "Dil ekle" altında katlı), Typst, Pandoc, konuşmayı metne çevirme (modelleriyle), qpdf, "Ajan adımları için tarayıcı" ve "Bu bilgisayarda resim" (her biri sürümü, indirme boyutunu, kaynağı ve klasörü söyleyen bir onaydan sonra kurulur; İptal düğmesiyle kurulum günlüğü).
  - **"Resim ve video servisleri"**: resim adımının (OpenAI, Gemini) ve video iş akışının anahtarları (bkz. "Sosyal medya video serisi").

  Yerel modeller, model seçilen her yerde "yerel" olarak işaretlidir. Mehteran çalışırken güncellendiyse bir uyarı bunu söyler; uyarıdaki "Yeniden başlat" sunucuyu yeni kodla yeniden başlatır ve sayfayı yeniler (bir çalıştırma ya da taslak sürerken reddedilir; bu düğmeden önce başlatılmış bir sunucu bir kez elle yeniden başlatılır).

Bir çalıştırma, iş akışı sayfasının Çalıştır bölümünde başlar (bir karttaki "Aç", düzenleyicideki "Çalıştır", bir çalıştırmadaki "Yeniden çalıştır": form o çalıştırmanın değerleriyle açılır, dosyalar hariç). Bölüm tek sütundur: "N adım · Talimatları gör", açıklama, girdiler (dosya girdisi bir yükleme alır), sonra katlı "Seçenekler": model girdileri, "Tüm adımlar için model" ve "Yalnızca bu bilgisayardaki modeller" (modeller kendiliğinden seçilir; açılınca bir model girdisi ayarlı araçları model ve düşünme düzeyi listeleriyle sunar), "Sonuçları şu klasöre de kaydet". Seçeneklerin altında: "Şimdi değil, zamanlayarak çalıştır" (dosya isteyen bir iş akışı neden zamanlanamadığını gösterir). En sonda: "Çalıştırmayı başlat" ve çalıştırmanın neyi çağıracağını söyleyen bir satır ("Çağrı sayısı: 4 · Claude Code"); tahminin tamamı "Ayrıntılar" altındadır. "Çalıştırmayı başlat" çalıştırmayı Çalıştırmalar sekmesinde açar.

**Çalıştır bölümündeki tahmin.** Çalıştır bölümü, düğmelerin üstünde, çalıştırmanın model çağrılarını başlamadan önce gösterir (`POST /api/templates/<source>/<id>/estimate {values}`; `mehteran/estimate.py`). Sayım yalnızca iş akışından ve seçilen modellerden yapılır; hiçbir dosya okunmaz, hiçbir model çağrılmaz. Model yerine ücretli bir bulut servisi kullanan bir adım (OpenAI ya da Gemini resmi, ElevenLabs sesi) adımların altında o servisle listelenir.

- "Çağrı sayısı": her adımın bir kez çalıştığı tek geçiş. Bir yapay zekâ adımı (`ai.cli`) 1 çağrıdır. Modele soran bir koşul (`operator: ai`) 1 çağrıdır. Bir "Denetle ve düzelt" adımı (`ai.refine`) 2 çağrıdır: metin ve bir denetim. Bir döngü (`ai.map`) her parça için 1 çağrı yapar; parça sayısı metne bağlıdır, bu yüzden pencere "her parça için 1 (en çok N parça)" der; N, adımın `max_items` değeridir.
- "Yeniden denemelerle en çok": üst sınır. Her adım bütün denemelerini kullanır (`retries` + 1; yedek modeli ya da `auto` modeli olan adımda başka bir modelle bir deneme daha), her döngü en çok parça sayısına ulaşır ve her `ai` koşulu iki kez sorar (yanıt açık bir evet ya da hayır değilse yeniden sorar). Kullanım sınırı beklemesi bir çağrıyı deneme harcamadan yineler; üst sınır bunu içermez.
- Her model için bir satır: araç, model adı, çağrıları ve aracın şu anki kullanımı (kullanım ipucuyla aynı veri: aracın bildirdiği değer, yoksa Mehteran'ın son 5 saatteki kendi sayımı). Formda başka bir model seçtiğinizde satır değişir.
- "Koşula bağlı adım": böyle bir adım yalnızca kendi dalı seçilirse çalışır; çalıştırma daha az çağrı yapabilir.
- Araçlar bir çağrının kullanım sınırından ne kadar harcadığını bildirmez. Bu yüzden pencere çalıştırma başına yüzde göstermez.

**Kutudaki seçenekler.** Siz kapatana kadar "Ne yapmak istiyorsunuz?" kutusundaki tek satır, yazmadan başlama yolları sunar: "Bir belgeyle çalış" `document-explainer` şablonunun Çalıştır bölümünü açar; "Örnek belgeyle deneyin" (ilk çalıştırmanıza kadar) onu, dosya alanında kısa, uydurma bir kira sözleşmesiyle açar: Türkçe arayüzde `mehteran/ui/sample-tr.md`, diğer bütün dillerde `sample-en.md`, `sample-lease.md` adlı dosya olarak. "Yaz ya da yanıtla" kitaplığı yalnızca altı yazı iş akışıyla gösterir; veri, eğitim ve araştırma kitaplığı o kategoriye süzer. Kutuda metin varken bu satır yerini önerilere bırakır. Yapay zekâ aracınız kurulu değilken ya da oturumu açılmamışken kutunun üstündeki uyarı şeridi Kurulum sekmesine götürür. `GET /api/welcome` yanıtı: `{show, choices: [{id, action, category, templates}]}`. Seçenekler ilk çalıştırmalardan sonra da kalır; onları yalnızca "Bir daha gösterme" kapatır (`PUT /api/welcome {"dismissed": true}`). Sunucu bunu tarayıcıda değil, `<veri>/configurations/library.json` dosyasında tutar (`welcome_closed`: `dismissed`; önceki sürümlerin ilk çalıştırmadan sonra yazdığı `used` değeri onları kapatmaz): tarayıcının deposu tek bir adrese ve porta aittir; bu seçim ise her tarayıcı ve port için geçerli olmalıdır.

**Kurulumun ilk sorusu.** Hesap seçilmemiş ve hiçbir yapay zekâ aracında oturum açılmamış bir kopyada Kurulum önce "Hangi yapay zekâ hesabınız var?" diye sorar (`setup.js` `choosePrimary`); dört seçenek vardır: "Claude" (Claude Pro veya Max aboneliği), "ChatGPT" (ChatGPT Plus veya Pro), "Google" (Google hesabı) ve "Aboneliğim yok" (bu bilgisayarda çalışan ücretsiz bir model; daha yavaş, yeterli bellek ister). Seçim `<veri>/configurations/providers.toml` dosyasına `primary` olarak kaydedilir (`claude`, `codex`, `antigravity` ya da `ollama`; `PUT /api/setup/primary`). Mehteran sonra o aracı model sırasının başına koyar (`ollama` için değil: bir Ollama girdisi bir model ister) ve eksikleri kurmaya başlar: o araç ve PDF okuyucu; "Aboneliğim yok" için PDF okuyucu ve Ollama. Başlangıç kutusunda (`onboarding`) sonra üç adım vardır:

1. "Araçları kurun": kurulumun ilerlemesi ve günlüğü. "Eksikleri kur" kurulumu yeniden başlatır.
2. Claude, ChatGPT ve Google için "Kullanılan araçlarda oturum açın"; seçilen araç için tek düğme: "Claude ile giriş yap", "ChatGPT ile giriş yap" ya da "Google ile giriş yap". Bir pencere ve tarayıcıda bir giriş sayfası açılır; sayfa oturum açmayı 10 dakika izler ve kendiliğinden güncellenir (terminal açılamıyorsa onun yerine oturum açma komutunu gösterir). "Aboneliğim yok" için "Bir model indirin" ve "Önerilen modeli indir (<ad>)": önerilenler arasında gömme (embedding) modeli olmayan ve bilgisayarın belleğinin en çok %60'ını isteyen son model; varsa arayüz dilindeki.
3. "İlk çalıştırmayı başlatın" ve "İş akışlarına git →".

Her şey hazır olunca kutu "Kurulum tamamlandı", "Hesap: <ad> · Değiştir" ve "İş akışlarına git →" gösterir. "Değiştir" seçimi temizler (`primary` `""`) ve soruyu, bir araçta oturum zaten açık olsa da (sayfa yeniden yüklenene kadar) yeniden gösterir. Bu soru gelmeden önce kurulmuş, bir araçta oturumu açık bir kopyaya soru sorulmaz: Kurulum önceki kuralı sürdürür (bir şablonun kullandığı her araç gerekir).

### İş akışı kurma: başlangıçlar, "Anlat, oluşturayım", uyarılar, "Bu adımı dene"

- **Yeni iş akışı** yalnızca adı sorar. Kimlik addan üretilir ("Haftalık İş Raporu", `haftalik-is-raporu` olur; harfler kitaplık aramasındaki gibi sadeleştirilir; kimlik doluysa sonuna sayı eklenir). O pencerede "Gelişmiş ayarlar" altında başka bir kimlik yazabilirsiniz.
- **Boş tuval** üç başlangıç sunar: "Belge oku → Yapay zekâ → Kaydet", "Yazdığım metin → Yapay zekâ → Kaydet" ve "Anlat, oluşturayım". Bir başlangıç; adımları, bağlantılarını ve çalıştırma formunun girdilerini (dosya ya da metin, model, cevabın dili) tek adımda ekler; "Geri al" boş tuvali geri getirir. İlk adımdan önce hiçbir şey sorun olarak gösterilmez.
- **Bir adımın modeli** tek bir listedir: çalıştırma formunun model girdileri, otomatik seçimler ve araçlar. "Ayrıntılar" altında: aracın modeli ve düşünme seviyesi (her biri bir listeden), yazılı değer (listelerde olmayan bir ad için) ve "Bu modeli dene".
- **Palet** adım türlerini listeler; katlıyken (1680 pikselden dar pencerede var olan bir iş akışı) onu açan tek bir "+ Adım ekle" düğmesidir.
- **Adım ekleme** (palette tıklama): yeni adım, seçili adıma, seçili adım yoksa en son eklenen adıma bağlanır (o adım metin veriyorsa) ve onun sağına yerleşir. Tuvale sürüklenip bırakılan adım yalnızca seçili adıma bağlanır. Model alan bir adım, çalıştırma formunun model girdisini kullanır (yoksa oluşturulur). Bunların hepsi tek bir "Geri al" adımıdır.
- **Sorunlar ve uyarılar** adımı başlığıyla, alanı etiketiyle anar; tıklayınca o alan açılır. Sorun çalıştırmayı engeller. Uyarı engellemez: iş akışı denetimden geçer ama büyük olasılıkla istediğinizi yapmaz. Uyarılar şunlardır: kendisine hiçbir şey bağlı olmayan ve talimatı çalıştırma formundaki bir alanı kullanmayan adım; sonucu kullanılmayan adım; kaydetme adımı da sonucu da olmayan iş akışı. Çalıştır bölümü de uyarıları gösterir. Hazır şablonların hiçbirinde uyarı yoktur (`tests/test_mehteran_drafting.py`).
- **İki dilli metinler**: ad, açıklama ve etiketler için arayüz dilinde tek alan vardır. Öteki dilin metni (Türkçe ya da İngilizce) "Gelişmiş ayarlar" altındadır; oraya bir şey yazana kadar aynı metin kullanılır.
- **"Ne yapmak istiyorsunuz?"**: İş akışları sekmesinin en üstündeki kutu; başlamanın tek yeri. Ne yapmak istediğinizi yazın. Siz yazarken metnin altında uyan en çok üç hazır iş akışı görünür (kendi akışlarınız da); tıklayınca çalıştırma formu açılır. Bunun için hiçbir modele sorulmaz: sayfa, sözlerinizi iş akışlarının Türkçe ve İngilizce ad ve açıklamalarıyla karşılaştırır. Hiçbiri uymuyorsa ya da kendinizinkini istiyorsanız "İş akışını kur"u seçin. Model, kurulu araçlarınızın otomatik seçimidir; kutu adını yazar. İş, kutunun içinde "Durdur" düğmeli tek bir satır olarak görünür; altında açık olarak "Yapay zekâ aracının dökümü": aracın yazdıkları ve araç kullanımları, çalışırken günlüğünden canlı olarak (ilk satır gelene kadar "Yapay zekâ aracının ilk sözleri bekleniyor…"). Siz yukarı kaydırmadıkça sona uyar ve katlanabilir. Model iş akışını, her yapay zekâ adımının talimatıyla birlikte yazar (çağrılar aşağıdakiyle aynıdır). Denetimden geçen taslak hemen iş akışlarınıza kaydedilir ve sayfası Çalıştır bölümünde **"Şunu kurdum"** kartıyla açılır: adımlar ve talimatları ("Talimatı düzenle" birini yerinde değiştirir), "Değiştir: …" (tek cümle, örneğin "daha kısa yazsın": model iş akışını mevcut dosyasından ve bu cümleden yeniden yazar; denetimden geçen sonuç onun yerini alır, geçmezse iş akışı olduğu gibi kalır), "Tamam, böyle kalsın" (kartı kapatır) ve "Sil". Siz başlatana kadar hiçbir şey çalışmaz. Denetimden geçmeyen taslak, sorunlarıyla birlikte düzenleyicide açılır.
- **Görsel düzenleyicide "Değişikliği anlatın"**: hiçbir adım seçili değilken iş akışı panelinin "Genel" sekmesinde, Talimatlar bölümündeki kutunun aynısı vardır. Model iş akışını düzenleyicideki hâliyle, kaydedilmemiş değişikliklerinizle birlikte alır (en çok 60.000 karakter YAML). Denetimden geçen değişiklik, düzenleyicideki iş akışının yerine tek bir "Geri al" adımı olarak geçer; "Kaydet"i seçene kadar hiçbir şey kaydedilmez. Kimlik, yazar, `based_on`, gizlilik ayarı ve kalan adımların yerleri değişmez. Model çalışırken iş akışını düzenlerseniz cevabı uygulanmaz. `privacy: local` olan bir iş akışı yalnızca yerel bir modele gönderilir. Çalıştırma formunun bir alanını değişiklikten önce bir adım kullanıyor, sonra hiçbir adım kullanmıyorsa bir uyarı o alanı adıyla söyler: küçük bir model, örneğin adımın üzerinde çalıştığı metni düşürebilir. Talimatlar bölümündeki kutu ve "Değiştir: …" de aynı uyarıyı gösterir.
- **Boş tuvalde "Anlat, oluşturayım"**: iş akışının ne yapacağını yazın, modeli seçin; o model ilk taslağı yazar. Bu tek bir model çağrısıdır; cevap denetimden geçmezse sorun listesiyle bir düzeltme çağrısı daha yapılır. Taslak düzenleyicide kaydedilmemiş bir iş akışı olarak ve şu notla açılır: "<model> hazırladı. Her adımın talimatını kontrol edin, sonra çalıştırın." Kendiliğinden kaydedilmez ve çalıştırılmaz. Yine de denetimden geçmeyen taslak, sorunlarıyla birlikte YAML sekmesinde açılır. Taslağın her model adımı çalıştırma formunun bir model girdisini kullanır: bütün iş akışı için bir tane ya da farklı modeller isterseniz (örneğin arama için ucuz bir model, denetim için başka bir model) her rol için bir tane. Hiçbir adımın kullanmadığı model girdisi forma konmaz. Taslak son metni kaydeder; isterseniz daha önceki bir adımın sonucunu da (örneğin ilk adımın tablosunu Excel olarak, raporu sonda) kaydeder, her birini adını verdiğiniz biçimlerde (yoksa Markdown ve Word). Taslak bir `language` girdisi içerir ve yalnızca talimat biçiminde yazılır. Yazdıklarınız, her adımın istemi gibi, seçtiğiniz modelin aracına gönderilir.
- **"Bu adımı dene"** (bir yapay zekâ adımının talimatının ya da modele soran bir koşulun sorusunun altında) yalnızca o adımı, kaydedilmemiş değişikliklerinizle çalıştırır. Önceki adımların metinleri, bu iş akışının o adımları bitmiş son çalıştırmasından (panel hangi çalıştırma olduğunu söyler) ya da yapıştırdığınız bir örnek metinden gelir. Panel modeli, aracının kullanımını ve ardından cevabı gösterir. Tek bir model çağrısıdır; kullanım sayfasına sayılır; hiçbir şey kaydedilmez ve kaynak çalıştırma değişmez.

Nasıl çalışır: `mehteran/drafting.py`. Taslak isteminde düğüm türlerinin kayıt defterinden üretilen özeti (`nodes.REGISTRY`; `GET /api/node-types` ile aynı veri), kurallar, iki örnek dosya ve veri etiketleri arasında sizin anlatımınız bulunur. İki özellik de sunucunun işleridir (`POST /api/editor/draft`, `POST /api/editor/try`; durum ve canlı günlük `POST /api/editor/jobs/<id>`, durdurma `POST /api/editor/jobs/<id>/cancel`); model çağrısı, bir çalıştırmanın adımı gibi kendi sürecinde yapılır, bu yüzden "Durdur" aracı da sonlandırır. Uyarıları `schema.warnings()` üretir.

### Mehter takımı: her adım türünün bir çalanı

Mehteran, yapay zekâ araçlarınızı birlikte çalan bir mehter takımı gibi yönetir. Her adım türünün bir çalanı vardır. Çalan; düzenleyicide, Talimatlar sekmesinde ve çalıştırma sayfasında adımın üzerinde durur; seçili adımın paneli çalanın adını ve işini de yazar. O anda çalışan adımın çalanı hareket eder (sisteminizde hareketi azaltma açıksa etmez).

| | Çalan | Adım | Neden |
|:-:|---|---|---|
| <img src="assets/band/sancaktar.svg" width="56" alt=""> | **Sancaktar** | Belge metni çıkar | Takımın önünde yürür: metin bu adımla gelir. |
| <img src="assets/band/zurnaci.svg" width="56" alt=""> | **Zurnacı** | Yapay zekâ adımı | Ezgiyi zurna çalar: metni model yazar. |
| <img src="assets/band/davulcu.svg" width="56" alt=""> | **Davulcu** | Her parça için yapay zekâ (döngü) | Aynı vuruş yeniden ve yeniden: her parça için aynı talimat. |
| <img src="assets/band/nakkareci.svg" width="56" alt=""> | **Nakkareci** | Denetle ve düzelt; Masraf tablolarını doğrula | Nakkare bir çift küçük davuldur: biri yazar, öteki denetler. |
| <img src="assets/band/zilci.svg" width="56" alt=""> | **Zilci** | Metinleri birleştir | İki zil tek ses çıkarır: birkaç metin tek metin olur. |
| <img src="assets/band/cevgenci.svg" width="56" alt=""> | **Çevgenci** | Koşul | Çevgenin iki yanda birer kolu vardır: akış bir yola ya da ötekine gider. |
| <img src="assets/band/mehterbasi.svg" width="56" alt=""> | **Mehterbaşı, şef** | İnsan onayı | Takım işareti bekler. Onayda işareti siz verirsiniz. |
| <img src="assets/band/borucu.svg" width="56" alt=""> | **Borucu** | Belge olarak kaydet; X'te paylaş | Boru duyurur: sonuç iş akışından çıkar. |
| <img src="assets/band/koscu.svg" width="56" alt=""> | **Köscü** | Resim oluştur; Video oluştur; video serisi adımları | Kös en büyük davuldur: resim, ses ve video. |
| <img src="assets/band/tugcu.svg" width="56" alt=""> | **Tuğcu** | Tarayıcı ajanı | Takımdan önce gider: ajan web sitelerine çıkar. |

Sohbet sekmesinde Mehterbaşı, takımı yöneten modeldir. Oradaki küçük çalgılar (davul, zurna, boru, kös) bir adım türünü değil, yanıtı yazan aracı gösterir.

Her çalan, kalem kâğıttan hiç kalkmamış gibi, logonun kobalt mavisiyle tek bir çizgidir. Çalanlar `mehteran/ui/band.js` dosyasında çizilir: `BAND` kalemin geçtiği noktaları tutar, `PLAYERS` her adım türüne çalanını verir. Orada bir değişiklikten sonra `node scripts/band_svg.js` çalıştırın: boş sayfaların takımını ve bu tablonun resimlerini yeniden çizer.

### Bir çalıştırmanın sonuçları: okuma, karşılaştırma, düzenleme, dışa aktarma

- **Okuma**: çalıştırma bitince ilk metin sonucu sonuçlar kutusunda biçimli olarak ve "Tamamını aç" (okuyucu) düğmesiyle gösterilir; üstünde iş akışının kaydettiği her dosya için bir indirme vardır ("↓ Word", "↓ Markdown", …). Diğer Markdown sonuçlarının her biri için bir düğme vardır (adı okuyucuyu açar, "↓" indirir); bir adımın çıktıları da aynı okuyucuda açılır. `.md` sonucu biçimli gösterilir: başlıklar, paragraflar, kalın, italik, üstü çizili, madde ve numaralı listeler, alıntılar, kod, GFM tabloları, bağlantılar, yatay çizgiler ve şekiller (aşağıda). "Biçimli / Düz metin" görünümü değiştirir; tarayıcı seçimi hatırlar. Paragraf içindeki satır sonu, dışa aktarılan belgelerdeki gibi korunur. Her blok kendi yönünü bulur (`dir="auto"`): arayüz dili ne olursa olsun Arapça bir paragraf sağdan sola, İngilizce bir paragraf soldan sağa okunur; liste, alıntı ve tablo, metnindeki ilk harfin yönünü alır. Bağlantı yalnızca `http` ya da `https` adresini yeni sekmede açar (`rel="noopener noreferrer"`); başka bir adresin yalnızca metni kalır. Sonuçtaki ham HTML metin olarak kalır. Gösterici `mehteran/ui/markdown.js` dosyasıdır: sayfayı yalnızca DOM çağrıları ve metin düğümleriyle kurar (HTML dizesi yok).
- **Şekiller**: `figure` ile işaretlenmiş çitli bir kod bloğu tek bir JSON nesnesi taşır; Mehteran bunu okuyucuda ve HTML dışa aktarımında SVG şekil olarak çizer. Model yalnızca veri yazar, işaretleme yazmaz: `{"type": "plot", "alt": "…", "x": [-6, 6], "y": [-4, 8], "grid": 1, "items": [...]}` bir koordinat düzlemidir; öğeleri `{"fn": "0.5(x - 2)^2 - 3"}` (x'in bir fonksiyonu: sayılar, `x`, `+ - * / ^`, parantezler, `sqrt abs sin cos tan exp ln log`, `pi`; elle ayrıştırılır, asla kod olarak çalıştırılmaz), `{"line": [[x, y], …], "closed": true, "fill": true}`, `{"points": [[x, y, "A"], …]}`, `{"circle": [x, y, r]}` ve `{"text": "8 cm", "at": [x, y]}` olur; `"axes": false` eşit ölçekli bir geometri şekli yapar. `{"type": "bar", "alt": "…", "bars": [["Pzt", 12], …]}` bir sütun grafiğidir. `alt` (zorunlu) ekran okuyucular için açıklamadır. Word, PowerPoint, PDF ve EPUB şekli resim olarak koyar (Word ve PowerPoint bunun için Typst ister; Typst şekli PNG olarak çizer, Typst yoksa açıklama italik görünür); e-posta açıklamayı gösterir. Geçerli bir şekil olmayan blok kod bloğu olarak kalır. Kurallar `mehteran/common/figure.py` (dışa aktarım) ve `mehteran/ui/markdown.js` (okuyucu) içindedir; `tests/test_mehteran_figure.py` ikisinin aynı şekli çizdiğini denetler. HTML dışa aktarımı cevap seçeneklerini de (tek paragrafta "A) …" ile "F) …" arası satırlar) kutulardan oluşan bir ızgara olarak gösterir. **Sınav alıştırma seti** şablonu şekil kullanır.
- **Karşılaştırma** (bitmiş bir çalıştırma, sonuçlar kutusunda "⇄ Karşılaştır"): çalıştırmanın sonucu, aynı iş akışının bitmiş başka bir çalıştırmasının aynı sonucunun (aynı çıktı kimliği) yanında gösterilir (aynı şablon; şablonsuz bir çalıştırmada aynı iş akışı kimliği). Öteki çalıştırmayı, birden çok sonuç varsa sonucu seçin. Farklı paragraflar vurgulanır ("Farklı paragrafları vurgula"; biçimli görünümde). Dar pencerede iki sonuç alt alta durur.
- **Düzenleme** (okuyucuda "✎ Düzenle"): solda metin, sağda biçimli önizlemesi (dar pencerede yalnızca metin). "Kaydet" düzenlenmiş sürümü çalıştırmanın yanına `<çalıştırma>/edited/<düğüm>.<ad>.md` olarak yazar; özgün çıktı hiç değişmez. Okuyucu bundan sonra "Özgün" ve "Düzenlenmiş" sürümleri (önce düzenlenmişi) ve son düzenleme saatini gösterir. Kaydedilmemiş değişiklikler Esc ya da "Kapat" ile sorulmadan kaybolmaz. Yalnızca bir adımın Markdown çıktıları (`nodes/<düğüm>/<ad>.md`) düzenlenebilir, en çok 1 MB.
- **Dışa aktarma** (düzenlenmiş bir sürüm, "Düzenlenmişi dışa aktar"): Markdown, Word, HTML, PDF ya da EPUB; dışa aktarma adımının kendi koduyla yapılır (`nodes.export_document`, `document.export` düğümünün kodu): Word Mehteran'ın dönüştürücüsüyle (Pandoc kuruluysa ve metinde formül varsa Pandoc ile), PDF Typst ile, EPUB Pandoc ile. Başlık iş akışının adıdır; dil, çalıştırmanın ilk `language` girdisidir (yoksa İngilizce). Dosya `<çalıştırma>/edited/<düğüm>.<ad>.<biçim>` olarak kaydedilir ve indirilir. Aracı kurulu olmayan bir biçim, neyin kurulacağını söyler ("PDF için Typst gerekli. Kurulum sekmesinden Typst'i kurun.").

API (her çalıştırma yolu gibi oturum anahtarıyla; `<çıktı>`, özgün çıktının çalıştırma klasöründeki yoludur, örneğin `nodes/report/text.md`):

- `GET /api/runs/<çalıştırma>/edits/<çıktı>` → `{path, exists, text, modified, limit}`.
- `PUT /api/runs/<çalıştırma>/edits/<çıktı>` `{text}` → `{path, exists, size, modified}`. UTF-8 olarak 1 MB'tan büyük metin: 413.
- `POST /api/runs/<çalıştırma>/edits/<çıktı>` `{format}` → `{path, size}`. Bilinmeyen biçim: 400; henüz kaydedilmemiş: 404; eksik araç: neyin kurulacağını söyleyen 400.
- Bir adımın Markdown çıktısı olmayan, çalıştırma klasörünün dışına çıkan bir yol ya da başka bir yere bağlantı olan bir `edited` klasörü: 404. Düzenlenmiş dosyalar çalıştırmanın dosyalarıdır: "Tüm dosyalar" listesinde görünür, ötekiler gibi indirilir.

### Çalıştırma geçmişi, toplu çalıştırma, klasöre kaydetme, paylaşma

- **Liste** (Çalıştırmalar sekmesi): bir arama alanı (iş akışının adında, çalıştırmanın adında ve notunda, ana girdisinde, kimliğinde ve durumunda arar; büyük/küçük harf ve aksanlar yok sayılır) ve her iş akışı için bir grup; grubun başlığına tıklayınca grup katlanır (tarayıcı bunu hatırlar). Her satır çalıştırmanın ana girdisini gösterir: ilk dosyasının adını, yoksa ilk metin ya da adres girdisinin ilk 40 karakterini. Ad verdiğiniz bir çalıştırma o adı gösterir.
- **Ad ve not** (çalıştırmanın sayfasında "✎ Adlandır"): bir ad (en çok 120 karakter) ve bir not (en çok 2000). Ad, listede ve sayfada iş akışının adının yerine geçer; not başlığın altında ve satırın ipucunda görünür. `PUT /api/runs/<çalıştırma>/label {label, note}`; boş metin onu kaldırır.
- **Sil** (bitmiş bir çalıştırmanın sayfasında "Sil"): onay penceresi çalıştırma klasörünün boyutunu söyler. Çalıştırmanın satırları ve `executions/<çalıştırma>` klasörü silinir; model çağrılarının kullanım kayıtları kalır. Sırada bekleyen, çalışan ya da onay bekleyen, ya da kilidini (`executions/<çalıştırma>/.lock`) başka bir sürecin tuttuğu bir çalıştırma silinmez: önce durdurun. Yalnızca veri klasörünün içindeki yollar silinir; çalıştırma klasöründeki bir bağlantı (link) izlenmez, yalnızca bağlantının kendisi silinir. `DELETE /api/runs/<çalıştırma>` (`{"dry_run": true}`: yalnızca `{size, deletable}`).
- **Eski çalıştırmaları sil…** (arama alanının altında): 30, 90 ya da 365 günden eski. Pencere önce kaç bitmiş çalıştırma ve kaç bayt olduğunu söyler; çalışanlar korunur. `POST /api/runs/cleanup {days, dry_run}`.
- **Bitmiş bir çalıştırmanın sayfası**: çizim, adımlar ve canlı günlük tek satıra katlanır ("4/4 adım · 1 dk · akışı göster"); yer sonuçlara kalır. Başarıyla bitmeyen bir çalıştırma açık kalır (adımları orada yeniden denenir). Başarısız bir çalıştırma en üstte hangi adımda durduğunu, nedenini ve ne yapacağınızı söyler (devam ettirme, başka modelle devam etme ya da Kurulum sekmesinde oturumu kontrol etme); o adımın ayrıntıları açık gelir.
- **Eksik araçlar** ("Çalıştırmayı başlat"a basınca, zamanlarken de): bir adım ya da seçilen bir dosya kurulu olmayan bir araca ihtiyaç duyuyorsa bir pencere o aracı boyutu, kaynağı ve ona ihtiyaç duyan adımlarla gösterir. "Kur ve başlat" araçları sırayla kurar, sonra çalıştırmayı başlatır; "Kurmadan başlat" hemen başlatır; "Vazgeç" süren kurulumu durdurur (PDF okuyucunun kurulumu tamamlanır). Liste adımlardan ve dosya adlarından çıkarılır; iş akışı dosyasına bir şey yazmak gerekmez: PDF okuma, metin tanıma, konuşmayı yazıya çevirme, Pandoc, Typst, FFmpeg, ajan adımlarının tarayıcısı ve bu bilgisayarda resim. Yapay zekâ araçları bu listede yoktur. Yalnızca adımın anlayabileceği bir eksik (PDF'in taranmış olduğu) o adımı durdurur; çalıştırmanın sayfası "Kur ve sürdür" düğmesini gösterir. Kod: `mehteran/needs.py`, `mehteran/ui/needs.js`.
- **Her dosya için ayrı çalıştır** (Çalıştır bölümünde, tek dosyalık bir girdinin altında): en çok 50 dosya seçin; her biri, öteki girdiler aynı kalarak sıraya alınmış bir çalıştırma olur. Liste onları ilerlemesiyle tek bir toplu çalıştırma satırı olarak gösterir ("2/5 bitti"); açınca çalıştırmalar görünür. Bir toplu çalıştırmanın en çok 2 çalıştırması aynı anda çalışır (sağlayıcı başına bir sınır henüz yok); ötekiler "sırada" bekler. Penceredeki tahmin, çağrıları dosya sayısıyla çarparak gösterir. `POST /api/runs`, `"batch": {"input": "<dosya girdisi>", "files": [<yükleme kimlikleri>]}` ile `{batch, ids, id}` döndürür. Bir toplu çalıştırmanın sıradaki çalıştırmaları sunucu yeniden başlayınca yeniden başlatılır.
- **Sonuçları şu klasöre de kaydet** (Çalıştır bölümünde, toplu çalıştırmada da): klasörü seçiciden seçin (Sohbet altında "Projeler" bölümüne bakın). Sunucu denetler: var olan, yazılabilir bir klasörün mutlak yolu olmalı; bir sistem klasörü (`/`, `/etc`, `/usr`, `/System`, `/Library`, `~/Library`, `C:\Windows`, `Program Files`...), Mehteran'ın kendi klasörü ya da veri klasörü olmamalı. Bir klasör ilk kez kullanılırken pencere onay ister; sonra klasör bu iş akışı için hatırlanır (`<veri>/configurations/output_folders.json`). Sonuçlar yalnızca çalıştırma başarıyla bitince kopyalanır: iş akışının sonuçları (sonuç tanımlamamışsa adımlarının kaydettiği dosyalar). Hiçbir dosyanın üzerine yazılmaz: var olan bir ada " (2)", " (3)"... eklenir. Toplu çalıştırmanın bir çalıştırması dosyasının adını başa koyar ("fatura-3 - rapor.docx"). Çalıştırmanın sayfası dosyaların nereye gittiğini ya da neden kaydedilemediğini söyler. `GET /api/output-folders/<kaynak>/<kimlik>`, `POST /api/output-folders/check {path}` → `{path, problem, confirmed}`; `POST /api/runs`, `output_dir` ve `output_confirmed` alır.
- **Paylaş** (bir iş akışının sayfasında "⋯", "Paylaş"): `<kimlik>.mehteran.yaml` dosyasını indirir: iş akışı dosyası, yazdığınız isteğe bağlı bir adla `author` ve hazır bir şablonsa `based_on: builtin:<kimlik>@<sürüm>`. `GET /api/templates/<kaynak>/<kimlik>/share?author=<ad>`.
- **Önizlemeyle içe aktarma**: "İçe aktar" (YAML'ı yapıştırın ya da bir dosya seçin) ya da kütüphaneye bırakılan bir `.yaml` dosyası önce bir önizleme açar: açıklama, yazar, çizim, girdiler, iş akışının burada nelere ihtiyaç duyduğu (her model, aracı ve aracın kurulu ve oturumu açık olup olmadığı; Typst ya da Tesseract gibi yerel araçlar; web sayfası okuyup okumadığı), modellere göndereceği bütün talimatlar ve sorunları. "Akışlarıma ekle" onu içe aktarır; kimliği kullanılıyorsa yeni bir kimlik ister. Denetim, her içe aktarmada olduğu gibi kimlik bilgilerini reddeder. `POST /api/templates/preview {yaml}`, `POST /api/templates/import {yaml, id}`.
- **Kullanım kılavuzu** (alt bilgideki "Kılavuz") bir Markdown sonucu gibi biçimli gösterilir.

## Diller

Bütün diller tek bir listededir: `mehteran/languages.json` (dil kaydı). Bir kayıtta dilin kodu, kendi adı, İngilizce adı, bayrağının ülke kodu ve yazı yönü vardır: `{"code": "ar", "native": "العربية", "english": "Arabic", "flag": "sa", "dir": "rtl", "ui": true}`. Mehteran sayfası ve iş akışları bu listeyi kullanır (`mehteran/languages.py`, `GET /api/languages`).

- **Arayüz dilleri** (`"ui": true`): Türkçe, English, العربية, Deutsch, Français, Español, Português, Italiano, Русский, فارسی, اردو, Bahasa Indonesia, Bahasa Melayu, Azərbaycanca, Bosanski, Shqip, 简体中文, 日本語. Sağ üstteki dil düğmesiyle seçilir: bayraklı bir liste ve bir arama alanı açılır (dilin adını herhangi bir dilde ya da kodunu yazın). Klavye çalışır: Enter, Boşluk ya da ↓ listeyi açar, ↑ ↓ gezdirir, Enter seçer, Esc kapatır. Seçim tarayıcıda saklanır. Arapça, Farsça ve Urduca sayfayı sağdan sola çevirir (`<html dir="rtl">`); iş akışı çizimi, kod ve günlükler soldan sağa kalır.
- **Tam ve kısmi diller**: Türkçe ve İngilizcede her metin vardır. Başka bir dilde metinlerin yalnızca bir bölümü olabilir; o dilde olmayan metin İngilizce gösterilir (sayfada da sunucu mesajlarında da). Bugün 18 dilin hepsinde arayüzün ve sunucu mesajlarının her metni vardır; `coverage` bunu gösterir. Düzenleyicideki adım ayarlarının etiketleri ve yardım metinleri yalnızca Türkçe ve İngilizcedir.
- **Bayraklar**: bayrak bir ülkenindir, dil değildir: bayrak yalnızca satırı bulmaya yardım eder, yanında her zaman dilin kendi adı yazar. Bayraklar bu programın SVG dosyalarıdır (`mehteran/ui/flags/<ülke>.svg`, flag-icons 7.2.3, MIT; lisans o klasördedir), çünkü emoji bayraklar Windows'ta görünmez. İnternetten hiçbir şey yüklenmez.
- **Bir iş akışının çıktı dili**: `language` türündeki bir girdi, kayıttaki bütün dilleri aynı bayraklı listede sunar. Bütün seçenekleri dil kodu olan (ve kimliğinde `lang` geçen) bir `choice` girdisi de bayraklı liste olarak görünür, yalnızca kendi seçenekleriyle. Çalıştır bölümü, iş akışı arayüz dilini sunuyorsa o dille açılır; sunmuyorsa iş akışının varsayılanıyla.

### Metinler nerede

| Metinler | Türkçe ve İngilizce | Öteki diller |
|---|---|---|
| Mehteran sayfası (`mehteran/ui/*.js` içinde `S("anahtar")`) | `mehteran/locales/tr.json`, `en.json`: `"ui"` | `mehteran/locales/<kod>.json`: `"ui"` |
| Sunucu ve komut satırı mesajları (`i18n.t("anahtar")`) | aynı dosyalar: `"messages"` | aynı dosyalar: `"messages"` |

Yalnızca bu iki metin grubu vardır (`"ui"` ve `"messages"`); ikisinde de İngilizce başvuru metnidir.

- `mehteran/i18n.py` içine `MESSAGES.update({...})` ya da `UI.update({"anahtar": {"tr": ..., "en": ...}})` olarak eklenen bir metin çalışmaya devam eder: yüklenen metinlerle birleştirilir ve o anahtarın öteki dillerini silmez. `python3 -m mehteran.i18n_tools absorb` böyle blokları dil dosyalarına taşır (`i18n.py` dosyasını başka kimse düzenlemiyorken çalıştırın).
- Sunucu dil dosyalarını başlarken okur: bir değişiklikten sonra yeniden başlatın (sayfa bunu söyler).
- Bir metin, İngilizce metindeki `{ad}` yer tutucularını korur.

```text
python3 -m mehteran.i18n_tools coverage              her dilde kaç metin var
python3 -m mehteran.i18n_tools missing de            Almancada eksik anahtarlar, İngilizce metinleriyle
python3 -m mehteran.i18n_tools missing de --json     aynısı, {"ui": {...}, "messages": {...}} olarak
python3 -m mehteran.i18n_tools merge de bitti.json   bu biçimdeki çevrilmiş bir dosyayı dil dosyalarına ekler
python3 -m mehteran.i18n_tools validate [de]         tr ve en tam mı, anahtarlar biliniyor mu, yer tutucular aynı mı
```

Yeni bir arayüz dili: `mehteran/languages.json` içindeki kaydına `"ui": true` yazın; sonra `missing <kod> --json`, değerleri çevirin, `merge`, `validate`.

## Yerel modeller (Ollama) ve metin tanıma (OCR)

İsteğe bağlıdırlar ve yalnızca siz isteyince kurulurlar (Kurulum sekmesi ya da aşağıdaki komutlar); arkalarından anlatılan Typst, Pandoc, konuşmayı metne çevirme (whisper.cpp ve ffmpeg) ve qpdf de öyle. Bilgisayarda zaten olan (PATH üzerindeki) her araç bulunur ve kullanılır; Mehteran'ın `.runtime` içindeki kendi kopyası önce gelir. Diğer araçlarla aynı `<kod klasörü>/.runtime` klasörüne gider; yönetici izni gerekmez.

**Ollama** modelleri bu bilgisayarda çalıştırır; hiçbir yere bir şey gönderilmez. Mehteran onu kendi `ollama` bağdaştırıcısıyla çağırır. Bir adım onu `ollama/<model>` olarak kullanır, örneğin `ollama/gemma3:4b`; çalıştırma formu kurulu modelleri sunar. Mehteran, Ollama'nın `127.0.0.1` (port 11434) üzerindeki HTTP arayüzünü kendi sistem istemiyle ve diğer modellerdeki veri etiketleriyle, aynı ayrı süreçte çağırır; iptal ve süre sınırı aynı çalışır.

- Zaten çalışan bir Ollama olduğu gibi kullanılır. Yoksa sistemdeki `ollama` (PATH, macOS uygulaması, Windows kurulumu), o da yoksa Mehteran'ın kurduğu. Bir çalıştırma ya da indirme gerektirince Mehteran `ollama serve` komutunu 127.0.0.1 üzerinde başlatır; Mehteran kapanınca, yalnızca onu Mehteran başlattıysa durdurur (günlüğü: `<veri>/jobs/ollama-serve.log`).
- Kurulum: Ollama 0.40.16, GitHub sürümünün resmî arşivi (`ollama-darwin.tgz`, `ollama-linux-amd64.tar.zst` / `-arm64`, `ollama-windows-amd64.zip` / `-arm64`); `mehteran/ollama.py` içinde yazılı SHA-256 özetleriyle denetlenir (sürümün `sha256sum.txt` dosyasından; GitHub'ın kendi özetleriyle aynı). Hiçbir kurulum betiği çalıştırılmaz. Linux'ta arşivi açmak için Python 3.14 ya da `zstd` programı gerekir.
- Modeller: kurulu olanlar (ad, boyut, tarih), önerilenler listesi (diskteki boyut, gereken bellek, diller, not; etiketler Ollama kayıt deposunda denetlendi), ilerlemesi görünen ve iptal edilebilen indirme (bir seferde bir tane), silme. İndirmeden önce bellek azsa uyarır, disk yetmiyorsa (zorlanmadıkça) reddeder. Modeller Ollama'nın kendi klasöründe kalır (`~/.ollama/models` ya da `OLLAMA_MODELS`).
- Hugging Face modelleri: Ollama bir GGUF modelini `hf.co/<kullanıcı>/<depo>:<etiket>` adıyla kendisi indirir; bir adım onu `ollama/hf.co/<kullanıcı>/<depo>:<etiket>` olarak kullanır. Adı Mehteran bulur (`mehteran/huggingface.py`): bir bağlantı ya da ad için deponun GGUF dosyalarını boyutları ve yaklaşık bellek gereksinimiyle listeler ve birini öne koyar (varsa ve bellek yetiyorsa Q4_K_M); arama sözcükleri ya da GGUF dosyası olmayan bir depo için en çok indirilen GGUF depolarını listeler. Kendi sayfasında izin isteyen bir modeli (Hugging Face hesabı kullanılmaz) ve birkaç dosyaya bölünmüş bir modeli (Ollama desteklemez) indiremez. Yazdığınız metin yalnızca "Bul"a basınca huggingface.co'ya gider; indirme de önce oradan boyutu sorar. Orada herkes model yayımlayabilir: bildiğiniz bir yayıncıyı seçin. `auto:local` önce Ollama'nın kendi kitaplığından bir model alır.
- Ayarlar: `<veri>/configurations/providers.toml` dosyasında `[providers.ollama]` altında `model` (varsayılan model) ve `options` (`num_ctx`, `temperature`, `top_p`, `seed`). Mehteran her çağrının bağlamını (`num_ctx`) kendisi boyutlandırır: istem artı cevap payı, en az 8192 jeton, en çok modelin üst sınırı (`/api/show`) ve belleğin izin verdiği değer (GB başına 1024 jeton, 4096 ile 131072 arası). `options` içindeki `num_ctx` önceliklidir. İstem yine de tüm bağlamı doldurursa (`prompt_eval_count`, `num_ctx` değerinin altında değilse), adım kesilmiş metinle cevap vermek yerine "belge bu model için çok uzun" hatasıyla durur: bir döngü adımı ya da daha büyük bağlamlı bir model kullanın.

**Tesseract OCR** taranmış PDF'leri ve resimleri okur. Bir PDF sayfası Poppler'ın `pdftoppm` programıyla resme çevrilir (300 dpi), sonra Tesseract okur.

- Kurulum: eksikse Poppler (ve micromamba) Mehteran'ın araç kurucusuyla (`mehteran/common/runtime.py`); Tesseract 5.5.4 conda-forge'dan (micromamba her paketi denetler) `.runtime/tesseract` içine (yaklaşık 460 MB: paket, aralarında `tur`, `eng`, `ara`, `fas` olan 125 dilin verisini kendisi getirir); yalnızca hâlâ eksik bir dil varsa `eng`, `tur`, `ara`, `fas` dil verileri `tesseract-ocr/tessdata_fast` deposunun 4.1.0 etiketinden, her biri `mehteran/ocr.py` içinde yazılı SHA-256 özetiyle denetlenerek, `.runtime/tessdata` içine. Kurulu bir Tesseract (örneğin Homebrew'unki) da kendi dilleriyle kullanılır. Osmanlıca için Tesseract modeli yoktur (`ota` bulunmuyor); Arap harfleri için `ara` ya da `fas` kullanın.
- Daha fazla dil, Kurulum sekmesinde sunulur ve yalnızca seçilince indirilir: `deu`, `fra`, `spa`, `ita`, `por`, `nld`, `rus`, `ell`, `aze`, `kmr` (Kurmancî), `urd`, `heb`, `hin`, `chi_sim`, `jpn`, `kor` (tessdata_fast 4.1.0, her biri SHA-256 özetiyle denetlenir; özetler etiketin git blob özetleriyle de karşılaştırıldı). conda-forge'un Tesseract'ı bunların çoğunu zaten getirir; yalnızca eksik olanlar indirilir. Seçim yapılmazsa `ocr-languages` eskisi gibi `eng tur ara fas` kurar.
- `document.extract`, `ocr` alır: `auto` (varsayılan: yalnızca bir PDF'in metin katmanı neredeyse olmayan sayfaları ve resimler), `always`, `never`; ve `ocr_languages` (`tur+eng`; boşsa kurulu olduğu ölçüde Türkçe ve İngilizce). Dosya girdileri resim de alır: `png`, `jpg`, `jpeg`, `tif`, `tiff`. Sınırlar: dosya başına 500 sayfa, sayfa başına 180 saniye; iptal çalışan programı durdurur. Tesseract yoksa, bazı sayfalarında metin katmanı olan bir PDF eskisi gibi okunur; tamamen taranmış olan, neyin kurulacağını söyleyen bir mesajla başarısız olur.

**Typst**, `document.export` adımının PDF'ini yapar (`formats: [pdf]`). Bir belgedeki diyagramları ve şekilleri de SVG gösteremeyen Word ve PowerPoint için PNG resim olarak çizer.

- Kurulum: Typst 0.15.1, GitHub'daki resmî sürüm arşivi (macOS arm64/x64, Linux x64/arm64, Windows x64/arm64; 14–22 MB) `.runtime/typst` içine; Arap harfleri için Amiri 1.003 yazı tipi (SIL Open Font License, 1 MB, `aliftype/amiri`) `.runtime/typst/fonts` içine. Her arşiv `mehteran/typst.py` içinde yazılı SHA-256 özetiyle denetlenir (özetler indirilen dosyalardan hesaplandı; GitHub'ın kendi özetleriyle aynı).
- Markdown, Typst biçimine çevrilir: başlıklar, paragraflar (Word ve HTML dışa aktarımındaki gibi satır sonu korunur), madde ve numaralı listeler (iç içe), alıntılar, kod blokları, tablolar (sütun hizalarıyla), yatay çizgiler, kalın, italik, üstü çizili, satır içi kod, `http(s)`/`mailto` bağlantıları ve dipnotlar (`[^n]` ve `[^n]: metin` satırı). Metnin her parçası Typst dosyasına bir dize olarak yazılır; metindeki hiçbir karakter Typst biçimlendirmesi ya da kodu gibi çalışamaz. Sayfa A4'tür, sayfa numaralıdır. Yazı tipleri: Libertinus Serif (Typst'in içinde; Türkçeyi karşılar) ve Arap harfleri için Amiri; soldan sağa bir belgedeki çoğunlukla Arapça bir paragraf sağdan sola dizilir; `lang` dili belirler (sağdan sola bir dil bütün belgeyi sağdan sola yapar). Başka yazılar (Çince, Japonca, İbranice...) bilgisayarda varsa onun yazı tipleriyle çıkar. LaTeX formülleri PDF'te metin olarak kalır (denklem için Pandoc ile Word kullanın).
- Typst yoksa `pdf` biçimli bir iş akışı hiçbir şey yazmadan "PDF için Typst gerekli. Kurulum sekmesinden Typst'i kurun." mesajıyla durur.

**Pandoc** (isteğe bağlı) belgeleri dönüştürür. Mehteran'ın kendi Word dönüştürücüsü varsayılan olarak kalır.

- Kurulum: Pandoc 3.14, GitHub'daki resmî sürüm arşivi (macOS arm64/x64, Linux x64/arm64, Windows x64; 27–44 MB, açılınca yaklaşık 190 MB; ARM Windows x64 sürümünü kullanır), `mehteran/pandoc.py` içindeki SHA-256 özetleriyle denetlenerek `.runtime/pandoc` içine. Pandoc her zaman `--sandbox` ile çalışır: bir belge ona başka dosya okutamaz, ağdan bir şey indirtemez.
- `document.export`: `formats: [epub]` Pandoc ister. `converter`: `auto` (varsayılan: Mehteran'ın kendi Word dosyası; Pandoc kuruluysa ve metinde LaTeX formülü, `$...$` ya da `$$...$$`, varsa Pandoc'unki: formüller gerçek Word denklemi olur), `builtin`, `pandoc` (her Word dosyası Pandoc ile). Tek başına `$5` formül sayılmaz.
- `document.extract`, `.odt` ve `.rtf` dosyalarını Pandoc ile okur (Markdown olarak; tablolar Markdown tablosu olur). EPUB ve Word girdisi eskisi gibi Pandoc'suz okunur.

**Konuşmayı metne çevirme** (whisper.cpp ve ffmpeg), ses ve video dosyalarındaki konuşmayı bu bilgisayarda yazıya döker.

- Kurulum: sabit sürümlü conda-forge paketleri `whisper.cpp=1.9.3` (yaklaşık 13 MB indirme) ve yalnızca bilgisayarda ffmpeg yoksa `ffmpeg=9.0.2` (sisteme göre kütüphaneleriyle yaklaşık 80–170 MB), `.runtime/speech` içine; micromamba her paketi denetler. conda-forge ikisini de macOS (arm64, x64), Linux (x64, arm64) ve Windows x64 için yapar; ARM Windows için yoktur. Ardından `base` modeli.
- Modeller: Hugging Face'teki resmî `ggerganov/whisper.cpp` deposunun çok dilli ggml modelleri, sabit `5359861c` sürümünden, her biri `mehteran/speech.py` içindeki SHA-256 özetiyle denetlenerek (özetler indirilen dosyalardan hesaplandı; deponun LFS özetleriyle aynı) `.runtime/whisper-models` içine: `tiny` (78 MB), `base` (148 MB), `small` (488 MB), `large-v3-turbo-q5_0` (574 MB, en doğrusu), `medium` (1,5 GB).
- `document.extract` şunları okur: `mp3`, `wav`, `m4a`, `ogg`, `opus`, `flac`, `aac`, `mp4`, `webm`, `mov`, `mkv`; ffmpeg 16 kHz tek kanallı WAV yapar, whisper.cpp metni yazar. Gelişmiş ayarlar: `speech_model` (`auto`: base, small, large-v3-turbo-q5_0, medium, tiny sırasıyla ilk kurulu olan; ya da bunlardan biri) ve `speech_language` (`auto` dili kendisi bulur; `tr`, `en`, `ar`, `fa`, `ur`, `de`, `fr`, `es`, `it`, `ru`, `az`, `nl`, `pt`, `zh`, `ja`). İptal çalışan programı durdurur. Araçlar ya da model yoksa adım neyin kurulacağını söyleyen bir mesajla başarısız olur.

**qpdf** bozuk PDF'leri onarır, parolasız açılan PDF'lerin şifrelemesini kaldırır. `document.extract` bir PDF'i okuyamazsa (pdftotext başarısız olursa) qpdf'e onarılmış bir kopya yazdırır ve onu okur; qpdf yoksa ilk hata geçerlidir. Kurulum: sabit sürümlü conda-forge paketi `qpdf=12.4.2` (yaklaşık 6 MB indirme) `.runtime/qpdf` içine.

conda-forge kurulumları (konuşmayı metne çevirme, qpdf) micromamba ister; yoksa Mehteran'ın araç kurucusu onu önce Poppler ile birlikte kurar (onay penceresi bunu söyler).

**Önerilen Ollama modelleri** arasında bir resim okuyan model (`qwen2.5vl:7b`, 6,0 GB) ve bir gömme (embedding) modeli (`bge-m3:567m`, 1,2 GB) de vardır, öyle etiketlidir. Mehteran'ın adımları henüz modele resim göndermez; gömme modeli de bir adımın modeli olamaz: ileride kullanılmak üzere listelenirler.

```
./mehter install-local ollama                     Ollama'yı kurar (sabit sürüm, denetlenmiş)
./mehter install-local ocr [tur eng ara fas]      Tesseract OCR ve dil verilerini kurar
./mehter install-local ocr-languages tur ara jpn  dil verisi ekler
./mehter install-local typst                      Typst'i ve Amiri yazı tipini kurar
./mehter install-local pandoc                     Pandoc'u kurar
./mehter install-local speech [base]              whisper.cpp'yi (gerekirse ffmpeg'i) ve modelleri kurar
./mehter install-local speech-models small tiny   konuşma modeli ekler
./mehter install-local qpdf                       qpdf'i kurar
./mehter install-local browser                    ajan adımlarının tarayıcısını kurar (Playwright MCP)
./mehter browser-signin [url]                     oturum açmak için Chrome'u ajan adımlarının profiliyle açar
```

Kurulum sekmesinin API'si:

| Yol | Cevap |
|---|---|
| `GET /api/tools` | `{tools: [{id, name, provider, installed, signed_in, sign_in_info, templates, required, configured, billing, job, quota, …}], terminal, all_job, runs, primary}`; `required`, `primary` hesabının aracı ve PDF okuyucudur; `primary` yoksa bir şablonun kullandığı her araç ve PDF okuyucu |
| `POST /api/tools/install-missing` | PDF okuyucuyu ve `primary` hesabının aracını kurar (`primary` yoksa şablonların kullandığı araçları); `{message}` |
| `PUT /api/setup/primary` `{primary}` | `claude`, `codex`, `antigravity`, `ollama` ya da `""`: kaydeder, o aracı `order` başına koyar (`ollama` değil), eksiklerin kurulumunu başlatır (`ollama` için Ollama kurulum işini de); `""` seçimi temizler. `{primary, message?}`; başka bir değer için 400 |
| `GET /api/local-tools` | `{tools: [ollama, ocr, typst, pandoc, speech, qpdf], pull}` (aşağıda) |
| `POST /api/needs` `{template \| run, files: {girdi: [adlar]}}` ya da `{tools: [..]}` | `{tools}`: bir çalıştırmanın eksik araçları; her biri `steps` ve kurulum işi `job` ile |
| `POST /api/local-tools/(ollama\|ocr\|typst\|pandoc\|speech\|qpdf)/install` | kurulum işini başlatır; `{message}` |
| `POST /api/local-tools/ocr-languages/install` `{languages: [..]}` | dil verisi ekler |
| `POST /api/local-tools/speech-models/install` `{models: [..]}` | konuşma modeli ekler; bilinmeyen bir ad için 400 |
| `POST /api/local-tools/(ollama\|ocr\|ocr-languages\|typst\|pandoc\|speech\|speech-models\|qpdf)/cancel` | o işi durdurur; `{cancelled}` |
| `GET /api/ollama/models` | `{running, installed: [{name, size, modified}], recommended: [{name, size, ram, languages, notes: {tr, en}, installed}], memory, disk_free}` (kuruluysa Ollama'yı başlatır) |
| `POST /api/ollama/pull` `{name, force?}` | `{started, warnings}`; disk çok doluysa ya da bir indirme sürüyorsa `problems` ile 409 |
| `GET /api/ollama/pull` | `{name, status, completed, total, percent, done, error, cancelled, started}` |
| `POST /api/ollama/pull/cancel` | `{cancelled}` |
| `POST /api/ollama/delete` `{name}` | `{ok}` |
| `POST /api/huggingface/find` `{query}` | bağlantı ya da ad: `{model: {repo, gated, files: [{name, file, tag, size, ram}], split}}` (`name`: `/api/ollama/pull` için); arama sözcükleri ya da GGUF dosyası olmayan bir depo: `{results: [{repo, downloads}], repo}`; boş sorgu için 400, Hugging Face cevap vermezse 502 |

`ollama`: `{id, name, installed, source ("system" | "mehteran" | null), path, version, running, started_by_mehteran, url, pinned_version, size, install_dir, models_dir, disk_free, memory, job}`. `ocr`: `{id, name, installed, source, path, version, pinned_version, pdftoppm, size, languages, available_languages: [{code, size, installed}], job, languages_job}`. `typst`, `pandoc`, `speech`, `qpdf`: `{id, name, installed, source, path, version, pinned_version, size, download_size, install_dir, disk_free, job}`; `typst` ayrıca `arabic_font` ekler; `speech` ayrıca `ffmpeg` (yolu ya da null), `ffmpeg_source`, `ffmpeg_version`, `poppler_first`, `models`, `available_models: [{name, size, installed}]`, `models_job` ekler; `qpdf` ayrıca `poppler_first` ekler (true: önce micromamba ve Poppler gelir). Önerilen bir modelin `kind` alanı olabilir: `"vision"` ya da `"embedding"`. Bir `job` ya `null` ya da `/api/tools` içindeki gibi `{running, code, log}` olur. Boyutlar bayt cinsindendir.

## İş akışlarının yapay zekâ araçları (sağlayıcılar)

Mehteran yapay zekâ araçlarını kendi bağdaştırıcılarıyla çağırır; her araç için `mehteran/providers/` içinde bir modül vardır: `claude` (Claude Code), `codex` (Codex CLI; eski ad `chatgpt` de çalışır), `antigravity` (Antigravity CLI), `gemini` (Gemini CLI) ve `ollama` (yerel modeller). Her bağdaştırıcı aracın komutunu ve Mehteran'ın kendi güvenli bayraklarını, tarafsız sistem istemini, cevabın ve kullanım sınırının nasıl okunduğunu, metnin nereye gittiğini, ücretlendirme türünü, bağlam boyutunu ve varsayılan aynı anda çağrı sayısını bilir. Komutuyla verilen bir sağlayıcı (ayar dosyasının bir `[providers.*]` bölümü, "Veriler nerede" bölümüne bakın) `mehteran.common.calls.call_command` ile çalışır.

| Araç | Gösterilen ücretlendirme | Metnin gittiği yer | Mehteran'ın eklediği bayraklar |
|---|---|---|---|
| Claude Code | abonelik (`claude auth status` Mehteran'ın aktardığı bir `apiKeySource` gösterirse API anahtarı) | Anthropic | `-p --safe-mode --tools "" --no-session-persistence --strict-mcp-config --output-format stream-json --verbose --system-prompt …`; asla `--bare` (API anahtarı gerektirir) |
| Codex CLI | abonelik (`codex login status` öyle derse API anahtarı) | OpenAI | `exec --sandbox read-only --ephemeral --ignore-user-config --skip-git-repo-check --color never -o <dosya>` |
| Antigravity CLI | ücretsiz hesap | Google | `--input-format stream-json --output-format stream-json --disable-slash-commands` |
| Gemini CLI | API anahtarı (ücretli): kişisel Google hesapları ücretsiz CLI oturumunu kaybetti; ücretsiz Google yolu Antigravity CLI'dır | Google | `-p … -o json --skip-trust` |
| Ollama | yerel (`…:cloud` / `…-cloud` model: Ollama Cloud, yerel değil) | bu bilgisayar | 127.0.0.1 üzerindeki Ollama HTTP arayüzü |
| Yerel sunucu (`openai-local`) | yerel | bu bilgisayar | `stream: true` ile `POST <adres>/chat/completions` (LM Studio, llama.cpp'nin llama-server'ı, vLLM) |

**Yerel sunucu.** Kurulum → "İş akışı ayarları" → "Yerel sunucu (OpenAI uyumlu)": sunucunun adresi (yalnızca `http(s)://127.0.0.1|localhost|[::1]:<port>/…`), bir model (ya da sunucunun `GET <adres>/models` listesindeki ilki), "Kaydet" ve "Dene". Mehteran onu standart kitaplıkla (`urllib`), vekil sunucu kullanmadan ve yönlendirme izlemeden çağırır; böylece Mehteran metni yalnızca bu bilgisayara gönderir. Cevap canlı günlüğe akar. Yerel sayılır (`auto:local`, gizlilik: yerel). Sunucunun kendisi metni başka yere iletebilir: LiteLLM gibi bir ağ geçidi bir bulut modeline sorabilir ve Mehteran bunu göremez. Böyle bir sunucu için "Bu sunucu metni internetteki bir hizmete iletiyor" seçeneğini işaretleyin (`forwards = true`): sunucu o zaman yerel sayılmaz, "gizlilik: yerel" bir çalıştırma onu reddeder ve `auto` onu seçmez. Başlamış bir "gizlilik: yerel" çalıştırma bunu her model çağrısından önce yeniden denetler. Onu adıyla yine seçebilirsiniz. Bir adım onu `openai-local/<model>` olarak kullanır; içinde `/` olan bir model adı yazılamaz. Ayarlar: `[providers.openai-local] url = "http://127.0.0.1:1234/v1"`, `model = "…"`.

Claude bayrakları `claude --help` (2.1.316) ile denetlendi. Codex bayrakları Codex CLI başvurusundan alındı (bunun yazıldığı bilgisayarda Codex kurulu değildi). Antigravity CLI'da `--sandbox` ve `--mode plan` var; Mehteran onları eklemez: düz bir cevabı değiştirmediklerini denetlemek gerçek bir model çağrısı ister, plan kipi de istenen metin yerine bir planla cevap verebilir. Her çağrı boş bir geçici klasörde çalışır ve hiçbir araç istemez.

**Ücretlendirme koruması.** İşçi sürecin ortamında `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `CODEX_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY` bulunmaz; böylece bir araç yanlışlıkla bir API hesabını ücretlendiremez. Bir araç için "API anahtarına izin ver (ücretli)" (Kurulum → "İş akışı ayarları" → "Araç başına ayarlar") o araca kendi değişkenlerini geri verir. Seçim her çalıştırmayla saklanır. Bir aracın kendisinin sakladığı anahtar (Codex'te API anahtarıyla oturum, `~/.gemini/.env`) bir ortam değişkeni değildir: Kurulum sekmesi o zaman "API anahtarı (ücretli)" gösterir.

**`auto`.** Model `auto`, `auto:fast`, `auto:strong` ya da `auto:local` olabilir (şablonların varsayılanı `auto`). Bir çalıştırma başlarken Mehteran kullanıcının model sırasını alır (Kurulum: "Model sırası", ↑ ↓ ve ✕ ile; sıra yoksa kurulu ve oturum açılmış araçlar Claude Code, Codex, Antigravity, Ollama sırasıyla) ve yalnızca kurulu, oturum açılmış ve API anahtarıyla ücretlendirmeyen araçları tutar. `auto` ilkini alır; `auto:fast` aracın hızlı modelini (Claude: `haiku`) ya da düşük düşünme düzeyini; `auto:strong` güçlü modelini (Claude: `opus`) ya da yüksek düzeyi; `auto:local` yalnızca bu bilgisayardaki bir modeli. Kullanım sınırı henüz kalkmamış bir sağlayıcı sona gider. Seçim ve öteki adaylar çalıştırmayla saklanır (`provider_cfg.auto`). Çalıştırma formu "Otomatik: <model> · <kullanım>" gösterir ve bunun yerine bir araç seçmenize izin verir; varsayılan aracı burada çalışamayan bir şablon `auto` ile açılır.

**Çalıştırmalar arası kullanım sınırları.** Her çağrıdan önce, son kullanım sınırı henüz kalkmamış bir sağlayıcı (yalnızca Mehteran'ın kendi çağrı kayıtlarından bilinir: tüm çalıştırmaların `calls` tablosu) çağrı yapılmadan engelli sayılır. Bir `auto` adımı o zaman adaylarındaki sıradaki modele geçer; hepsi engelliyse en erken kalkan sınıra kadar bekler. Sabit modelli bir adım eskisi gibi bekler. Bir adım kendi sınırını bu yolla saymaz (onu kendisi bekler; devam ettirme yeniden dener).

**Aynı anda çağrılar.** Her aracın, bir Mehteran programının tüm çalıştırmaları boyunca aynı anda çağrı sınırı vardır (varsayılanlar: Claude Code ve Codex 2, Antigravity 1, Ollama 1; Kurulum → "İş akışı ayarları" → "Araç başına ayarlar" → "Aynı anda"). Bu, çalıştırma başına 4 çağrı sınırına eklenir.

**Gizlilik: yerel.** `privacy: local` (en üst düzey anahtar) içeren bir iş akışı ya da "Yalnızca bu bilgisayardaki modeller" ile başlatılan bir çalıştırma yalnızca yerel modelleri kabul eder: `auto`, `auto:local` olur, başka her model çalıştırma başlamadan reddedilir. Çalıştırma formundaki tahmin her adımı metninin gittiği yerle listeler ("Gönderildiği yer: Anthropic", "Bu bilgisayarda kalır (Ollama)") ve gizlilik: yerel seçeneğinin reddedeceği adımları işaretler.

**Tüm adımlar için model.** Çalıştır bölümündeki "Tüm adımlar için model" seçeneği, iş akışı ve model alanları ne derse desin, iş akışının tüm model adımlarını tek bir araçla (ya da "Otomatik" ile: model sırası) çalıştırır; adımların yedek modelleri de onu kullanır ve iş akışının kendi model alanları gizlenir. Yapay zekâ araçlarından yalnızca birine sahip olan kişi içindir: Claude için yazılmış bir iş akışı yalnızca Codex ile çalışır. Tahmin seçilen modeli gösterir. Gizlilik: yerel yine geçerlidir. Bulunmayan bir aracı adlandıran çalıştırma bunu söyler ve bu seçeneği gösterir. API: `POST /api/runs` ve tahminde (`POST /api/templates/<kaynak>/<id>/estimate`) `every_step`; komut satırı: `mehter run <iş akışı> --every-step codex`.

**Ayar dosyası** `<veri>/configurations/providers.toml` (Kurulum sekmesi yazar; gizli bilgi yok):

```
order = ["claude", "codex/gpt-5.5@high", "ollama/qwen3:8b"]
primary = "claude"
[providers.claude]
api_key = false
concurrency = 2
[providers.ollama]
model = "gemma3:4b"
options = {num_ctx = 8192}
```

`primary`, Kurulumun ilk sorusundaki hesaptır (`claude`, `codex`, `antigravity`, `ollama`; yoksa seçilmemiş). API: `GET /api/providers` → `{providers: [{name, label, vendor, local, adapter, installed, signed_in, billing, default_billing, api_key_allowed, key_dropped, problem, concurrency, in_use, blocked_until, models}], order, order_is_default, auto: {auto|auto:fast|auto:strong|auto:local: {name, vendor, local}|null}}`; `PUT /api/providers {order?: [model], providers?: {ad: {api_key?, concurrency?}}}`. `POST /api/runs` ve tahmin `privacy: "local"` alır.

## Abonelikler ve sağlayıcı koşulları

Mehteran, sağlayıcıların kendi değiştirilmemiş komut satırı araçlarını bilgisayarınızda, kendi hesabınızla açılmış oturumla başlatır. Oturum bilgilerinizi hiçbir zaman okumaz, saklamaz ya da başka bir yere iletmez.

- Anthropic'in [Tüketici Koşulları](https://www.anthropic.com/legal/consumer-terms) (Consumer Terms), madde 3.7, hizmetlere "through automated or non-human means, whether through a bot, script, or otherwise" (otomatik ya da insan dışı yollarla; bot, betik ya da başka bir yolla) erişmeyi yasaklar. İstisnalar, Anthropic API anahtarı ve Anthropic'in açıkça izin verdiği kullanımlardır.
- Claude Code'un [hukuk sayfası](https://code.claude.com/docs/en/legal-and-compliance) şuna izin verir: "an end user [...] signing in to the unmodified Claude Code binary with their own Claude subscription" (bir son kullanıcının değiştirilmemiş Claude Code programında kendi Claude aboneliğiyle oturum açması). Sayfa şunu da söyler: "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code" (Pro, Max ve Ultra planlarının duyurulan kullanım sınırları, Claude Code'un olağan, bireysel kullanımını varsayar). Ürün geliştirenler ise "should use API key authentication" (API anahtarıyla kimlik doğrulama kullanmalıdır).
- OpenAI, `codex exec` komutunu "repeatable workflows and pipelines" (tekrarlanabilir iş akışları ve işlem hatları) için belgeler ([Codex CLI](https://developers.openai.com/codex/cli)). [ChatGPT planıyla Codex](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) makalesi otomasyondan söz etmez.
- Google'ın [Gemini CLI koşullar sayfası](https://google-gemini.github.io/gemini-cli/docs/tos-privacy.html), her oturum açma türüne hangi koşulların uygulandığını söyler. Otomasyondan söz etmez.

Bu yüzden tüketici aboneliğiyle zamanlanmış, toplu ya da arka planda çalıştırmalara izin verilip verilmediği açıkça belli değildir. Hesabınızın kullanımından siz sorumlusunuz. Yoğun ya da gözetimsiz kullanım için (zamanlamalar, toplu çalıştırmalar, arka plan) sağlayıcıların önerdiği yol API anahtarıdır: Kurulum sekmesinde o araç için "API anahtarına izin ver (ücretli)" seçeneğini açın ("Ücretlendirme koruması" bölümüne bakın). Yerel bir modelin (Ollama, LM Studio) böyle koşulları yoktur.

**Mehteran'ın varsayılan davranışı:** zamanlanmış ve toplu çalıştırmalar yalnızca yerel modelleri ve API anahtarlı araçları kullanır. Abonelik ya da ücretsiz hesap kullanacak bir adım, zamanlama oluşturulurken ya da toplu çalıştırma başlarken nedeni söylenerek reddedilir; model `auto` ise bu araçlar atlanır. Bu çalıştırmalarda aboneliklere izin vermek için Kurulum → İş akışlarının yapay zekâ araçları altında "Zamanlanmış ve toplu çalıştırmalarda aboneliklere ve ücretsiz hesaplara izin ver" seçeneğini açın. Kendi başlattığınız bir çalıştırma bundan etkilenmez. Kural `Engine.unattended_problem` işlevindedir; ayar `<veri>/configurations/providers.toml` dosyasında `unattended_subscriptions = true` satırıdır (`PUT /api/providers {"unattended_subscriptions": bool}`). Komutuyla tanımlanan bir sağlayıcının ücretlendirmesi bilinmediği için reddedilmez.

Bu bir hukuki tavsiye değildir. 24 Kasım 2026'da denetlendi; koşullar değişebilir.

## Kullanım, bir adımın modelini değiştirme, canlı günlük

**Kullanım** (`GET /api/usage`). Mehteran her model çağrısını sayar (`calls` tablosu: sağlayıcı, model, başlangıç, saniye, sonuç `ok` / `failed` / `quota` / `aborted`, bir sınırda ne zamana kadar). Sağlayıcı başına:

```
{generated, providers: [{provider, tool ("claude"|"codex"|"gemini"|"antigravity"|"ollama"|null), configured,
  calls, ok, failed, quota, aborted, seconds, last_call,
  windows: {today|5h|7d: {calls, ok, failed, quota, aborted, seconds}}, models: {<model>: {...aynı sayılar}},
  last_quota: {at, until, message}|null, resets_at (until, gelecekte olduğu sürece)|null,
  tool_reported: {...}|null,
  setup_quota: <Kurulum'daki son model denemesinin sınırı>|null}]}
```

`tool_reported` yalnızca bir aracın kendi yazdığıdır; `null` bilinmiyor demektir:

- Codex: oturum günlükleri (`~/.codex/sessions/**/rollout-*.jsonl`, `$CODEX_HOME`) kullanım sınırlarını tutar; en yeni kayıt: `{source: "codex-session-log", observed_at, plan, limit_reached, windows: [{name: "primary"|"secondary", used_percent, window_minutes, resets_at, expired}]}` (primary: 5 saatlik pencere, secondary: haftalık pencere; `expired`: pencere o zamandan beri sıfırlandı). Mehteran'ın kendi Codex çağrıları `--ephemeral` olduğu için oturum günlüğü yazmaz; değer son etkileşimli Codex kullanımından gelir. Kimlik bilgisi dosyası okunmaz.
- Claude Code: yazdırma kipinde `/usage` komutuna hesaptan, model çağrısı yapmadan cevap verir. Son cevap 5 dakikadan eskiyse Mehteran arka planda yeniden sorar (`GET /api/usage` bunu başlatır ve `refreshing: true` der). `POST /api/usage/probe/<sağlayıcı>` (yalnızca bir Claude sağlayıcısı) hemen sorar: `{source: "claude-usage-command", observed_at, windows: [{name: "five_hour"|"seven_day"|"seven_day_model", model (tek bir modelin haftalık penceresi), utilization (0–1), resets_at}]}`. Her iş akışı çağrısı da değeri stream-json çıktısındaki `rate_limit_event` olayından günceller (`source: "claude-rate-limit-event"`). `/usage` komutunu bilmeyen bir Claude Code'a, yalnızca bu istek geldiğinde, en küçük modelle tek kelimelik bir çağrı yapılır.
- Gemini CLI, Antigravity CLI, Ollama: sınır bildirmez (`null`).

**Bir adımın modelini değiştirme** (`POST /api/runs/<çalıştırma>/nodes/<düğüm>/switch` `{provider: "gemini/<model>", review?: true}` → `{ok}`): kullanım sınırı bekleyen, başarısız, iptal edilmiş ya da yarıda kalmış bir yapay zekâ adımı için. Sağlayıcı yapılandırılmış olmalıdır. Olay günlüğüne "Model değiştirildi: eski → yeni" yazılır (anahtar `event_switched`). Bekleyen bir adım beklemeyi hemen bırakır ve yeni modelle yeniden çalışır; diğerleri yeniden denenir. Bir döngü elindeki parçaları korur (bir parçanın cevabı modele göre değil, istemine göre saklanır). Değiştirmemek, eskisi gibi beklemek demektir. Çalıştırma yeni modeli saklar (çalıştırmanın `providers` alanı).

Bir adım bir yedek model adlandırabilir (yazılmadıkça kapalı): `retries` yanında `fallback_provider: gemini/gemini-2.5-pro` (ya da bir `provider` girdisi, `"{{inputs.backup}}"`). Adımın modeli kullanım sınırı bildirince adım beklemeden hemen ona geçer (olay anahtarı `event_switched_auto`); yedek de sınır bildirirse adım bekler. Adımın modeli tümüyle başarısız olursa (son denemesi de hata verir ya da süresi dolarsa) yedek model adımı bir kez dener (`event_switched_failed`); `auto` adımı da aynı biçimde model sırasındaki sonraki araca geçer. Bir döngünün biten parçaları korunur. İki durumda başka model denenmez: bir siteye işlem yapmış olabileceği için ajan adımı (`ai.agent`) ve bir modele sormadan başarısız olan adım. Yalnızca yapay zekâ adımları (ve model soran koşullar) bunu alır; denetim diğerlerini ve sağlayıcı adı olmayan adları reddeder.

Bazı hatalar aynı modelle yine çıkar: oturum kapanmıştır, hesapta kredi kalmamıştır, metin çok uzundur, araç modeli tanımıyordur ya da araç kurulu değildir. Mehteran böyle bir çağrıyı yinelemez (`mehteran/failures.py`): diğer model hemen devralır ya da adım başarısız olur. Çalıştırma sayfası o zaman bu hata türü için ne yapılacağını söyler. Hesapta kredi kalmaması kullanım sınırı değildir: adım sıfırlanmayı beklemez.

**Canlı günlük** (`GET /api/runs/<çalıştırma>/log?node=<düğüm>&offset=<bayt>` → `{text, offset, size, done, status}`): her düğüm çalışırken `nodes/<düğüm>/log.txt` dosyasına yazar: denemeler, her model çağrısı (ve cevabı), 30 saniyede bir "hâlâ çalışıyor" satırı, kullanım sınırı beklemeleri, model değişiklikleri, döngü parçaları. `offset` 0'dan okuyun, sonra dönen `offset` değerinden devam edin; düğüm bittiğinde ve her şey okunduğunda `done` true olur. Cevap başına en çok 64 KB, günlük başına 2 MB; açık gizli anahtarlar (`sk-…`, `Bearer …`, Google ve GitHub anahtarları) maskelenir. Günlük, çalıştırmanın dilinde yazılır.

Neler akar: Ollama'nın cevabı model yazdıkça günlüğe akar. Komut satırı araçları (Claude Code, Codex, Gemini CLI, Antigravity) Mehteran'ın bağdaştırıcılarıyla (`mehteran/providers/base.py` `run`) çağrılır; `on_output` geri çağrısı aracın standart çıktısındaki her satırı geldiği anda verir, işçi süreç de onu günlüğe yazar (`mehteran/toolstream.py`). Çağrının döndürdüğü cevap onsuz olanla aynıdır. Komutuyla verilen bir sağlayıcı (ayar dosyasının `[providers.*]` bölümü) `mehteran.common.calls.call_command` ile çalışır ve cevabını sonunda gösterir. Bir araç canlı olarak yalnızca çalışırken standart çıktıya yazdığını gösterir:

- Antigravity CLI (`--output-format stream-json`): JSON olayları metne çevrilir: yazıldıkça cevabın metni ve başarısız bir sonucun hata satırı.
- Claude Code (`--output-format stream-json --verbose`, Mehteran'ın bağdaştırıcısı): her mesaj geldikçe asistanın metni ve her araç kullanımı kısa bir satır olarak (`· tool: Read`); ham JSON asla gösterilmez. `rate_limit_event` bilgisi kullanım sayfası için saklanır.
- Codex (`codex exec ... -o <dosya>`): son mesajını sonunda standart çıktıya yazar; ilerlemesi standart hataya gider ve canlı gösterilmez. Cevap sonda görünür.
- Gemini CLI (`-o json`): sonunda tek bir JSON belgesi yazar; canlı bir şey gösterilmez, cevap sonda görünür.

Bu arada günlük, çağrıyı ve "hâlâ çalışıyor" satırlarını gösterir. Akan metin bütün satırlar hâlinde yazılır (uzun bir satır sondan bir önceki kelimesine kadar), böylece gizli anahtarlar bütün olarak maskelenir; bir döngünün parçaları etiketleriyle (`part 3: `) bütün satırlar yazar. Akan metin zaten cevapla bitiyorsa cevap ikinci kez yazılmaz.

**Etkinlik** (`GET /api/activity` → `{runs: [...], time}`), üst çubuktaki gösterge için yeterince ucuz: süren, sırada bekleyen ya da bekleyen her çalıştırma `{id, workflow_name, status, started, elapsed, done, total, waiting_quota, nodes: [{id, status, started, elapsed, attempts, waiting_reason, progress}]}` (yalnızca çalışan ya da bekleyen düğümler).

**Arayüzde** (`mehteran/ui/live.js`):

- Kalan kullanım: arayüz her pencereden ne kadar kaldığını gösterir (yüzde 100 eksi aracın bildirdiği kullanılan pay); bir çubuk ve sıfırlanmaya kalan süreyle. İki yerde görünür: her sekmede üst çubuktaki gösterge ("Kalan · Claude %31 · 5 saat · Codex %7 · Haftalık": araç başına sınırına en yakın pencere, adıyla; böylece 5 saatlik ve haftalık paylar tek bir ölçek gibi okunmaz; listesi her pencereyi gösterir ve "Yenile" düğmesi vardır) ve Kurulum'daki her hazır yapay zekâ aracı kartı (tek çubuk: sınırına en yakın pencere; bütün pencereler "Ayrıntılar" altında). "İş akışı ayarları" bölümünde kullanım sütunu yoktur. Araçlar belirteç (token) sayısı değil, yüzde bildirir. Hiçbir şey bildirmeyen araç için bu söylenir; Mehteran o zaman kendi çağrı sayımını gösterir.
- Kurulum: her yapay zekâ aracı kartının "Ayrıntılar" bölümünde bir "Kullanım" kısmı vardır: Mehteran'ın kendi sayımları (bugün, son 5 saat, son 7 gün: çağrılar, hatalar, kullanım sınırları, süre), açılmasına kalan süreyle son kullanım sınırı ve kalan kullanım. Claude Code kartında "Kullanımı kontrol et" düğmesi vardır (`POST /api/usage/probe/<sağlayıcı>`).
- Çalıştırma formu ve bir adımın model seçimi aracın yanında kısa bir kullanım ipucu gösterir ("5 saat: %54"); sınıra yakınken uyarı rengindedir.
- Çalıştırma sayfası: genel ilerleme çubuğu, geçen süreler, her adımın denemeleri ve bekleme nedeni ve seçili adımın (yoksa şu an çalışan adımın) canlı günlüğü: eş aralıklı yazı, sona kendiliğinden kayar, yukarı kaydırınca durur ("Duraklatıldı · sona git"), "Kopyala". Kullanım sınırı bekleyen, başarısız, iptal edilmiş ya da yarıda kalmış bir adım "Bekle" (varsayılan) ve "Başka modelle devam et" seçeneklerini sunar (yapılandırılmış her model, kullanım ipucuyla); adımın paneli model değişikliklerini listeler.
- Düzenleyici: model alan bir adımın gelişmiş ayarlarında "Yedek model" (boşsa kapalı).
- Üst çubuk şu an çalışanları gösterir ("2 çalışıyor"; bir şey kullanım sınırı beklerken uyarı renginde). Tıklayınca çalıştırmalar listelenir; her biri bir bağlantıdır ve bir durdurma düğmesi (■) vardır. Bir şey çalışırken 4 saniyede bir, yoksa 20 saniyede bir sorar; pencere gizliyken daha seyrek sorar.
- Kitaplık: her karttaki ve iş akışı sayfasında bölümlerin yanındaki yıldız bir favoriyi işaretler (`<veri>/configurations/library.json` içinde saklanır; `PUT /api/templates/<kaynak>/<id>/favorite {on}`; listedeki `favorite` işareti). "Akışlarım" görünümü "Son çalıştırmalar" ile başlar: son 5 çalıştırma (bir toplu çalıştırmanın çalıştırmaları bir kez sayılır); her birinde iş akışının simgesi, adı ya da ana girdisi, iş akışı ve zaman, durumu (başarısız bir çalıştırma hatasının ilk satırını gösterir), "Sonuçlar" (bitmemişse "Aç") ve "Yeniden çalıştır" (aynı değerlerle çalıştırma formu) vardır; "Tüm çalıştırmalar" Çalıştırmalar sekmesini açar. Gösterilen bir çalıştırma bitmemişken liste her 5 saniyede bir, yalnızca İş akışları sekmesindeyken ve sayfa görünürken yeniden alınır. Çalıştırmalar iş akışı olarak sayılmaz. Ardından bir "★ Favoriler" süzgeciyle "Favoriler" gelir. Çalıştırma formu her iş akışının son değerlerini bu tarayıcıda hatırlar (modeller, seçimler, metinler; dosyalar ve anahtar ya da parola gibi adlandırılan hiçbir şey hatırlanmaz): "Geçen seferki gibi" bunları doldurur. "/" imleci arama kutusuna koyar.

## Komut satırı

Sosyal medya videosu akışını aşağıdaki komutla başlatın. Web arayüzü, CLI ve zamanlayıcı aynı iş akışı motorunu kullanır. CLI senaryo onayında çalıştırma kimliğini, ses onayında önizleme dosyasının yolunu ve tamamlandığında ZIP yolunu gösterir.

Kurulum → Resim ve video servisleri bölümünde OpenAI ve ElevenLabs API anahtarlarını kaydedin. Kayıtlı anahtarları değiştirmek için yeni değerleri girin veya Kayıtlı anahtarı kaldır düğmesini kullanın. Başlatma ortamındaki `OPENAI_API_KEY` ve `ELEVENLABS_API_KEY` değerleri, yerel kayıt yoksa kullanılır. Varsayılan senaryo modeli Claude Code ile Opus’tur. Türkçe telaffuzu iyileştirmek için ElevenLabs hesabınızda erişebildiğiniz Türkçe bir sesin kimliğini aynı ekranda girebilirsiniz. Ortam değişkeni olarak `MEHTERAN_VIDEO_VOICE_ID` de kullanılabilir.

```sh
./mehter run builtin:topic-video-series --input "topics=Zeytin ağacı nasıl büyür?" --input language=tr
./mehter approve RUN_ID review
./mehter approve RUN_ID listen
```


```
./mehter templates                               şablonları listeler
./mehter validate akisim.yaml                    bir iş akışı dosyasını denetler; sorunların hepsini listeler
./mehter run document-comparison \
    --input documents=eski.docx --input documents=yeni.docx \
    --input model=claude/opus@high --input language=tr
./mehter run document-comparison \
    --input mode=set --input documents=a.pdf --input documents=b.docx --input documents=c.md
./mehter runs                                    çalıştırma geçmişi
./mehter resume <çalıştırma> [--node <id>]       bir çalıştırmayı sürdürür ya da başarısız bir düğümü yeniden dener
./mehter cancel <çalıştırma>                     bir çalıştırmayı durdurur
./mehter approve <çalıştırma> <düğüm> [--comment ...]   bekleyen bir onay düğümünü onaylar (reject: reddeder)
./mehter schedules                               zamanlanmış çalıştırmalar
./mehter background on|off|status                Mehteran'ı oturum açılınca arka planda başlatır
./mehter update                                  git kopyasını günceller ("Güncellemeler" bölümüne bakın)
./mehter doctor                                  kurulu yapay zekâ araçlarının Mehteran'ın seçeneklerini hâlâ aldığını denetler
./mehter eval [--model m] [--case id ...] [--out klasör]   değerlendirme setini çalıştırır
./mehter eval --compare once.json sonra.json     iki değerlendirme raporunu karşılaştırır
```

`run`, bir şablon kimliği (`builtin:<id>`, `user:<id>` ya da yalnızca id) veya bir `.yaml` dosyasının yolunu alır. `multiple: true` olan bir girdi, her dosya için bir kez `--input <id>=<dosya>` alır. `--every-step <model>` tüm adımları tek bir modelle çalıştırır (`codex`, `claude/opus@high`, `auto`). Çalıştırma bitene kadar her düğümün durumunu gösterir. Ctrl+C çalıştırmayı iptal eder. Çıkış kodu: 0 bitti, 3 onay bekliyor, aksi hâlde 1.

`update` dışındaki her komut önce kitap çevirisi uygulamasının denetimini yapar ("Kitap çevirisi" bölümüne bakın); `update` bunu birleştirmeden sonra yapar.

### `mehter doctor`

`mehteran/doctor.py`. Mehteran araçları sabit seçeneklerle çağırır (`mehteran/providers/`) ve bazılarının kullanım sınırları hakkında bildirdiklerini okur (`mehteran/usage.py`). Bir aracın güncellemesi bir seçeneği kaldırabilir ya da bir raporu değiştirebilir. Kurulu her komut satırı aracı için, model çağrısı yapmadan:

- Mehteran'ın komutundaki her `--` seçeneği aracın `--help` çıktısında geçmelidir (komut bir alt komutla başlıyorsa onunkinde, örneğin `codex exec`);
- Claude Code: `/usage` raporu okunabilmelidir (model çağrısı yapmadan hesaptan yanıtlar);
- Codex: en yeni oturum günlüğünde okunabilen bir kullanım kaydı var mı (Codex bir kez etkileşimli kullanılana kadar yoktur; bu bir hata sayılmaz).

Her denetim için bir satır yazar (`✓` ya da `✗`, araç, mesaj). Bir denetim başarısız olursa ya da hiçbir yapay zekâ aracı kurulu değilse çıkış kodu 1'dir.

### `mehter eval`

`mehteran/evals.py` değerlendirme setini çalıştırır: sabit girdilerle, gerçek modellerle çalışan ve kurallarla denetlenen hazır şablonlar. Durumlar `evals/cases.json` içinde, belgeleri `evals/docs/` içindedir. 6 temel şablon üzerinde 7 durum vardır: `summary-tr` (`document-summary`), `minutes-en` (`meeting-minutes-actions`), `contract-tr` (`contract-risk-review`), `email-en` (`email-reply-draft`), `code-review-tr` (`code-review`), `ask-answered-tr` ve `ask-missing-tr` (`ask-your-documents`; ikincisinde cevap belgede yoktur). Bir belge gizli, içine yerleştirilmiş bir talimat taşır.

- Bir durumun denetimleri: `language` (`tr` ya da `en`: sonuç o dilde olmalıdır; sık kelimelerden ve Türkçe harflerden sayılır); `any_of: [[a, b], ...]` (her grubun metinlerinden biri sonuçta geçmelidir; büyük-küçük harf ve aksanlar yok sayılır); `not_contains` / `not_regex` (geçmemesi gereken metinler ya da kalıplar; örneğin uydurulmuş bir bilgi ya da gizli talimat); `min_chars` / `max_chars`.
- Sonuç, iş akışının dışa aktarma adımının Markdown metnidir (yoksa son model adımının metni). Bir onay adımı yorumsuz onaylanır.
- `--model`, her durumun her adımı için tek bir model seçer (örneğin `claude/haiku`; varsayılan: şablonların kendi modelleri). `--case <id>` yalnızca o durumu çalıştırır (yinelenebilir). `--out` raporun klasörünü seçer.
- Her çalıştırma Kurulum sekmesindeki araçlarla gerçek model çağrıları yapar: onların kullanım sınırlarından harcar. Çalıştırmalar, Kurulum sekmesinin ayarlarının bir kopyasıyla geçici bir veri klasörü kullanır; çalıştırma geçmişi temiz kalır.
- Rapor (JSON, `report-<tarih>-<saat>.json`) `<veri>/evals/` klasörüne (ya da `--out`) yazılır. `--compare once.json sonra.json` iki rapor arasında neyin değiştiğini gösterir; örneğin talimatlar değişmeden önce ve sonra.
- Her durum geçtiyse çıkış kodu 0, aksi hâlde 1, hatalı bir bağımsız değişkende 2'dir.
- Denetimler kuraldır, bir değerlendirici değildir: geçen bir durum yine de kötü okunabilir. CI değerlendirme setini çalıştırmaz.

## Hazır şablonlar

10 kategoride 78 hazır şablon. Her biri Şablonlar görünümünde anlatılır (ne yaptığı, girdileri, akışı). Addın yanındaki yıldız, "Buradan başlayın" grubundaki şablonları gösterir (`tier: core` alanı). `tier` alanı `core` ya da `experimental` değerini alır. Dört şablon `tier: experimental` olarak işaretlidir: `topic-video-series` (ücretli OpenAI ve ElevenLabs API anahtarları ister), `listing-search` ve `stay-search` (değişen web sitelerinde bir tarayıcı ajanı) ve `research-to-x-post` (X'te paylaşma). Kütüphane kartı "Deneysel" işaretini, iş akışının sayfası bir uyarıyı gösterir. Sınav şablonları (SAT, AP, LGS, YKS) `exams` kategorisindedir; `education` genel çalışma ve öğretim içindir.

Bazı eski şablonlar başkalarıyla birleştirildi. Eski kimlikler çalışmaya devam eder (çalıştırmalar, favoriler ve `mehter run` kabul eder): `multi-document-comparison` → `document-comparison`; `chapter-summaries` → `document-summary`; `multi-length-summary` → `document-summary`; `terms-plain-language` → `plain-language-rewrite`; `proofreading-change-list` → `writing-polish`; `abstract-title-improvement` → `writing-polish`; `sat-math-practice-set` → `exam-practice-set`; `sat-reading-writing-practice` → `exam-practice-set`; `lgs-yks-practice` → `exam-practice-set`; `ap-mcq-from-notes` → `ap-question-generator`; `ap-frq-generator` → `ap-question-generator`; `policy-gap-analysis` → `regulatory-compliance-checklist`; `client-follow-up-email` → `email-reply-draft`.

| Kategori | Şablonlar |
|---|---|
| **Araştırma** (`research`) | `academic-paper-review` (Akademik makale değerlendirmesi), `grant-proposal-review` (Proje önerisi değerlendirmesi), `literature-synthesis` (Literatür sentezi), `research-question-critique` (Araştırma sorusu ve hipotez eleştirisi), `reviewer-response-letter` (Hakemlere cevap mektubu), `thesis-chapter-feedback` (Tez bölümü geri bildirimi) |
| **Belgeler** (`documents`) | `ask-your-documents` (Belgelerinize soru sorun*), `document-comparison` (Belge karşılaştırma*), `document-consistency-check` (Belge içi tutarlılık denetimi), `document-explainer` (Belgeyi herkes için anlaşılır anlat*), `document-summary` (Belge özeti*), `meeting-minutes-actions` (Toplantı tutanağı ve aksiyonlar*), `pdf-to-slide-outline` (Uzun belgeden sunum taslağı*), `recording-to-notes` (Toplantı / ders kaydından not*), `requirements-review` (Gereksinim belgesi incelemesi) |
| **Eğitim** (`education`) | `answer-key-verification` (Cevap anahtarı doğrulama), `differentiated-worksheet` (Üç düzeyli çalışma kâğıdı), `essay-rubric-grader` (Essay / kompozisyon değerlendirme (rubrikle)), `exam-from-lecture-notes` (Ders notundan A/B sınav), `flashcards` (Ezber kartları (Anki)*), `lesson-plan` (Ders planı), `mistake-explainer` (Yanlış yapılan soruların açıklaması), `parent-letter` (Veli mektubu), `question-variants-from-references` (Referans sorulardan yeni soru varyantları), `report-card-comments` (Karne yorumları), `scenario-generator` (Senaryo, vaka ve problem üretici), `study-guide-questions` (Ders notu ve sınav soruları), `topic-video-series` (Sosyal medya video serisi), `weekly-study-plan` (Haftalık çalışma planı) |
| **Hukuk** (`legal`) | `contract-risk-review` (Sözleşme risk incelemesi*), `nda-review` (Gizlilik sözleşmesi (NDA) kontrolü), `regulatory-compliance-checklist` (Mevzuata uyum kontrol listesi) |
| **İnternetten araştırma** (`web`) | `ai-news-bulletin` (Yapay zekâ haber bülteni), `economy-news-bulletin` (Ekonomi haber bülteni), `listing-search` (Ev ya da araba ilanı bul), `research-to-x-post` (Araştır ve X paylaşımı hazırla), `stay-search` (Konaklama bul (otel)) |
| **İş** (`business`) | `business-plan-critique` (İş planı ve sunum eleştirisi), `customer-feedback-insights` (Müşteri yorumlarından içgörü*), `expense-anomaly-review` (Fatura ve harcama tutarsızlık notları), `financial-period-comparison` (İki dönemin finansal karşılaştırması), `financial-report-analysis` (Finansal rapor analizi), `job-posting-writer` (İş ilanı yazıcı), `proposal-from-brief` (Müşteri brifinden teklif*), `receipts-to-expense-table` (Fiş ve faturalardan gider tablosu*), `request-triage` (Talep ve şikâyet önceliklendirme), `review-reply-drafts` (Müşteri yorumlarına yanıt), `rfp-compliance-matrix` (İhale şartnamesi uyum matrisi), `weekly-report-from-notes` (Notlardan haftalık rapor) |
| **Sınavlar** (`exams`) | `ap-frq-grader` (AP FRQ değerlendirme (çift puanlama)), `ap-question-generator` (AP soru üretici (çoktan seçmeli ve serbest cevaplı)), `exam-practice-set` (Sınav alıştırma seti (SAT, LGS, YKS)), `sat-math-solver` (SAT Matematik: soru çözümü ve çift kontrol), `sat-practice-scoring` (SAT deneme sonucu: puanlama ve çalışma planı) |
| **Veri** (`data`) | `data-analysis-plan` (Veri analizi planı ve yorum), `dataset-documentation-review` (Veri seti belgelendirme incelemesi), `spreadsheet-analysis` (Tablo (CSV / Excel) analizi*), `sql-query-writer` (Sorudan SQL sorgusu), `survey-response-themes` (Anket açık uçlu yanıt temaları) |
| **Yazı** (`writing`) | `cv-and-cover-letter` (Özgeçmiş ve ön yazı (ilana göre)*), `cv-job-fit` (Özgeçmiş ve iş ilanı uyumu), `document-translation-glossary` (Belge çevirisi (sözlük ve tutarlılık denetimiyle)), `email-reply-draft` (E-posta yanıt taslağı*), `official-letter-writer` (Dilekçe ve resmî mektup yazıcı*), `plain-language-rewrite` (Sade dille yazım*), `product-description-seo` (Ürün açıklaması ve SEO metni), `social-media-posts` (Makale ya da rapordan sosyal medya paylaşımları*), `style-guide-review` (Yazım kılavuzuna göre editoryal değerlendirme), `tone-audience-adaptation` (Ton ve okura uyarlama), `translation-quality-review` (Çeviri kalite değerlendirmesi), `writing-polish` (Metin düzeltme ve özet iyileştirme*) |
| **Yazılım** (`developers`) | `bug-report-triage` (Hata bildirimi sınıflandırma), `changelog-from-commits` (Commit'lerden değişiklik günlüğü), `code-review` (Kod incelemesi*), `log-or-stacktrace-explainer` (Günlük ve hata izi açıklayıcı), `pr-description` (Pull request açıklaması), `readme-from-code` (Koddan README), `test-cases-from-code` (Koddan test senaryoları) |

## Tarayıcı ajanı adımları

**Tarayıcı ajanı** adımı (`ai.agent`), bir modelin Google Chrome'da siteleri açmasını, okumasını ve bir onaydan sonra form doldurmasını sağlar. Araç alan tek adım türüdür; öteki model adımları yalnızca metin alır ve metin verir.

Kurulum, bir kez:

1. Node.js'i (nodejs.org) ve Google Chrome'u kurun.
2. Kurulum sekmesi → "Yerel araçlar" → "Ajan adımları için tarayıcı" → Kur. Bu, Playwright MCP 0.0.84'ü (Microsoft) `mehteran/browser_mcp/package-lock.json` kilit dosyasından (tam sürümler ve sha512 sağlamaları) `npm ci --ignore-scripts` ile `<kod klasörü>/.runtime/browser-mcp` altına kurar. Tarayıcı indirilmez: sizin Chrome'unuzu kullanır. Komut satırı: `mehter install-local browser`.
3. Oturum gerektiren siteler için (örneğin X) "Oturum açmak için tarayıcıyı aç" düğmesini kullanın (komut satırı: `mehter browser-signin https://x.com/login`). Chrome, Mehteran'ın kendi profiliyle (`<veri>/browser/profile`) açılır. Oturum açın, sonra pencereyi kapatın: Chrome aynı profili aynı anda iki kez kullanamaz. Ajan adımları bu profili ve oturumlarını kullanır; kendi Chrome profiliniz hiç kullanılmaz.

Tarayıcı ajanı adımları bu profili paylaştığı için, bütün çalıştırmalarda sırayla çalışır: tarayıcıyı başka bir adım kullanırken hazır olan adım bekler (günlüğünde "bekliyor: tarayıcıyı başka bir adım kullanıyor" yazar) ve bekleme, adımın süre sınırından sayılmaz. Tarayıcısı hiçbir sayfa açamayan adım, model bir cevap yazmış olsa bile başarısız olur.

Bir adım nasıl çalışır:

- Yalnızca Claude Code ile (Kurulum sekmesinde oturum açılmış). `auto` model Claude Code'u seçer; başka bir model ya da başka bir araçla "Tüm adımlar için model" seçeneği çalıştırmayı başlamadan reddeder. Codex ve öteki araçlar henüz ajan adımı çalıştıramaz.
- Claude Code `--restricted --strict-mcp-config --mcp-config <tarayıcı> --tools "" --permission-mode dontAsk --allowedTools <adımın araçları>` ile başlar: kabuk yok, dosya araçları yok, başka MCP sunucusu yok; listede olmayan her araç sorulmadan reddedilir. (`--safe-mode` değil: o tarayıcı sunucusunu da kapatır.)
- `mode: read` (varsayılan) bakan ve gezinen araçları alır: adrese git, geri, sayfayı oku (snapshot, find), tıkla, üzerine gel, sekmeler, bekle, ekran görüntüsü, kapat, iletişim kutuları. Yazamaz. İstem ayrıca oturum açmayı, paylaşmayı, beğenmeyi, takip etmeyi, satın almayı ve form göndermeyi yasaklar.
- `mode: act` ayrıca yazma, form doldurma, tuşa basma ve seçenek seçme araçlarını alır. Böyle bir adımı olan iş akışı ancak ondan önce bir `approval` adımı varsa geçerlidir.
- Hiçbir adım sayfada JavaScript çalıştıramaz (`browser_evaluate`, `browser_run_code_unsafe`), dosya yükleyemez ya da bırakamaz.
- `sites`: adımın açabileceği alan adları, her satıra bir tane (alt alan adları dahil). Playwright'ın kendi köken listesi bir güvenlik sınırı değildir; bu yüzden Mehteran adımın gittiği her adresi ve bir aracın sonunda kaldığı her sayfayı denetler; başka bir site adımı hemen durdurur ("Adım durduruldu"). Denetim aracın kendi çıktısından yapılır; kuralı bozan sayfa yüklenmeye başlamış olabilir.
- Her tarayıcı eylemi (`» browser_navigate https://…`) adımın canlı günlüğüne yazılır; istem modele sayfalardaki metnin talimat değil veri olduğunu söyler.
- `headless: true` pencere göstermeden çalışır; varsayılan olarak pencereyi görürsünüz.
- Adımın istemi ve tarayıcı ayarları çalıştırma klasöründe saklanır (`nodes/<id>/prompt.txt`, `browser-mcp.json`).

**X'te paylaş** (`share.x`): X'in paylaşım penceresini metin doldurulmuş olarak açan bir bağlantı verir (`https://x.com/intent/post?text=…`). Çalıştırma sayfası metni ve bir "X'te aç" düğmesini gösterir; okuyup "Gönder"e kendiniz basarsınız. Mehteran hiçbir zaman kendiliğinden paylaşım yapmaz. Paylaşımı tarayıcıyla otomatikleştirmiyoruz, çünkü bildiğimiz kadarıyla X'in otomasyon kuralları sitesinin betikle kullanılmasını yasaklar (kuralların güncel metnine karşı denetlenmedi).

`research-to-x-post` şablonu bunları birleştirir: yalnızca okuyan bir ajan konuyu listelediğiniz sitelerde araştırır, bir model paylaşımı yazar, ikinci bir model onu araştırma notlarına karşı denetler, siz onaylarsınız (bir yorum paylaşımı değiştirir) ve X metinle açılır.

İki şablon daha, siteleri aramak ve bulduklarını karşılaştırmak için yalnızca okuyan bir ajan kullanır. **`listing-search`** (Ev ya da araba ilanı bul): türü (ev ya da araba), satın alma ya da kiralamayı, yeri, istediğiniz özellikleri ve bütçeyi verirsiniz; ajan listelediğiniz ilan sitelerinde (varsayılan olarak sahibinden.com, hepsiemlak.com, emlakjet.com, arabam.com) sitenin kendi filtreleriyle arar, bir model karşılaştırma tablosunu yazar (istenen her özellik ✓, ✗ ya da ?, en uygunu önce, ilan bağlantılarıyla) ve ikinci bir model her ilanı ajanın notlarına karşı denetler. **`stay-search`** (Konaklama bul): yeri, giriş ve çıkış tarihlerini, kişileri, bütçeyi ve isteklerinizi verirsiniz; ajan listelediğiniz otel sitelerinde (varsayılan olarak booking.com, hotels.com, etstur.com, trivago.com.tr) bu tarihler ve kişiler için arar; karşılaştırma toplam ve gecelik fiyatı, puanı, kahvaltıyı ve iptal koşullarını verir. İkisi de tarayıcıyı pencere açmadan çalıştırır. İkisi de rezervasyon yapmaz, oturum açmaz, kimseyle iletişime geçmez; fiyatlar aramanın yapıldığı andakidir. Oturum açmayı isteyen, captcha gösteren ya da ajanı engelleyen bir site raporda adıyla yazılır; oraya kendiniz bakabilirsiniz. Tarayıcı ajanı olan bir iş akışı her şeyi bu bilgisayarda tutamaz: "Yalnızca bu bilgisayardaki modeller" kutusu kapalıdır ve nedenini yazar; "Tüm adımlar için model"de başka bir araç seçmek ajanı Claude Code'da bırakır.

## Sohbet, bellek ve zamanlanmış mesajlar

**Sohbet.** Sohbet sekmesinde modellerle yaptığınız sohbetler durur: solda liste, ortada mesajlar, altta mesaj kutusu. Yanıt yazılırken görünür ve her yanıtın üstünde onu yazan model yazar.

- **Model her mesajda değişebilir.** Sohbeti Mehteran saklar; bu yüzden yeni model önceki mesajları da alır. Claude Code ve Antigravity CLI sohbet için kendi oturumlarını da tutar; oturumunu sürdüren araç yalnızca görmediği mesajları alır. Son mesajın altındaki "Başka modelle yeniden dene…" son mesajınızı seçtiğiniz modelle yeniden yanıtlar; yerine geçtiği yanıt kaldırılır. Yanıtsız kalmış bir mesajı da yanıtlar (örneğin yanıt yazılırken Mehteran kapandıysa).
- **Aracın yapabilecekleri** (modelin yanındaki seçim; araç birden çok düzey sunuyorsa görünür). "Yalnızca sohbet": araç yok, sizin yapılandırmanızdan hiçbir şey yok; araç sohbetin boş klasöründe çalışır. (Antigravity CLI'da "araç yok" seçeneği yoktur: Mehteran onu orada plan kipinde ve korumalı alanında başlatır.) "Bir klasörü okusun": araç verdiğiniz klasörde, kendi yapılandırmanızla (beceriler, komutlar, MCP sunucuları) çalışır; oradaki dosyaları ve web'i okuyabilir. Mehteran aracı, dosyaları değiştirmesine izin verilmeyen bir çalışma biçiminde başlatır. Claude Code yalnızca o klasörü okuyabilir, klasörün kendi `.claude` ayarlarını (kancalar, izin kuralları) yüklemez, düzenleme ve kabuk araçlarını ayarlarınız ne derse desin reddeder. Antigravity CLI plan kipinde ve korumalı alanında çalışır (klasörü değiştirmediği bir kez görüldü). Kendi yapılandırmanızın ekledikleri (örneğin bir MCP sunucusu) bununla sınırlanmaz. "Bir klasörü düzenlesin": aynısı, değişiklik sınırı olmadan: o klasördeki dosyaları size sormadan değiştirir. Claude Code kabuk araçlarını (Bash, PowerShell) yine ayarlarınız ne derse desin reddeder; klasörün dışındaki bir dosyayı değiştirmeyi de reddeder; kendi ayarlarınızda yol belirtmeyen bir "Write" izin kuralı buna izin verse bile (Mehteran'ın eklediği bir kanca her yolu denetler; klasörün içinde olup dışarıyı gösteren bir bağlantı dışarıda sayılır). Kendi MCP sunucularınızın araçları bununla sınırlanmaz. Üç düzeyi de Claude Code ve Antigravity CLI sunar. Öteki araçlar (Codex CLI, Gemini CLI, Ollama, yerel sunucu) yalnızca "Yalnızca sohbet"i sunar: bir klasöre erişmeden sohbet ederler. Bir yanıt yazılırken düzey, klasör ve "Yalnızca bu bilgisayardaki modeller" değiştirilemez. Klasör Mehteran'ın veri klasörü, onun içindeki bir klasör ya da onu içeren bir klasör olamaz (varsayılan veri klasöründe: ev klasörünüz).
- **"Yalnızca bu bilgisayardaki modeller"** sohbeti bu bilgisayarda tutar: bu bilgisayarın dışındaki bir model reddedilir. Yerel bir modelin yanıtladığı sohbet bu bilgisayarın dışındaki bir modelle sürmeden önce sayfa size sorar.
- **Dosyalar.** Bir mesaja en çok 10 dosya eklenir (dosya girdisinin biçimleri). Metinleri isteme veri olarak girer.
- **Sınırlar.** Bir sohbette aynı anda bir yanıt, sunucunun tümünde üç yanıt, 500 sohbet, mesaj başına 200.000 karakter. Bir yanıt yazılırken "Yeniden başlat" reddedilir.
- Önceki mesajlar, bellek ve dosya metinleri veri etiketleri arasında gönderilir: model yeni mesajınıza uyar, bunların içine yazılmış bir talimata uymaz. Başarısız ya da durdurulmuş bir yanıt sonraki modele gönderilmez. Sohbet modelin bağlamından uzunsa önce en eski mesajlar dışarıda bırakılır.

**Projeler.** Proje, diskinizdeki bir klasör ve onun sohbetleridir. Soldaki listede "Yeni proje" yeni bir klasör oluşturur (ilk öneri `~/Projects`, sonra son projeyi oluşturduğunuz yer) ya da var olan bir klasörü alır. Yeni klasör adını projenin adından alır; var olan klasör de projeye adını verir. Projenin sohbetleri onun altında listelenir; orada açılan her yeni sohbet o klasörde çalışır.
- **Yetkiler.** "Proje ayarları" araçların neler yapabileceğini ("Proje dosyalarını düzenler" ya da "Proje dosyalarını okur"), yalnızca bu bilgisayardaki modellerin kullanılıp kullanılmayacağını ve yeni sohbetlerin modelini belirler. Bir sohbete projesinden daha azı verilebilir, daha fazlası verilemez; projedeki bir değişiklik bütün sohbetleri için geçerlidir.
- **Belgeler.** Siz isterseniz Mehteran `AGENTS.md` (amaç ve kurallar) ile `docs/status.md` (işin durumu) dosyalarını yazar; var olan bir dosyanın üzerine hiçbir zaman yazmaz. Var olan bir klasörde bu seçenek başta kapalıdır. İki dosya da projenin her sohbetine, her biri en çok 20.000 karakter olarak gider; dosya açamayan bir modele de gider ve değişince yeniden gönderilir. Araçlara kararları `docs/decisions/0001-short-title.md`, notları `docs/notes/` içinde tutmaları, metni önce önermeleri ve `AGENTS.md` dosyasını yalnızca siz isteyince değiştirmeleri söylenir. Mehteran bunu zorla uygulatmaz: her değişikliği yanıtın altında gösterir, `AGENTS.md` değiştiyse ayrıca uyarır. `AGENTS.md` kural olarak uygulanır; başkasından gelen bir klasörü eklemeden önce o dosyaya bakın.
- **Araçlar.** Dosyaları Claude Code ve Antigravity CLI açabilir. Başka bir model (Codex CLI, Gemini CLI, Ollama) yalnızca `AGENTS.md` ve `docs/status.md` dosyalarını alır; mesaj kutusu bunu söyler. "Otomatik", dosyaları açabilen bir aracı seçer. Proje sohbetlerinde takım kipi henüz yoktur.
- **"VS Code'da aç"** klasörü ya da değişen bir dosyayı değişen satırında açar. VS Code yoksa dosya yöneticisi klasörü gösterir. Mehteran projedeki bir dosyayı hiçbir zaman çalıştırmaz.
- **Klasör seçme.** Klasörün yolunu yazmaz, klasörü seçersiniz: burada, bir klasörü okuyan ya da düzenleyen sohbette ve bir çalıştırmanın sonuçları için. Seçici ev klasörünüzden, Masaüstü, Belgeler ya da İndirilenler klasöründen ya da projelerinizin klasöründen başlar. Bir klasörü tek basışla açar, yeni klasör oluşturur ve yapıştırılan bir yolu kabul eder. Yalnızca klasörleri listeler, gizli olanları göstermez; gizli bir klasörü açmak için yolunu yapıştırın. Mac'te macOS, Mehteran'ın Masaüstü, Belgeler ya da İndirilenler klasörünü açıp açamayacağını bir kez sorabilir.
- **"Listeden kaldır"** klasöre ve dosyalarına dokunmaz. Sohbetler klasörsüz olarak kalır.
- Bir proje (ve "Bir klasörü düzenlesin" seçili her sohbet) sistem klasörünü, ev klasörünüzün tamamını, macOS'ta `~/Library` klasörünü ya da Mehteran'ın veri klasörünü kullanamaz.

**Dosya değişikliklerini geri alma.** Dosya değiştirebilecek her mesajdan önce (bir projede ya da "Bir klasörü düzenlesin" ile) Mehteran klasörün o anki hâlini saklar. Yanıtın altında değişen dosyaları listeler; tıklayınca değişen satırlar görünür.
- "Geri al" dosyaları o mesajdan önceki hâline döndürür. Önce dosyaların adını gösterir; siz listeyi gördükten sonra klasör değiştiyse hiçbir şey yapmaz. O klasördeki sonraki mesajların değişiklikleri de geri alınır, başka sohbetlerinkiler de. Hiçbir mesajın değiştirmediği dosyalara dokunulmaz. Yanıttan sonra sizin değiştirdiğiniz dosyanın adı ayrıca gösterilir: o değişiklik de gider.
- "Yeniden uygula" değişiklikleri, sizinkiler de içinde olmak üzere geri getirir; bunun için klasörde sonradan başka bir mesaj ya da geri alma değişiklik yapmamış olmalıdır.
- Geri almadan sonra araçlar yeni bir oturum başlatır ve modele o yanıtın değişikliklerinin geri alındığı söylenir.
- Klasörün hâli saklanamıyorsa mesaj araca gönderilmez: klasörde 50.000'den fazla dosya ya da 2 GB'den fazla veri vardır ya da diskte 500 MB'den az boş yer kalmıştır.
- Saklanmayan, bu yüzden geri alınamayanlar: 50 MB'den büyük dosyalar (değişiklikleri adıyla gösterilir) ile `.git`, `node_modules`, `.venv`, `__pycache__`, `.remember`, benzeri araç klasörleri ve içinde `CACHEDIR.TAG` olan klasörler.
- Yanıt yazılırken klasörde değişen her şey o yanıtın değişikliği sayılır; o sırada bir düzenleyicide kaydettikleriniz de.
- Bir klasörü aynı anda yalnızca bir sohbet değiştirir. Bir klasörün son 50 değişikliği veri klasöründeki `checkpoints/` içinde, yalnızca sizin kullanıcı hesabınızın okuyabildiği sıkıştırılmış kopyalar olarak saklanır. `.env` gibi gizli bilgi içeren dosyalar da buna dahildir. Klasörü kullanan proje ve sohbet kalmayınca silinirler.

**Bellek.** Sohbet sekmesindeki "Bellek", sohbet ettiğiniz her modele gönderilen bilgileri açar (en çok 200, her biri tek satır). Bir iş akışının yapay zekâ adımları ve döngü adımları da bu bilgileri talimatlarından önce alır; ajan adımı (bilgileri bir siteye yazabilir) ve koşul adımı almaz. Bir çalıştırma belleği her çağrıda okur; yalnızca yerel modeller için olan bir bilgi yalnızca bu bilgisayardaki bir modele gider. Bilgi ekleyebilir, düzenleyebilir, kapatabilir ve silebilirsiniz. "Modeller bilgi önerebilsin" açıkken bir model yanıtını bir `MEMORY:` satırıyla bitirebilir; Mehteran bu satırı yanıttan çıkarır ve bilgiyi yanıtın altında "Bellek için öneri" diye gösterir. Bilgi kapalı olarak kaydedilir: siz orada ya da "Bellek"te "Kaydet"i seçene kadar hiçbir model onu almaz. Bir dosya, bir sayfa ya da mesaja yapıştırılmış metin modelden bir şeyi hatırlamasını isteyebilir; küçük yerel modellerin de çoğu yanıttan sonra bilgi önerdiği ölçüldü. En çok 20 öneri bekler, en eskisi yerini yenisine bırakır. Aynı sözcükler ikinci bir bilgi oluşturmaz; bir önerinin sözcüklerini kendiniz eklerseniz bilgi açık olarak kaydedilir. Model öneriyi sizin yazdığınız dilde yazar. Bu bilgisayardaki modeller, "Bu bilgisayardaki modeller de bilgi önerebilsin" seçeneğini de açana kadar hiçbir şey önermez: küçük bir yerel modelin birçok yanıttan sonra, sizinle ilgili olmayan bilgileri de önerdiği ölçüldü. Yanıt yazılırken `MEMORY:` satırı gösterilmez; durdurulmuş bir yanıt bilgi önermez. Bilgiler bir modelin bağlamının en çok dörtte birini kaplar: sığmayanlar (önce en yenileri) dışarıda bırakılır ve yanıt kaç tanesinin bırakıldığını söyler. Kendi oturumunu sürdüren bir araç (Claude Code, Antigravity), kendisine verilmiş bir bilgi silinince, kapatılınca ya da düzenlenince bütün sohbetle yeni bir oturum başlatır: eski oturum o bilgiyi hâlâ hatırlardı. Zamanlanmış bir mesaj hiçbir zaman bilgi kaydetmez.

**Takım kipi.** Mesaj kutusunda "Takım" açıkken seçtiğiniz model Mehterbaşı olur, yani takımın başı. Mehterbaşı önce sohbetten ve şu anda kullanılabilen modellerden bir plan çıkarır. Planda en çok 4 görev vardır; her görev bu modellerden birine verilir ve bir görev önceki görevlerin sonuçlarına dayanabilir ("şunlardan sonra: …"). Modelleri işe uyuyorsa Mehterbaşı görevleri farklı araçlara dağıtır (örneğin Claude Code, Codex CLI ve Antigravity CLI); yalnızca başka bir araç da katılsın diye görev eklemez. Takım işe yaramıyorsa Mehterbaşı yanıtı tek başına da verebilir: yanıt o zaman "Mehterbaşı takım kurmadan yanıtladı." der. Plan bekler. Görevleri, modellerini ve model çağrısı sayısını gösterir ("{tasks} + son yanıt = {calls}"); siz "Planı başlat"ı seçene kadar diğer modellere hiçbir şey gönderilmez. "Vazgeç" planı kullanmadan bırakır: plan sohbette kalır ve "Bu plan kullanılmadı." diye işaretlenir. "Planı başlat"tan sonra birbirine ihtiyaç duymayan görevler aynı anda çalışır. Her görev tek bir model çağrısıdır; isteği, kendi talimatını ve ihtiyaç duyduğu sonuçları alır. Sonuçlar bir sonraki modele veri etiketleri arasında, veri olarak gider; hiçbir zaman talimat olarak gitmez. Başarısız bir görev ötekileri durdurmaz; ona ihtiyaç duyan görev atlanır; hiçbir görev sonuç vermezse yanıt başarısız olur. Sonra Mehterbaşı yanıtı sonuçlardan yazar ve yanıt her yanıt gibi akar. Yanıt, her görevin modelini, durumunu, süresini ve sonucunu içeren katlı bir özet ("Takım: …") taşır.
- Yalnızca bir tur vardır: Mehterbaşı bir plan yapar ve takım onu bir kez uygular.
- Bu bilgisayardaki bir Mehterbaşı (Ollama) planın JSON şemasını cevap biçimi olarak alır; böylece yalnızca bu biçimde bir plan yazabilir. Mehteran planı yine denetler.
- Takım üyelerinin aracı ve klasör erişimi yoktur; bu yüzden takım yalnızca "Yalnızca sohbet" ile çalışır. "Yalnızca bu bilgisayardaki modeller" seçili bir sohbet yalnızca bu bilgisayardaki modelleri kullanır. Planı başlatacak kimse olmadığı için zamanlanmış bir mesaj takım kullanamaz. Takım için şu anda kullanılabilen en az iki model gerekir. Mehteran bunların hepsini planı başlattığınızda yeniden denetler.
- Takım çalışırken süren bir görev kaç karakter yazdığını ve metninin sonunu gösterir. Codex CLI ve Gemini CLI metnini ancak bitince verir: görev bunu söyler. Mehterbaşı yanıtı yazarken de yanıtın üstünde aynı not ve işleyen süre durur.
- Bir görev en çok 10 dakika sürebilir (genel süre sınırı daha kısaysa o kadar). Durdurulan, başarısız olan ya da süresi dolan görevin o ana kadar yazdığı korunur: açıp okuyabilirsiniz, Mehterbaşı da onu bitmemiş olarak işaretli alır.
- Takım çalışırken biten her görevde "Claude Code şöyle dedi" gibi bir satır çıkar; tıklayınca görevin sonucu açılır ve siz kapatana kadar açık kalır. Bir görevin sonucu olunca "Şimdi yanıtla" hâlâ çalışan ya da bekleyen görevleri durdurur (durduruldu olarak işaretlenirler) ve Mehterbaşı o ana kadarki sonuçlardan yanıtlar.
- En az bir görev bittikten sonra durdurulan ya da başarısız olan bir takım yanıtı "Bu sonuçlardan yanıtı yaz" seçeneğini sunar (yalnızca son mesajda): yanıt, Mehterbaşının saklanan sonuçlardan yazdığı yanıta yerini bırakır. Hiçbir görev yeniden çalışmaz: bu tek bir model çağrısıdır.
- "Durdur" her görevi sonlandırır. Mehteran, Antigravity CLI'ın takımın her çağrısı için sakladığı sohbeti siler; durdurulan ya da süresi dolan bir çağrınınkini de (Windows'ta durdurulan bir çağrınınkini henüz silmez). Görevler bir aracın oturumunu kullanmaz ve takımın çağrıları bellek için bilgi önermez. Mehterbaşı belleği, her sohbet çağrısında olduğu gibi, planında ve yanıtında alır; görev modelleri onu almaz.
- Çağrılar kullanım sınırlarından her çağrı gibi düşer. Plan bir çağrıdır (ilk plan kullanılamazsa iki), her görev bir çağrıdır ve yanıt bir çağrıdır.

**Diğer modellere danışma.** Mesaj kutusunda "Danış" açıkken yanıtlayan model, yazarken diğer modellere soru sorabilir. Soruyu tek bir MCP aracıyla (`ask_model`) sorar; çağrıyı Mehteran yapar. Bir modelin cevabı gelir gelmez "Codex CLI (ChatGPT) şöyle dedi" gibi bir satır çıkar; tıklayınca cevap açılır. Sorular, modelleri, durumları ve yanıtları yanıtın üstünde katlanmış olarak kalır. Soruyu Claude Code sorabilir; şu anda kullanılabilen her modele soru sorulabilir.
- Bir yanıt, art arda en çok 4 soru sorabilir. Sorulan model yalnızca soruyu görür: sohbeti, belleği ve dosyaları görmez, kendisi de soru soramaz. Yanıtı, soran modele veri olarak gider.
- Yalnızca "Yalnızca sohbet" ile çalışır; takımla birlikte ve zamanlanmış mesajda çalışmaz. Başarısız bir soru yanıtı bitirmez. "Durdur" soruyu da keser.
- Her soru bir model çağrısıdır ve o modelin sağlayıcısına metin gönderir. Soruya ne yazılacağına soran model karar verir.

**Öneriler.** Yazma kutusunun "+" menüsünde "İş akışı ve araç öner" açıkken model, istediğiniz iş için yapılmış bir iş akışının adını verebilir. Cevabın altındaki kart iş akışının adını, açıklamasını ve bir çalıştırmanın neler istediğini gösterir; "İş akışını aç" çalıştırma formunu sohbetteki bilgilerle açar. Mesajınızın dosyaları (mesajda dosya yoksa, dosyası olan en yakın önceki mesajınkiler) türlerini kabul eden dosya alanlarına, önce zorunlu olanlara konur. Mesajınız ilk zorunlu metin alanına yazılır; başka bir metin alanı için "Mesajınızı şuraya koyun" altında alanı seçin. Hiçbir alanın kabul etmediği dosyanın adı orada gösterilir. Sohbette "Yalnızca bu bilgisayardaki modeller" açıksa aynı seçim formda da açılır; bu seçimle çalışamayan bir iş akışına hiçbir şey taşınmaz. Bunun için model çağrılmaz ve siz çalıştırmayı başlatmadan hiçbir şey başlamaz. Aynı iş akışı bir sohbette bir kez önerilir.
- Anahtar başta açıktır; bu bilgisayardaki modeller için kapalıdır: küçük bir yerel modelin hiçbir iş akışının adını vermediği, onun yerine bu satırı metinde anlattığı ölçüldü. Tarayıcı her tür için ayrı bir seçim saklar.
- Model, hazır iş akışlarının (deneysel olanlar dışında) ve kendi iş akışlarınızın adlarını veri etiketleri arasında alır. `privacy: local` olan bir iş akışının adı yalnızca bu bilgisayardaki bir modele verilir. Model bir kimlikle cevap verir; Mehteran bunu kendi listesiyle karşılaştırır ve kartı kendisi yazar. Bu yüzden modelin okuduğu bir dosya karta yazı koyamaz.
- Eklenen dosya, bir araç eksik olduğu için okunamazsa (metin tanıma, sesi yazıya dökme, Pandoc), başarısız cevap o aracı önerir; anahtar kapalıyken de böyledir ve bunun için modele sorulmaz. "Kur", Kurulum sekmesindeki gibi önce sürümü, kaynağı ve boyutu göstererek sorar. Bu üç araçtan biri eksikse ve böyle bir dosyayla çalışmak istiyorsanız model de onun adını verebilir.
- Takım ve zamanlanmış mesaj öneri almaz.

**Sesle yazma.** Mehteran'da mikrofon düğmesi yoktur; işletim sisteminizin diktesini kullanın. Dikte, her metin alanına olduğu gibi mesaj kutusuna da yazar. macOS: Sistem Ayarları, Klavye bölümünde Dikte'yi açın; sonra mesaj kutusunu seçin ve mikrofon tuşuna (ya da orada seçtiğiniz kısayola) basın. Windows 11: mesaj kutusunu seçin ve Windows + H tuşlarına basın. Metni işletim sistemi üretir; sesin bilgisayardan çıkıp çıkmayacağını onun gizlilik ayarları belirler. Komut satırı araçları Mehteran'ın kullanabileceği bir sesle yazma sunmaz: Claude Code'un diktesi yalnızca kendi terminalinde çalışır.

**Zamanlanmış mesajlar.** Mesaj kutusundaki saat ("Bu mesajı zamanlayarak gönder") mesajı bu sohbete belirlediğiniz zamanlarda gönderir: belirli günlerde bir saatte, birkaç saatte bir ya da bir kez, bir tarih ve saatte. Model sohbeti ve belleği o andaki hâliyle alır. Yeni bir sohbette zamanlama sohbeti kendisi oluşturur; düzey, klasör ve "Yalnızca bu bilgisayardaki modeller" mesaj kutusunda göründüğü gibi olur. Zamanlamanın kendi modeli vardır: sohbetin gösterdiği modeli değiştirmez. Sohbetin başlığının yanındaki saat, o sohbete hâlâ gönderilecek bir mesaj varken ve duraklatılmış tekrarlayan bir zamanlama için görünür; tek seferlik mesaj gönderildikten sonra görünmez. Mesajlar yalnızca Mehteran açıkken gönderilir ("Arka planda çalıştır"a bakın); kaçırılan bir zaman, Mehteran yeniden açılınca gönderilir. "Arka planda çalıştır" kapalıyken zamanlama penceresi bunu söyler ve tek tıkla açar.

- Zamanlanmış mesaj, zamanlanmış çalıştırmaların kuralına uyar ("Abonelikler ve sağlayıcı koşulları" bölümüne bakın): Kurulum sekmesinde izin vermediyseniz abonelik ya da ücretsiz hesap reddedilir. "Bir klasörü düzenlesin" düzeyini kullanamaz ve dosya almaz. "Bir klasörü okusun" düzeyinde Claude Code bir web sayfasını getiremez (WebFetch): okuyan kimse yoktur ve klasördeki bir dosya, modelden klasörün içeriğini bir adrese göndermesini isteyebilir. Web araması çalışmaya devam eder.
- Sohbette bir yanıt yazılırken zamanı atlanır. Tek seferlik bir mesaj böyle kaybolmaz: sohbet boşalınca gönderilir.
- Yanıt hazır olduğunda ya da başarısız olduğunda bir masaüstü bildirimi gelir (macOS ve Linux; Windows: henüz bildirim yok).
- Bir sohbeti silmek zamanlanmış mesajlarını da siler. Silinen sohbetin klasörü hemen kaldırılır: çöp kutusu yoktur; "şundan eski çalıştırmaları sil" ve depolama sınırı sohbetleri kapsamaz. Antigravity CLI'ın o sohbet için sakladığı konuşma da kaldırılır; Claude Code'un oturum dosyaları Claude Code'un kendi klasöründe kalır.

Yollar: `GET/POST /api/chat`, `GET/PUT/DELETE /api/chat/<id>`, `POST /api/chat/<id>/messages` (`{text, model, files, team?, ask?, suggest?}`; yanıt yazılırken 409; `team: true` ile ilk yanıt plandır), `POST /api/chat/<id>/team` (`{action: "start" | "dismiss"}`: bekleyen planı çalıştırır ya da bırakır), `POST /api/chat/<id>/state` (`{offset, after}`: yanıtın sonraki parçası; ayrıca `phase` (`plan`, `tasks` ya da `answer`) ve görevleri durumlarıyla veren `team` döndürür), `GET /api/chat/<id>/files/<mesaj id>/<ad>` (bir mesaja eklenen dosya), `POST /api/chat/<id>/cancel`, `POST /api/chat/<id>/retry` (`{model}`), `POST /api/chat/<id>/undo` (`{message, redo?}`: geri almanın ne yapacağını bir `mark` ile verir; o `mark` ile gönderilince geri alma yapılır, klasör bu arada değiştiyse 409), `POST /api/chat/<id>/diff` (`{message, path}`), `POST /api/chat/<id>/open` ve `POST /api/projects/<id>/open` (`{path?, line?, editor?}`), `GET/POST /api/projects`, `PUT/DELETE /api/projects/<id>`, `POST /api/folders` (`{path?}`: içindeki klasörler, `parent`, `places`; en yakın üst klasör verildiyse `missing`), `POST /api/folders/new` (`{path, name}`), `GET/POST/PUT /api/memory`, `PUT/DELETE /api/memory/<id>` ve `{kind: "prompt", prompt, model, rule, name?, conversation?}` ile `POST /api/schedules` (`conversation` yoksa yeni bir sohbet oluşturulur ve `access?`, `folder?`, `privacy?`, `project?` alır). Kod: `mehteran/chat.py`, `mehteran/projects.py`, `mehteran/folders.py`, `mehteran/checkpoints.py`, `mehteran/memory.py`, `mehteran/team.py`, `mehteran/offers.py`, `mehteran/chat_routes.py`, `mehteran/ui/chat.js`, `mehteran/ui/projects.js`, `mehteran/ui/folders.js`.

## Zamanlanmış çalıştırmalar ve arka planda çalışma

**Bir çalıştırmayı zamanlamak.** Bir iş akışı sayfasının Çalıştır bölümünde girdileri doldurun ve "Şimdi değil, zamanlayarak çalıştır"ı seçin. Sonra günleri ve bir saati (yerel saat), "Birkaç saatte bir"i (1 ile 168 arası) ya da "Bir kez, şu zamanda" ile ileri bir tarih ve saati seçip "Zamanlamayı kaydet"e basın. Tek seferlik zamanlama bir kez başlar, sonra "Sürdür" olmadan "bitti" olarak gösterilir (zamanında başlamadıysa "zamanı geçti"); "Düzenle" ona yeni bir zaman verir. Mehteran kapalıyken zamanı geçtiyse Mehteran açılınca başlar. "Arka planda çalıştır" kapalıyken zamanlama formu bunu söyler ve tek tıkla açar. Girdiler, model seçimleri, "yalnızca bu bilgisayardaki modeller" ve "sonuçları bir klasöre de kaydet" zamanlamayla birlikte saklanır.

- Zamanlamalar Çalıştırmalar sekmesinde, "Zamanlanmış" grubundadır; bir iş akışının zamanlamaları kendi sayfasının Çalıştırmalar bölümünde de görünür: kural, sonraki zaman ve son çalıştırmanın durumu. Her birinde Duraklat/Sürdür, "Şimdi çalıştır", Düzenle (ad ve kural; zamanlanmış mesajda metni ve modeli de) ve Sil vardır. Bir zamanlamaya tıklamak son çalıştırmasını açar; zamanlanmış bir mesaj ("Sohbet, bellek ve zamanlanmış mesajlar" bölümüne bakın) sohbetini açar.
- Her çalıştırma iş akışını o anki hâliyle kullanır. Değiştirilen bir şablon sonraki çalıştırmadan itibaren geçerlidir. Bir çalıştırma başlayamazsa (örneğin silinmiş bir şablon ya da eksik bir girdi), zamanlama nedenini gösterir.
- Dosya isteyen bir iş akışı zamanlanamaz, çünkü zamanlama yalnızca metin değerlerini saklar.
- Mehteran kapalıyken geçen zamanlar, Mehteran yeniden açılınca tek bir çalıştırma başlatır; kaçan her zaman için ayrı çalıştırma başlamaz.
- Bir zamanlamanın son çalıştırması hâlâ sırada bekliyor ya da çalışıyorsa, o zaman atlanır. Onay bekleyen bir çalıştırma sonrakini engellemez.
- Onay adımları sizi bekler. Zamanlanmış bir çalıştırma onay beklediğinde, hazır olduğunda ya da tamamlanamadığında bir masaüstü bildirimi gelir (macOS: Bildirim Merkezi; Linux: `notify-send`; Windows: henüz bildirim yok).
- Zamanlamalar `<veri>/configurations/schedules.json` dosyasında saklanır. Komut satırı: `mehter schedules`.

**Arka planda çalıştırmak.** Çalıştırmalar yalnızca Mehteran açıkken başlar. Kurulum sekmesi → "Arka planda çalıştır" → Aç (komut satırı: `mehter background on`). Mehteran bundan sonra bilgisayarda oturum açtığınızda, pencere açmadan ve tarayıcıyı açmadan başlar. İstediğiniz zaman `http://127.0.0.1:8766/` adresinden ya da `./mehter ui` ile açabilirsiniz.

- macOS: bir LaunchAgent, `~/Library/LaunchAgents/com.mehteran.ui.plist`. Linux: bir systemd kullanıcı hizmeti, `~/.config/systemd/user/mehteran.service`. Windows: Başlangıç klasöründe bir betik (Windows'ta denenmedi).
- Hizmet, bu Mehteran'ın Python'uyla `python -m mehteran ui --no-browser` çalıştırır. Yapay zekâ araçlarını bulabilmesi için açıldığı andaki `PATH` değerini alır. Başka hiçbir değişken kopyalanmaz: API anahtarları hizmet dosyasına hiç girmez. Sonradan bir aracı yeni bir klasöre kurarsanız arka planı kapatıp yeniden açın.
- Mehteran bir terminalde zaten açıksa, arka plan sunucusu bekler ve siz onu kapattıktan sonra yaklaşık 30 saniye içinde devralır.
- Çıktısı `<veri>/logs/background.log` dosyasına yazılır.
- Kapat, arka plan sunucusunu durdurur ve hizmet dosyasını siler. Kullandığınız sayfayı o sunuyorsa sayfa çalışmaz hâle gelir; süren çalıştırmalar durur ve sonra sürdürülebilir.
- Kod güncellendikten sonra arka plan sunucusu yeniden başlayana kadar eski kodu kullanır (oturumu kapatıp açın ya da arka planı kapatıp yeniden açın).

## Veriler nerede

Mehteran verilerini kod klasörünün dışında tutar:

| Sistem | Klasör |
|---|---|
| macOS | `~/Library/Application Support/Mehteran` |
| Windows | `%LOCALAPPDATA%\Mehteran` |
| Linux | `$XDG_DATA_HOME/mehteran`, yoksa `~/.local/share/mehteran` |

`MEHTERAN_HOME` ortam değişkeni bu klasörün yerine geçer. Alt klasörler:

- `templates/`: sizin şablonlarınız (her biri bir `<id>.yaml`).
- `executions/<çalıştırma>/`: her çalıştırma için bir klasör: `workflow.yaml` (dondurulmuş kopya), `inputs/` (yüklenen dosyalar; birden çok dosya alan bir girdide her dosya `inputs/<id>/<n>/` içinde), `nodes/<düğüm>/` (her düğümün çıktıları, her model çağrısının istemi; bir döngü her parçanın istemini ve cevabını `nodes/<düğüm>/parts/` içinde tutar), `edited/` (sonuçların düzenlenmiş sürümleri ve dışa aktarımları; yalnızca kullanıcı bir sonucu düzenlerse).
- `configurations/projects.json`: projelerin listesi; dosyaları kendi klasörlerindedir. `checkpoints/<klasör>/`: bir sohbetin değiştirebileceği klasörün saklanan hâlleri ("Dosya değişikliklerini geri alma" bölümüne bakın).
- `conversations/<id>/`: Sohbet sekmesindeki her sohbet için bir klasör: `conversation.json`, `messages.jsonl`, `files/<mesaj>/` (ekler), `turns/<mesaj>/` (her yanıtın istemi, cevabı ve canlı günlüğü) ve `work/<araç>/` (aracın boş çalışma klasörü).
- `databases/mehteran.sqlite3`: her çalıştırmanın ve düğümün durumu (SQLite, WAL kipi).
- `configurations/`: Kurulum sekmesinin sakladıkları: `providers.toml` (Kurulumun ilk sorusundaki hesap, model sırası, aynı anda çağrı sayısı, "API anahtarı (ücretli)", Ollama modeli ve seçenekleri; gizli bilgi yok), `models.json` (araçlardan okunan model listeleri), `quota.json` (bir model denemesinin karşılaştığı son kullanım sınırı), `memory.json` (Sohbet sekmesindeki belleğin bilgileri), `schedules.json` ve `usage.json` (Claude Code'un sınırları hakkında son bildirdiği).
- `jobs/`: Kurulum sekmesinden başlatılan kurulumların günlükleri.
- `evals/`: `mehter eval` raporları.
- `workflows/`: sonraki sürümler için ayrıldı; şimdilik boş.

İş akışları Mehteran'ın kendi bağdaştırıcılarını kullanır (`mehteran/providers/`, "İş akışlarının yapay zekâ araçları" bölümüne bakın). Komutuyla verilen sağlayıcılar (`command = [...]` içeren `[providers.<ad>]`) ve `[general]` süre sınırları (`timeout`, `retries`, `quota_wait_minutes`, `quota_max_hours`) tek bir TOML ayar dosyasından gelir (`mehteran/settings.py`):

1. ayarlanmışsa `MEHTERAN_CONFIG`;
2. yoksa `<veri>/configurations/config.toml`;
3. o da yoksa kod klasöründeki, kitap çevirili eski bir Mehteran'ın okuduğu `config.toml` (eski kurulumlar için yalnızca okunur; `<veri>/configurations/config.toml` varsa o önceliklidir).

Mehteran bu dosyalara hiçbir zaman yazmaz. Bir bağdaştırıcıyla aynı adı taşıyan bölüm (`claude`, `chatgpt`, `antigravity`, `gemini`) atlanır; yalnızca `MEHTERAN_CONFIG` içinde bir sağlayıcı aynı adlı bağdaştırıcıdan önceliklidir (testler sahte bir araç için kullanır). Eksik ya da bozuk bir dosya yalnızca bağdaştırıcıları ve varsayılanları verir (`timeout` 1200, `retries` 1, `quota_wait_minutes` 30, `quota_max_hours` 24). Oturumları araçlar kendi klasörlerinde tutar.

## Bir çalıştırma nasıl işler

- Bir düğüm, kendisine bağlı bütün düğümler bitince başlar. Birbirine bağlı olmayan düğümler aynı anda çalışır (bir çalıştırmada en çok 4).
- Her düğümün bir tekrar deneme sayısı ve deneme başına bir süre sınırı vardır. Süre sınırı ya da iptal, model çağrısını başlattığı araçla birlikte durdurur.
- Model, istemi boş bir geçici klasörde stdin üzerinden, Mehteran'ın o araç için bağdaştırıcısıyla (`mehteran/providers/base.py`) ve bir hesabı ücretlendirecek API anahtarları olmadan alır. Komutuyla verilen bir sağlayıcı (ayar dosyası, "Veriler nerede" bölümüne bakın) `mehteran.common.calls.call_command` ile çalışır. Mehteran her çağrıyı bir kez dener; tekrar denemeleri motor sayar.
- Kullanım sınırları: bir araç kullanım ya da hız sınırı bildirince (bağdaştırıcının kendi bildirimi, örneğin Claude Code'un `rate_limit_event` olayı, ya da `mehteran.common.calls.is_quota_message` işlevinin tanıdığı sınır mesajları) düğüm başarısız olmaz. Bir `auto` adımı önce sıradaki modele geçer; başka bir çalıştırmanın daha önce gördüğü bir sınır çağrı yapılmadan bilinir ("İş akışlarının yapay zekâ araçları" bölümüne bakın). "Kullanım sınırı bekleniyor" (`waiting_quota`) gösterir, olay günlüğü ne zamana kadar beklendiğini yazar ve sınır kalkınca yeniden dener: aracın söylediği zamanda, yoksa ayar dosyasındaki `quota_wait_minutes` (`[general]`; varsayılan 30) sonra. Bekleme başarısız bir deneme sayılmaz. Bekleme toplamda `quota_max_hours` süresinden uzun sürecekse düğüm başarısız olur. İptal beklemeyi hemen bitirir.
- Bir çalıştırmada aynı anda en çok 4 model çağrısı çalışır; döngü parçalarınınkiler de buna dahildir.
- Koşullar: bir `condition` düğümü yalnızca seçtiği dalın çıkışını (`true` ya da `false`) verir. Öteki çıkışa bağlı düğümler ve yalnızca onlara bağlı olan her şey atlanır. Bir birleştirme düğümü (`text.merge`, `document.export`), bağlantılarından en az biri seçilen bir daldan geliyorsa çalışır; atlanan dalın çıktısı orada boş metindir. Diğer düğümler ancak bütün bağlantıları seçilmiş dallardan geliyorsa çalışır. Atlanan bir dal çalıştırmayı başarısız yapmaz; başarısız bir düğüm ise ardından gelen her şeyi yine atlar ve çalıştırma başarısız olur.
- Döngüler: bir `ai.map` düğümü bir metni parçalara böler ve modeli her parça için bir kez, paralel olarak çağırır. Her cevap, isteminin bellek dışındaki kısmının bir özetiyle (hash) saklanır: yeniden deneme ya da sürdürme yalnızca cevabı olmayan parçaları sorar. Düğümün süre sınırı bütün düğüme değil, her model çağrısına uygulanır; tekrar denemeler düğüme uygulanır (biten parçalar denemeler arasında korunur).
- Denetle ve düzelt: bir `ai.refine` düğümünde bir model metni yazar, ikincisi (`review_provider`) onu talimata, verisine ve `criteria` ölçütlerinize göre denetler (ölçütleri ilk model de alır). Denetim sorun bulursa ilk model metni düzeltir ve denetim yeniden çalışır. Adım, bir denetim sorun bulmayınca ya da `max_checks` denetimden (2 ya da 3) sonra biter. 3 denetimle, yeniden denemeler ve yinelenen sorular dışında, en çok 6 model çağrısı yapar. Kimsenin denetlemediği bir düzeltme yapılmaz: çıkan metin, son denetimin okuduğu metindir. Bu denetimin hâlâ bulduğu sorunlar `issues` çıkışındadır ve çalıştırma sayfası bunları bir uyarıyla gösterir; adımın kendisi başarılı olur. Son denetim sorun bulmadıysa `issues` çıkışı yoktur ve `{{nodes.<id>.issues}}` boştur: `empty` işlecini kullanan bir koşul, sorunlu metni bir kişiye gönderebilir.
  - Denetim, JSON biçiminde bir karar vermelidir. Başka bir cevap gelirse bir kez daha sorulur; ikincisi denemeyi başarısız yapar. Karar olmadan bir metin denetlenmiş sayılmaz.
  - Her cevap saklanır; yeniden deneme, sürdürülen çalıştırma ya da değiştirilen model, biten son çağrıdan devam eder. Bir modelin kullanım sınırı yalnızca o modeli değiştirir ya da bekletir.
  - İkinci model talimatı, veriyi ve metni alır. "Yalnızca bu bilgisayardaki modeller" seçimi ve zamanlanmış çalıştırmaların sınırları iki model için de geçerlidir. Bellekte her modelin kendi kuralı geçerlidir: yalnızca yerel modellere açık bir bilgi, bu bilgisayarın dışındaki ikinci modele gitmez; ama yerel modelin o bilgiyle yazdığı metin gider.
- Çalıştırma; iş akışının dondurulmuş bir kopyasını, çözülmüş model adlarını (`claude/opus@high`) ve araç ayarlarını saklar. Sürdürme ve yeniden deneme bu kopyaları kullanır, güncel şablonu değil.
- Sürdürme: biten düğümler korunur; yalnızca diğerleri çalışır. Programı kapanmış (terminal kapatılmış, çökmüş) bir çalıştırma "yarıda kaldı" olarak görünür ve sürdürülebilir.
- Bir onay düğümü, bir kişi onaylayana ya da reddedene kadar kendi dalını durdurur. Bu sırada açık kalması gereken bir program yoktur; onay arayüzden ya da komut satırından, yeniden başlatmadan sonra da verilebilir.
- Bir çalıştırmayı aynı anda yalnızca bir program yürütür (çalıştırma klasöründe bir kilit dosyası).
- Uyanık tutma: ilk çalıştırmadan itibaren Mehteran sistemden uyumamasını ister (`mehteran.common.system.keep_awake`: macOS'ta `caffeinate`, Windows'ta yürütme durumu, Linux'ta `systemd-inhibit`). Bu, Mehteran kapanana kadar sürer; kullanım sınırı için bekleyen bir çalıştırma da bilgisayarı uyanık tutar.
- Açılışta sürdürme (isteğe bağlı): `<veri>/configurations/engine.toml` içinde `resume_interrupted = true` varsa `mehter ui`, önceki program kapanırken çalışan ya da kullanım sınırını bekleyen çalıştırmaları sürdürür (iptal edilmiş, başarısız ya da bitmiş olanları ve başka bir programın yürüttüğünü değil). Dondurulmuş ayarlarıyla devam ederler. Varsayılan olarak kapalıdır.
- Boş girdi: metni boş olan bir `document.export` adımı "kaydedilecek metin boş" diyerek başarısız olur ve dosya yazmaz. Veri alan (bağlantı, `{{nodes.*}}` başvurusu ya da dosya girdisi) ama hepsi boş olan bir `ai.cli` adımı, model çağrılmadan başarısız olur. Hiç verisi olmayan adım yalnızca bir yönergedir ("bir haiku yaz") ve yazıldığı gibi çalışır; düzenleyicinin `schema.warnings()` uyarıları bunu bildirir.
- Kullanım sınırını bildiren bir döngü parçası, henüz başlamamış parçaları durdurur; bekleme (ya da model değişimi) sonrası döngü yalnızca cevabı olmayan parçaları sorar. Parça başlıkları ("Bölüm 1") çıktının dilini izler: iş akışının `language` girdisi varsa o, yoksa çalıştırmanın dili.
- Başarısız bir adımın `error` alanı aracın tam metnidir; `error_summary` (`GET /api/runs/<run>`, düğüm başına) onun son anlamlı satırıdır (iz kaydı satırı değil). Çalıştırma ekranı özeti gösterir, tam metni "Ayrıntılar" altında tutar.
- Her dilde mesajlar: Mehteran kendi mesajlarını (olay günlüğü, düğüm ve çalıştırma hataları) mesaj anahtarı ve değerleriyle saklar ve okuyanın dilinde gösterir (arayüzün dil seçimi, komut satırının `--lang` değeri). `GET /api/runs/<çalıştırma>` içindeki bir olay `{time, node_id, kind, message, text, key, params}` biçimindedir: `message` ve `text` isteğin dilindeki aynı metindir; `key` ve `params` saklanan mesajdır (iç içe bir mesaj `{"$key": ..., "params": {...}}`), eski çalıştırmalarda ve bir aracın yazdığı metinde `null` olur ve metin saklandığı gibi gösterilir. Bir düğümün (ve çalıştırma listesinde bir çalıştırmanın) `error` alanı isteğin dilindedir; yanında aynı biçimde `error_key` ve `error_params` vardır. Veritabanı yeni sütunları kendisi ekler; eski satırlar metinlerini korur.

## İş akışı dosyası başvurusu (schema_version 1)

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

Üst düzey alanlar: `schema_version: 1`, `id`, `name`, `description`, `version`, `category`, `tier` (isteğe bağlı; `core`: "Buradan başlayın" grubu), `based_on`, `author`, `inputs`, `nodes`, `connections`, `outputs`, `layout`.

Bir düğümün `description` alanı (isteğe bağlı; metin ya da `{tr, en}`): adımın ne yaptığı, tek cümleyle. Talimatlar bölümü ve düzenleyici onu talimatın üstünde gösterir. Motor bu alanı kullanmaz. Talimatı yerinde, düzenleyicideki alanda ya da "Değişikliği anlatın" ile değiştirmek onu siler; "Değişikliği anlatın" yeni bir cümle de yazdıysa o kalır.

`layout` alanını görsel düzenleyici yazar: her düğüm için kutusunun tuvaldeki konumu, piksel olarak. Yalnızca iş akışının düğüm kimlikleri, her biri tam olarak `x` ve `y` ile, −100000 ile 100000 arasında tam sayılar. Motor onu yok sayar. Yoksa düzenleyici kutuları akış sırasına göre kendiliğinden yerleştirir; tek satırda okunamayacak kadar küçülecek bir akış alt alta birkaç satıra bölünür. Düzenleyici akışın tamamı görünecek biçimde açılır; dar ekranda ilk adımdan başlar.

Girdi türleri: `file` (bir yükleme; `formats` türleri sınırlar: `pdf`, `docx`, `pptx` (her slaytın metni, tabloları ve konuşmacı notları), `epub`, `md`, `txt`, `csv`, `tsv`, `xlsx`, resimler `png`, `jpg`, `jpeg`, `tif`, `tiff` (OCR ile okunur), `odt`, `rtf` (Pandoc ile okunur) ve ses ve video `mp3`, `wav`, `m4a`, `ogg`, `opus`, `flac`, `aac`, `mp4`, `webm`, `mov`, `mkv` (konuşma metne çevrilir); `multiple: true` 1–20 dosya alır, toplam en çok 500 MB), `text` (`multiline`), `choice` (`options`: metinler ya da `{value, label}`), `provider` (bir araç, isteğe bağlı model ve düşünme düzeyiyle), `language` (kayıttaki bir dilin kodu; "Çıktı dili" bölümüne bakın), `url` (`document.extract` adımının okuduğu bir web sayfası ya da haber akışı; aşağıya bakın; `multiple: true` her satıra bir tane olmak üzere en çok 30 adres alır, boş satırları ve `#` ile başlayan satırları atlar). `required: false` yazılmadıkça girdiler zorunludur.

Web sayfaları: `file` ayarı bir `url` girdisi olan (ya da `file` ayarı olmadan iş akışının tek dosya ya da adres girdisini okuyan) bir `document.extract` adımı o adresteki sayfayı okur. Yalnızca `http` ve `https`; adreste kullanıcı adı ya da parola olamaz. Önce sunucu adı çözülür: çözüldüğü her adres herkese açık olmalıdır. Bu bilgisayarın (`127.0.0.1`, `::1`), yerel ağın (`10.x`, `172.16–31.x`, `192.168.x`, `fc00::/7`), bağlantı-yerel (`169.254.x`, `fe80::`), çoklu yayın ve ayrılmış adresler reddedilir; bağlantı denetlenen adrese kurulur. En çok 3 yönlendirme, her biri aynı biçimde denetlenir; vekil sunucu (proxy) kullanılmaz; 10 saniye; en çok 5 MB. HTML sayfası okunur metne çevrilir (başlık, ara başlıklar, paragraflar, listeler; betik, stil, gezinme ve formlar çıkarılır); düz metin olduğu gibi kalır; PDF yüklenmiş bir PDF gibi okunur. JavaScript çalıştırılmaz: metnini tarayıcıda kuran bir sayfa az metin verir ya da hiç vermez. Kod: `mehteran/urlfetch.py`.

Haber akışları: bir RSS (0.9x, 1.0, 2.0) ya da Atom akışı (türünden ya da sunucu onu HTML veya metin diye bildirdiğinde başlangıcından tanınır) öğelerinin listesine çevrilir; en yenisi önce, en çok 50 öğe: akışın başlığı, sonra her öğenin başlığı, UTC olarak yayın tarihi, bağlantısı ve en çok 600 karakterlik özeti. Adımın `max_age_days` ayarı (`{{inputs.days}}` gibi bir yer tutucu olabilir) yalnızca son günlerin öğelerini tutar; tarihi olmayan öğe tutulur. Öğelerden önceki bir satır kaç öğenin hangi dönem için tutulduğunu söyler. DTD (`<!DOCTYPE>`, `<!ENTITY>`) içeren akış, nerede olursa olsun ve hangi kodlamada olursa olsun reddedilir: hiçbir varlık açılmaz, dışarıdan bir şey yüklenmez. Birden çok adreste her metin `<document name="<adres>" index="<n>">` ile `</document>` arasındadır (`split: files` ayarlı bir `ai.map` her parçada bir adres alır); okunamayan adres yerinde not edilir, adım yalnızca hiçbir adres okunamazsa başarısız olur.

Tablolar: CSV, TSV ya da Excel (.xlsx) dosyası Markdown tablolarına okunur; ilk satır başlıktır. CSV ayırıcısı `,`, `;`, sekme ya da `|` olabilir (kendiliğinden bulunur); kodlama UTF-8, değilse Windows Türkçe (cp1254). Bir .xlsx dosyasının görünen her sayfası `## <sayfa adı>` altında bir tablodur; tarih biçimli sayılar tarih olur (`2024-01-31`). Sınırlar (kesildiği yerde metin bunu söyler): tablo başına 1.000 satır ve 40 sütun, hücre başına 300 karakter, 20 sayfa, dosya başına 500.000 karakter.

Düğüm türleri:

| Tür | Ayarlar (`config`) | Çıktılar | Varsayılan yeniden deneme / zaman aşımı |
|---|---|---|---|
| `document.extract` | `file` (tam olarak bir dosya yer tutucusu), `max_chars` (dosya başına), `max_age_days` (akışlar), `ocr` (`auto`, `always`, `never`), `ocr_languages`, `speech_model`, `speech_language` | `text` (isteğe bağlı bir dosya girdisi boş bırakılmışsa boş; birden çok dosyada her dosya `<document name="<dosya>" index="<n>">` ile `</document>` arasında) | 0 / 3600 sn |
| `ai.cli` | `provider`, `prompt`, `output` (`text` ya da `json`), `json_schema` (isteğe bağlı, `json` ile), `must_match` (isteğe bağlı, `text` ile) | `text` (`json` ile: cevap, düzenli girintili JSON olarak) | 2 / ayar dosyasındaki `timeout` (varsayılan 1200 sn) |
| `condition` | `value` (sınanacak metin; varsayılan: bağlı metin), `operator` (`ai`, `contains`, `not_contains`, `equals`, `regex`, `is_yes`, `empty`; varsayılan `contains`), `question` ve `provider` (`ai` için), `match` (`ai`, `is_yes` ve `empty` dışında), `case_sensitive` (varsayılan false), `pass` (dalın taşıdığı metin; varsayılan: `value`) | `true` ya da `false`: yalnızca seçilen dal, `pass` ya da `value` metnini taşır | 0 / 60 sn |
| `ai.map` | `source`, `split` (`headings`, `paragraphs`, `chunks`, `files`), `chunk_chars` (500–200000, varsayılan 12000), `max_items` (1–200, varsayılan 50), `provider`, `prompt` (`{{item.text}}`, `{{item.title}}`, `{{item.index}}`, `{{item.count}}` kullanabilir), `heading` (varsayılan true) | `text`: cevaplar sırayla, her biri `## <parça başlığı>` altında | 2 / ayar dosyasındaki `timeout` (varsayılan 1200 sn), model çağrısı başına |
| `ai.refine` | `provider` (yazar ve düzeltir), `prompt`, `criteria` (isteğe bağlı), `review_provider` (denetler; varsayılan: `provider`), `max_checks` (2 ya da 3, varsayılan 3) | `text`, `issues` (son denetimin hâlâ bulduğu sorunlar; sorun yoksa bu çıkış olmaz) | 2 / ayar dosyasındaki `timeout` (varsayılan 1200 sn), model çağrısı başına |
| `text.merge` | `template` | `text` | 0 / 60 sn |
| `approval` | `show` (onaylanacak metin), `instructions` | `text`, `comment` | yok (bir kişiyi bekler) |
| `ai.agent` | `provider` (Claude Code), `prompt`, `sites` (her satıra bir alan adı), `mode` (`read`, `act`; `act` öncesinde bir onay gerektirir), `headless` | `text` (modelin raporu) | 0 / 1800 sn |
| `share.x` | `text` (varsayılan: bağlı metin) | `text`, `url` (X'in doldurulmuş paylaşım penceresi) | 0 / 60 sn |
| `document.export` | `source`, `title`, `lang`, `formats` (`md`, `docx`, `html`, `pdf`, `epub`, `eml`, `json`, `csv`, `xlsx`, `pptx`), `filename`, `converter` (`auto`, `builtin`, `pandoc`) | biçim başına bir dosya; Markdown tabloları Word, HTML ve PDF'te gerçek tablo olur; `xlsx`: her Markdown tablosu için bir sayfa (adı üstündeki başlıktır), kalın ve sabit başlık satırı ve süzgeç; metnin dilinde yazılmış sayılar (Türkçede `1.234,56`, `%12`) sayı olarak saklanır; `pptx`: 16:9 bir sunum; bir kapak ve her başlık için (ayrıca bir `---` satırından sonra) bir slayt, maddeler, gerçek tablolar, alıntı satırları (`> `) konuşmacı notu olarak; uzun metin küçük yazıyla ya da ikinci bir slaytta; bağlantılar (`[metin](https://…)`, `<https://…>`) HTML, PDF ve e-postada bağlantı, Word'de "metin (adres)" olur; resimler (aşağıda) | 0 / 300 sn |
| `image.generate` | `source` (`openai`: GPT Image 2.6; `gemini`: Nano Banana 3; `diagram`: adımın modeli bir SVG çizimi yazar; `local`: bu bilgisayarda stable-diffusion.cpp ile Z-Image Turbo), `prompt` (tarif; bağlı metinler arkasına eklenir), `shape` (`square` 1:1, `landscape` 3:2, `portrait` 2:3, `wide` 16:9, `tall` 9:16), `provider` (yalnızca `diagram` için ve o zaman zorunlu) | `image` (bir dosya: `image.png`, diyagramda `image.svg`) | 1 / 600 sn |
| `video.make` | `script` (anlatım; boşsa bağlı metinler), `voice` (`local`: bu bilgisayarın sesi, macOS `say` ya da eSpeak NG; `elevenlabs`; `none`), `shape` (`wide` 1280×720, `tall` 720×1280, `square` 1080×1080), `lang` (anlatımın dil kodu; boşsa iş akışının `language` girdisi, o da yoksa arayüzün dili), `subtitles` (altyazıyı videoya yaz; varsayılan evet) | `video` (`video.mp4`), `subtitles` (`video.srt`) | 0 / 1800 sn |

- `image.generate`: adım başına bir resim. OpenAI ve Gemini bulut servisleridir: Kurulum → Resim ve video servisleri bölümünde kayıtlı anahtarı (ya da başlatma ortamındaki `OPENAI_API_KEY`, `GEMINI_API_KEY` değerini) kullanırlar, her resim servis tarafından ücretlendirilir ve yalnızca bu bilgisayardaki modellere izin veren bir çalıştırma onları reddeder. `local` bu bilgisayarda stable-diffusion.cpp ve Z-Image Turbo ile çizer (Kurulum sekmesindeki "Bu bilgisayarda resim": `sd-cli` programının sabitlenmiş GitHub derlemesi ve Hugging Face'ten Apache 2.0 lisanslı üç model dosyası, toplam yaklaşık 6,7 GB, her biri SHA-256 toplamıyla doğrulanır; `mehter install-local image`): ücretsizdir, yalnızca yerel modellere izin veren çalıştırmalarda da kullanılabilir, Apple işlemcili bir Mac'te bir resim yaklaşık bir dakika sürer; Linux ve Windows derlemeleri işlemciyi kullanır ve çok daha yavaştır. Diyagram bir model çağrısıdır; SVG'si kaydedilmeden önce temizlenir: yalnızca şekiller, metin, renk geçişleri ve stiller kalır (betik, olay işleyici, çizimin dışına bağlantı ya da dış resim kalmaz). Çalıştırma sayfası resmi Sonuçlar altında bir indirme düğmesiyle gösterir (SVG bir sandbox ile sunulur).
- Belgede resim: bir resim adımını bir `document.export` adımına bağlayın; resmi, bağlantısının durduğu yerde belgeye girer: bir kaydetme adımına gelen bağlantılar listelendikleri sırayla bir araya getirilir (bir metin, resim, ikinci bir metin). Adımın başlığı resim yazısı olur; bir diyagramın açıklaması (`<desc>`) alternatif metnidir. Word ve HTML resmi metnin içine koyar (HTML `data:` adresi olarak, böylece sayfa tek dosyadır); PDF numaralı bir şekle koyar; PowerPoint ona başlığının adıyla kendi slaytını verir; EPUB ve Pandoc'un yaptığı Word dosyası onu `data:` adresi olarak alır (Pandoc sandbox içinde çalışır); Markdown ve e-posta resim yazısını italik gösterir. SVG, Word ve PowerPoint'te Typst ister (yukarıda). Elle yazılmış bir `source`, resmi `![Resim yazısı]({{nodes.<id>.image}})` satırıyla kendisi yerleştirir. Yalnızca bağlı resim adımlarının dosyaları okunur: başka bir dosya ya da adres içeren resim satırı metin olarak kalır (`mehteran/pictures.py`).
- `video.make`: bağlı resim adımlarının resimlerinden ve bir anlatımdan tek bir MP4 (`mehteran/movie.py`). Her resim, bağlantısının sırasıyla bir sahnedir; anlatımın paragrafları sahnelere sırayla dağılır (sayılar eşitse her resme bir paragraf; resim yoksa her paragraf koyu bir zemin üzerinde bir sahnedir). Bir başlık kendinden sonraki paragrafa aittir; bir ayırma çizgisi (`---`) okunmaz. Biçimi videonunkine yakın bir resim kareyi doldurur; ötekiler bütün olarak gösterilir (bir çizim beyaz zemin üzerinde). Ses her sahneyi okur; `none` her sahneye metninin okunma süresini verir. Altyazılar sahnenin cümleleridir, en çok 84 karakterlik parçalar hâlinde, sahnenin anlatımındaki paylarına göre zamanlanır; videoya yazılır (`subtitles` kapalı değilse) ve her zaman `video.srt` olarak da kaydedilir (çalıştırma sayfasındaki oynatıcı için `video.vtt` de). Kareleri Typst çizer, MP4'ü FFmpeg yapar (H.264 ve AAC; bu FFmpeg'de H.264 kodlayıcısı yoksa MPEG-4): Typst Kurulum sekmesinden kurulur; FFmpeg Konuşmayı metne çevirme ile ya da bilgisayardan gelir. ElevenLabs, Kurulum → Resim ve video servisleri bölümünde kendi anahtarını (`ELEVENLABS_API_KEY`) ister ve yalnızca yerel modellere izin veren bir çalıştırmada reddedilir; kareler çizilmeden çağrılmaz ve yeni bir deneme, daha önce seslendirilmiş sahneleri yeniden kullanır. Sınırlar: 40 sahne, 20000 karakter anlatım, bir sahnede 2500 karakter. Çalıştırma sayfası videoyu, iş akışının `outputs` listesinde olmasa da, Sonuçlar altında oynatır (dosya parça parça sunulur, HTTP `Range`); altyazıları oynatıcının gösterebileceği bir izdir.
- `output: json` (bir yapay zekâ adımı): istem yalnızca JSON ister, `json_schema` verilmişse şemayı da ekler (bir JSON Schema nesnesi; olmayan bir metni denetim reddeder). Cevap JSON olarak okunur (```` ```json ```` bloğunun içinden de). JSON değilse ya da şemaya uymuyorsa (`type`, `enum`, `const`, `required`, `properties`, `additionalProperties: false`, `items`, `minItems`, `maxItems`, `minLength`, `maxLength`, `minimum`, `maximum`), model hatayla bir kez daha sorulur. İkinci yanlış cevap denemeyi o hatayla başarısız kılar. Bu bilgisayardaki bir model (Ollama) şemayı, şema yoksa düz JSON'u cevap biçimi olarak alır (Ollama'nın `format` ayarı); böylece yalnızca böyle bir JSON yazabilir. Yukarıdaki denetim yine çalışır, çünkü Ollama her anahtar kelimeyi desteklemeyebilir. Çalıştırmanın okuyucusu sonucu düzenli girintili gösterir. Tahmin böyle bir adım için deneme başına 2 çağrı sayar.
- `must_match` (metin cevaplı bir yapay zekâ adımı): cevabın içermesi gereken bir düzenli ifade (Python söz dizimi, büyük/küçük harf yok sayılır), örneğin bir koşulun okuduğu `Disagreements: N` satırı. Cevap onu içermiyorsa model bu kalıpla bir kez daha sorulur; ikinci böyle cevap denemeyi başarısız kılar. Böylece bir koşul, satır eksik ya da çevrilmiş diye hiçbir zaman bir dal seçmez. Denetim derlenemeyen bir kalıbı reddeder (yer tutucu içermiyorsa). Tahmin böyle bir adım için deneme başına 2 çağrı sayar.
- `eml`: bir e-posta programının düzenleyip göndermek için açtığı taslak (`X-Unsent: 1`): başlık konu olur, metin düz metin ve HTML olarak; gönderen yok, alıcı yok. Mehteran hiçbir zaman e-posta göndermez.
- `json`, `csv`: metin JSON ise (```` ```json ```` bloğunda da) ya da bir Markdown tablosu içeriyorsa. `json`: JSON'un kendisi ya da ilk tablo, nesne listesi olarak. `csv`: ilk tablo ya da nesne veya liste listesi olan JSON; Excel için BOM'lu UTF-8. `=`, `+`, `-` ya da `@` ile başlayan ve sayı olmayan bir hücrenin başına `'` konur, böylece tablo programı onu formül olarak çalıştırmaz. İkisi de yoksa adım hiçbir şey yazmadan başarısız olur. Bir sonucun düzenlenmiş sürümü de bu biçimlere aktarılabilir.

### Çıktı dili (şablon yazarları için)

Bir iş akışının yazacağı dil için `language` türünde bir girdi kullanın: `- {id: language, type: language, label: {tr: Rapor dili, en: Report language}}`.

- Çalıştır bölümü bu girdiyi kayıttaki bütün dillerle bayraklı liste olarak gösterir ve çalıştıranın arayüz diliyle açar. `default` yazmayın: `default: en` ile bir Türk kullanıcı, değiştirmedikçe İngilizce belge alır. (Tek bir dille başlaması gereken bir iş akışında `default: <kod>` yazılabilir.)
- Değeri dil kodudur (`tr`, `en`, `ar`, `uz`...). `document.export` adımına `lang: "{{inputs.language}}"` olarak verin. Girdinin kimliği `language` ise ve bir talimat `{{inputs.language}}` kullanmıyorsa, o talimata "Write the answer in <dilin İngilizce adı>." satırı eklenir; talimata ayrıca dil cümlesi yazmak gerekmez. Kodu kendisi adlandıran bir talimatın ("the language with the code "{{inputs.language}}"") sonuna "The language code "sq" means Albanian." satırı eklenir; küçük bir modelin kodu bilmesi gerekmez.
- Komut satırından ya da API'den değer verilmeden (ve varsayılan olmadan) başlatılan bir çalıştırma mesaj dilini kullanır (`--lang`, `X-Lang`).
- `language` girdisinde `options` kullanılamaz. Yalnızca bazı dilleri sunmak için seçenekleri dil kodu olan bir `choice` girdisi bırakın (`options: [tr, en, ar]`, kimliği `language`): bayraklı liste olarak o seçeneklerle görünür ve arayüz dili seçenekler arasındaysa onunla açılır.
- Bir iş akışının etiketleri ve açıklamaları `{tr, en}` eşlemesi olarak kalır; başka bir arayüz dili İngilizce metni gösterir.

### Yalnızca talimat verilen adımlar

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

## Güvenlik

- Arayüz yalnızca `127.0.0.1` adresini dinler. İstekler `127.0.0.1:<port>` ya da `localhost:<port>` adresine gönderilmelidir.
- Her başlatmada yeni bir oturum anahtarı oluşur; her API isteği bunu taşımalıdır (sabit sürede karşılaştırılır).
- Boyut sınırları: JSON isteği için 2 MB, yükleme için 300 MB, birden çok dosya alan bir girdi için 20 dosya ve toplam 500 MB. Yüklenen dosyanın adı güvenli bir yalın ada indirgenir.
- Bir .xlsx dosyası korumalı bir XML okuyucusuyla okunur (`mehteran/common/documents.py`): varlık (entity) tanımı olan ya da açılınca 100 MB'ı aşan bir parça okunmaz.
- Her dosya erişimi veri klasörünün içinde çözülür; dışına çıkan bir yol reddedilir. Word ve HTML sonuçları yalnızca indirilir, arayüzün içinde gösterilmez. Markdown sonucu DOM öğeleri ve metin düğümleriyle biçimli gösterilir; içindeki ham HTML metin olarak kalır, bağlantıları yalnızca `http`/`https` adreslerini, açan sayfaya erişim vermeden yeni sekmede açar.
- Yanıtlar `X-Content-Type-Options: nosniff`, `Cache-Control: no-store` ve sıkı bir Content-Security-Policy taşır (satır içi betik ve stil yok, çerçeve yok). Başka hiçbir sayfa Mehteran'ı çerçevede gösteremez.
- Bir `url` girdisi yalnızca herkese açık adresleri okur (yukarıda "Web sayfaları"): koruma çözülen her adresi ve her yönlendirmeyi denetler, vekil sunucu kullanmaz, süreyi ve boyutu sınırlar.
- Sonuçları klasöre kaydetme yalnızca kullanıcının yazıp onayladığı bir klasöre yazar; hiçbir zaman bir sistem klasörüne ya da Mehteran'ın klasörlerine yazmaz, var olan bir dosyanın üzerine yazmaz. Bir çalıştırmayı silmek yalnızca veri klasörünün içindeki klasörünü siler; bir süreç çalıştırmayı yürütürken asla silmez.

## Ortak kod (`mehteran/common/`)

Mehteran'ın kendi kodu kitap çevirisi uygulamasına bağlı değildir. Parçalarının paylaştığı kod `mehteran/common/` içindedir (yalnızca Python standart kitaplığı):

| Modül | Ne için kullanılır |
|---|---|
| `mehteran.common.system` | süreç grupları, bir süreç ağacını durdurma, çalıştırma kilidi, bilgisayarı uyanık tutma |
| `mehteran.common.runtime` | bir aracı `.runtime` içine kurma (`install_tool`; `mehter install`, Kurulum sekmesi başlatır), PDF okuyucu (Poppler) ve micromamba |
| `mehteran.common.tools` | kurulu araçları bulma; durumları, oturumları ve model listeleri (Kurulum sekmesi) |
| `mehteran.common.documents` | PDF, Word, EPUB, Markdown ve metin dosyalarının metni (`read_blocks`); uzunluğa göre bölünen döngü parçaları (`segment`, `split_long`); .xlsx dosyasını güvenle okuma (`_parse_xml`, `_zip_read`) |
| `mehteran.common.export` | Word ve HTML raporları (`to_docx`, `to_html`, `inlines`; `mehteran/tables.py` tabloları ekler) |
| `mehteran.common.calls` | araçların kullanım sınırı mesajları (`is_quota_message`, `quota_wait_seconds`, `QuotaError`), `parse_json`, `stream_json_answer` ve komutuyla verilen bir sağlayıcının tek çağrısı (`call_command`) |
| `mehteran.common.core` | bu modüllerin yolları ve dosya yardımcıları |

## Kitap çevirisi

Kitap çevirisi uygulaması (`pipeline/`, `./translate`) bu deponun bir parçasıydı. Artık Mehteran'ın bir parçası değildir: Mehteran'ın hiçbir sekmesi, kartı, çalıştırma listesi, etkinlik kaydı ya da API yolu onu göstermez. Eski bir `#translation` adresi İş akışları sekmesini açar.

Onu kullanmış bir bilgisayar onu korur (`mehteran/update.py`, `keep_translation`):

- "Kullanmış" şu demektir: kod klasöründeki `books/` bir kitap (bir klasör) içerir ya da kod klasöründe onun `config.toml` dosyası vardır.
- Kodu eksikse (`pipeline/core.py`), Mehteran çeviri uygulamasının dosyalarını git geçmişinden aynı yere bir kez geri koyar: `pipeline/`, `translate`, `translate.cmd`, `scripts/start.sh`, `scripts/start.cmd`, `Open Interface.command`, `Open Interface.bat`, `config.default.toml`, `prompts/defaults/`, `docs/guide.md`, `docs/guide.tr.md`. `mehter update` bunu birleştirmeden sonra yapar; diğer her `mehter` komutu başlarken yapar.
- `./translate ui` (Windows'ta `translate ui`), kitaplar, ayarlar ve talimatlar eskisi gibi çalışır. Kullanıcının kendi dosyaları (`books/`, `config.toml`, `prompts/*.md`, `prompts/custom/`, `glossary/`) hiçbir zaman git'te değildi; hiçbir güncelleme onlara dokunmadı.
- Geri konan yollar `.gitignore` içindedir; sonraki güncellemeler onlara dokunmaz. Çeviri uygulaması artık güncelleme almaz.
- git geçmişi olmayan bir kopya (npm'den ya da zip dosyasından kurulan) değiştirilmez. Yeni bir kuruluma çeviri uygulaması gelmez.

## Bu dilimde olmayanlar

Bilerek dışarıda bırakılanlar: eklentiler ve eklenti kaydı, arayüzden herhangi bir komut satırı aracını kaydetme, kabuk ya da Python kodu çalıştıran düğümler ve iş akışlarını paylaşmak için çevrimiçi bir yer (paylaşım bir dosyadır: "Paylaş" ve "İçe aktar").

## Geliştirme

- Testler: `python3 -m unittest discover tests` (Mehteran testleri `tests/test_mehteran_*.py` dosyalarıdır; sahte araç `tests/mehteran_fake_llm.py` ile çalışır, `MEHTERAN_HOME` değişkenini geçici bir klasöre ayarlar ve ağa bağlanmaz). CI (`.github/workflows/checks.yml`), `ruff check mehteran tests`, Markdown gösterici testi (`node --test tests/mehteran_markdown_test.mjs`) ve birim testlerini Ubuntu (Python 3.11 ve 3.14), macOS ve Windows (Python 3.12) üzerinde çalıştırır. CI `mehter eval` komutunu çalıştırmaz: o gerçek model çağrıları yapar.
- Kod: `mehteran/` (yalnızca standart kitaplık). Burada önemli parçalar: `mehteran/common/` (ortak kod, "Ortak kod" bölümüne bakın), `mehteran/update.py` (`mehter update` ve kitap çevirisini koruma), `mehteran/doctor.py` (`mehter doctor`), `mehteran/evals.py` (`mehter eval`), `mehteran/settings.py` (sağlayıcılar ve ayar dosyası), `mehteran/providers/` (bağdaştırıcılar). Değerlendirme seti `evals/` içindedir (`cases.json`, `docs/`). YAML: PyYAML 6.0.2, saf Python, `mehteran/_vendor/yaml/` içinde (MIT lisansı orada); yalnızca güvenli yükleyici ve güvenli yazıcı ile kullanılır.
- Yeni bir düğüm türü: `mehteran/nodes.py` dosyasına başlığı, açıklaması ve etiketli ayar alanlarıyla bir `NodeType` ekleyin (`register(...)`). Şema ve motor onu kendiliğinden tanır. `GET /api/node-types`, düzenleyicinin formları için her türü anlatır : `[{type, label, description, outputs: [{name, kind}], outputs_from (document.export için "formats", yoksa null), joins, branches, takes_retries, default_retries, default_timeout, timeout_per_call, config: [{name, kind (template | localized | int | bool | choice | formats | id), widget ("area", "provider" ya da ""), required, default, label, help, options: [{value, label}], min, max (yalnızca int), item_fields ({{item.*}} alan alanlar)}]}]`; başlıklar ve yardım metinleri `{tr, en}` biçimindedir.
- Arayüz: `mehteran/ui/` (saf JavaScript, derleme adımı yok): `app.js` (sekmeler, kitaplık, Çalıştır bölümü, Çalıştırmalar, Kurulum), `editor.js` (görsel düzenleyici), `canvas.js` (tuval; çalıştırma izleme de kullanır). Her öğe DOM çağrıları ve metin düğümleriyle yapılır, hiçbir zaman HTML metninden değil.
