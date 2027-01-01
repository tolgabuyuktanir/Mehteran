# Gizlilik ve güvenlik

- Arayüz yalnızca `127.0.0.1` üzerinde dinler. Her başlangıçta, her isteğin taşıması gereken yeni bir oturum anahtarı oluşur; böylece başka web siteleri ona komut gönderemez.
- Bir iş akışının model çağrısı boş bir geçici klasörde çalışır, araçtan kendi araçlarını kullanmamasını ister ve belge metnini veri olarak işaretlenmiş veri etiketleri arasında alır.
- Sohbette çalışma yeri seçtiğiniz düzeye bağlıdır. "Yalnızca sohbet" sohbetin boş klasöründe çalışır. "Bir klasörü okusun" ve "Bir klasörü düzenlesin" verdiğiniz klasörde, kendi araç yapılandırmanızla çalışır ([Sohbetler](../reference/chat.md)).
- Sohbette bir model yalnızca **Manuel**, **Düzenlemeleri kabul et** ve **Otomatik** modlarında komut çalıştırır. Komut, siz izin verene kadar bir kartta bekler; **Otomatik** modda komutlar kart göstermeden de çalışır. macOS'ta korumalı alan komutların ağa çıkmasını engeller ve yalnızca klasöre yazmalarına izin verir. Varsayılan olarak açıktır ([Sohbet](../use/chat.md#modelin-yapabilecekleri-mod)). Windows ve Linux'ta henüz korumalı alan yok.
- Kendi eklediğiniz bir ajan, sizin yetkilerinizle çalışan bir programdır. Yalnızca güvendiğiniz bir programı ekleyin ([Kendi ajanlarınız](../use/own-agents.md)).
- Bu bilgisayarın dışındaki bir model şunları alabilir: mesajınızı, sohbetin önceki mesajlarını, eklerin metnini, ortak bellekten ve proje belgelerinden bulunan parçaları ve bir klasör düzeyinde okuduğu dosyaları. Hiçbir şeyin bu bilgisayardan çıkmasını istemiyorsanız **Yalnızca bu bilgisayardaki modeller** seçeneğini açın.
- `url` girdisi yalnızca herkese açık adresleri okur. Bu bilgisayarın ve yerel ağın adresleri, yönlendirmeden sonra da reddedilir.
- Sonuçları bir klasöre kaydetmek hiçbir zaman bir sistem klasörüne ya da var olan bir dosyanın üzerine yazmaz. Bir çalıştırmayı silmek yalnızca onun klasörünü kaldırır.
- Sayfa sıkı bir Content-Security-Policy gönderir ve her sonucu metin düğümlerinden kurar; bir sonuç tarayıcınızda kod çalıştıramaz.
- Günlükler belirgin gizli bilgileri maskeler (`sk-…`, `Bearer …`, Google ve GitHub anahtarları).
