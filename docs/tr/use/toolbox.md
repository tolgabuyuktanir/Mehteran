# Araç kutusu: bağlantılar, beceriler, eklentiler ve kancalar

Bir aracı Mehteran'a bir kez eklersiniz; onu kullanabilen her model kullanır: Claude Code, Codex, Antigravity CLI ve araç çağırabilen yerel modeller. Aynı şeyi her biri için yeniden kurmazsınız. Hepsi **Kurulum** sekmesindedir.

| Ne | Nedir | Örnek |
|---|---|---|
| **Bağlantı** | Modellerin MCP sunucusu aracılığıyla sorabildiği bir hizmet | GitHub, web araması |
| **Beceri** | Bir iş türü için talimatlar | Haftalık raporunuzun nasıl olacağı |
| **Eklenti** | Birbirine ait beceriler ve bağlantılar | Bir hizmetin becerileri ve sunucusu |
| **Kanca** | Kendiliğinden çalışan bir komut | Model dosya değiştirince testler |

## Bulmak ve eklemek

1. **Kurulum** → **Ekle**'yi açın. Bağlantılar (MCP sunucuları), eklentiler, beceriler ve yerel araçlar tek listededir.
2. Bir tür ya da **Veritabanı** gibi bir grup seçin veya arayın. Arama sözcükleriniz herkese açık MCP kayıt defterine de gider.
3. Bir kaydı açın, ne getirdiğini okuyun ve ekleyin.

Bunu sohbette de yapabilirsiniz:

- **İsteyin**: “Bana Notion için bir eklenti bul” ya da “Bunu beceri olarak kaydet”. Model yanıtının altına bir kart koyar. İçine bakar ve onaylarsınız.
- Mesaj kutusuna **bir kurulum komutu yapıştırın**: `/plugin install …`, `claude mcp add …` ya da `npx skills add …` gibi.

Siz onaylamadan hiçbir şey kurulmaz.

### Mehteran'la gelenler

Bunlar listede **Mehteran** adıyla en önde durur. Zaten bilgisayarınızdadır, bu yüzden hiçbir şey indirilmez. Hangisini ekleyeceğinizi siz seçersiniz.

| Tür | Ne sağlar? |
|---|---|
| **Beceriler** | Bir değişikliği incelemek, hatayı önce testle gösterip düzeltmek, bir şeyi sade anlatmak, kaynakları her bilginin yerini vererek özetlemek |
| **“Git workflow” eklentisi** | Üç beceri: commit mesajı, pull request açıklaması, sürüm notları |
| **“Project memory” eklentisi** | Üç beceri: durum dosyası, her karar için bir dosya, sonraki oturum için devir notu |
| **Hazır kancalar** | On komut: kodu biçimlendirmek (Prettier, Ruff, gofmt, rustfmt), denetlemek (Ruff, TypeScript), testleri çalıştırmak (npm, pytest) ve modele Git'in durumunu ya da son commit'leri vermek |

Hazır bir kanca Node.js, uv ya da Git gibi bir araç ister. Hangisi gerektiği kartında yazar.

## Bağlantılar

GitHub'ı, web aramasını, kütüphane belgelerini ya da başka bir MCP sunucusunu **Kurulum** → **Bağlantılar** bölümünde bağlayın.

- **Önce yalnızca okuma.** Modeller başta yalnızca okur. **Değişiklik de yapabilsin**, hizmette size her seferinde sormadan değişiklik yapmalarına izin verir.
- **Klasör isteyen sunucu.** Komutuna `${PROJECT}` yazın. Sunucu o zaman sohbetin projesinin klasörünü alır.
- **Her yerde değil.** Bir proje ya da sohbet bir bağlantıyı dışarıda bırakabilir. **Yalnızca bu bilgisayardaki modeller** açık olan bir sohbet hiçbirini kullanmaz.
- **Bilgisayarınızdan ne çıkar.** Modelin hizmete gönderdiği soru o hizmete gider.

Ayrıntılar: [Bağlantılar](../reference/connections.md).

## Beceriler

**Kurulum** → **Beceriler** bölümünde bir beceriyi kendiniz yazın ya da GitHub'daki açık bir depodan veya bir klasörden ekleyin. Saklanmadan önce okursunuz.

- **Kim kullanır.** Araç kullanabilen bir model uygun beceriyi kendisi okur. Sohbetin **+** menüsü bir beceriyi istediğiniz modele verir.
- **Ek yetki yok.** Beceri, model için yalnızca bir metindir. Mehteran bir becerinin betiklerini hiçbir zaman çalıştırmaz.

Ayrıntılar: [Beceriler](../reference/skills.md).

## Eklentiler

Eklentiyi **Kurulum** → **Eklentiler** bölümünde kurun. Claude Code ve Codex eklentilerinin herkese açık dizinlerinde arayın ya da GitHub'daki bir depoyu veya bir klasörü verin. Antigravity eklentileri de çalışır.

- **Önce bakın.** Kurmadan önce eklentide ne olduğunu görürsünüz.
- **Yalnızca güvendiğinizi kurun.** Bu bilgisayarda program çalıştıran bir eklenti sizin yapabildiğiniz her şeyi yapabilir.

Ayrıntılar: [Eklentiler](../reference/plugins.md).

## Kancalar

Kanca, kendiliğinden çalışan bir komuttur ve her modelde aynıdır. Kancalar **Kurulum** → **Kancalar** bölümündedir.

| Ne zaman çalışır | Ne işe yarar |
|---|---|
| Her mesajdan önce | Modele Git'in durumunu vermek |
| Model dosyaları değiştirince | Kodu biçimlendirmek, testleri çalıştırmak |
| Her yanıttan sonra | Son bir denetim |

- **Bir denetim başarısız olursa** model işini düzeltebilir; bir yanıtta en çok üç kez.
- **Siz izin verene kadar kapalı.** Önce komutun tamamını görürsünüz. Bu, bir eklentinin getirdiği kanca için de geçerlidir. Bir değişiklikten sonra Mehteran size yeniden sorar.
- **Sizin yetkileriniz.** Kanca, bu bilgisayarda sizin yapabildiğiniz her şeyi yapabilir.

Ayrıntılar: [Kancalar](../reference/hooks.md).

## Ayrıca bakın

- [Ekleme ve arama](../reference/adding.md)
- [Sohbet](chat.md)
- [Yerel modeller ve araçlar](local-models.md)
