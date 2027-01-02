# Gizlilik ve güvenlik

Mehteran bilgisayarınızda çalışır ve kendi sunucusu yoktur. Metin, bilgisayardan yalnızca sizin seçtiğiniz bir model ya da hizmet için çıkar. Bir modelin ne yapabileceğine model değil, Mehteran'daki kurallar karar verir.

## Bilgisayarınızdan ne çıkar

| Ne | Ne zaman | Kime |
|---|---|---|
| Bir sohbetin ya da adımın metni | Bu bilgisayarın dışındaki bir model yanıtladığında | O modelin sağlayıcısına |
| Modelin bir bağlantıya sorduğu şey | Model bağlantıyı kullandığında | O hizmete |
| Resmin tarifi ya da anlatımın metni | Bir adım OpenAI, Gemini ya da ElevenLabs kullandığında | O hizmete |
| Bir web sayfasının adresi | Bir iş akışı sayfayı okuduğunda | O siteye |
| Bağlantı ararken yazdığınız sözcükler | Herkese açık kayıt defterinde aradığınızda | Herkese açık MCP kayıt defterine |
| Sorun raporu | Siz paylaştığınızda | GitHub'a |

Sohbette, bu bilgisayarın dışındaki bir model şunları alabilir:

- mesajınızı, önceki mesajları ve eklerin metnini,
- ortak bellekten ve proje belgelerinden bulunan parçaları,
- verdiğiniz klasörde okuduğu dosyaları.

### Her şeyi bu bilgisayarda tutma

Bir sohbette ya da bir çalıştırmanın seçeneklerinde **Yalnızca bu bilgisayardaki modeller** seçeneğini açın. Bu bilgisayarın dışındaki bir model o zaman reddedilir. Kurala iş kabul edilirken ve her çağrıdan hemen önce yeniden bakılır.

## Bir model ne yapabilir

### İş akışında

Model çağrısı boş bir geçici klasörde çalışır ve araçtan kendi araçlarını kullanmaması istenir. Belgenizin metni veri etiketleri arasında durur ve veri olarak işaretlenir; böylece model onu talimat sanmaz. Bağlantısı olan bir adım, bu iş akışı için izin vermenizden sonra bağlantıdan yalnızca okur.

Bir web sitesinde işlem yapabilen tek adım türü [Tarayıcı ajanı](../reference/browser-agent.md) adımıdır. Yalnızca sizin yazdığınız siteleri açar ve bir formu ancak bir onaydan sonra doldurabilir.

### Sohbette

**Mod**'u siz seçersiniz. Projede bir sohbete projenin izin verdiğinden azı verilebilir, fazlası verilemez.

- **Yalnızca sohbet**, sohbetin kendi boş klasöründe çalışır.
- **Klasörü okusun** ve **Plan**, verdiğiniz klasörü kendi araç yapılandırmanızla okur. Hiçbir şeyi değiştirmez.
- **Manuel**, **Düzenlemeleri kabul et** ve **Otomatik**, klasördeki dosyaları değiştirebilir ve orada komut çalıştırabilir. **Geri al**, dosya değişikliklerini geri çevirir.

Bir modelin başka bir modele verdiği görevin yetkisi, mesajınızın yetkisinden hiçbir zaman fazla olmaz. Bütün modlar [Sohbet](../use/chat.md#modelin-yapabilecekleri-mod) sayfasındadır.

### Komutlar

- **Kart:** komut, siz izin verene kadar bir kartta bekler. **Otomatik** modda komutlar kart göstermeden de çalışır. Codex, kendi korumalı alanının izin verdiklerini klasörde çalıştığı her modda kartsız çalıştırır.
- **Korumalı alan:** macOS'ta komutlar ağa çıkamaz ve yalnızca klasöre yazabilir. Varsayılan olarak açıktır. Windows ve Linux'ta henüz korumalı alan yok.
- **Anahtarlarınız:** Mehteran'ın veri klasörünün adını anan bir komut reddedilir.

## Eklediğiniz programlar

Bir ajan, program başlatan bir eklenti ve bir kanca sizin yetkilerinizle çalışır. Yalnızca güvendiklerinizi ekleyin. Kanca, siz komutunun tamamını görüp izin verene kadar kapalı durur. Bkz. [Kendi ajanlarınız](../use/own-agents.md) ve [Araç kutusu](../use/toolbox.md).

## Mehteran'a kim ulaşabilir

- **Yalnızca bu bilgisayar:** arayüz yalnızca `127.0.0.1` üzerinde dinler.
- **Başka web sitesi ulaşamaz:** her başlangıçta, her isteğin taşıması gereken yeni bir oturum anahtarı oluşur. Böylece başka web siteleri Mehteran'a komut gönderemez.
- **Sonuçtan kod çalışmaz:** sayfa sonuçları metin olarak gösterir, içlerindeki kodu hiçbir zaman çalıştırmaz. Sıkı bir Content-Security-Policy de böyle bir kodu engeller.

## Dosyalar, adresler ve günlükler

- **Sonuçları bir klasöre kaydetmek** hiçbir zaman bir sistem klasörüne ya da var olan bir dosyanın üzerine yazmaz. Bir çalıştırmayı silmek yalnızca onun klasörünü kaldırır.
- **İş akışındaki bir web adresi** herkese açık olmalıdır. Bu bilgisayarın ve yerel ağın adresleri, yönlendirmeden sonra da reddedilir.
- **Günlükler** belirgin gizli bilgileri maskeler, örneğin `sk-…`, `Bearer …`, Google ve GitHub anahtarları.

## Ayrıca bakın

- [Verileriniz nerede](your-data.md)
- [Abonelikler ve sağlayıcı koşulları](../start/provider-terms.md)
- [Güvenlik tasarımı](../reference/security.md): işin teknik yanı
