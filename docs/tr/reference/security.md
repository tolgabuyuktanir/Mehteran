# Güvenlik tasarımı

Mehteran bilgisayarınızda, sizin yetkilerinizle programlar çalıştırır. Bu sayfa bir model, bir web sitesi ya da bir dosya ile bu yetkiler arasında neyin durduğunu anlatır. Bunun metinleriniz ve hesaplarınız için anlamı [Gizlilik ve güvenlik](../help/security.md) sayfasındadır.

**Mimarideki yeri:** Korumalar ve bütün parçaların çevresindeki sunucu ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/web.py`, `mehteran/providers/folder_guard.py`, `mehteran/providers/command_guard.py`. Hangi modelin kullanılabileceğine daha önce, [İstek ve politika](requests-and-policy.md) sayfasındaki kurallar karar verir.

## Bir komuta nasıl karar verilir?

![Bir komuta karar veren sorular, sırasıyla; ve çalışan komutun çevresindeki korumalı alan](../../assets/figures/command-tr.svg)
*Yanıtı “evet” olan ilk soru karar verir. Son kutu aracın korumalı alanıdır.*

Klasörde çalışan bir model, örneğin testler için, komut çalıştırmak isteyebilir. Yanıtı `command_guard.py` şu sırayla verir (1-5 `decide()` işlevinden, 6 ve 7 onu çağıran koddan gelir):

1. Komut okunamıyorsa, projede komutlar kapalıysa ya da komut 4.000 karakterden uzunsa **reddedilir**: bu uzunlukta bir komutu kartta bütünüyle okuyamazsınız.
2. Mehteran'ın veri klasörünü anıyorsa **reddedilir**, çünkü anahtarlarınız oradadır. Bu soru, izin verebilecek her şeyden önce gelir; izin verdiğiniz bir kalıp bu klasörü açamaz.
3. Her zaman izin verdiğiniz bir kalıba uyuyorsa **çalışır**.
4. Zamanlanmış mesajda olduğu gibi başında kimse yoksa **reddedilir**.
5. "Otomatik" modda, dosya listelemek gibi zararsız komutların kısa listesindeyse **çalışır**.
6. Claude Code'un "Otomatik" modunda kalanlara aracın kendi güvenlik denetimi karar verir. Komutu çalıştırır, reddeder ya da size bir kartla sordurur.
7. Öteki bütün durumlarda **kart** çıkar. 10 dakika içinde yanıt gelmezse komut reddedilir.

Bu sorulara hangi komutların geldiği araca bağlıdır: Codex, kendi korumalı alanının izin verdiği komutları her modda sormadan çalıştırır ve yalnızca kalanlar için sorar ([Sohbetler](chat.md)).

### İki ayrı koruma

Modelle dosyalarınız arasında iki şey durur: bu sorular ve çalışan komutun çevresindeki korumalı alan.

- **Sorular** yalnızca metni görür. `build.py` ne yaparsa yapsın, `python build.py` zararsız görünür.
- **Korumalı alan** komutu anlamaz ama komutun başlattıkları için de geçerlidir. macOS'ta bu, aracın kendi korumalı alanıdır.

Bu yüzden korumalı alanı kapatırsanız geriye yalnızca sizin karta bakışınız kalır. Açıkken, komutu onun dışında çalıştırma isteği kart gösterilmeden reddedilir: Codex'in isteği, Antigravity CLI'nin isteği (`BypassSandbox`) ve eklediğiniz bir ajanın her komutu (`mehteran/providers/acp.py`).

Denetimin kendisi hata verirse komut reddedilir.

## Bilgisayarınızdaki sunucu

| Tehlike | Ne önler? |
|---|---|
| Başka bir bilgisayar bağlanır | Sunucu yalnızca `127.0.0.1` adresini dinler. İstek `127.0.0.1:<port>` ya da `localhost:<port>` adresine gönderilmelidir |
| Başka bir web sitesi istek gönderir | Her başlatmada yeni bir oturum anahtarı oluşur. Her API isteği onu taşımalıdır; anahtar sabit sürede karşılaştırılır |
| Bir sayfa Mehteran'ı çerçeveye alır ya da bir betik sızar | Sıkı bir Content-Security-Policy: satır içi betik ve stil yok, çerçeve yok. Ayrıca `X-Content-Type-Options: nosniff` ve `Cache-Control: no-store` |
| Bir istek belleği doldurur | JSON isteği için 2 MB, yükleme için 300 MB, birden çok dosya alan girdi için 20 dosya ve toplam 500 MB |

## Dosyalar

- **Yollar.** Her dosya erişimi veri klasörünün içinde çözülür. Dışına çıkan bir yol reddedilir. Yüklenen dosyanın adı güvenli bir yalın ada indirgenir.
- **Sonuçlar.** Word ve HTML sonuçları yalnızca indirilir, sayfanın içinde gösterilmez. Markdown sonucu DOM öğeleri ve metin düğümleriyle kurulur: ham HTML metin olarak kalır, bağlantılar yalnızca `http` ve `https` adreslerini, açan sayfaya erişim vermeden yeni sekmede açar.
- **Excel dosyaları** korumalı bir XML okuyucusuyla okunur (`mehteran/common/documents.py`): varlık (entity) tanımı ve açılınca 100 MB'ı aşan parça kabul edilmez.
- **Klasöre kaydetme** yalnızca sizin yazıp onayladığınız bir klasöre yazar. Sistem klasörüne ya da Mehteran'ın klasörlerine hiçbir zaman yazmaz, var olan bir dosyanın üzerine de yazmaz.
- **Çalıştırma silmek** yalnızca veri klasörünün içindeki klasörünü siler; bir süreç çalıştırmayı yürütürken silinmez.

## Başkalarının kodu ve araçları

| Parça | Sınırı |
|---|---|
| [Kancalar](hooks.md) | Komutun tamamını görüp izin vermenizden sonra çalışır; değişiklik yeni bir izin ister. Sizin yetkilerinizle ve korumalı alan olmadan çalışır |
| [Python kodu adımları](python-steps.md) | İnternete, başka programlara ve dosyalarınıza ulaşamayan korumalı bir alanda çalışır |
| [Yapay zekâ adımlarında bağlantılar](step-connections.md) | Adım onlardan yalnızca okur; çalıştırma, bu iş akışı için izin vermenizden sonra başlar |
| `url` girdisi ([İş akışı dosyası](workflow-file.md)) | Yalnızca herkese açık adresleri okur. Çözülen her adres ve her yönlendirme denetlenir, vekil sunucu kullanılmaz, süre ve boyut sınırlıdır |
| [Eklediğiniz ajanlar](choosing-a-model.md#yeni-bir-yapay-zekâ-eklemek) | Yalnızca denemeden sonra ve yalnızca adıyla seçtiğiniz yerde çalışır |

## Ayrıca bakın

- [İstek ve politika](requests-and-policy.md)
- [Sohbetler](chat.md): sohbetin modları ve korumalı alan
- [Bellek](memory.md): hangi bilgi hangi modele gider
