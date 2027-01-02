# Kendi iş akışınızı oluşturma

İş akışı, adım adım yazılmış bir iştir: belgeyi oku, modele sor, yanıtı denetle, dosyayı kaydet. Sırayı bir kez yazarsınız; her çalıştırmada adımları Mehteran yönetir. Bir iş akışını bir cümleyle anlatabilir, tuvalde çizebilir ya da hazır olandan başlayabilirsiniz.

## Başlamanın üç yolu

| Elinizde ne var | Nasıl başlanır |
|---|---|
| Bir fikir | **Ne yapmak istiyorsunuz?** kutusunda anlatın |
| Neredeyse uyan hazır bir iş akışı | Onu değiştirin: **Değişikliği anlatın** ya da görsel düzenleyici |
| Adımların belli bir resmi | **Yeni iş akışı** ve tuval |

## Bir cümleyle anlatma

1. **İş akışları** sekmesinde ne istediğinizi **Ne yapmak istiyorsunuz?** kutusuna yazın.
2. Yazdığınızın altındaki hazır iş akışlarına bakın. Uyan en çok üçü, model çağrısı yapılmadan hemen görünür. Birine tıklayınca çalıştırma formu açılır.
3. Hiçbiri uymuyorsa **İş akışını kur**'a tıklayın. Kurulu araçlarınızın otomatik seçimi onu yazar; kutu modelin adını söyler.
4. Araç çalışırken **Yapay zekâ aracının dökümü**, yazdıklarını ve yaptıklarını canlı gösterir. **Durdur** onu bitirir.
5. İş akışı kaydedilir ve **Şunu kurdum** kartıyla açılır. Kart, her adımı modelin yazdığı talimatla gösterir.

Kartta bir talimatı yerinde düzeltebilir ya da bir cümle yazıp **Değiştir**'e tıklayabilirsiniz. **Tamam, böyle kalsın** kartı kapatır, **Sil** iş akışını kaldırır. Siz başlatmadan hiçbir şey çalışmaz. Denetimden geçmeyen bir taslak, sorunlarıyla birlikte düzenleyicide açılır.

## Değişikliği anlatma

1. İş akışını ve **Talimatlar** bölümünü açın. **Değişikliği anlatın** kutusu adımların altındadır.
2. Neyin değişmesi gerektiğini yazın, örneğin "sona üç ana noktayı listeleyen bir adım ekle". **Değişikliği hazırla**'ya tıklayın.
3. Değişen iş akışına bakın. Yeni adımlar **Yeni**, değişen adımlar **Değişti** olarak işaretlenir; kaldırılan adımların adı yazılır. Henüz hiçbir şey kaydedilmez.
4. Kaydedin ya da iş akışını olduğu gibi bırakmak için **Vazgeç**'e tıklayın.

- **Kendi iş akışınız:** **Değişikliği kaydet** onu yerinde kaydeder.
- **Hazır şablon:** düğmenin adı **Kopyam olarak kaydet**'tir. Sonuç kendi iş akışınız olur; şablon hiç değişmez.
- **Değişmesini istemedikleriniz kalır:** her adımın modeli, talimatların ifadesi ve dili, tuvalin düzeni.
- **Sorunlu bir sonuç** önerilmez. Kutu sorunlarını gösterir.

## Tuvalde çizme

**Yeni iş akışı**'na tıklayın ve bir ad yazın. Var olan bir iş akışını açmak için kartında **⋯** → **Görsel düzenleyicide aç**'ı seçin. Hazır bir şablon, henüz kaydedilmemiş kendi kopyanız olarak açılır.

Boş tuval üç başlangıç sunar:

- **Belge oku → Yapay zekâ → Kaydet**
- **Yazdığım metin → Yapay zekâ → Kaydet**
- **Anlat, oluşturayım:** iş akışının ne yapacağını yazın ve bir model seçin. Model ilk taslağı bir çağrıyla yazar; taslakta sorun varsa bir çağrı daha yapar. Taslak kaydedilmemiş olarak açılır. Çalıştırmadan önce her adımın talimatını kontrol edin.

![Görsel düzenleyici](../../assets/screens/tr-editor.png)
*Koşullu bir akışla düzenleyici: seçili adımın talimatı ve modeli sağda.*

### Adımlarla çalışma

