# Kendi modelleriniz (ComfyUI)

Bu bilgisayardaki [ComfyUI](https://www.comfy.org/) içinde çalışan bir model, Mehteran için resim ve video üretebilir. Modeli sayfadan bir kez ekler ve bir kez denersiniz. Kod yazmazsınız.

| Nerede | Orada ne yapar |
|---|---|
| İş akışının **Resim oluştur** adımı | Resmin kaynağıdır. |
| İş akışının **Video üret** adımı | Video modelidir. |
| Sohbet | Ücretsizse, yalnızca bu bilgisayarda çalışıyorsa ve denendiyse resim üretir. |

**Bu bilgisayarda resim** aracı kuruluysa ve bilgisayarınızın belleği ona yetiyorsa sohbet önce onu kullanır. Öteki durumda sizin modelinizi kullanır.

## Mehteran onu nerede kullanabilir

Mehteran, iş akışınızın her düğümünü ComfyUI'a sorar. Yalnızca ComfyUI'ın kendi düğümlerine kefil olabilir. Modelin nerede çalışacağını yanıt belirler:

| İş akışında ne var | Mehteran ne gösterir | Model nerede çalışır |
|---|---|---|
| yalnızca ComfyUI'ın kendi düğümleri | Bu bilgisayarda çalışıyor, ücretsiz | iş akışı adımları, sohbet, yalnızca bu bilgisayardaki modelleri kabul eden çalıştırmalar |
| ücretli bir servisi çağıran bir düğüm (API düğümü) | Ücretli bir bulut servisi kullanıyor | modeli denedikten sonra, yalnızca onu adıyla seçen bir iş akışı adımı |
| başka herhangi bir düğüm (özel düğüm) | Nerede çalıştığı bilinmiyor | modeli denedikten sonra, yalnızca onu adıyla seçen bir iş akışı adımı |

Mehteran, özel bir düğümün ne yaptığını bilemez. Böyle bir düğüm tarifinizi başka bir bilgisayara gönderebilir ya da ücrete yol açabilir. Bu yüzden model "bilinmiyor" olarak kalır ve bunu hiçbir ayar değiştirmez.

Ücretli bir servis kullanan ya da bilinmeyen düğümleri olan bir modeli, bir adım kullanmadan önce Kurulum'da denemeniz gerekir. Ücreti ya da bilinmeyen düğümleri deneme sırasında kabul edersiniz.

## Model ekleme

1. ComfyUI'ı bu bilgisayarda başlatın.
2. ComfyUI'da resminizi ya da videonuzu üreten iş akışını açın. Çalıştığını bilmek için bir kez çalıştırın.
3. ComfyUI'ın menüsünden **Workflow → Export (API)** seçin. ComfyUI bir `.json` dosyası kaydeder. Olağan **Save** dosyası çalışmaz.
4. Mehteran'da **Kurulum → Resim ve video servisleri → Kendi modelleriniz (ComfyUI)** bölümünü açın ve **Model ekle**'yi seçin.
5. Bir ad, ComfyUI'ın adresini (çoğunlukla `http://127.0.0.1:8188`) ve dışa aktarılan dosyayı verin. **Sonraki**'yi seçin.
6. Mehteran'ın bulduklarını kontrol edin:
   - **Tarifinizin yazılacağı yer**: Mehteran'ın, yerine tarifinizi yazdığı iş akışı metni. Yanlışsa listeden başka bir metin seçin. Mehteran bu metni bulamazsa hiçbir şey seçili gelmez ve onu sizin seçmeniz gerekir. Sonuçta olmaması gerekeni söyleyen metni (negatif prompt) seçmeyin.
   - **Boyut**: Mehteran biçimi (kare, geniş, uzun) değiştirir ve dosyadaki piksel sayısını yaklaşık olarak korur; çünkü her modelin kendi boyutu vardır.
   - **Başlangıç resmi**: bağlı bir resim adımı resmi yalnızca bir video iş akışı tam olarak bir resim yüklediğinde verir. Resim yükleyen bir resim iş akışı ve birden çok resim yükleyen bir video iş akışı her zaman dosyada adı geçen resimleri kullanır.
   - **Düğümler**: bu bilgisayarda ücretsiz, ücretli bir bulut servisi ya da bilinmiyor.
7. **Model ekle**'yi seçin.

Mehteran yalnızca bu bilgisayardaki bir adresi kabul eder. Dosya en çok 1024 KB olabilir.

## Modeli deneme

Yeni bir model "henüz denenmedi" durumundadır. Satırındaki **Dene**'yi seçin. Deneme, ComfyUI'da küçük bir sonuç üretir. Birkaç dakika sürebilir ve onu durdurabilirsiniz.

- Model ücretsizse ve bu bilgisayarda çalışıyorsa deneme hemen başlar.
- Model ücretli bir bulut servisi kullanıyorsa ya da bilinmeyen düğümleri varsa, Mehteran önce bunu söyler ve size sorar. Deneme yalnızca siz kabul ettikten sonra başlar.

Başarılı bir denemeden sonra satır, modelin nerede çalıştığını ve denemenin tarihini gösterir. Zamanlanmış ve toplu çalıştırmalar yalnızca denenmiş bir modeli kullanır.

### Ne zaman yeniden denemeniz gerekir

- Adını ya da adresini değiştirdiniz.
- İki dosyasından biri değişti.
- Bir düğüm denemeden sonra ComfyUI'da değişti; örneğin artık ücretli bir servisi çağırıyor. Mehteran her işten önce ComfyUI'a sorar ve adımı hiçbir iş yapılmadan reddeder.

## Modeli değiştirmek ya da kaldırmak

Her satır bir modelin durumunu gösterir. Sorunlu bir model sorununu kendi satırında gösterir; öteki modeller çalışmaya devam eder.

- **Kullanımda**: modeli kaldırmadan kapatır.
- **Düzenle**: adı ya da adresi değiştirir.
- **Kaldır**: Mehteran önce sorar. Bu modeli seçen bir iş akışı sonra başlamaz. ComfyUI'da hiçbir şey silinmez.

Bir modelin iş akışını değiştirmek için onu yeniden dışa aktarın ve yeni bir model olarak ekleyin.

## ComfyUI'da ne kalır

Mehteran sonucu çalıştırmaya ya da sohbete kopyalar. Şunlar ComfyUI'da kalır ve Mehteran onları silmez:

- ComfyUI'ın çıktı klasöründeki sonuç, denemenin sonucu da;
- ComfyUI'ın geçmişinde, tarifinizle birlikte iş;
- ComfyUI'ın geçici klasöründeki başlangıç resmi.

## Modeli bir iş akışında kullanma

- **Resim adımı**: modeli **Kaynak** altında seçin.
- **Video üret** (`video.generate`): modeli seçin, tarifi yazın ve biçimi seçin. Modelin iş akışı tam olarak bir resim yüklüyorsa tam olarak bir resim adımı bağlayın: onun resmi başlangıç resmi olur. Çalıştırma sayfası videoyu oynatır (MP4 ya da WebM).

Bir iş akışı bu bilgisayarda olmayan bir modeli seçiyorsa, Mehteran çalıştırma başlamadan önce hangi adımın onu istediğini söyler. Başkasından içe aktardığınız bir iş akışı hiçbir zaman model getirmez: kendi modelinizi ekleyin ve adımda onu seçin.

## Ayrıca bakın

- [İş akışı dosyası başvurusu](../reference/workflow-file.md): bir modelin arkasındaki dosyalar
- [Kendi ajanlarınız (ACP)](own-agents.md)
- [Yerel modeller ve araçlar](local-models.md)
