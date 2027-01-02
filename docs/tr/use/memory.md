# Ortak bellek

Kendinizle ilgili bir şeyi Mehteran'a bir kez söylersiniz, bütün modeller bilir: Claude, Codex, bu bilgisayardaki bir model. Bellek kısa bir bilgi listesidir. Mehteran onu bilgisayarınızda saklar ve mesajınızla birlikte modele verir. Listenin tamamını görürsünüz; siz onaylamadan hiçbir bilgi kullanılmaz.

İyi bir bilgi kısadır ve uzun süre doğru kalır:

- Raporlarımı Türkçe yazarım.
- Lisede fizik öğretiyorum.
- Kod örneklerini Python ile ver.

## Kendiniz bilgi ekleyin

1. **Sohbet** sekmesini açın ve **Bellek**'i seçin.
2. Bir bilgiyi tek cümleyle yazın.
3. **Ekle**'ye tıklayın. Bundan sonraki mesajınız, hangi modele giderse gitsin, bu bilgiyi de götürür.

Bir bilgiyi aynı listede düzenler, bir süreliğine kapatır ya da kaldırırsınız. Bellekte en çok 200 bilgi durur; her biri en çok 500 karakterdir.

## Modelin önerdiğini kaydedin

Kendinizle ilgili kalıcı bir şey söylediğinizde ya da bir şeyi hatırlamasını istediğinizde model bir bilgi önerebilir. Öneriyi yanıtın altında **Bellek için öneri** olarak görürsünüz. Siz **Kaydet**'i seçene kadar hiçbir model onu almaz. Bir şey yapmazsanız hiçbir şey olmaz.

Bunu **Bellek**'teki iki anahtar belirler:

- **Modeller bilgi önerebilsin** önerileri kapatır ve açar.
- **Bu bilgisayardaki modeller de bilgi önerebilsin** başta kapalıdır; çünkü küçük modeller birçok yanıttan sonra bilgi önerir.

## Bilgileri kim alır

| Nerede | Belleği alır mı? |
|---|---|
| Sohbetteki her model, projede de | Evet |
| Takım: Mehterbaşı ve her görev | Evet |
| İş akışındaki yapay zekâ, döngü ve "kontrol et ve düzelt" adımları | Evet |
| Ajan adımları (tarayıcıda çalışır) ve koşullar | Hayır |

### Bilgisayarınızdan ne çıkar

Açık olan bir bilgi, yapay zekâ araçlarınızın arkasındaki hizmetlere de gider. Bu yüzden belleğe parola, kart numarası ya da sağlık bilgisi yazmayın.

**Yalnızca bu bilgisayardaki modeller** açık olan bir sohbette modelin önerdiği bilgi burada kalır. Onu yalnızca yerel modeller alır. Yanında **yalnızca bu bilgisayardaki modeller** yazar.

## Ne bellektir, ne değildir

| İstediğiniz | Kullanacağınız |
|---|---|
| Her model, her sohbette bunu bilsin | **Bellek** |
| Sıradaki model bu sohbette konuştuklarımızı bilsin | Bir şey yapmanız gerekmez: sohbetin önceki mesajlarını alır |
| Bu projenin her sohbeti şu kurallara uysun | Projenin `AGENTS.md` dosyası |
| Model, projenin başka bir sohbetindeki bir şeyi bulsun | Sorun: araç kullanabilen bir model, projenin diğer sohbetlerinde arar |
| Model belgelerimden yanıtlasın | Belgelerin klasöründe durduğu bir [proje](projects.md) |

Bellek eski sohbetlerinizde arama yapmaz ve hiçbir modeli eğitmez.

## Sorular

**Model bir bilgiyi kullanmıyor.** **Bellek**'te bilginin açık olduğuna bakın. Bir öneri ancak **Kaydet**'ten sonra geçerlidir. Bağlamı küçük bir modelde bütün bilgilere yer olmayabilir. Yanıt o zaman kaç bilginin gönderilmediğini söyler.

**Bir bilgiyi kaldırdım. Unutuldu mu?** Sonraki mesajdan başlayarak hiçbir model onu almaz. Claude Code ve Antigravity CLI yeni bir oturum başlatır, çünkü eski oturum onu hâlâ bilirdi. Bir sohbete yazdığınız orada kalır; önceki yanıtların ve çalıştırmaların dosyaları da o gün gönderileni saklar. Onu da kaldırmak için sohbeti ya da çalıştırmayı silin.

**Yalnızca bir proje için bellek olur mu?** Bellek her yerde aynıdır. Bir projeye ait olanı projenin `AGENTS.md` dosyasına yazın.

## Ayrıca bakın

- [Bellek nasıl çalışır](../reference/memory.md)
- [Sohbet](chat.md)
- [Projeler](projects.md)
