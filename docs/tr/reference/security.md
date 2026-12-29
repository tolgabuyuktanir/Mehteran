# Güvenlik tasarımı

- Arayüz yalnızca `127.0.0.1` adresini dinler. İstekler `127.0.0.1:<port>` ya da `localhost:<port>` adresine gönderilmelidir.
- Her başlatmada yeni bir oturum anahtarı oluşur; her API isteği bunu taşımalıdır (sabit sürede karşılaştırılır).
- Boyut sınırları: JSON isteği için 2 MB, yükleme için 300 MB, birden çok dosya alan bir girdi için 20 dosya ve toplam 500 MB. Yüklenen dosyanın adı güvenli bir yalın ada indirgenir.
- Bir .xlsx dosyası korumalı bir XML okuyucusuyla okunur (`mehteran/common/documents.py`): varlık (entity) tanımı olan ya da açılınca 100 MB'ı aşan bir parça okunmaz.
- Her dosya erişimi veri klasörünün içinde çözülür; dışına çıkan bir yol reddedilir. Word ve HTML sonuçları yalnızca indirilir, arayüzün içinde gösterilmez. Markdown sonucu DOM öğeleri ve metin düğümleriyle biçimli gösterilir; içindeki ham HTML metin olarak kalır, bağlantıları yalnızca `http`/`https` adreslerini, açan sayfaya erişim vermeden yeni sekmede açar.
- Yanıtlar `X-Content-Type-Options: nosniff`, `Cache-Control: no-store` ve sıkı bir Content-Security-Policy taşır (satır içi betik ve stil yok, çerçeve yok). Başka hiçbir sayfa Mehteran'ı çerçevede gösteremez.
- Bağlantısı olan bir yapay zekâ adımı onlardan yalnızca okur; çalıştırma, siz bu iş akışı için izin verdikten sonra başlar ([Yapay zekâ adımlarında bağlantılar ve beceriler](step-connections.md) bölümüne bakın).
- Bir kanca, siz komutunun tamamını görüp izin verdikten sonra çalışır; bir değişiklik yeni bir izin ister. Sizin haklarınızla ve korumalı alan olmadan çalışır ([Kancalar](hooks.md) sayfasına bakın).
- Bir `code.python` adımının Python kodu; internete, başka programlara ve dosyalarınıza ulaşamayan korumalı bir alanda çalışır ([Python kodu adımları](python-steps.md) bölümüne bakın).
- Bir `url` girdisi yalnızca herkese açık adresleri okur ([İş akışı dosyası başvurusu](workflow-file.md) sayfasına bakın): koruma çözülen her adresi ve her yönlendirmeyi denetler, vekil sunucu kullanmaz, süreyi ve boyutu sınırlar.
- Sonuçları klasöre kaydetme yalnızca kullanıcının yazıp onayladığı bir klasöre yazar; hiçbir zaman bir sistem klasörüne ya da Mehteran'ın klasörlerine yazmaz, var olan bir dosyanın üzerine yazmaz. Bir çalıştırmayı silmek yalnızca veri klasörünün içindeki klasörünü siler; bir süreç çalıştırmayı yürütürken asla silmez.
