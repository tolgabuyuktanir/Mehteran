# Araç kutusu: bağlantılar, beceriler, eklentiler ve kancalar

Bir aracı bir kez ekleyin, her model kullansın: Claude Code, Codex, Antigravity CLI ve araç çağırabilen yerel modeller. Aynı şeyi her biri için yeniden kurmazsınız. Hepsi **Kurulum** sekmesindedir.

- **Bağlantılar**: GitHub'ı, web aramasını, kütüphane belgelerini ya da başka bir MCP sunucusunu **Kurulum** → **Bağlantılar** bölümünde bir kez bağlayın. Modeller başta yalnızca okur; **Değişiklik de yapabilsin**, size her seferinde sormadan değişiklik yapmalarına izin verir. Klasör isteyen bir sunucunun komutuna `${PROJECT}` yazarsanız sohbetin projesinin klasörünü alır. Bir proje ya da sohbet bir bağlantıyı dışarıda bırakabilir.
- **Beceriler**: bir iş türü için talimatlar, örneğin haftalık raporunuzun nasıl olacağı. **Kurulum** → **Beceriler** bölümünde kendiniz yazın ya da GitHub'daki açık bir depodan veya bir klasörden ekleyin; saklanmadan önce okursunuz. Araç kullanabilen modeller uygun olanı kendileri okur; **+** menüsü bir beceriyi istediğiniz modele verir. Mehteran bir becerinin betiklerini hiçbir zaman çalıştırmaz.
- **Eklentiler**: birbirine ait beceriler ve bağlantılar; **Kurulum** → **Eklentiler** bölümünde her model için bir kez kurulur. Claude Code ve Codex eklentilerinin herkese açık dizinlerinde arayın ya da GitHub'daki bir depoyu veya bir klasörü verin; Antigravity eklentileri de çalışır. Kurmadan önce eklentide ne olduğunu görürsünüz; bu bilgisayarda program çalıştıran bir eklenti sizin yapabildiğiniz her şeyi yapabilir, bu yüzden yalnızca güvendiğinizi kurun.
- **Kancalar**: kendiliğinden çalışan komutlar, her modelde aynı: her mesajdan önce, model dosyaları değiştirince (bir biçimlendirici, testler) ya da her yanıttan sonra. Bir denetim başarısız olursa model işini düzeltebilir; bir yanıtta en çok üç kez. **Kurulum** → **Kancalar** bölümündeki her kanca, siz komutunun tamamını görüp izin verene kadar kapalı kalır; bir eklentinin getirdiği de. Kanca, bu bilgisayarda sizin yapabildiğiniz her şeyi yapabilir. Bir değişiklik size yeniden sorar.

## Bulmak ve eklemek

**Kurulum** → **Ekle**; bağlantıların (MCP sunucuları), eklentilerin, becerilerin ve yerel araçların tek listesidir. Bir tür ya da “Veritabanı” gibi bir grup seçin, arayın ve sayfalarda gezin. Bağlantılar herkese açık MCP kayıt defterinden de gelir.

### Mehteran'la gelenler

Bunlar listede **Mehteran** adıyla en önde durur. Zaten bilgisayarınızdadır, bu yüzden hiçbir şey indirilmez. Hangisini ekleyeceğinizi siz seçersiniz.

| Tür | Ne sağlar? |
|---|---|
| **Beceriler** | Bir değişikliği incelemek, hatayı önce testle gösterip düzeltmek, bir şeyi sade anlatmak, kaynakları her bilginin yerini vererek özetlemek |
| **“Git workflow” eklentisi** | Üç beceri: commit mesajı, pull request açıklaması, sürüm notları |
| **“Project memory” eklentisi** | Üç beceri: durum dosyası, her karar için bir dosya, sonraki oturum için devir notu |
| **Hazır kancalar** | On komut: kodu biçimlendirmek (Prettier, Ruff, gofmt, rustfmt), denetlemek (Ruff, TypeScript), testleri çalıştırmak (npm, pytest) ve modele Git'in durumunu ya da son commit'leri vermek |

Hazır bir kanca; Node.js, uv ya da Git gibi bir araç için yazılmış bir komuttur, hangisi gerektiği kartında yazar. Siz komutu görüp izin verene kadar kapalı kalır.

Sohbette de isteyebilirsiniz: “Bana Notion için bir eklenti bul” ya da “Bunu beceri olarak kaydet”. Model yanıtının altına bir kart koyar; siz içine bakar ve onaylarsınız. `/plugin install …`, `claude mcp add …` ya da `npx skills add …` gibi bir kurulum komutu da mesaj kutusunda çalışır. Siz onaylamadan hiçbir şey kurulmaz.

Ayrıntılar başvuru belgelerinde: [Bağlantılar](../reference/connections.md) · [Beceriler](../reference/skills.md) · [Eklentiler](../reference/plugins.md) · [Kancalar](../reference/hooks.md) · [Ekleme ve arama](../reference/adding.md).
