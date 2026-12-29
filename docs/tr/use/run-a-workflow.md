# İş akışı çalıştırma

**İş akışları** sekmesinde bir iş akışı bulun ve **Aç**'a tıklayın. Sayfası üç bölümle açılır: **Çalıştır** (çalıştırma formu, ilk gösterilen), **Talimatlar** (adımlar sade sözlerle, her yapay zekâ adımı talimatıyla) ve **Çalıştırmalar** (bu iş akışının çalıştırmaları). Yıldız ve **⋯** (düzenle, çoğalt, indir, paylaş, sil) yanlarındadır.

1. Girdileri doldurun: dosyayı yükleyin, metni yazın, çıktı dilini seçin. Modeller kendiliğinden seçilir; değiştirmek için **Seçenekler**'i açın. **Geçen seferki gibi**, son çalıştırmanızın değerlerini doldurur (dosyaları ve parolaya benzeyen hiçbir şeyi doldurmaz).
2. **Çalıştırmayı başlat**'ın yanındaki satırı okuyun: model çağrısı sayısı ve araçlar. **Ayrıntılar** tahminin tamamını gösterir: yeniden denemelerle üst sınır, her aracın şu anki kullanımı ve her adımın metnini nereye gönderdiği ("Gönderildiği yer: Anthropic", "Bu bilgisayarda kalır").
3. **Çalıştırmayı başlat**'a tıklayın. Çalıştırma **Çalıştırmalar** sekmesinde açılır; her adımı canlı görürsünüz.

![Bir iş akışı sayfasının Çalıştır bölümü](../../assets/screens/tr-runform.png)
*"Belge özeti" iş akışının Çalıştır bölümü: adım sayısı ve talimatlara bağlantı, sonra girdiler; seçenekler ve "Çalıştırmayı başlat" onların altındadır.*

## Çalıştır bölümünün seçenekleri

- **Yalnızca bu bilgisayardaki modeller**: her adım yerel bir model kullanmak zorundadır. `auto`, `auto:local` olur; başka bir model çalıştırma başlamadan reddedilir. Bir iş akışı bunu `privacy: local` ile zorunlu kılabilir. Tarayıcı ajanı olan bir iş akışı bunu yapamaz: kutu kapalıdır ve nedenini yazar.
- **Eksik araçlar**: bir adım ya da dosya kurulu olmayan bir araca ihtiyaç duyuyorsa (örneğin EPUB için Pandoc) Mehteran bunu çalıştırmayı başlatırken söyler. Onayınızdan sonra aracı kurar ve çalıştırmayı başlatır.
- **Her dosya için ayrı çalıştır**: en fazla 50 dosya seçin. Her dosya, diğer girdileri aynı olan ayrı bir çalıştırma olur. Toplu çalıştırmanın aynı anda en fazla 2 çalıştırması çalışır.
- **Sonuçları şu klasöre de kaydet**: bir klasör seçin. Mehteran ilk seferde onayınızı ister ve hiçbir dosyanın üzerine yazmaz: var olan bir ada " (2)", " (3)" gibi bir ek getirir.

## Sizin için sitelerde arama

İki şablon, yalnızca okuyan bir tarayıcı ajanıyla (Claude Code ve Kurulum sekmesindeki tarayıcı) sitelerde arar ve bulduklarını karşılaştırır. **Ev ya da araba ilanı bul**: tür, satın alma ya da kiralama, yer, istediğiniz özellikler ve bütçe; bağlantılı bir ilan tablosu alırsınız, istenen her özellik ✓, ✗ ya da ? ile işaretlidir. **Konaklama bul (otel)**: yer, tarihler, kişiler, bütçe ve istekleriniz; toplam ve gecelik fiyatı, puanı, kahvaltıyı ve iptal koşullarını gösteren seçenekler alırsınız. İkisi de pencere açmadan çalışır ve yaklaşık 15-20 dakika sürer. Rezervasyon yapmaz, oturum açmaz, kimseyle iletişime geçmez. Aramayı engelleyen bir site raporda bağlantısıyla yazılır; oraya kendiniz bakabilirsiniz. Bir site doğrulama isterse onu Kurulum → **Yerel araçlar** → **Ajan adımları için tarayıcı** altındaki **Oturum açmak için tarayıcıyı aç** ile bir kez açın.

## Deneysel şablonlar

Dört şablonun kütüphane kartında **Deneysel** işareti, sayfasında da bir uyarı vardır: **Sosyal medya video serisi** (ücretli OpenAI ve ElevenLabs API anahtarları ister), **Ev ya da araba ilanı bul**, **Konaklama bul (otel)** (değişen web sitelerinde bir tarayıcı ajanı) ve **Araştır ve X paylaşımı hazırla** (X'te paylaşma). Çalışırlar, ama sonucu kullanmadan önce denetleyin.

## Durdurma, devam ettirme, yeniden deneme

Çalışan her şeyin bir durdurma düğmesi (■) vardır: çalıştırma listesinde, çalıştırma sayfasında ve üst çubukta şu an çalışanların listesinde. **Devam ettir**, başarısız, iptal edilmiş ya da yarıda kalmış bir çalıştırmayı sürdürür; biten adımlar korunur. Başarısız bir adım tek başına yeniden denenebilir. Programı kapanan (terminali kapatılan) bir çalıştırma "yarıda kaldı" olarak görünür ve devam ettirilebilir.
