# Kendi iş akışınızı oluşturma

**Yeni iş akışı**'na tıklayın ve bir ad yazın. Bir şablonu değiştirmek için kartında **⋯** → **Görsel düzenleyicide aç**'a tıklayın: hazır şablon, kaydedilmemiş kendi kopyanız olarak açılır. Ya da değişikliği bir cümleyle anlatın (aşağıya bakın).

## Hızlı başlangıç

Boş tuval üç başlangıç sunar:

- **Belge oku → Yapay zekâ → Kaydet**
- **Yazdığım metin → Yapay zekâ → Kaydet**
- **Ne yapmak istiyorsunuz?**: İş akışları sekmesinin en üstündeki kutu. Ne istediğinizi yazın. Uyan en çok üç hazır iş akışı, model çağrısı yapılmadan, metnin altında hemen görünür; birine tıklayınca çalıştırma formu açılır. Hiçbiri uymuyorsa **İş akışını kur**'a tıklayın. Kurulu araçlarınızın otomatik seçimi onu yazar. Araç çalışırken kutu **Yapay zekâ aracının dökümü**'nü gösterir: aracın yazdıklarını ve yaptıklarını canlı olarak. **Durdur** onu bitirir. Denetimden geçen taslak kaydedilir ve **Şunu kurdum** kartıyla açılır: modelin her adım için yazdığı talimatla adımlar (yerinde düzenlenebilir), tek cümlelik "Değiştir: …", "Tamam, böyle kalsın" ve "Sil". Sorunlu taslak düzenleyicide açılır.
- **Anlat, oluşturayım (düzenleyici)**: iş akışının ne yapacağını yazın ve bir model seçin. Model ilk taslağı yazar (bir çağrı; taslakta sorun varsa bir onarım çağrısı daha). Taslak düzenleyicide kaydedilmemiş olarak açılır. Çalıştırmadan önce her adımın talimatını kontrol edin.

![Görsel düzenleyici](../../assets/screens/tr-editor.png)
*Koşullu bir akışla düzenleyici: seçili adımın talimatı ve modeli sağda.*

## Değişikliği anlatın

Bir iş akışının **Talimatlar** sekmesinde, adımların altında **Değişikliği anlatın** kutusu vardır. Neyin değişmesi gerektiğini kendi sözlerinizle yazın, örneğin "sona üç ana noktayı listeleyen bir adım ekle", ve **Değişikliği hazırla**'ya tıklayın. Bir model (kurulu araçlarınızın otomatik seçimi; kutu adını söyler) iş akışını mevcut dosyasından ve cümlenizden yeniden yazar. Çalışırken dökümünü görürsünüz.

- Önce değişen iş akışı görünür. Yeni adımlar **Yeni**, değişen adımlar **Değişti** olarak işaretlenir; kaldırılan adımların adı yazılır. Henüz hiçbir şey kaydedilmez.
- Kendi iş akışınızda **Değişikliği kaydet** onu yerinde kaydeder. Hazır bir şablonda düğme **Kopyam olarak kaydet**'tir: sonuç kendi iş akışınız olur, şablon hiç değişmez. **Vazgeç** iş akışını olduğu gibi bırakır.
- Bir değişiklik istemediğiniz şeyleri korur: her adım kendi modelini tutar (ilkini denetleyen ikinci bir model de), mevcut talimatlar dillerini ve ifadelerini, tuval de düzenini korur.
- Denetimi geçmeyen bir sonuç önerilmez; kutu sorunlarını gösterir.

## Tuvalde düzenleme

- Eklemek için paletteki bir adım türüne tıklayın (katlı palet tek bir **+ Adım ekle** düğmesidir). Yeni adım seçili adıma bağlanır; model gerektiriyorsa çalıştırma formunun model girdisini alır. **Geri al** bunu geri çevirir.
- Bir adımı yan panelde düzenlemek için seçin: talimatı, modeli ve **Gelişmiş ayarlar** altında yeniden deneme sayısı, zaman aşımı ve **Yedek model**.
- **Sorunlar** çalıştırmayı engeller (örneğin talimatı olmayan bir yapay zekâ adımı). **Uyarılar** engellemez: sonucunu kimsenin kullanmadığı bir adımı ya da dışa aktarma adımı olmayan bir akışı gösterir. Tıklamak ilgili alanı açar.
- **Bu adımı dene**, yalnızca seçili yapay zekâ adımını kaydedilmemiş değişikliklerinizle çalıştırır. Önceki adımların metinleri son çalıştırmadan ya da yapıştırdığınız örnek bir metinden gelir. Bir model çağrısı yapar, hiçbir şey kaydetmez.
- **YAML** sekmesi aynı iş akışını dosya olarak gösterir. İki taraftaki değişiklikler de aynı şekilde denetlenir.

## İş akışında bağlantılar ve beceriler

Bir yapay zekâ adımı bağlantılarınızdan okuyabilir, örneğin Exa ile internette arama yapabilir; becerilerinizin anlattığı gibi de çalışabilir. Bunları düzenleyicide, yapay zekâ adımında seçin ya da kendi sözlerinizle isteyin. **Çalıştırmayı başlat**'a bastığınızda Mehteran burada olmayanları söyler ve bu iş akışının bağlantılarından okuyup okuyamayacağını bir kez sorar. Model orada hiçbir şeyi değiştirmez. Yalnızca güvendiğiniz bir iş akışına izin verin: işlediği bir metin, modeli o metnin bir bölümünü bu servislerden birine göndermeye yöneltebilir.

## Python ile kesin sayılar

**Python kodu çalıştır** adımı, model olmadan tabloları toplar, CSV ve Excel dosyalarını birleştirir ve grafik çizer. Bunu kendi sözlerinizle isteyin (**Anlat, oluşturayım**) ya da kodu kendiniz yazın. **Çalıştırmayı başlat**'a bastığınızda Mehteran, `pandas` gibi eksik Python paketlerini söyler ve siz onaylayınca kurar. Kod korumalı bir alanda çalışır: verdiğiniz dosyaların kopyalarını görür; internete, başka programlara ve dosyalarınıza ulaşamaz. [Başvuru](https://github.com/tolgabuyuktanir/Mehteran/blob/main/docs/mehteran.tr.md#python-kodu-adımları).

**Sohbet** sekmesinde araç kullanabilen her model de Python çalıştırır: bir tablo ekleyin, toplam ya da grafik isteyin. Grafik yanıtın altında durur, öteki dosyaları oradan indirirsiniz. Bir Python paketi eksikse yanıtın altındaki kart onu önerir; siz **Kur**'a basmadan hiçbir şey kurulmaz.

## Paylaşma ve içe aktarma

**Paylaş**, iş akışını tek bir `<id>.mehteran.yaml` dosyası olarak indirir; isterseniz adınızı yazar olarak ekler. **İçe aktar** (ya da kütüphaneye bırakılan bir `.yaml` dosyası) önce bir önizleme gösterir: çizimi, girdileri, gerektirdiği araçları ve bu bilgisayarda hazır olup olmadıklarını, modele gönderdiği her talimatı ve sorunlarını. **Akışlarıma ekle** onu içe aktarır.
