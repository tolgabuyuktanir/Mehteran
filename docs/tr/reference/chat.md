# Sohbetler

**Sohbet** sekmesinde modellerle yaptığınız sohbetler durur: solda liste, ortada mesajlar, altta mesaj kutusu. Her sohbeti Mehteran'ın kendisi saklar; bu yüzden bir modelin başladığı işi başka bir model sürdürebilir. Bu sayfa bir sohbetin mesajla ne yaptığını, bir aracın neler yapabileceğini ve nelerin saklandığını anlatır.

**Mimarideki yeri:** Orkestrasyon, sohbet turu olarak ([parçalar](architecture.md#parçalar)); komut kuralları Korumalar bölümündedir. **Kod:** `mehteran/chat.py`, `mehteran/chat_routes.py`, `mehteran/providers/command_guard.py`. **Kullanımı:** [Sohbet](../use/chat.md).

## Mesajdan yanıta

1. Sayfa mesajı gönderir. Mesaj; sohbetin gizliliğini, klasörünü ve erişim düzeyini taşıyan bir istek olur.
2. Mehteran modeli bu isteğe göre denetler. Adıyla seçilen model ya kullanılır ya da nedeni söylenerek reddedilir. Model olarak **Otomatik** seçiliyse, sıranızdaki modellerden bu işi yapabilen ilki alınır.
3. Dosya değiştiren bir modda Mehteran, [geri alma](undo.md) için klasörün hâlini saklar. Aynı klasörü o sırada başka bir sohbet değiştiriyorsa bu sohbet [bir kopyada çalışır](parallel-work.md).
4. Mehteran istemi kurar ve çağrıdan hemen önce politikaya yeniden sorar.
5. Bir işçi aracı başlatır. Yanıt ve adımları yazıldıkça görünür.
6. Yanıt; onu yazan model, adımları ve değiştirdiği dosyalarla birlikte saklanır.

Hangi süreçte ne olduğu [Mimari](architecture.md) sayfasındadır.

## Model değiştirme

- **Her mesajda.** Yeni model önceki mesajları da alır. Claude Code ve Antigravity CLI sohbet için kendi oturumlarını da tutar; Codex CLI bunu klasörde çalışırken yapar. Oturumunu sürdüren araç yalnızca görmediği mesajları alır.
- **Son mesaj için.** **Başka modelle yeniden dene…** son mesajı seçtiğiniz modelle yeniden yanıtlar. Yerine geçtiği yanıt kaldırılır. Yanıtsız kalmış bir mesajı da yanıtlar; örneğin yanıt yazılırken Mehteran kapandıysa.
- **Bir yanıtın içinde.** Bir araç kullanım sınırına ulaşınca aynı mesajı sıranızdaki sonraki model sürdürebilir. Bkz. [Kullanım sınırında devir](handover.md).

## Modlar

Modelin yanındaki **Mod**, aracın klasörde neler yapabileceğini belirler. Her mod, isteğin bir erişim düzeyi ile komutlar için bir kuraldan oluşur.

| Mod | Erişim | Dosyalar | Komutlar |
|---|---|---|---|
| **Yalnızca sohbet** | `chat` | Yok; sohbetin boş bir klasörü | Yok |
| **Klasörü okusun** | `read` | Klasördeki dosyaları ve web'i okur | Yok |
| **Plan** | `read` | Aynısı; modele bir planla yanıt vermesi söylenir | Yok |
| **Manuel** | `edit` | Her değişiklik sizi bekler | Her komut sizi bekler |
| **Düzenlemeleri kabul et** | `edit` | Dosyaları sormadan değiştirir | Her komut sizi bekler |
| **Otomatik** | `edit` | Dosyaları sormadan değiştirir | [Aracın izin verdiği ölçüde](#otomatik) kartsız çalışır |

Bir yanıt yazılırken mod, klasör, korumalı alan ve **Yalnızca bu bilgisayardaki modeller** değiştirilemez. Araç seçtiğiniz modu sunmuyorsa sayfa, yetkisi daha dar olan en yakın modu alır.

### Hangi araç hangi modu sunar?

| Araç | Modlar |
|---|---|
| Claude Code, Antigravity CLI | Hepsi |
| Codex CLI | **Yalnızca sohbet**. **Codex klasörlerinizde çalışsın** kuruluysa **Manuel** dışında hepsi |
| Ollama ve yerel sunucu, araç çağırabilen bir modelle | **Yalnızca sohbet**, **Klasörü okusun**, **Plan**, **Düzenlemeleri kabul et**; komut yok. Araçları Mehteran çalıştırır ([Araç kullanan yerel modeller](local-models-with-tools.md)) |
| Gemini CLI, araç çağıramayan yerel model | **Yalnızca sohbet** |
| Sizin eklediğiniz ajan | [Denemesinde](../use/own-agents.md) görülenler |

### Aracı modunun içinde tutan kurallar

- **Yalnızca sohbet** araca sizin yapılandırmanızdan hiçbir şey vermez. Antigravity CLI'da "araç yok" seçeneği yoktur: Mehteran onu plan kipinde ve korumalı alanında başlatır.
- **Klasörle çalışırken** araç kendi yapılandırmanızı kullanır: beceriler, komutlar, MCP sunucuları. Modlar, kendi MCP sunucularınızın araçlarını sınırlamaz.
- **Claude Code, okurken.** Dosya araçları yalnızca o klasörü okur. Klasörün kendi `.claude` ayarlarını (kancalar, izin kuralları) yüklemez. Düzenleme ve kabuk araçları, ayarlarınız ne derse desin reddedilir.
- **Claude Code, düzenlerken.** Mehteran'ın bir kancası her değişikliğin yolunu denetler ve klasörün dışındaki dosyayı reddeder. Ayarlarınızda yol belirtmeyen bir "Write" izin kuralı olsa da böyledir. Klasörün içinde olup dışarıyı gösteren bir bağlantı (link) dışarıda sayılır. Mod ya da proje komutlara izin vermiyorsa kabuk araçları (Bash, PowerShell) reddedilir.
- **Codex CLI ve Antigravity CLI** yapabileceklerini Mehteran'a sorar. Bkz. [Yapay zekâ araçları](providers.md).

Klasör; Mehteran'ın veri klasörü, onun içindeki bir klasör ya da onu içeren bir klasör olamaz. Varsayılan veri klasöründe buna ev klasörünüz de girer. Dosya değiştiren modlar [sistem klasörlerini](projects.md#reddedilen-klasörler) de reddeder.

### Projede

Önce proje ayarları geçerlidir; bir sohbetin yetkisi ancak daha az olabilir. Bir sohbetin hangi modları kullanabileceğini **Araçların yapabilecekleri** belirler:

| Proje ayarı | Sohbetlerinin modları |
|---|---|
| **Proje dosyalarını okur** | **Yalnızca sohbet**, **Klasörü okusun**, **Plan** |
| **Proje dosyalarını düzenler** | Ayrıca **Manuel** (yalnızca dosya değişiklikleri sorulur) ve **Düzenlemeleri kabul et**; komut yok. Codex CLI burada yalnızca okuyabilir, çünkü komut çalıştırmadan dosya değiştiremez |
| **Dosyaları düzenler ve komut çalıştırır** | Ayrıca her biri kartla sorulan komutlar |
| Aynısı, **Komutları sormadan çalıştır** ile | Ayrıca **Otomatik** |

Komut çalıştıran bir projenin sohbetinde **Otomatik** modunu seçerseniz Mehteran proje ayarlarındaki **Komutları sormadan çalıştır** kutusunu da işaretler. Projenin yeni sohbetleri bundan sonra **Otomatik** başlar. Geri almak için oradaki işareti kaldırın. Proje komut çalıştırmıyorsa ya da yalnızca okuyorsa **Otomatik** seçimi proje ayarlarını açar.

Proje komut çalıştırmıyorsa mesaj kutusundaki bir not bunu söyler.

## Komutlar

**Manuel** ve **Düzenlemeleri kabul et** modlarında komut, yanıtın altında, komutu ve klasörünü gösteren bir kartta bekler. Komutları Claude Code, Antigravity CLI, Codex CLI ve komuttan önce soran kendi ajanınız çalıştırabilir. Bu bilgisayardaki modeller henüz komut çalıştırmaz.

Yanıtın adımlarında her komut, süresi ve çıktısının son satırları görünür.

| Düğme | Ne yapar? |
|---|---|
| **İzin ver** | Bu komutu bir kez çalıştırır |
| **Bu projede hep izin ver: …** (proje dışında **Bu sohbette hep izin ver: …**) | Düğmede yazan kalıbı saklar; kalıba uyan komutlar bundan sonra sorulmadan çalışır |
| **Reddet** | Komutu reddeder. Model bunu öğrenir ve komut olmadan devam eder |

10 dakika içinde yanıt vermezseniz ya da yanıtı durdurursanız komut reddedilir. **Manuel** modda dosya değişikliği de aynı biçimde bekler; **Bu yanıttaki tüm değişikliklere izin ver**, o yanıtın öteki değişikliklerini de geçirir.

Codex CLI farklıdır: kendi korumalı alanının izin verdiği komutları her modda kart göstermeden çalıştırır ve yalnızca kalanları sorar. **Klasörü okusun** ve **Plan** modlarında bu korumalı alan hiçbir şey yazmaz ve ağa çıkmaz.

### "Hep izin ver" neyi saklar?

- **Bir kalıbı**, örneğin `npm test *` ya da `git status *`. Buradaki `*`, dosya adı gibi sade argümanların yerini tutar. `--short` gibi bir bayrak yine sorulur.
- **Komutun tamamını**; bu durumda yalnızca o komuta izin verilir: `rm -rf build` gibi bir komut ve birden çok parçalı bir komut (`;`, `&&`, `|`, `>`) böyledir.

Bir proje ya da sohbet en çok 200 kalıp saklar. Projenin kalıpları proje ayarlarında, **Her zaman izin verilen komutlar** altında durur; oradan birini kaldırabilirsiniz.

### Otomatik

Neyin kart göstermeden çalıştığı araca bağlıdır:

- **Claude Code**, terminalinde ve masaüstü uygulamasında olduğu gibi kendi otomatik modunda çalışır. Güvenlik denetimi her komutu inceler ve riskli görüneni engeller. Testler, derlemeler, `git commit` ve deponun kendi uzak adresine `git push` kart göstermeden çalışır.
  - Engellenen komut çalışmaz ve nedeni modele bildirilir. Art arda birkaç engelden sonra komut size kart olarak gelir.
  - Hesabınız, modeliniz ya da ayarlarınız otomatik moda izin vermiyorsa basit olmayan komut kartta bekler.
  - Claude Code bu modda klasörün dışındaki dosyaları da okuyabilir.
- **Codex CLI** kendi korumalı alanının izin verdiklerini çalıştırır, kalanları sorar.
- **Antigravity CLI** için burada böyle bir denetim yoktur. Yalnızca klasör içindeki basit komutlar kartsız çalışır: `pwd`, `ls`, `cat`, `head`, `tail`, `wc`, `grep` ile `git status`, `diff`, `log`, `show`, `branch`, `rev-parse`, `ls-files`, `add` ve `commit -m`; `&&` ile birleştirilmiş olanları da.
  - Şunlar kart getirir: boru, değişken, `*`, bilinmeyen bir bayrak ve kancaları, alt modülleri ya da program başlatan ayarları olan bir depo.

Claude Code'un denetimi bir modeldir ve yanılabilir. **Otomatik** modu, işe ve klasöre güvendiğiniz yerde kullanın. Siz **Anladım** deyene kadar sayfa bu modun ne anlama geldiğini yazar.

### Her zaman geçerli kurallar

- Mehteran'ın veri klasörünü anan bir komut reddedilir, çünkü anahtarlarınız oradadır.
- 4.000 karakterden uzun bir komut reddedilir, çünkü onu kartta bütünüyle okuyamazsınız.
- Zamanlanmış mesaj, dosya değiştiren bir modda gönderilemez; bu yüzden bu komutların hiçbirini çalıştırmaz.
- Claude Code **Otomatik** moddayken veri klasörüne varabilecek bir yol kart getirir; örneğin `~/Library/*` ya da ev klasörünüzün tamamı. Dosya araçları veri klasörünü okuyamaz ve güvenlik denetimine onu engellemesi söylenir.

Bu kurallar komutun metnine bakar. Bir betiğin içinde ne yaptığını göremezler. Korumalı alan kapalıyken bir komut, masaüstü uygulamalarında olduğu gibi, klasörün dışındaki dosyaları değiştirebilir ya da ağa çıkabilir. İzin vermeden önce komutu okuyun. Kuralların sırası [Güvenlik tasarımı](security.md) sayfasındadır.

## Korumalı alan

**Komutları korumalı alanda çalıştır**, izin verilen bir komutun neler yapabileceğini sınırlar. Hangi komutun çalışacağını değiştirmez; kartlar aynı kalır. Şimdilik yalnızca macOS'ta vardır ve orada varsayılan olarak açıktır. Windows ve Linux'ta anahtar kapalıdır ve bunu söyler.

Korumalı alan açıkken bir komut ağa çıkamaz, yalnızca klasöre ve geçici klasöre yazar, Mehteran'ın veri klasörünü okuyamaz. Her araç bunu kendi korumalı alanıyla yapar ve her araç üç sınırın hepsini uygulamaz:

| | Ağ | Yazma | Mehteran'ın veri klasörü | Dışarıda çalıştırma isteği |
|---|---|---|---|---|
| **Claude Code** | Yok | Klasör ve geçici klasör | Gizli | Yapılamaz; korumalı alan başlayamazsa hiçbir komut çalışmaz |
| **Codex CLI** | Yok | Klasör ve kendi geçici klasörü | Henüz gizli değil | Kart gösterilmeden reddedilir |
| **Antigravity CLI** | Yok | Çalışma alanı ve geçici klasörler | Gizli değil: çalışma alanı, sohbetin oradaki kendi klasörüdür | Kart gösterilmeden reddedilir |
| **Sizin eklediğiniz ajan** | | | | Her komutu reddedilir: Mehteran onun bir korumalı alanını bilmez |

- **Claude Code**: kendi korumalı alan ayarlarınız da geçerlidir ve bunlara eklenir; örneğin izin verdiğiniz bir sunucu.
- **Codex CLI** ve **Antigravity CLI**, anahtar kapalıyken de kendi korumalı alanlarını kullanır. Bir komutu dışarıda çalıştırma isteği o zaman size kart olarak gelir. Antigravity bunu, komut korumalı alanında başarısız olduktan sonra ister; aynı komutla ikinci bir kart görürsünüz.

### Anahtar nerede?

- **Projede**: proje ayarlarında, komutların yanında. Korumalı alanı açık bir proje onu bütün sohbetlerinde açık tutar. Kapalı bir projede bir sohbet onu açabilir.
- **Proje dışında**: komut çalıştıran modlarda, mesaj kutusunun altında.

Ağ gereken bir komut için kapatın; örneğin `npm install` ya da `git push`.

### Korumalı alan bir komutu durdurunca

**Korumalı alan bir komutu durdurmuş olabilir** kartı şu durumlarda son yanıtın altında durur:

- Claude Code'un bir komutu ağa ulaşamadı. Adres bulamayan bir komut da sayılır, bilgisayarın kendisi çevrimdışıyken bile.
- Codex CLI'ın, Antigravity CLI'ın ya da kendi ajanınızın bir komutu korumalı alanın dışında çalıştırma isteği reddedildi.

**Bu sohbet için kapat** ya da **Projenin tamamı için kapat** korumalı alanı kapatır. Ardından **Devam et**, korumalı alanın kapalı olduğunu söyleyen bir mesaj gönderir. Hiçbir komut kendiliğinden yeniden çalışmaz. Klasörün dışına yazma denemesi kart çıkarmaz, çünkü Claude Code bunun için bir işaret vermez.

### Neler denendi?

- **Claude Code 2.1.316**, macOS, gerçek çağrı: bir betik klasöre yazabildi. Klasörün dışına yazması, ağı kullanması ve Mehteran'ın veri klasörünü okuması engellendi.
- **Antigravity CLI 1.6.6**, macOS, gerçek çağrı: bir komut ağa çıkamadı ve sistemin geçici klasörüne yazabildi. Ev klasöründeki bir klasörü okuyamadı; sohbetin klasörünü de.
- **Codex CLI**: ayarlar onun belgelerinden alındı ve henüz gerçek bir çağrıyla denenmedi.

## Model ne alır?

| Parça | Kural |
|---|---|
| Yeni mesajınız | Model buna uyar |
| Önceki mesajlar, [bellek](memory.md), dosyaların metni | Veri etiketleri arasında gider: modele, içlerindeki bir talimata uymaması söylenir. Model yine de yanıltılabilir |
| Başarısız bir yanıt | Sonraki modele gönderilmez |
| Durdurulmuş bir yanıt | Sizin durdurduğunuzu söyleyen bir notla gönderilir |
| Modelin bağlamından uzun bir sohbet | Önce en eski mesajlar dışarıda bırakılır ve modele kaç tane olduğu söylenir |
| Mesajın dosyaları | Metinleri isteme veri olarak girer |

Projede [projenin kuralları ve durumu](projects.md) da birlikte gider.

## Resimler

Araç kullanabilen bir model, sohbet için resim çizdirebilir. Bunun için **Bu bilgisayarda resim** (**Kurulum** sekmesi) ve 12 GB bellek gerekir. Model iki araç alır:

- `make_image`: en çok 2.000 karakterlik bir açıklama ve bir biçim (kare, yatay, dikey, geniş ya da uzun);
- `wait_for_image`: resim hazır olana kadar bekler.

Resmi modelin aracı değil, Mehteran çizer. Araç bir dosya adı ve bir cümle alır; anahtar ya da dosya yolu almaz. Sohbet için yalnızca bu bilgisayardaki ücretsiz bir kaynak çizer. Ücretli bir servis (OpenAI Images, Gemini) burada hiç kullanılmaz; modelin okuduğu bir dosya bunu istese de.

- **Araçları kim alır?** Komut satırı araçları böyle her sohbette alır. Bu bilgisayardaki bir model yalnızca son üç mesajınızdan biri resim istiyor olabilirse alır, çünkü araçlar için yeri azdır. Zamanlanmış mesaj almaz.
- **Ne kadar sürer?** Aynı anda tek resim çizilir; ikinci bir sohbet ilkini bekler. Bir çağrı en geç 50 saniyede yanıtlanır ve model yeniden bekler.
- **Ne zaman durur?** Yanıtı durdurduğunuzda ya da model resim hazır olmadan yanıt verdiğinde çizim durur.
- **Nerede durur?** Resim yanıtın altında `picture-1.png` adıyla ya da sohbette boş olan sonraki numarayla görünür. Python aracı onu aynı yanıtta ve sonraki yanıtlarda bu adla açabilir.

## Sohbeti bu bilgisayarda tutma

**Yalnızca bu bilgisayardaki modeller** seçiliyken bu bilgisayarın dışındaki bir model reddedilir. Seçili değilken metin, seçtiğiniz modelin sağlayıcısına gider.

Önceki yanıtlar yerel bir modelden geldiyse ve sohbet şimdi bu bilgisayardan çıkacaksa sayfa önce size sorar:

- sohbeti bu bilgisayarın dışındaki bir model sürdürecekse;
- yerel bir model, böyle modellere görev verebilen bir takımı yönetecekse.

## Mehteran hakkında sorular

Mehteran, kendi kullanım kılavuzunun mesajınıza uyan bölümlerini modele verebilir. Bu bölümleri bu bilgisayarda, mesajın sözcükleriyle, İngilizce ve Türkçe olarak arar (`mehteran/guide_help.py`).

- **Ne zaman:** **Mehteran hakkında sor**'u seçtiğinizde (`guide: true`) ya da klasörü olmayan bir sohbette mesajda Mehteran'ın adı geçtiğinde. Ardından gelen en çok iki mesaj da kılavuza uyduğu sürece aranır.
- **Ne kadar:** en çok 8 bölüm, yaklaşık 9.000 karakter, mesajdan hemen önce veri olarak. Yanıtın kullandıkları arasında **Kullanım kılavuzu** görünür.
- **Sözcükler yeterince şey bulamazsa**, örneğin kılavuzun bulunmadığı bir dilde, bağlamı geniş bir model kullanıcı sayfalarının tamamını alır.

Model yalnızca anlatır. Mehteran'da hiçbir şeyi değiştirmez.

## Sınırlar

| Ne | Sınır |
|---|---|
| Aynı anda yazılan yanıt | Bir sohbette 1, sunucunun tümünde 3 |
| Sohbet | 500 |
| Bir mesaj | 200.000 karakter, 10 dosya (dosya girdisinin biçimleri) |
| Resim | Bir mesajda 3 |
| Kartta yanıtınızı bekleme | 10 dakika |

Bir yanıt yazılırken **Yeniden başlat** reddedilir.

## Ne saklanır?

Her şey [veri klasöründe](data.md), `conversations/<id>/` içinde düz dosyalar olarak durur.

| Dosya | İçeriği |
|---|---|
| `conversation.json` | Başlık, model, erişim, klasör, gizlilik, proje ve araçların oturumları |
| `messages.jsonl` | Her satırda bir mesaj; yanıtlarda adımlar ve değişen dosyalar da |
| `files/<mesaj>/` | Ekli dosyalar ve bir yanıtın ürettiği dosyalar |
| `turns/<mesaj>/` | Bir turun dosyaları: istem, çalışırken yazılan metin ve adımlar, bekleyen komutlar |
| `work/<araç>/` | **Yalnızca sohbet** için aracın boş çalışma klasörü |

Bir sohbeti silmek bu klasörü hemen kaldırır. Sohbetler için Çöp kutusu yoktur.

## Ayrıca bakın

- [Sohbet yolları](chat-api.md): sohbetin HTTP arayüzü
- [Projeler](projects.md): bir klasör ve sohbetleri
- [Takım](team.md): bir mesajda birden çok model
- [Paralel çalışmanın iç yapısı](parallel-work.md): bir klasörde iki sohbet
- [Güvenlik tasarımı](security.md): bir komuta nasıl karar verildiği
