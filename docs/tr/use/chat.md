# Sohbet

**Sohbet** sekmesinde modellerle yaptığınız sohbetler durur: solda liste, ortada mesajlar, altta mesaj kutusu. Claude Code, Codex, Antigravity CLI ve bu bilgisayardaki modeller aynı sohbette çalışır. Yanıt yazılırken görünür ve her yanıtın üstünde onu yazan model yazar. Sohbetler bu bilgisayarda saklanır.

![Sohbet sekmesi: Claude Code sözler ve süreler tablosuyla yanıtlar, ardından Codex CLI aynı sohbette ikinci görüşü verir](../../assets/readme/tr-chat.jpg)
*Claude Code bir tabloyla yanıtlar ve belleğe bir bilgi önerir. Sonraki mesaj Codex CLI'a gider; Codex, Claude'un yanıtını da alır ve ikinci görüşü verir.*

Sohbet diskinizdeki bir klasörde de çalışabilir. Bunun için bir [proje](projects.md) oluşturun. Bağlantılar, beceriler, eklentiler ve kancalar için [Araç kutusu](toolbox.md) sayfasına bakın. Bir mesajda birden çok modelin çalışması için [Takım](team.md) sayfasına bakın.

## Yazmak ve göndermek

- **Modeli her mesajda değiştirin.** Sohbeti Mehteran kendisi saklar; bu yüzden yeni model önceki mesajları da alır. Son mesajın altındaki **Başka modelle yeniden dene…** o mesajı seçtiğiniz modelle yeniden yanıtlar.
- **Kullanım sınırı işi bitirmez.** Otomatik seçimde sıranızdaki sonraki model kaldığı yerden sürdürür ve yanıtın üstündeki bir satır bunu söyler. [Ayrıntılar](usage-limits.md#sohbette-ve-takımda).
- **Yanıt yazılırken yazın.** **Gönder** mesajı kutunun üstündeki kuyruğa koyar; yanıt bitince bekleyen mesajlar tek mesaj olarak birlikte gider. Başka bir model ya da başka ayarlarla yazılan mesaj ayrı gider. Bir mesajı kuyruktan çıkarabilirsiniz. Kuyruk, başka bir sohbet açıkken bekler; sayfayı yenilerseniz silinir. **Yeniden dene** ve **Düzenle** de aynı biçimde bekler.
- **Bir klasörde iki sohbet.** İki sohbet aynı klasördeki dosyaları aynı anda değiştirebilir. İkincisi bir kopyada çalışır ve değişiklikleri, yanıtı bitince klasöre gelir. Yanıtın üstündeki bir satır bunu söyler. İkisi de aynı satırları değiştirdiyse klasörde ilk değişiklik kalır; yanıt ötekini gösterir ve dosyanın kendi sürümünü saklar. Commit, öteki sohbet bitene kadar beklemelidir, çünkü kopyada git yoktur. Bazı durumlarda mesaj bunun yerine kuyrukta bekler, örneğin "Manuel" modunda ya da çok büyük bir klasörde. [Ayrıntılar](../reference/parallel-work.md#aynı-klasörde-ikinci-sohbet).
- **Aynı klasördeki sohbetler birbirinden haberdar olur.** Başka bir sohbet klasörde dosya değiştirdiyse modele hangileri olduğu söylenir; model onları yeniden okur. Yanıtta o zaman **Öteki sohbetlerin değişiklikleri** yazar. Yalnızca dosya adları verilir, öteki sohbette konuşulanlar verilmez.
- Claude Code'da **Bu yanıta ekle**, düz metni o anda yazılan yanıta iletir.
- **`/` ile komutlar**: listeyi görmek için mesaj kutusuna `/` yazın. `/compact` sohbeti özetler: modeller bundan sonra önceki mesajlar yerine özeti alır. `/clear` yeni bir sohbet başlatır. `/plan`, `/manual`, `/accept` ve `/auto` modu değiştirir (aşağıya bakın); `/mode plan` da aynısını yapar. Projede `/status`, `docs/status.md` dosyasını günceller. `/help` komutları listeler.
- **Dosyalar**: bir mesaja en çok 10 dosya eklenir. Metinleri mesajla birlikte modele gider.
- **Resimler**: bir resim isteyin; model onu **Bu bilgisayarda resim** aracıyla (Kurulum sekmesinden kurun) ya da ComfyUI içindeki [kendi modelinizle](own-models.md) üretir. Resim sizin bilgisayarınızda çizilir: ücretsizdir ve bilgisayarınızdan hiçbir şey çıkmaz. Bir dakika ya da daha uzun sürer ve yanıtın altında görünür. Bir mesaj en çok 3 resim alır. Zamanlanmış mesaj resim üretmez.
- **Bellek**: sizinle ve tercihlerinizle ilgili, her modelin aldığı bilgiler (en çok 200, her biri tek satır). Bilgiyi siz eklersiniz ya da model yanıtının altında önerir ve siz **Kaydet**'i seçersiniz. Bkz. [Ortak bellek](memory.md).
- **Ses**: bir yanıt hazır olunca davul ve zilden kısa bir mehter çağrısı duyarsınız; Mehteran'ın başka bir sekmesindeyken de. Durdurduğunuz bir yanıt ses çıkarmaz. **+** menüsündeki **Yanıt hazır olunca ses çal** onu kapatır; bu tarayıcı seçiminizi hatırlar.
- **Sesle yazma**: işletim sisteminizin diktesini kullanın; dikte mesaj kutusuna yazar. macOS: Sistem Ayarları, Klavye bölümünde **Dikte**'yi açın, sonra mikrofon tuşuna basın. Windows 11: Windows + H tuşlarına basın. Mehteran'da mikrofon düğmesi yoktur ve komut satırı araçları Mehteran'ın kullanabileceği bir sesle yazma sunmaz.

## Modelin yapabilecekleri: mod

Modelin yanındaki **Mod**, aracın klasörde neler yapabileceğini belirler:

| Mod | Araç ne yapar |
|---|---|
| **Yalnızca sohbet** | Araç yok, klasör yok. |
| **Klasörü okusun** | Klasörü okur, hiçbir şeyi değiştirmez. |
| **Plan** | Klasörü okur ve bir planla yanıt verir. Hiçbir şeyi değiştirmez, komut çalıştırmaz. |
| **Manuel** | Her dosya değişikliği ve her komut siz izin verene kadar bekler. |
| **Düzenlemeleri kabul et** | Dosyaları sormadan değiştirir. Her komut siz izin verene kadar bekler. |
| **Otomatik** | Dosyaları değiştirir ve komutları sormadan çalıştırır. Claude Code kendi denetiminin riskli bulduğunu engeller; Codex korumalı alanının dışını, Antigravity basit komutlar dışındaki her komutu sorar. |

- **Komut bir kartta bekler.** Kart yanıtın altında durur ve komutu ile klasörünü gösterir. **İzin ver** komutu bir kez çalıştırır. **Bu projede hep izin ver** komutu sonrası için saklar. **Reddet** komutu reddeder; model komut olmadan devam eder. İzin vermeden önce komutu okuyun: korumalı alan kapalıyken, masaüstü uygulamalarında olduğu gibi, bir komut klasörün dışındaki dosyaları değiştirebilir ya da ağa çıkabilir.
- **Komutları korumalı alanda çalıştır** (macOS; varsayılan olarak açık): komutlar ağa çıkamaz, yalnızca klasöre yazabilir ve Mehteran'ın veri klasörünü göremez. Ağ gereken bir komut için kapatın, örneğin `npm install`. Anahtar mesaj kutusunun altındadır (projede: proje ayarlarında, komutların yanında). Claude Code üç sınırı da uygular. Codex ilk ikisini uygular; korumalı alan açıkken bir komutu kendi korumalı alanının dışında çalıştırma istekleri reddedilir. Aynısı Antigravity CLI için de geçerlidir; onun korumalı alanında bir komut çoğu zaman klasörünüzü bile okuyamaz, bu yüzden Antigravity komut çalıştıracaksa korumalı alanı kapatın. Windows ve Linux'ta henüz korumalı alan yok. Ayrıntılar: [tam başvuru](../reference/chat.md).
- **Korumalı alan bir komutu durdurunca** yanıtın altındaki bir kart bunu söyler. **Bu sohbet için kapat** (korumalı alanı açık bir projede: **Projenin tamamı için kapat**) korumalı alanı kapatır; ardından **Devam et**, modelden işi sürdürmesini ister. Yalnızca komutların yaptığına güveniyorsanız kapatın.
- **Her araç her modu sunmaz.** Claude Code ve Antigravity CLI hepsini sunar. Codex CLI, Kurulum sekmesindeki **Codex klasörlerinizde çalışsın** kurulunca sunar, ama **Manuel**'i sunmaz. Araç çağırabilen bir yerel model (Kurulum sekmesinde **araçlar** işaretli, örneğin `qwen3`) dosyaları okur ve değiştirir, komut çalıştırmaz. Gemini CLI yalnızca **Yalnızca sohbet**'i sunar.
- **Projede önce proje ayarları geçerlidir.** Bir sohbete projesinden daha az yetki verilebilir, daha fazlası verilemez.
- **Aracın ne yaptığını görürsünüz.** Araç çalışırken o anki adım yanıtın altında görünür: aracın adı, kısa bir açıklama ve geçen süre. Oradaki araç adlarına tıklayınca son adımların listesi açılır. Her komut, süresi ve çıktısının son satırlarıyla görünür.
- **Geri alma**: dosya değiştirebilecek her mesajdan önce Mehteran klasörün hâlini saklar. Yanıtın altında değişen dosyaları ve satırları görürsünüz; **Geri al** onları o mesajdan önceki hâline döndürür, **Yeniden uygula** değişiklikleri geri getirir. 50 MB'den büyük dosyalar ile `.git` ve `node_modules` gibi klasörler saklanmaz.

Her modun ve komut kurallarının ayrıntıları [ayrıntılı başvuru belgesinde](../reference/chat.md).

## Gizlilik ve diğerleri

- **Yalnızca bu bilgisayardaki modeller** sohbeti bu bilgisayarda tutar. Yerel bir modelin yanıtladığı sohbet bu bilgisayarın dışındaki bir modelle sürmeden önce sayfa size sorar. Yerel bir model, bu bilgisayarın dışındaki modellere görev verebilen bir takımı yönetecekse de sorar.
- **Mehteran hakkında sorular**: burada sorun. Mesajda Mehteran'ın adı geçtiğinde ya da boş sohbetin altındaki **Mehteran hakkında sor**'u seçtiğinizde model, bu kılavuzun uygun bölümlerini alır ve onlardan yanıtlar. Yanıtın altında **Kullanım kılavuzu** yazar. Bu her modelle çalışır; yerel modelle ve internet olmadan da. Projede kılavuzdaki düğmeyi kullanın: orada yalnızca adın geçmesi yetmez.
- **Zamanlanmış mesajlar**: mesaj kutusundaki saat, mesajı sohbete belirli günlerde bir saatte, birkaç saatte bir ya da bir kez gönderir. Mesajlar yalnızca Mehteran açıkken gönderilir. Zamanlanmış mesaj, zamanlanmış çalıştırmayla aynı kurala uyar (bkz. [Abonelikler ve sağlayıcı koşulları](../start/provider-terms.md)): aboneliği yalnızca Kurulum sekmesinde izin verdiyseniz kullanır. Dosya değiştiremez, dosya almaz ve bilgi kaydetmez; Claude Code onun için web sayfası getirmez. Zamanlaması Çalıştırmalar sekmesinde, **Zamanlanmış** grubundadır.

**Sil**, bir sohbeti ve zamanlanmış mesajlarını hemen kaldırır. Sohbetler için Çöp kutusu yoktur; **Eski çalıştırmaları sil…** ve depolama sınırı sohbetleri kapsamaz. Ayrıntılar [ayrıntılı başvuru belgesinde](../reference/chat.md).
