# Sohbet

**Sohbet** sekmesinde bütün modellerle tek bir sohbette konuşursunuz: Claude Code, Codex, Antigravity CLI ve bu bilgisayardaki modeller. Yanıtı Mehteran yazmaz. Mesajınızı seçtiğiniz modele verir, yanıtı yazılırken gösterir ve sohbeti bu bilgisayarda saklar.

![Sohbet sekmesi: Claude Code sözler ve süreler tablosuyla yanıtlar, ardından Codex CLI aynı sohbette ikinci görüşü verir](../../assets/readme/tr-chat.jpg)
*Claude Code bir tabloyla yanıtlar ve belleğe bir bilgi önerir. Sonraki mesaj Codex CLI'a gider; Codex, Claude'un yanıtını da alır ve ikinci görüşü verir.*

## Sohbet başlatmak

1. **Sohbet** sekmesini açın. Solda sohbetlerinizin listesi, yanında mesajlar, altta mesaj kutusu durur.
2. Mesaj kutusunda modeli seçin. **Otomatik**, [sıranızda](usage-limits.md) bu işi yapabilen ilk modeli alır.
3. **Mod**'u seçin: modelin bir klasörde neler yapabileceğini belirler. Bkz. [modlar](#modelin-yapabilecekleri-mod).
4. Mesajınızı yazın ve **Gönder**'i seçin. Her yanıtta onu yazan model görünür.

Sohbet diskinizdeki bir klasörde de çalışabilir. Birkaç sohbet aynı klasöre aitse bir [proje](projects.md) oluşturun. Bir mesajda birden çok modelin çalışması için [Takım](team.md)'ı açın.

## Modeli değiştirmek

Her mesajda başka bir model seçebilirsiniz. Sohbeti Mehteran saklar; bu yüzden yeni model önceki mesajları da alır.

