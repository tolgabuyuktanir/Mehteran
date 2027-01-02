# Bir çalıştırma nasıl işler

Çalıştırma, bir iş akışının adımlarını yürütür. Motor her adımın durumunu veritabanında saklar. Bu yüzden programı kapanan bir çalıştırma sürdürülebilir ve bir onay, hiçbir program açık değilken bekleyebilir.

**Mimarideki yeri:** Orkestrasyon ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/engine.py`, `mehteran/nodes.py`. **Kullanımı:** [İş akışı çalıştırma](../use/run-a-workflow.md).

![Adımlar öncekiler bitince başlar; kullanım sınırına gelen adım sıradaki modelle sürer, onay adımı insanı bekler](../../assets/figures/run-graph-tr.svg)
*Örnek: iki model aynı belgeyi aynı anda okur, sonra bir insan karar verir.*

## Bir adımın durumları

![Bir adımın durumları: bekliyor, çalışıyor, sınırı ya da insanı bekliyor ve bitiş yolları](../../assets/figures/step-states-tr.svg)
*Bir adımın durumları, API'deki adlarıyla. “İptal et” çizimde yoktur: çalışan ya da bekleyen adım o zaman `cancelled` olur.*

## Bir adım ne zaman başlar?

- Bir adım, önündeki bütün adımlar bitince başlar. Birbirine bağlı olmayan adımlar aynı anda çalışır; bir çalıştırmada en çok 4.
- Bir çalıştırmada aynı anda en çok 4 model çağrısı yapılır, döngü parçaları da buna dahildir. Her aracın, bütün çalıştırmalar için ayrıca kendi sınırı vardır ([Yapay zekâ araçları](providers.md)).
- Her adımın bir yeniden deneme sayısı ve deneme başına bir süre sınırı vardır. Süre sınırı ya da iptal, model çağrısını başlattığı araçla birlikte durdurur.

Model istemini boş bir geçici klasörde, stdin üzerinden, aracının [uyarlayıcısıyla](providers.md) ve hesabınızı ücretlendirecek API anahtarları olmadan alır. Bir çağrı bir denemedir; yeniden denemeleri motor sayar. Ayar dosyasında komutuyla verilen bir araç `mehteran.common.calls.call_command` ile çalışır.

## Çalıştırma neyi saklar?

Çalıştırma başlarken iş akışının dondurulmuş bir kopyasını, tam model adlarını (`claude/opus@high`) ve araçların ayarlarını saklar. Sürdürme ve yeniden deneme, şablonun şimdiki hâlini değil, bu kopyaları kullanır.

Bir çalıştırmayı aynı anda yalnızca bir program yürütür: çalıştırmanın klasöründeki kilit dosyasını o tutar.

## Kullanım sınırında

Kullanım sınırı adımı başarısız yapmaz. Mehteran sınırı uyarlayıcının bildiriminden, örneğin Claude Code'un `rate_limit_event` olayından, ya da aracın mesajından (`mehteran.common.calls.is_quota_message`) öğrenir.

1. Otomatik seçimli adım, sıradaki modelle sürer. Başka bir çalıştırmanın daha önce karşılaştığı sınır, çağrı yapılmadan bilinir.
2. Model sabitse ya da bütün modeller sınırdaysa adım bekler. "Kullanım sınırı bekleniyor" (`waiting_quota`) gösterir; olay günlüğü ne zamana kadar beklendiğini yazar.
3. Aracın söylediği zamanda, yoksa ayar dosyasındaki `quota_wait_minutes` (`[general]`, varsayılan 30) kadar sonra yeniden dener.
4. Bekleme toplamda `quota_max_hours` süresinden uzun sürecekse adım başarısız olur.

Bekleme başarısız bir deneme sayılmaz ve **İptal et** onu hemen bitirir. Sohbette kurallar başkadır: bkz. [Devir](handover.md).

## Koşullar

Bir `condition` adımı yalnızca seçtiği dalın çıkışını verir: `true` ya da `false`.

- Öteki çıkışa bağlı adımlar ve yalnızca onlara bağlı olan her şey atlanır.
- Birleştirme adımı (`text.merge`, `document.export`), bağlantılarından en az biri seçilen bir daldan geliyorsa çalışır. Atlanan dalın çıktısı orada boş metindir.
- Öteki adımlar ancak bütün bağlantıları seçilmiş dallardan geliyorsa çalışır.

Atlanan bir dal çalıştırmayı başarısız yapmaz. Başarısız bir adım yapar ve ardından gelen her şey atlanır.

## Döngüler

Bir `ai.map` adımı metni parçalara böler ve modele her parça için bir kez, paralel olarak sorar.

- Her yanıt, isteminin bellek dışındaki kısmının özetiyle (hash) saklanır. Yeniden deneme ya da sürdürme yalnızca yanıtı olmayan parçaları sorar.
- Süre sınırı her model çağrısına uygulanır. Yeniden denemeler adımın tamamına uygulanır ve biten parçalar aralarında korunur.
- Kullanım sınırı bildiren bir parça, başlamamış parçaları durdurur. Beklemeden sonra ya da sıradaki modelle yalnızca eksik parçalar sorulur.
- Parça başlıkları ("Bölüm 1") iş akışının `language` girdisi varsa onun, yoksa çalıştırmanın dilindedir.

## Denetle ve düzelt

Bir `ai.refine` adımında metni bir model yazar; ikincisi (`review_provider`) onu talimata, veriye ve `criteria` ölçütlerinize göre denetler.

1. İlk model yazar. Ölçütleri o da bilir.
2. İkinci model JSON biçiminde bir karar verir. Başka bir yanıt gelirse bir kez daha sorulur; ikincisi denemeyi başarısız yapar. Karar gelmeden hiçbir metin denetlenmiş sayılmaz.
3. Karar sorun bildirirse ilk model metni düzeltir ve denetim yeniden çalışır.
4. Bir denetim sorun bulmayınca ya da `max_checks` denetimden (2 ya da 3) sonra adım biter.

Adım 3 denetimle, yeniden denemeler ve yinelenen sorular dışında, en çok 6 model çağrısı yapar.

**Çıkan metin her zaman son denetimin okuduğu metindir.** Kimsenin denetlemediği bir düzeltme yapılmaz. Son denetimin hâlâ bulduğu sorunlar `issues` çıkışındadır ve çalıştırma sayfası onları bir uyarıyla gösterir; adımın kendisi başarılı olur. Sorun yoksa `{{nodes.<id>.issues}}` boştur; böylece `empty` işlecini kullanan bir koşul, kuşkulu bir metni bir kişiye gönderebilir.

Her yanıt saklanır: yeniden deneme biten son çağrıdan sürer ve bir kullanım sınırı yalnızca kendi modelini etkiler.

"Yalnızca bu bilgisayardaki modeller" seçimi ve zamanlanmış çalıştırmaların sınırları iki model için de geçerlidir. Yerel modellere açık bir bellek bilgisi bu bilgisayarın dışındaki ikinci modele gitmez; yerel modelin o bilgiyle yazdığı metin gider.

## Onay

Onay adımı, bir kişi onaylayana ya da reddedene kadar dalını durdurur. Bu sırada hiçbir programın açık kalması gerekmez. Yanıt sayfadan ya da komut satırından, yeniden başlatmadan sonra da verilebilir.

## Yarıda kalan çalıştırmalar

Programı kapanan, örneğin terminali kapatılan bir çalıştırma "yarıda kaldı" olarak görünür. **Devam ettir** biten adımları korur ve ötekileri çalıştırır.

`<veri>/configurations/engine.toml` içinde `resume_interrupted = true` varsa `mehter ui` bunu açılışta, çalışan ya da kullanım sınırını bekleyen çalıştırmalar için yapar. İptal edilen, başarısız olan, biten ya da başka bir programın yürüttüğü çalıştırmalar olduğu gibi kalır. Ayar başta kapalıdır.

Mehteran, ilk çalıştırmadan başlayarak kendisi kapanana kadar sistemden uyumamasını ister: macOS'ta `caffeinate`, Windows'ta yürütme durumu, Linux'ta `systemd-inhibit` ile. Böylece bir çalıştırma sınırın kalkmasını beklerken de bilgisayar uyanık kalır.

## Boş girdi

- Metni boş bir `document.export` adımı "kaydedilecek metin boş" diyerek başarısız olur ve dosya yazmaz.
- Veri alan, ama verisinin tamamı boş olan bir `ai.cli` adımı, model çağrılmadan başarısız olur. Veri; bir bağlantı, bir `{{nodes.*}}` başvurusu ya da bir dosya girdisidir.
- Hiç verisi olmayan adım yalnızca bir talimattır ("bir haiku yaz") ve yazıldığı gibi çalışır. Düzenleyici bunu bir uyarıyla bildirir.

## Hatalar ve mesajlar

Başarısız bir adımın `error` alanı aracın tam metnidir. `error_summary` onun, hata izi (traceback) satırları dışındaki son anlamlı satırıdır. Çalıştırma sayfası özeti gösterir, tam metni "Ayrıntılar" altında tutar.

Mehteran kendi mesajlarını anahtarı ve değerleriyle saklar ve okuyanın dilinde gösterir: arayüzün dili ya da komut satırında `--lang`. `GET /api/runs/<run>` içindeki bir olayın alanları:

| Alan | İçeriği |
|---|---|
| `time`, `node_id`, `kind` | Ne zaman, hangi adım, ne tür olay |
| `message`, `text` | İsteğin dilinde aynı metin |
| `key`, `params` | Saklanan mesaj. İç içe bir mesaj `{"$key": ..., "params": {...}}` biçimindedir. Aracın yazdığı metinde ve eski çalıştırmalarda ikisi de `null` olur |

Bir adımın ve çalıştırma listesindeki bir çalıştırmanın `error` alanı isteğin dilindedir; yanında aynı biçimde `error_key` ve `error_params` bulunur.

## Ayrıca bakın

- [Model seçimi](choosing-a-model.md): otomatik seçimin sırası
- [İş akışı dosyası başvurusu](workflow-file.md): her adımın alanları
- [Zamanlama](schedules.md): kendiliğinden başlayan çalıştırmalar
