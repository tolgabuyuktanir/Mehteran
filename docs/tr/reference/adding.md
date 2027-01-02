# Ekleme ve arama

Bağlantılar, eklentiler, beceriler ve kancalar bir kez eklenir; onları kullanabilen her model kullanır. Bu sayfa, Mehteran'ın bunları Kurulum'da ve sohbette nerede aradığını ve biri saklanmadan önce ne olduğunu anlatır.

**Mimarideki yeri:** giriş yollarından biri ve Uyarlayıcı ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/addons.py`, `mehteran/catalog.py`, `mehteran/registry.py`. **Kullanımı:** [Araç kutusu](../use/toolbox.md).

## Eklemenin üç yolu

| Yol | Ne yaparsınız? |
|---|---|
| Kurulum'daki liste | **Kurulum** → **Ekle** bölümünü açar, seçer ya da arar, sonra **İçine bak** düğmesine basarsınız |
| Sohbette kendi sözleriniz | İstersiniz. Yanıtın altındaki bir kart, modelin bulduğunu gösterir |
| Bir adres ya da komut | Arama alanına bir adres, bir kurulum komutu ya da bir sunucunun JSON'unu yapıştırırsınız. Kurulum komutu mesaj alanında da çalışır |

Üçü de aynı pencereyi açar. Model yalnızca önerir: siz bakıp onaylamadan hiçbir şey kurulmaz, saklanmaz ya da kaldırılmaz.

## Kurulum'daki liste

Bir tür, bir grup ya da ikisini birden seçin; kalanların içinde arayın. Bir sayfada 20 kayıt vardır.

- **Türler:** Bağlantılar (MCP sunucuları), Eklentiler, Beceriler, Kancalar, Yerel araçlar.
- **Gruplar:** Kod, Belgeler, Veritabanı, Tasarım, İletişim.

Mehteran kayıtları adlarındaki ve açıklamalarındaki sözcüklere göre gruplara ayırır. Bir kayıt birkaç grupta olabilir ya da hiçbirinde olmayabilir. Grupta bulamazsanız arayın.

### Kayıtlar nereden gelir?

| Kaynak | İçinde ne var? | Nasıl okunur? |
|---|---|---|
| Mehteran'ın kitaplığı | 4 beceri, her birinde 3 beceri olan 2 eklenti, 10 hazır kanca ([Mehteran'la gelenler](../use/toolbox.md#mehteranla-gelenler)) | Her seferinde `mehteran/library/` klasöründen, internet olmadan. Listenin başındadır |
| Mehteran'ın kendisi | Adını verdiği [bağlantılar](connections.md#listedeki-servisler), Qdrant ve kurabildiği yerel araçlar, örneğin "Kodunuzun haritası" | Programın parçasıdır |
| GitHub'daki açık listeler | Claude Code ve Codex eklentileri, Anthropic ve OpenAI becerileri | Günde bir kez okunur, bu bilgisayarda aranır |
| Herkese açık MCP kayıt defteri | Herkesin yayımlayabildiği sunucular | Siz arayınca internet üzerinden sorulur |

Okunamayan bir liste eski kayıtlarını korur. Mehteran onu on dakika sonra yeniden dener.

**Hazır bir kanca**, yeni kanca formunu doldurur. Kendi yazdığınız bir kanca gibi kaydedilir ve izin alır ([Kancalar](hooks.md#siz-izin-verene-kadar-kapalı)).

**Qdrant**, bu bilgisayarda aranabilir bir bellektir: modeller not saklar ve onları anlamlarıyla bulur. `uvx` ister, hesap istemez. İlk başlangıçta küçük bir model indirir. Not saklamak için **Değişiklik de yapabilsin** açık olmalıdır.

## Herkese açık kayıt defteri

Mehteran [herkese açık MCP kayıt defterine](https://registry.modelcontextprotocol.io) şu durumlarda sorar:

| Ne seçtiniz? | Kayıt defterine ne gider? |
|---|---|
| Bir arama | Aramanın en çok üç sözcüğü |
| Sözcük yazmadan bir grup | O grup için birkaç sabit sözcük, örneğin "postgres" |
| Sözcük ve grup olmadan **Bağlantılar** | Hiçbir sözcük. Mehteran bütün kayıt defterini sayfa sayfa gezer |

Kayıt defteri kaç kaydı olduğunu söylemez. Bu yüzden son durumda sayfa sayısı görünmez.

Oraya herkes yayımlayabilir ve Mehteran bir sunucunun ne yaptığını denetlemez. Kimin yayımladığını gösterir: "Yayımlayan: notion.com", bu alan adının sahibinin yayımladığı anlamına gelir. Servisin kendi sunucusu önce gelir.

Paket olan bir sunucu (npm, PyPI ya da kapsayıcı) kaydın adını verdiği sürümle başlar. `npx` ya da `uvx` yoksa Mehteran kurmayı önerir. `docker`ı siz kurarsınız.

## Sohbetten ekleme

| Siz yazarsınız | Model | Kart |
|---|---|---|
| "Bana Notion için bir eklenti bul" | Listelerde arar ve uygun olanı önerir | **İçine bak**, Kurulum'daki pencerenin aynısını açar |
| "Bu raporu nasıl yazdığımızı beceri olarak kaydet" | Bir taslak yazar. Kendi yazdığınız bir beceriyi de değiştirebilir | **Oku ve kaydet**: okur, değiştirir ve kaydedersiniz |
| "Python dosyalarımı biçimlendiren bir kanca yap" | Bir taslak yazar | **Oku ve kaydet**, ardından **İzin ver ve aç** |
| "Notion eklentisini kaldır" | Hangisini kastettiğinizi bulur | **Kaldır**, siz onaylayınca onu kaldırır |

- Bir yanıtta böyle en çok üç kart olur.
- Modelin önerdiği adres sizin bir mesajınızda geçmelidir. Böylece modelin okuduğu bir sayfa ya da dosya karta adres koyamaz.
- Bunun için araç kullanabilen bir model gerekir. Küçük bir yerel model bunu kaçırabilir: komutu yazın ya da Kurulum'u kullanın.
- Zamanlanmış mesaj hiçbir şey ekleyemez, çünkü kimse izlemez.

### Kurulum komutları

Bir eklentinin sayfasındaki kurulum komutu mesaj alanında olduğu gibi çalışır:

```text
/plugin install notion@claude-plugins-official
claude mcp add …
codex mcp add …
agy plugin install …
gemini extensions install …
npx skills add …
```

Mehteran komutu çalıştırmaz. Komutun adını verdiği şeyi okur ve onun penceresini açar. Komutun bir seçeneğini yapamıyorsa hangisi olduğunu söyler.

## Bilgisayarınızdan ne çıkar?

- **Açık listeler:** GitHub, listelerin okunduğunu ve hangi deponun içine baktığınızı görür; ne aradığınızı görmez.
- **Kayıt defteri:** yukarıdaki tabloda yazan sözcükleri alır; sizin için bir model aradığında da böyledir.
- **"Yalnızca bu bilgisayardaki modeller" seçili bir sohbet** kayıt defterine sormaz.
- **Yalnızca yerel modellere açık bilgileri ve sohbetleri alan yerel bir model** de sormaz; sözcükleri burada kalır. **Kurulum** → **Ekle** bölümünde kendiniz arayabilirsiniz.

## Ayrıca bakın

- [Bağlantılar](connections.md)
- [Eklentiler](plugins.md)
- [Beceriler](skills.md)
- [Kancalar](hooks.md)
