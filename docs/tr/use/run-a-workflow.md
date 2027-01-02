# İş akışı çalıştırma

İş akışı, bir işi önceden belirlenmiş adımlarla yapar: bir belgeyi okur, bir modele sorar, yanıtı denetler, bir dosya kaydeder. Siz girdileri doldurup başlatırsınız. Her adımı ona uyan model yapar ve her adımı çalışırken görürsünüz.

## Çalıştırma başlatmak

1. **İş akışları** sekmesini açın, bir iş akışı bulun ve **Aç**'a tıklayın.
2. Girdileri doldurun: dosyayı seçin ya da alanının üzerine sürükleyin, metni yazın, çıktı dilini seçin. Çalıştırmanın ihtiyaç duydukları en üsttedir; **İsteğe bağlı** altındaki alanları olduğu gibi bırakabilirsiniz. **Geçen seferki gibi**, son çalıştırmanızın değerlerini doldurur; dosyaları ve parolaya benzeyen hiçbir şeyi doldurmaz.
3. Modelleri değiştirmek için **Seçenekler**'i açın. Açmazsanız modeller sıranıza göre kendiliğinden seçilir.
4. **Çalıştırmayı başlat**'ın yanındaki satırı okuyun: model çağrısı sayısı ve araçlar.
5. **Çalıştırmayı başlat**'a tıklayın. Çalıştırma **Çalıştırmalar** sekmesinde açılır; her adımı canlı görürsünüz.

![Bir iş akışı sayfasının Çalıştır bölümü](../../assets/screens/tr-runform.png)
*"Belge özeti" iş akışının Çalıştır bölümü: adım sayısı ve talimatlara bağlantı, sonra girdiler; seçenekler ve "Çalıştırmayı başlat" onların altındadır.*

### Başlatmadan önce: maliyet ve gizlilik

**Çalıştırmayı başlat**'ın yanındaki **Ayrıntılar**, tahminin tamamını gösterir:

- yeniden denemelerle birlikte en yüksek çağrı sayısı;
- her aracın kullanım sınırının şu anda ne kadarının dolu olduğu;
- her adımın metnini nereye gönderdiği, örneğin "Gönderildiği yer: Anthropic" ya da "Bu bilgisayarda kalır".

### İş akışının sayfası

| Bölüm | Orada ne var |
|---|---|
| **Çalıştır** | Girdiler, seçenekler ve başlatma düğmesi |
| **Talimatlar** | Adımlar sade sözlerle, her yapay zekâ adımı talimatıyla |
| **Çalıştırmalar** | Bu iş akışının çalıştırmaları |

Yıldız, iş akışını favorilere ekler. **⋯** menüsünde düzenle, çoğalt, indir, paylaş ve sil vardır.

## Seçenekler

| Seçenek | Ne yapar |
|---|---|
| **Yalnızca bu bilgisayardaki modeller** | Her adım yerel bir model kullanmak zorundadır. Otomatik seçim yalnızca yerel modelleri alır. Başka bir model, çalıştırma başlamadan reddedilir. |
| **Her dosya için ayrı çalıştır** | En fazla 50 dosya seçersiniz. Her biri, diğer girdileri aynı olan ayrı bir çalıştırma olur. Toplu çalıştırmanın aynı anda en fazla 2 çalıştırması çalışır. |
| **Sonuçları şu klasöre de kaydet** | Bir klasör seçer ve ilk seferde onaylarsınız. Mehteran hiçbir dosyanın üzerine yazmaz: var olan bir ada " (2)", " (3)" gibi bir ek getirir. |

- **Bir iş akışı yerel modelleri zorunlu kılabilir**: `privacy: local`.
- **Tarayıcı ajanı olan bir iş akışı yalnızca yerel modellerle çalışamaz.** Kutu kapalıdır ve nedenini yazar.
- **Toplu çalıştırma, zamanlanmış çalıştırmanın kuralına uyar.** Aboneliği yalnızca izin verdiyseniz kullanır. Bkz. [Abonelikler ve sağlayıcı koşulları](../start/provider-terms.md).
- **Eksik araç başlatırken söylenir**, örneğin EPUB için Pandoc. Mehteran aracı onayınızdan sonra kurar ve çalıştırmayı başlatır.

## Durdurma, devam ettirme, yeniden deneme

- **Durdurma.** Çalışan her şeyin bir durdurma düğmesi (■) vardır: çalıştırma listesinde, çalıştırmanın sayfasında ve üst çubukta şu an çalışanların listesinde.
- **Devam ettir**; başarısız, iptal edilmiş ya da yarıda kalmış bir çalıştırmayı sürdürür. Biten adımlar korunur ve yeniden ücretlendirilmez.
- **Yeniden deneme.** Başarısız bir adımı tek başına yeniden deneyebilirsiniz.
- **Terminal kapanırsa** çalıştırma "yarıda kaldı" olarak görünür. Onu devam ettirebilirsiniz.
- **Kullanım sınırında** adım bekler ya da başka bir model sürdürür. Bkz. [Kullanım sınırları](usage-limits.md).

## Sizin için sitelerde arama

İki şablon, tarayıcı ajanıyla sitelerde arar ve bulduklarını karşılaştırır. Claude Code ve **Kurulum** sekmesindeki **Ajan adımları için tarayıcı** gerekir.

| Şablon | Siz ne verirsiniz | Ne alırsınız |
|---|---|---|
| **Ev ya da araba ilanı bul** | Tür, satın alma ya da kiralama, yer, istediğiniz özellikler, bütçe | Bağlantılı bir ilan tablosu; istenen her özellik ✓, ✗ ya da ? ile işaretlidir |
| **Konaklama bul (otel)** | Yer, tarihler, kişiler, bütçe, istekleriniz | Toplam ve gecelik fiyatı, puanı, kahvaltıyı ve iptal koşullarını gösteren seçenekler |

- **Yalnızca okurlar.** Rezervasyon yapmaz, oturum açmaz, kimseyle iletişime geçmezler.
- **Süre.** Pencere açmadan çalışırlar ve yaklaşık 15-20 dakika sürerler.
- **Aramayı engelleyen bir site** raporda bağlantısıyla yazılır; oraya kendiniz bakabilirsiniz.
- **Doğrulama isteyen bir site**: onu **Kurulum** → **Yerel araçlar** → **Ajan adımları için tarayıcı** altındaki **Oturum açmak için tarayıcıyı aç** ile bir kez açın.

## Deneysel şablonlar

Dört şablonun kartında **Deneysel** işareti, sayfasında da bir uyarı vardır. Çalışırlar, ama sonucu kullanmadan önce denetleyin.

- **Sosyal medya video serisi** ücretli OpenAI ve ElevenLabs API anahtarları ister. Bkz. [Sosyal medya video serisi](video-series.md).
- **Ev ya da araba ilanı bul** ve **Konaklama bul (otel)**, değişen web sitelerini okur.
- **Araştır ve X paylaşımı hazırla**, X için bir paylaşım hazırlar. Paylaşımı siz gönderirsiniz.

## Ayrıca bakın

- [Sonuçlar ve geçmiş](results.md)
- [Kendi iş akışınızı oluşturma](../build/build-a-workflow.md)
- [Zamanlama ve arka plan](../reference/schedules.md): bir iş akışını siz olmadan başlatmak
- [Bir çalıştırma nasıl işler](../reference/how-a-run-works.md)
