# Sorun giderme

Gördüğünüz sorunu aşağıdaki başlıklarda bulun. Hiçbiri uymuyorsa [sorunu bildirin](#sorun-bildirme).

## Mehteran başlamıyor

### macOS dosyayı açamadığını söylüyor

1. **Sistem Ayarları** → **Gizlilik ve Güvenlik**'i açın ve aşağı kaydırın.
2. `Open Mehteran.command` için **Yine de Aç**'a tıklayın ve onaylayın.

Eski macOS sürümlerinde `Open Mehteran.command` dosyasına sağ tıklayıp **Aç**'ı seçin.

"Uygun erişim izinleriniz yok" mesajını görürseniz Terminal'i açın ve `sh` yazıp bir boşluk bırakın. Dosyayı pencereye sürükleyin ve Enter'a basın.

### Windows: Mehteran başlamıyor

Mehteran'ın penceresi zip dosyasının içinden başlatılamayacağını söylerse önce zip dosyasını açın: sağ tıklayın ve **Tümünü Ayıkla…** seçeneğini seçin. Sonra `Open Mehteran.bat` dosyasını açılmış klasörden başlatın.

### Sayfa kodun değiştiğini söylüyor

Mehteran çalışırken kodu güncellenmiştir. Mesajdaki **Yeniden başlat**'a tıklayın: Mehteran yeni kodla yeniden başlar ve sayfa yenilenir.

- Bir çalıştırma, taslak ya da sohbet yanıtı sürerken yeniden başlatma reddedilir; böylece iş kaybolmaz. Bitince düğmeye yeniden tıklayın.
- Sayfa sunucunun kendini yeniden başlatamadığını söylerse terminal penceresini kapatıp Mehteran'ı yeniden başlatın.

## Yapay zekâ araçları

### Bir araç "oturum açılmamış" görünüyor

1. **Kurulum** sekmesinde aracın giriş düğmesine tıklayın: üstteki kutuda ya da aracın kartında **… ile giriş yap**.
2. Bir pencere ve tarayıcınızda bir giriş sayfası açılır. Orada giriş yapın. Kurulum sayfası kendiliğinden güncellenir.
3. Pencereyi kapatın.

### Bir adım kullanım sınırını bekliyor

Bu normaldir: çalıştırma sınır sıfırlanınca devam eder. Hemen sürdürmek için adımda **Başka modelle devam et**'e tıklayın. Bkz. [Kullanım sınırları ve model değiştirme](../use/usage-limits.md).

### Bir yapay zekâ aracı güncellendikten sonra hata veriyor

`./mehter doctor` komutunu çalıştırın (Windows'ta `mehter doctor`). Mehteran'ın komutundaki seçeneklerden aracın artık tanımadıklarını tek tek yazar. Kullanım raporunun hâlâ okunup okunamadığını da söyler. Sonra Mehteran'ı güncelleyin (bkz. [Güncellemeler](../start/install.md#güncellemeler)).

### Antigravity CLI'nin takım görevi yanıtsız bitiyor

Bu, klasörsüz bir sohbette Antigravity orada bir komut çalıştırmak istediğinde olabilir. Öteki görevler sürer ve Mehterbaşı yine yanıt verir. O görev gerekiyorsa mesajı yeniden gönderin ve görev için başka bir model isteyin.

## İş akışları ve dosyalar

### PDF dışa aktarma Typst gerektiğini söylüyor

**Kurulum** → **Yerel araçlar** altında Typst'i kurun, sonra yeniden dışa aktarın. EPUB da aynı şekilde Pandoc gerektirir.

### Taranmış bir PDF'ten metin çıkmıyor

**Kurulum** → **Yerel araçlar** altında Tesseract OCR'ı belgenin dilleriyle birlikte kurun.

## Sohbetler

### Sohbetteki bir komut ağa çıkamıyor ya da klasörü okuyamıyor

macOS'ta komutu korumalı alan durdurur. Korumalı alanda komutlar ağa çıkamaz ve yalnızca klasöre yazabilir; bu yüzden `git push` ve `npm install` orada çalışmaz. Antigravity CLI'nin komutları orada çoğu zaman klasörünüzü de okuyamaz.

1. Komutun ne yaptığını okuyun. Korumalı alan kapalıyken komut, klasörün dışındaki dosyaları değiştirebilir ve ağa çıkabilir.
2. Komuta güveniyorsanız yanıtın altındaki kartta **Bu sohbet için kapat**'a tıklayın. Korumalı alanı açık bir projede düğmenin adı **Projenin tamamı için kapat**'tır.
3. **Devam et**'e tıklayın.

Kart yoksa **Komutları korumalı alanda çalıştır** anahtarını mesaj kutusunun altından ya da proje ayarlarından kapatın. Bkz. [Sohbet](../use/chat.md#modelin-yapabilecekleri-mod).

### Mesaj bekliyor, gönderilmiyor

Başka bir sohbet bu klasördeki dosyaları değiştiriyor ve mesajınız bir kopyada çalışamıyor. Nedeni şunlardan biridir:

- Öteki sohbet bunun içindeki ya da onu içeren bir klasörde çalışıyor.
- Sohbetinizin modu **Manuel**.
- Klasör çok büyük.

Mesaj, o sohbet bitince gider. Hemen göndermek için öteki sohbeti durdurun.

Kuyruktaki mesajlar, siz başka bir sohbete baktığınızda da bekler. Göndermek için kendi sohbetlerini açın.

## Sorun bildirme

1. Yan panelin altındaki sürüm numarasına, ardından **Sorun bildir**'e tıklayın.
2. **Ne oldu?** alanına ne yaptığınızı ve ne gördüğünüzü yazın.
3. Raporu okuyun. Değiştirmek ya da çıkarmak istediğiniz yerleri düzenleyin.
4. Raporu kopyalamak için **Kopyala**'ya, GitHub'da taslak açmak için **GitHub'da bir sorun kaydı aç**'a tıklayın. Kaydı GitHub'da siz gönderirsiniz.

Rapor taslak bağlantısına sığmazsa Mehteran tam metni panoya kopyalar; siz de sorun kaydına yapıştırırsınız.

### Raporda neler var

- **Sistem:** Mehteran sürümü, biliniyorsa nasıl kurulduğu, işletim sistemi, işlemci mimarisi, Python sürümü ve arayüz dili.
- **Her yapay zekâ aracı:** kurulu olup olmadığı, sürümü ve oturumunun açık olup olmadığı. Hesap adları ve e-posta adresleri raporda yoktur.
- **Denetimler:** `mehter doctor` komutunun yerel denetimlerinin sonuçları.
- **Varsa son başarısız çalıştırma:** iş akışının kimliği, başarısız adım, hata mesajı ve adım günlüğünün son 40 satırı.

Mehteran raporu bu bilgisayarda hazırlar ve kendiliğinden hiçbir şey göndermez. Ev klasörünüzün yolunu `~` ile değiştirir. E-posta adreslerini, tanıdığı anahtarları ve belirteçleri, web adreslerinin `?` işaretinden sonrasını çıkarır.