- **Yeniden sormak.** Son mesajın altındaki **Başka modelle yeniden dene…** o mesajı seçtiğiniz modelle yeniden yanıtlar. Yeni yanıt eskisinin yerine geçer.
- **Kullanım sınırında.** **Otomatik** seçiliyse yanıtı sıranızdaki sonraki model sürdürür ve yanıtın üstündeki bir satır bunu söyler. Adıyla seçtiğiniz model değiştirilmez. Bkz. [Kullanım sınırları](usage-limits.md#sohbette-ve-takımda).

## Yanıt yazılırken yazmak

- **Kuyruk.** **Gönder**, mesajınızı kutunun üstündeki kuyruğa koyar. Yanıt bitince bekleyen mesajlar tek mesaj olarak birlikte gider. Başka bir model ya da başka ayarlarla yazılan mesaj ayrı gider.
- **Vazgeçmek.** Bir mesajı kuyruktan çıkarabilirsiniz. **Yeniden dene** ve **Düzenle** de kuyrukta bekler.
- **Kuyruğun sınırları.** Başka bir sohbet açıkken bekler. Sayfayı yenilerseniz silinir.
- **Yanıta eklemek.** Claude Code'da **Bu yanıta ekle**, düz metni o anda yazılan yanıta iletir.

## Dosyalar, resimler ve bellek

- **Dosyalar.** Bir mesaja en çok 10 dosya eklenir. Metinleri mesajla birlikte modele gider.
- **Resimler.** Bir resim isteyin. Model onu **Bu bilgisayarda resim** aracıyla (**Kurulum** sekmesinden kurun) ya da ComfyUI içindeki [kendi modelinizle](own-models.md) üretir. Ücretsizdir ve resim sizin bilgisayarınızda çizilir.
- **Resimlerin sınırları.** Bir resim bir dakika ya da daha uzun sürer ve yanıtın altında görünür. Bir mesaj en çok 3 resim alır. Zamanlanmış mesaj resim üretmez.
- **Bellek.** Sizinle ilgili kaydettiğiniz bilgileri her model alır; en çok 200 bilgi olur. Bilgiyi siz eklersiniz ya da model yanıtının altında önerir ve siz **Kaydet**'i seçersiniz. Bkz. [Ortak bellek](memory.md).
- **Bağlantılar, beceriler, eklentiler ve kancalar.** Bunları bütün modeller için bir kez eklersiniz. Bkz. [Araç kutusu](toolbox.md).

## / ile komutlar

Listeyi görmek için mesaj kutusuna `/` yazın.

| Komut | Ne yapar |
|---|---|
| `/compact` | Sohbeti özetler. Modeller bundan sonra önceki mesajlar yerine özeti alır. |
| `/clear` | Yeni bir sohbet başlatır. |
| `/plan`, `/manual`, `/accept`, `/auto` | Modu değiştirir. `/mode plan` da aynısını yapar. |
| `/status` | Projenin `docs/status.md` dosyasını günceller. Yalnızca projede çalışır. |
| `/help` | Komutları listeler. |

## Modelin yapabilecekleri: mod

Modelin yanındaki **Mod**, klasörle ilgili sizin kararınızdır. Hiçbir model, işi devralan model de, seçtiğinizden fazla yetki almaz.

| Mod | Araç ne yapar |
|---|---|
| **Yalnızca sohbet** | Araç yok, klasör yok. |
| **Klasörü okusun** | Klasörü okur, hiçbir şeyi değiştirmez. |
| **Plan** | Klasörü okur ve bir planla yanıt verir. Hiçbir şeyi değiştirmez, komut çalıştırmaz. |
| **Manuel** | Her dosya değişikliği ve her komut siz izin verene kadar bekler. |
| **Düzenlemeleri kabul et** | Dosyaları sormadan değiştirir. Her komut siz izin verene kadar bekler. |
| **Otomatik** | Dosyaları değiştirir ve komutları sormadan çalıştırır. |

**Otomatik** modda her aracın kendi freni vardır. Claude Code, kendi denetiminin riskli bulduğunu engeller. Codex, bir komut korumalı alanının dışına çıkacaksa sorar. Antigravity CLI, basit komutlar dışındaki her komutu sorar.

Projede önce proje ayarları geçerlidir: bir sohbete projesinden daha az yetki verilebilir, daha fazlası verilemez.

Her araç her modu sunmaz:

| Araç | Modlar |
|---|---|
| Claude Code, Antigravity CLI | Hepsi |
| Codex CLI | **Kurulum** sekmesindeki **Codex klasörlerinizde çalışsın** kurulduktan sonra **Manuel** dışında hepsi |
| Araç çağırabilen yerel model (Kurulum'da **araçlar** işaretli, örneğin `qwen3`) | Dosyaları okur ve değiştirir; komut çalıştırmaz |
| Gemini CLI, araç çağıramayan yerel model | **Yalnızca sohbet** |

### Bir komuta izin vermek

Yanıtınızı gerektiren komut, yanıtın altında bir kartta bekler. Kart komutu ve klasörünü gösterir.

- **İzin ver** komutu bir kez çalıştırır.
- **Bu projede hep izin ver** (proje dışında: **Bu sohbette hep izin ver**) komutu sonrası için saklar.
- **Reddet** komutu reddeder. Model komut olmadan devam eder. Yanıt vermezseniz komut 10 dakika sonra reddedilir.

İzin vermeden önce komutu okuyun. Korumalı alan kapalıyken bir komut klasörün dışındaki dosyaları değiştirebilir ya da ağa çıkabilir.

### Komutlar için korumalı alan

**Komutları korumalı alanda çalıştır** macOS'ta varsayılan olarak açıktır. Komutlar o zaman ağa çıkamaz ve yalnızca klasöre yazabilir. Anahtar mesaj kutusunun altında, projede ise proje ayarlarındadır. Windows ve Linux'ta henüz korumalı alan yoktur.

- **Ağ gereken bir komut için kapatın**, örneğin `npm install` ya da `git push`.
- **Korumalı alan bir komutu durdurunca** yanıtın altındaki bir kart bunu söyler. **Bu sohbet için kapat** (ya da **Projenin tamamı için kapat**) korumalı alanı kapatır. Ardından **Devam et**, modelden işi sürdürmesini ister. Yalnızca komutların yaptığına güveniyorsanız kapatın.

| Araç | Korumalı alan ne yapar |
|---|---|
| Claude Code | Ağ yok, yalnızca klasöre yazar, Mehteran'ın veri klasörünü göremez |
| Codex CLI | Ağ yok, yalnızca klasöre yazar; bir komutu dışarıda çalıştırma isteği reddedilir |
| Antigravity CLI | Codex ile aynı, ama bir komut çoğu zaman klasörünüzü bile okuyamaz. Antigravity komut çalıştıracaksa korumalı alanı kapatın. |

### Değişenleri görmek ve geri almak

- **Adımlar.** Araç çalışırken o anki adım yanıtın altında görünür: araç, kısa bir açıklama ve süre. Son adımları görmek için oradaki araç adlarına tıklayın. Her komut, süresi ve çıktısının son satırlarıyla görünür.
- **Geri al.** Dosya değiştirebilecek her mesajdan önce Mehteran klasörün hâlini saklar. Yanıtın altında değişen dosyaları ve satırları görürsünüz. **Geri al** onları o mesajdan önceki hâline döndürür, **Yeniden uygula** değişiklikleri geri getirir.
- **Geri almanın sınırları.** 50 MB'den büyük dosyalar ile `.git` ve `node_modules` gibi klasörler saklanmaz. Kurallar [Dosya değişikliklerini geri alma](../reference/undo.md) sayfasındadır.

## Bir klasörde iki sohbet

İki sohbet aynı klasördeki dosyaları aynı anda değiştirebilir.

1. İkinci sohbet klasörün bir kopyasında çalışır. Yanıtın üstündeki bir satır bunu söyler.
2. Yanıtı bitince değişiklikleri klasöre gelir.
3. İki sohbet de aynı satırları değiştirdiyse klasörde ilk değişiklik kalır. Yanıt öteki değişikliği gösterir ve dosyanın kendi sürümünü saklar.

- **Commit.** Kopyada git yoktur. Commit, öteki sohbet bitene kadar beklemelidir.
- **Bazen mesaj bunun yerine bekler**, örneğin **Manuel** modda ya da çok büyük bir klasörde.
- **Öteki sohbetlerin değişiklikleri.** Başka bir sohbet dosya değiştirdiyse modele dosyaların adları söylenir ve model onları yeniden okur. Öteki sohbette konuşulanlar ona hiç söylenmez.

Ayrıntılar [Paralel çalışma](../reference/parallel-work.md#aynı-klasörde-ikinci-sohbet) sayfasındadır.

## Bilgisayarınızdan ne çıkar

Mesajınız, dosyaları ve sohbet, seçtiğiniz modelin hizmetine gider; bir Mehteran sunucusuna gitmez. Bu bilgisayardaki bir model dışarıya hiçbir şey göndermez.

- **Yalnızca bu bilgisayardaki modeller**, model listesindedir ve sohbetin tamamını burada tutar. O zaman yalnızca yerel modeller seçilebilir.
- **Mehteran önce sorar**: yerel bir modelin yanıtladığı sohbet bu bilgisayarın dışındaki bir modelle sürecekse. Yerel bir model, böyle modellere görev verebilen bir takımı yönetecekse de sorar.

## Zamanlanmış mesajlar

Mesaj kutusundaki saat, mesajı bu sohbete sonra gönderir: belirli günlerde bir saatte, birkaç saatte bir ya da bir kez.

- Mesajlar yalnızca Mehteran açıkken gönderilir.
- Zamanlanmış mesaj, aboneliği yalnızca **Kurulum** sekmesinde izin verdiyseniz kullanır. Bkz. [Abonelikler ve sağlayıcı koşulları](../start/provider-terms.md).
- Dosya değiştiremez, dosya almaz ve bilgi kaydetmez. Claude Code onun için web sayfası getirmez.
- Zamanlaması **Çalıştırmalar** sekmesinde, **Zamanlanmış** grubundadır.

## Mehteran hakkında sormak

Mehteran ile ilgili sorularınızı sohbette sorun. Mesajınızda Mehteran'ın adı geçtiğinde ya da boş sohbetin altındaki **Mehteran hakkında sor**'u seçtiğinizde model, bu kılavuzun uygun bölümlerini alır ve onlardan yanıtlar. Yanıtın altında o zaman **Kullanım kılavuzu** yazar. Bu her modelle çalışır; yerel modelle ve internet olmadan da.

Projede yalnızca adın geçmesi yetmez, çünkü kodunuzun adı da olabilir. Orada kılavuzdaki düğmeyi kullanın.

## Ses ve sesle yazma

- **Ses.** Bir yanıt hazır olunca davul ve zilden kısa bir çağrı duyarsınız; Mehteran'ın başka bir sekmesindeyken de. Durdurduğunuz bir yanıt ses çıkarmaz. **+** menüsündeki **Yanıt hazır olunca ses çal**, sesi bu tarayıcıda kapatır.
- **macOS'ta sesle yazma.** Sistem Ayarları, Klavye bölümünde **Dikte**'yi açın. Sonra mikrofon tuşuna basın.
- **Windows 11'de sesle yazma.** Windows + H tuşlarına basın.

Mehteran'ın kendi mikrofon düğmesi yoktur.

## Sohbeti silmek

**Sil**; bir sohbeti, dosyalarını ve zamanlanmış mesajlarını hemen kaldırır. Sohbetler için Çöp kutusu yoktur. **Eski çalıştırmaları sil…** ve depolama sınırı sohbetleri kapsamaz.

## Ayrıca bakın

- [Başvuruda sohbet](../reference/chat.md): her mod ve komut kuralları
- [Projeler](projects.md)
- [Takım](team.md)
- [Zamanlanmış mesajlar](../reference/scheduled-messages.md)
