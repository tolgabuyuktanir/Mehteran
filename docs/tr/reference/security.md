# Güvenlik tasarımı

- Arayüz yalnızca `127.0.0.1` adresini dinler. İstekler `127.0.0.1:<port>` ya da `localhost:<port>` adresine gönderilmelidir.
- Her başlatmada yeni bir oturum anahtarı oluşur; her API isteği bunu taşımalıdır (sabit sürede karşılaştırılır).
- Boyut sınırları: JSON isteği için 2 MB, yükleme için 300 MB, birden çok dosya alan bir girdi için 20 dosya ve toplam 500 MB. Yüklenen dosyanın adı güvenli bir yalın ada indirgenir.
- Bir .xlsx dosyası korumalı bir XML okuyucusuyla okunur (`mehteran/common/documents.py`): varlık (entity) tanımı olan ya da açılınca 100 MB'ı aşan bir parça okunmaz.
- Her dosya erişimi veri klasörünün içinde çözülür; dışına çıkan bir yol reddedilir. Word ve HTML sonuçları yalnızca indirilir, arayüzün içinde gösterilmez. Markdown sonucu DOM öğeleri ve metin düğümleriyle biçimli gösterilir; içindeki ham HTML metin olarak kalır, bağlantıları yalnızca `http`/`https` adreslerini, açan sayfaya erişim vermeden yeni sekmede açar.
- Yanıtlar `X-Content-Type-Options: nosniff`, `Cache-Control: no-store` ve sıkı bir Content-Security-Policy taşır (satır içi betik ve stil yok, çerçeve yok). Başka hiçbir sayfa Mehteran'ı çerçevede gösteremez.
- Bağlantısı olan bir yapay zekâ adımı onlardan yalnızca okur; çalıştırma, siz bu iş akışı için izin verdikten sonra başlar ([Yapay zekâ adımlarında bağlantılar ve beceriler](step-connections.md) bölümüne bakın).
- Sohbetteki bir komuta `mehteran/providers/command_guard.py` karar verir: kullanıcıya gösterilen bir kart, kullanıcının her zaman izin verdiği kalıplar ya da "Otomatik" modun kuralları. Mehteran'ın veri klasörünün adını içeren bir komut reddedilir. Bu kurallar komutun metnini okur, bu yüzden bir betiğin içinde ne yaptığını göremez. macOS'ta komutun kendisini aracın korumalı alanı sınırlar ([Sohbetler](chat.md) sayfasına bakın).
- Bir sohbetin korumalı alanı açıkken, bir komutu onun dışında çalıştırma isteği kart gösterilmeden reddedilir: Codex'in isteği, Antigravity CLI'nin isteği (`BypassSandbox`) ve kullanıcının eklediği bir ajanın her komutu (`mehteran/providers/acp.py`).
- Bir kanca, siz komutunun tamamını görüp izin verdikten sonra çalışır; bir değişiklik yeni bir izin ister. Sizin haklarınızla ve korumalı alan olmadan çalışır ([Kancalar](hooks.md) sayfasına bakın).
- Bir `code.python` adımının Python kodu; internete, başka programlara ve dosyalarınıza ulaşamayan korumalı bir alanda çalışır ([Python kodu adımları](python-steps.md) bölümüne bakın).
- Bir `url` girdisi yalnızca herkese açık adresleri okur ([İş akışı dosyası başvurusu](workflow-file.md) sayfasına bakın): koruma çözülen her adresi ve her yönlendirmeyi denetler, vekil sunucu kullanmaz, süreyi ve boyutu sınırlar.
- Sonuçları klasöre kaydetme yalnızca kullanıcının yazıp onayladığı bir klasöre yazar; hiçbir zaman bir sistem klasörüne ya da Mehteran'ın klasörlerine yazmaz, var olan bir dosyanın üzerine yazmaz. Bir çalıştırmayı silmek yalnızca veri klasörünün içindeki klasörünü siler; bir süreç çalıştırmayı yürütürken asla silmez.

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

Modelle dosyalarınız arasında iki şey durur: bu sorular ve çalışan komutun çevresindeki korumalı alan. İkisinin işi farklıdır. Sorular yalnızca metni görür. `build.py` ne yaparsa yapsın, `python build.py` zararsız görünür. Korumalı alan komutu anlamaz ama komutun başlattıkları için de geçerlidir. Bu yüzden korumalı alanı kapatırsanız geriye yalnızca sizin karta bakışınız kalır. Denetimin kendisi hata verirse komut reddedilir.