- **Adım ekleme:** soldaki listede bir adım türüne tıklayın. Liste katlıysa önce **+ Adım ekle**'ye tıklayın. Yeni adım seçili adıma bağlanır. Model gerektiriyorsa çalıştırma formunun modelini alır. [Bütün adım türleri](step-types.md)
- **Adım düzenleme:** adımı seçin. Talimatı ve modeli yan paneldedir. **Gelişmiş ayarlar**'da yeniden deneme sayısı, süre sınırı ve **Yedek model** vardır.
- **Geri al**, son değişikliği geri çevirir.
- **YAML sekmesi** aynı iş akışını [dosya olarak](workflow-file.md) gösterir. İki taraftaki değişiklikler de aynı şekilde denetlenir.

### Sorunlar ve uyarılar

- **Sorun** çalıştırmayı engeller, örneğin talimatı olmayan bir yapay zekâ adımı. Böyle bir iş akışını **Taslak olarak kaydet** ile saklayabilirsiniz.
- **Uyarı** engellemez. Sonucunu kimsenin kullanmadığı bir adımı ya da hiç dosya kaydetmeyen bir iş akışını gösterir.
- İkisinde de tıklamak ilgili alanı açar.

### Tek bir adımı deneme

**Bu adımı dene**, yalnızca seçili yapay zekâ adımını kaydedilmemiş değişikliklerinizle çalıştırır. Önceki adımların metinleri son çalıştırmadan ya da yapıştırdığınız örnek bir metinden gelir. Bir model çağrısı yapar ve hiçbir şey kaydetmez. Bağlantısı ya da becerisi olan bir adım tek başına denenemez.

## İş akışının ihtiyaçlarını ekleme

### Bağlantılar ve beceriler

Bir yapay zekâ adımı bağlantılarınızdan okuyabilir, örneğin Exa ile internette arama yapabilir; becerilerinizin anlattığı gibi de çalışabilir. Bunları düzenleyicide, yapay zekâ adımında seçin ya da kendi sözlerinizle isteyin.

**Çalıştırmayı başlat**'a tıkladığınızda Mehteran burada olmayanları söyler. Bu iş akışının bağlantılarından okuyup okuyamayacağını da bir kez sorar. Model orada hiçbir şeyi değiştirmez. Yalnızca güvendiğiniz bir iş akışına izin verin: işlediği bir metin, modeli o metnin bir bölümünü bu hizmetlerden birine göndermeye yöneltebilir. Devamı: [Yapay zekâ adımlarında bağlantılar ve beceriler](../reference/step-connections.md).

### Python ile kesin sayılar

**Python kodu çalıştır** adımı, model olmadan tabloları toplar, CSV ve Excel dosyalarını birleştirir ve grafik çizer. Bunu kendi sözlerinizle isteyin ya da kodu kendiniz yazın.

- **Eksik paketleri**, örneğin `pandas`'ı, Mehteran siz **Çalıştırmayı başlat**'a tıklayınca söyler ve onayınızla kurar.
- **Korumalı alan:** kod, verdiğiniz dosyaların kopyalarını görür. İnternete, başka programlara ve dosyalarınıza ulaşamaz.

Devamı: [Python kodu adımları](../reference/python-steps.md). Sohbette modeller aynı korumalı alanı kullanabilir.

## Paylaşma ve içe aktarma

- **Paylaş**, iş akışının sayfasındaki **⋯** menüsündedir. İş akışını tek bir dosya, `<id>.mehteran.yaml`, olarak indirir; isterseniz adınızı yazar olarak ekler. Dosyada parola ya da anahtar bulunmaz.
- **İçe aktar**, **Ne yapmak istiyorsunuz?** kutusunun yanındadır. Bir `.yaml` dosyası seçin ya da dosyanın web adresini verin. Dosyayı sayfaya da bırakabilirsiniz.

Hiçbir şey eklenmeden önce bir önizleme görürsünüz: çizim, girdiler, gereken araçlar ve burada hazır olup olmadıkları. Modele giden her talimatı ve sorunları da gösterir. **Akışlarıma ekle** onu ekler.

## Ayrıca bakın

- [Adım türleri](step-types.md)
- [İş akışı çalıştırma](../use/run-a-workflow.md)
- [Uygulamada iş akışı kurma](../reference/building-workflows.md): bütün ayrıntılar
