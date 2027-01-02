# Zamanlanmış mesajlar

Zamanlanmış mesaj, bir sohbete belirlediğiniz zamanlarda siz olmadan gönderilir. Model sohbeti ve belleği o andaki hâliyle alır.

**Mimarideki yeri:** giriş yollarından biri ([parçalar](architecture.md#parçalar)). Zamanı gelince mesaj, sizin gönderdiğiniz gibi bir isteğe dönüşür; istekte onu kimsenin izlemediği yazar. **Kod:** `mehteran/schedules.py`, `mehteran/chat.py`. **Kullanımı:** [Sohbet](../use/chat.md).

Bir iş akışını belirli zamanlarda başlatmak için [Zamanlama ve arka plan](schedules.md) sayfasına bakın.

## Mesajı zamanlamak

1. Mesajı yazın.
2. **+** menüsünü açıp **Bu mesajı zamanlayarak gönder** seçeneğini seçin.
3. Zamanı seçin: belirli günlerde bir saatte, birkaç saatte bir ya da bir kez, bir tarih ve saatte.
4. **Zamanlamayı kaydet** düğmesine basın.

Yeni bir sohbette zamanlama sohbeti kendisi oluşturur. Erişim, klasör, proje ve "Yalnızca bu bilgisayardaki modeller" mesaj alanında göründüğü gibi olur.

Zamanlamanın kendi modeli vardır. Sohbetin gösterdiği modeli değiştirmez.

## Değiştirmek ya da durdurmak

**Çalıştırmalar** sekmesi zamanlamaları **Duraklat**, **Sürdür**, **Şimdi çalıştır**, **Düzenle** ve **Sil** düğmeleriyle listeler. Sohbetin başlığının yanındaki saat oraya götürür. Bu saat, sohbete hâlâ gönderilecek bir mesaj varken ve duraklatılmış tekrarlayan bir zamanlama için görünür. Tek seferlik mesaj gönderildikten sonra görünmez.

## Ne zaman gönderilir?

Mesajlar yalnızca Mehteran açıkken gönderilir. [Arka planda çalıştır](schedules.md#arka-planda-çalıştırmak) kapalıyken zamanlama penceresi bunu söyler ve tek tıkla açar.

| Durum | Ne olur? |
|---|---|
| Zamanı geldiğinde Mehteran kapalıydı | Mehteran yeniden açılınca mesaj bir kez gönderilir; birkaç zaman kaçmış olsa da bir kez |
| Sohbette bir yanıt yazılıyor ya da zaten üç yanıt yazılıyor | Tekrarlayan zamanlama bu zamanı atlar. Tek seferlik mesaj yol açılana kadar bekler |
| Modele ya da erişime artık izin yok | Mesaj gönderilmez. Zamanlama nedenini gösterir, bir bildirim de haber verir |

Yanıt hazır olduğunda ya da başarısız olduğunda bir masaüstü bildirimi gelir (macOS ve Linux; Windows: henüz bildirim yok).

## Neler yapabilir?

Kimse izlemediği için zamanlanmış mesajın hakları, sizin gönderdiğiniz bir mesajınkinden azdır. [Politikaya](requests-and-policy.md) zamanlamayı kaydettiğinizde, mesaj gönderilirken ve model çağrısından hemen önce sorulur.

| Ne? | Zamanlanmış mesajda |
|---|---|
| Abonelik ya da ücretsiz hesap | **Kurulum** → **Sıra ve izinler** bölümünde izin vermediyseniz reddedilir ([kural](provider-terms.md)) |
| Dosya değiştirmek | Olmaz |
| Klasör okumak | "Klasörü okusun" ile olur. Claude Code o zaman bir web sayfasını getiremez (WebFetch); web araması çalışmaya devam eder |
| [Bağlantılar](connections.md#zamanlanmış-mesajda) | Yalnızca okur, klasörle birlikte kullanılamaz |
| [Beceriler](skills.md) | Her sohbetteki gibi |
| Mesaja eklenen dosyalar | Olmaz |
| [Kancalar](hooks.md), takım, [öneriler](suggestions.md), bir şey eklemek | Olmaz |
| Belleğe yeni bilgi | Kaydedilmez |

Klasör kuralının nedeni şudur: klasördeki bir dosya, modelden klasörün içeriğini bir adrese göndermesini isteyebilir.

## Sohbeti silmek

Bir sohbeti silmek zamanlanmış mesajlarını da siler ve klasörünü hemen kaldırır. Çöp kutusu yoktur. Eski çalıştırmaların silinmesi ve depolama sınırı sohbetleri kapsamaz.

Antigravity CLI'nin o sohbet için sakladığı konuşma da kaldırılır. Claude Code'un oturum dosyaları Claude Code'un kendi klasöründe kalır.

## Sınırlar

| Ne? | Sınır |
|---|---|
| Zamanlama, mesajlar ve iş akışları birlikte | 50 |
| Bir mesajın metni | 20.000 karakter |
| "Birkaç saatte bir" | 1 ile 168 saat arası |

Zamanlamalar veri klasöründeki `configurations/schedules.json` dosyasındadır.
