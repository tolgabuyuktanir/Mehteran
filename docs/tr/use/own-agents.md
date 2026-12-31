# Kendi ajanlarınız (ACP)

[Agent Client Protocol](https://agentclientprotocol.com) (ACP) konuşan bir yapay zekâ aracı, Mehteran onu tanımasa da Mehteran'da çalışabilir. Aracı, onu başlatan komutla eklersiniz. Kod yazmazsınız.

Ajanı ekleyip denedikten sonra:

- Onu bir sohbette seçebilirsiniz.
- Bir iş akışı adımı onu model olarak kullanabilir; öteki modellerinizle ve [kendi ComfyUI modellerinizle](own-models.md) birlikte çalışır.

## Başlamadan önce

Ajan, bilgisayarınızda sizin haklarınızla çalışan bir programdır. Dosyalarınızı okuyabilir ve interneti kullanabilir. Mehteran ajanın sorularını yanıtlar ama programı kapalı tutamaz. Yalnızca güvendiğiniz bir programı ekleyin.

Mehteran, ajanın metninizi nereye gönderdiğini ve ne kadara mal olduğunu bilmez. Bu yüzden ajan yalnızca adıyla seçtiğiniz yerde çalışır:

| Nerede | Ajan orada çalışır mı? |
|---|---|
| onu adıyla seçen bir sohbet ya da iş akışı adımı | evet, denemeden sonra |
| **Otomatik** model seçimi | hayır |
| başka bir modelin verdiği görev ya da ekip | hayır |
| **Yalnızca bu bilgisayardaki modeller** | hayır |
| zamanlanmış ve toplu çalıştırmalar | yalnızca denemeden sonra ve bu çalıştırmalar için aboneliklere izin verdiyseniz (Kurulum → **Sıra ve izinler** → **Zamanlanmış ve toplu çalıştırmalar**) |

## Ajan ekleme

1. Aracı kurun ve bir terminalde oturum açın.
2. Aracı ACP ajanı olarak başlatan komutu bulun. Komut aracın belgesinde yazar, örneğin `opencode acp`.
3. Mehteran'da **Kurulum → Yapay zekâ hesapları → Kendi ajanlarınız** bölümünü açın ve **Ajan ekle**'yi seçin.
4. Bir ad ve komutu verin. Komuta anahtar ya da parola yazmayın: Mehteran, içinde anahtara benzeyen bir şey olan komutu reddeder.
5. **Ajan ekle**'yi seçin.

## Ajanı deneme

Yeni bir ajan "henüz denenmedi" durumundadır ve siz onu deneyene kadar hiçbir yerde çalışmaz.

1. Satırındaki **Dene**'yi seçin. Mehteran komutun tamamını gösterir.
2. Programa güveniyorsanız **Başlat ve dene**'yi seçin. Bundan önce hiçbir şey başlamaz.

Deneme, boş bir klasörde ajana üç kısa mesaj gönderir. O araçtaki hesabınızı kullanır. Denemeyi durdurabilirsiniz. Mehteran üç şeye bakar:

1. Ajan yanıt veriyor mu?
2. Bir dosyayı değiştirmeden önce soruyor mu?
3. Bir komutu çalıştırmadan önce soruyor mu?

Mehteran ajanın iki sorusunu da reddeder; böylece hiçbir şey değişmez. Ajanın ne yapabileceğini sonuç belirler:

| Denemede görülen | Sohbette seçebileceğiniz |
|---|---|
| dosyadan ve komuttan önce sordu | okunacak ya da düzenlenecek bir klasör ve komutlar |
| yalnızca dosyadan önce sordu | okunacak ya da düzenlenecek bir klasör, komutsuz |
| dosyadan önce sormadı | **Yalnızca sohbet** |

macOS'ta sohbet, komutları korumalı bir alanda çalıştırır; bu alan kendi ajanlarınızla çalışmaz. **Komutları korumalı alanda çalıştır** açıkken Mehteran böyle bir ajanın her komutunu reddeder. Ajanın komut çalıştırmasını istiyorsanız bu seçeneği o sohbet ya da proje için kapatın. Komutlar o zaman sizin haklarınızla çalışır.

Deneme, ajanın bir kez nasıl davrandığını gösterir. Ajanın güvenli olduğunu kanıtlamaz. Aracın bir ayarı ya da projenizdeki bir ayar dosyası, ajanın sormadan çalışmasına izin verebilir. Mehteran, bir ajanın sormadan dosya değiştirdiğini ya da komut çalıştırdığını görürse onu durdurur ve ajan yeniden "denenmedi" sayılır. Değişiklik o sırada yapılmış olur: klasörünüze bakın.

Adını ya da komutunu değiştirdiğinizde ya da aracın sürümü değiştiğinde ajan yeniden "denenmedi" sayılır. Mehteran, metninizi göndermeden önce sürümü denetler. Aracı güncelledikten sonra ajanı yeniden deneyin. Bazı araçlar sürümünü söylemez: Mehteran böyle bir aracın güncellendiğini fark edemez.

## Böyle bir ajan ne yapamaz

- Modelini ya da düşünme düzeyini Mehteran'da seçemezsiniz. Ajan, aracın kendisinde ayarlı modeli kullanır.
- Bağlantılarınızı, eklentilerinizi ve **Bu bilgisayarda resim** gibi Mehteran araçlarını almaz.
- Ortamınızda, adı bir anahtar, jeton, parola ya da kimlik bilgisi tuttuğunu söyleyen değişkenleri ve içinde oturum bilgisi olan bir adres tutanları almaz. Aracın kendisiyle oturum açın.
- Sorusunda Mehteran'ın bilmediği bölümler varsa komut çalıştıramaz. Mehteran size komutun tamamını gösteremeyeceği için böyle bir soruyu reddeder.

## Liste

- **Kullanımda**: ajanı kaldırmadan kapatır.
- **Düzenle**: adı ya da komutu değiştirir.
- **Kaldır**: Mehteran önce sorar. Bu ajanı seçen bir iş akışı ya da sohbet sonra başlamaz. Program kurulu kalır.

## Çalışmadığında

| İleti | Ne yapmalı |
|---|---|
| ajan oturum açmanızı istiyor | Aracı bir terminalde başlatın, orada oturum açın ve yeniden deneyin. |
| ajan yanıt vermedi | Komutun bir ACP ajanı başlattığını denetleyin. Birçok araç `acp` ya da `--acp` gibi bir sözcük ister. |
| ajan protokolün 1. sürümünü konuşmuyor | Aracı güncelleyin. |
| ajanın sürümü denediğinizden farklı | Kurulum'da yeniden deneyin. |
| ajan sormadan bir dosyayı değiştirdi ya da komut çalıştırdı | Neyi değiştirdiğine, aracın ve projenin ayarlarına bakın. Sonra onu Kurulum'da yeniden deneyin. |

Bir ajanın dosyası için [İş akışı dosyası başvurusuna](../reference/workflow-file.md) bakın.
