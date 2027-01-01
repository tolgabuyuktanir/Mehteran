# Sorun giderme

## Sorun bildirme

1. Kenar çubuğunun altındaki sürüm numarasına, ardından **Sorun bildir** düğmesine tıklayın.
2. **Ne oldu?** alanında ne yaptığınızı ve ne gördüğünüzü yazın. Raporu gözden geçirin, değiştirmek veya çıkarmak istediğiniz yerleri düzenleyin.
3. Raporu kopyalamak için **Kopyala**, GitHub'da bir taslak açmak için **GitHub'da bir sorun kaydı aç** düğmesine tıklayın. Rapor taslak bağlantısına sığmazsa Mehteran tam metni panoya kopyalar. Metni sorun kaydına yapıştırabilirsiniz. Sorun kaydını GitHub'da siz gönderirsiniz.

Rapor, Mehteran sürümünü ve biliniyorsa kurulum yöntemini, işletim sistemini, işlemci mimarisini, Python sürümünü ve arayüz dilini listeler. Her yapay zekâ aracının kurulu olup olmadığını, sürümünü ve oturum durumunu gösterir. Hesap adlarını ve e-posta adreslerini içermez. Yerel Doctor denetimlerinin sonuçlarını ve varsa son başarısız çalıştırmanın iş akışı kimliğini, başarısız adımını, hata mesajını ve adım günlüğünün son 40 satırını içerir.

Mehteran ev klasörünüzün yolunu `~` ile değiştirir. E-posta adreslerini, tanıyabildiği anahtarları ve belirteçleri, ayrıca URL sorgularını kaldırır. Rapor bu bilgisayarda hazırlanır ve hiçbir bilgi otomatik olarak gönderilmez.

## macOS dosyayı açamadığını söylüyor

**Sistem Ayarları** → **Gizlilik ve Güvenlik**'i açın, aşağı kaydırın, `Open Mehteran.command` için **Yine de Aç**'a tıklayın ve onaylayın. Eski macOS sürümlerinde `Open Mehteran.command` dosyasına sağ tıklayıp **Aç**'ı seçin. "Uygun erişim izinleriniz yok" mesajını görürseniz Terminal'i açın, `sh` yazın (bir boşlukla), dosyayı pencereye sürükleyin ve Enter'a basın.

## Windows: Mehteran başlamıyor

Mehteran'ın penceresi zip dosyasının içinden başlatılamayacağını söylerse zip dosyasını önce açın (sağ tıklayın, **Tümünü Ayıkla…**). `Open Mehteran.bat` dosyasını zip dosyasının içinden değil, açılmış klasörden başlatın.

## Bir araç "oturum açılmamış" görünüyor

Kurulum sekmesinde aracın giriş düğmesine tıklayın: üstteki kutuda ya da aracın kartında **… ile giriş yap**. Bir pencere ve tarayıcıda bir giriş sayfası açılır. Orada giriş yapın; sayfa kendiliğinden güncellenir. Sonra pencereyi kapatabilirsiniz.

## Bir adım kullanım sınırını bekliyor

Bu normaldir: çalıştırma sınır sıfırlanınca devam eder. Hemen sürdürmek için adımda **Başka modelle devam et**'e tıklayın.

## PDF dışa aktarma Typst gerektiğini söylüyor

Kurulum sekmesinde (Yerel araçlar) Typst'i kurun, sonra yeniden dışa aktarın. EPUB da aynı şekilde Pandoc gerektirir.

## Taranmış bir PDF'ten metin çıkmıyor

Kurulum sekmesinde Tesseract OCR'ı belgenin dilleriyle birlikte kurun.

## Sayfa kodun değiştiğini söylüyor

Mesajdaki **Yeniden başlat**'a tıklayın: Mehteran yeni kodla yeniden başlar ve sayfa yenilenir. Bir çalıştırma sürerken bekler. Bu düğmeden önce başlatılmış bir Mehteran bir kez elle yeniden başlatılır: terminal penceresini kapatıp yeniden başlatın.

## Sohbetteki bir komut ağa çıkamıyor ya da klasörü okuyamıyor

macOS'ta komutu korumalı alan durdurur: korumalı alanda komutlar ağa çıkamaz ve yalnızca klasöre yazabilir. `git push` ve `npm install` orada çalışmaz. Antigravity CLI'nin komutları orada çoğu zaman klasörünüzü de okuyamaz.

1. Komutun ne yaptığını okuyun. Korumalı alan kapalıyken komut, klasörün dışındaki dosyaları değiştirebilir ve ağa çıkabilir.
2. Komuta güveniyorsanız yanıtın altındaki kartta **Bu sohbet için kapat**'a (korumalı alanı açık bir projede: **Projenin tamamı için kapat**), sonra **Devam et**'e tıklayın.

Kart yoksa **Komutları korumalı alanda çalıştır** anahtarını mesaj kutusunun altından ya da proje ayarlarından kapatın. Bkz. [Sohbet](../use/chat.md#modelin-yapabilecekleri-mod).

## Mesaj bekliyor, gönderilmiyor

Başka bir sohbet bu klasördeki dosyaları değiştiriyor ve kopya çıkarılamıyor: öteki sohbet bunun içindeki ya da onu içeren bir klasörde çalışıyor, mod "Manuel" ya da klasör çok büyük. Mesaj, o sohbet bitince gider. Hemen göndermek için öteki sohbeti durdurun. Kuyruktaki mesajlar, siz başka bir sohbete baktığınızda da bekler: göndermek için kendi sohbetlerini açın.

## Antigravity CLI'nin takım görevi yanıtsız bitiyor

Bu, klasörsüz bir sohbette Antigravity orada bir komut çalıştırmak istediğinde olabilir. Öteki görevler sürer ve Mehterbaşı yine yanıt verir. O görev gerekiyorsa mesajı yeniden gönderin ve görev için başka bir model isteyin.

## Bir yapay zekâ aracı güncellendikten sonra hata veriyor

`./mehter doctor` komutunu çalıştırın (Windows'ta `mehter doctor`). Komut, Mehteran'ın komutundaki seçeneklerden aracın artık tanımadıklarını söyler ve kullanım raporunun hâlâ okunup okunamadığını bildirir.
