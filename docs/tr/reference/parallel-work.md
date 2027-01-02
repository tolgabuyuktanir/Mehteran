# Paralel çalışmanın iç yapısı

Bu sayfa, birden çok modelin ve sohbetin birbirinin değişikliklerini kaybetmeden nasıl çalıştığını anlatır: klasöre kim yazabilir, değişiklikler nasıl birleşir, geri alma ne kaydeder ve çağrılar bir aracı nasıl bekler. Bunun ekranda gördüğünüz yanı [Takım](team.md) ve [Dosya değişikliklerini geri alma](undo.md) sayfalarındadır. Arkasındaki karar [0006](https://github.com/tolgabuyuktanir/Mehteran/blob/main/docs/decisions/0006-parallel-changes.md) numaralı kayıttır.

Web sitesinin giriş sayfası bunun [bir kaydını oynatır](https://tolgabuyuktanir.github.io/Mehteran/tr/#parallel): aynı klasörde beş yazar ve yarıda durdurulan bir iş. Bir test, bu sayfada anlatılan koda ikisini de yeniden yaptırır ve sonucu karşılaştırır.

**Mimarideki yeri:** Orkestrasyon; klasör kopyaları, geri alma günlüğü ve çağrı yerleri ([parçalar](architecture.md#parçalar)).

| Parça | Kod |
|---|---|
| Sohbet için klasör ya da kopya, sayfadaki kuyruk | `mehteran/chat.py` (`_apart`, `_put_in`, `retry`), `mehteran/ui/chat.js` (`chatFolderTry`, `chatRetryWaits`) |
| Kopyalar, değişikliklerin birleşmesi | `mehteran/copies.py` |
| Geri alma günlüğü, klasör kilidi | `mehteran/checkpoints.py` |
| Sohbete öteki sohbetlerin neyi değiştirdiğini söyleme | `mehteran/chat.py` (`_others`, `_tell`, `_may_name`), `mehteran/checkpoints.py` (`others`), `mehteran/providers/folder_news.py` |
| Çağrı yerleri | `mehteran/chat.py` (`_task_place`), `mehteran/providers/__init__.py` (`slot`) |
| Mehterbaşı'nın model listesi | `mehteran/team.py` (`roster`), `mehteran/asks.py` |

## Kim yazabilir?

- **Birinci sohbet klasörün kendisinde çalışır. Aynı klasördeki ikinci sohbet bir kopyada çalışır.** Değişiklikleri, yanıtı bitince klasöre gelir. Bkz. [Aynı klasörde ikinci sohbet](#aynı-klasörde-ikinci-sohbet).
- **Bir sohbetin içinde Mehterbaşı doğrudan klasöre yazar.** Dosya değiştiren her görev bir kopyada çalışır. Böylece en çok 4 görev ve Mehterbaşı aynı anda yazabilir. Klasör kopya için çok büyükse (20.000'den çok dosya ya da 500 MB'tan büyük) ya da diskte yeterli boş yer yoksa aynı anda tek model, doğrudan klasörde dosya değiştirir.
- **Modellerin araçlarını bir kilit durdurmaz.** Mehteran, bir komut satırı aracını dosyayı kaydetmeden önce bekletemez. Bu yüzden aşağıdaki kurallar kimin neyi değiştirdiğini sonradan bulur ve dosyayı değiştirmeden hemen önce yeniden karşılaştırır.

## Aynı klasörde ikinci sohbet

![A sohbeti klasörde çalışır; sonra başlayan B bir kopyada çalışır ve değişiklikleri sonda klasörle birleşir](../../assets/figures/second-chat-tr.svg)
*Bir klasörde iki sohbet, zaman içinde.*

1. Mesaj gönderilince Mehteran, bu klasörde dosya değiştiren başka bir tur var mı diye bakar. Yoksa sohbet her zamanki gibi klasörde çalışır.
2. Varsa Mehteran bir kopya çıkarır, aracı orada başlatır ve bunu modele söyler. Sayfa yanıtın üstünde bir satır gösterir.
3. Araç, komutları, kancalarınız (hook) ve başka modellere verilen görevler kopyada çalışır.
4. Yanıt bitince değişiklikler, kendi geri alma kaydıyla tek seferde klasöre gelir. Bu, hata veren ya da durdurulan yanıt için de geçerlidir; klasörde çalışan sohbetin değişiklikleri de o durumda kalır.
5. Klasörde de değişmiş satırların değişikliği eklenmez. Yanıt dosyanın adını ve değişikliği gösterir, dosyanın kendi sürümünü de yanıtın altında saklar (50'den çok dosyayı tek arşiv olarak). Model bunu sonraki mesajla birlikte öğrenir; değişikliği yeniden yapmasını isteyebilirsiniz.

### Kopya nasıl hazırlanır?

| Konu | Nasıl? |
|---|---|
| Kopyanın yeri | Veri klasörünün yanında, yalnızca sizin hesabınıza açık `chat-copies-…`. Veri klasöründe değildir: orada anahtarlarınız durur, hiçbir komut orayı kullanamaz. Sistemin geçici klasöründe de değildir: korumalı alanlar her komutun oraya, öteki sohbetin kopyasına da yazmasına izin verir. |
| Aracın oturumu | Bir sohbetin kopyası hep aynı yoldadır, bu yüzden oturum kopyadan kopyaya sürer. Kopya ile klasör arasında geçince, konuşmanın tamamıyla yeni bir oturum başlar. |
| git | Kopyada `.git` yoktur. Kopyalanan klasörün yanındaki `.git` adlı boş dosya, git'in üst klasörlerde bir depo bulmasını önler. Modele, işin geri kalanını yapması ve commit'i öteki sohbet bitince isteyebileceğinizi söylemesi bildirilir. |
| Kurulu paketler | `node_modules` ve `.venv`, klasördekilere bağlantıdır. Korumalı alan kapalıyken `npm install` gibi bir komut onları klasörün kendisinde değiştirir. |
| Bağlantılar (link) | Klasördeki bir bağlantı kopyada yoktur; modelin oluşturduğu bağlantı da klasöre gelmez. |

### Mesaj ne zaman bekler?

Şu durumlarda sunucu 423 yanıtı verir. Sayfa mesajı kuyrukta tutar ve 3 saniyede bir yeniden dener:

- öteki sohbet bu klasörün içindeki ya da onu içeren bir klasörde çalışıyorsa: böyle klasörlerin geri alma günlüğü ve kilidi ayrıdır;
- mod "Manuel" ise: her değişikliğe klasörün kendisinde bakarsınız;
- klasör kopya için çok büyükse (20.000'den çok dosya ya da 500 MB'tan büyük), yeterli boş yer yoksa ya da kopyaların yeri başka hesaplara da açıksa;
- klasörde bir geri alma sürüyorsa.

Klasörde bir sohbet çalışırken, kopyada olsa bile, geri alma reddedilir.

### Mehteran bu sırada kapanırsa

İkinci sohbet yazarken Mehteran kapanır ya da çökerse sohbetin kopyası diskte kalır. Sonraki açılış değişiklikleri aynı kurallarla getirir (`chat.py` içindeki `_recover()`): sohbet, bunları adlarıyla ve geri alma düğmesiyle gösteren durdurulmuş bir yanıt alır.

Kopyanın yerini sohbetin klasöründeki `turns/<id>/copy.json` söyler. Kopya silinmeden önce bu dosya "iş klasöre geldi" diye değişir; yoksa yarısı silinmiş bir kopya, sohbet dosyaları silmiş gibi görünürdü. Yanıt kaydedilince dosya silinir.

Gelemeyen dosyalar da saklanamazsa, örneğin disk doluysa, kopya kalır ve sonraki açılış yeniden dener.

## Sohbetler birbirinden ne öğrenir?

Model, daha önce okuduğunu aklında tutar. Bu arada başka bir sohbet dosyayı değiştirirse bu bilgi eskir ve model fark etmeden eski bilgiyle çalışabilir. Bu yüzden Mehteran ona öteki sohbetlerin hangi dosyaları değiştirdiğini söyler. Sohbetler birbirine yazmaz: her not Mehteran'dan gelir ve geri alma günlüğüne dayanır.

### Sonraki mesajla

Klasörde çalışan bir model mesajı almadan önce Mehteran günlüğe bakar. Bu sohbetin yanıt aldığı son mesajdan sonra kapanan, başka sohbetlere ait kayıtları bulur. Geri alma ve yineleme de sayılır. Model `changed: src/app.py` gibi satırlardan oluşan bir liste alır ve bir dosyaya güvenmeden önce onu yeniden okuması istenir. Yanıt, araçları arasında **Öteki sohbetlerin değişiklikleri** yazısını gösterir.

- Liste bütün kayıtların birleşimidir: eski hâline dönmüş bir dosya listede yoktur.
- En çok 40 dosyanın adını verir, ötekilerin sayısını yazar.
- Bir sohbetin ilk mesajında not yoktur: model henüz bir şey okumamıştır.
- Klasörde başka bir sohbet hâlâ çalışıyorsa Mehteran önce klasöre bakar. Böylece o sohbetin o ana kadar kaydettikleri de listeye girer.
- Hata veren yanıt ve takım yanıtı, yanıt sayılmaz. Bu yüzden sonraki mesaj dosyaları yeniden söyler. Şüphede kalınan dosya iki kez söylenir, hiç atlanmaz.
- Liste yanıtla birlikte saklanır (`others`). Konuşmanın tamamıyla yeni bir oturum başlarsa liste yine oradadır.

![A sohbeti fiyatı okur, B değiştirir, Mehteran bunu A'ya sonraki araç çağrısında söyler ve A dosyayı yeniden okur](../../assets/figures/news-tr.svg)
*A sohbeti, bildiği bir dosyanın değiştiğini yanıtının ortasında öğrenir.*

### Yanıt yazılırken

İkinci sohbetin değişiklikleri klasöre gelince, klasörün kendisinde çalışan sohbet bunu bir sonraki araç çağrısının sonucuyla öğrenir:

| Model | Nasıl? |
|---|---|
| Claude Code | Bir `PostToolUse` kancası `folder_news.py` dosyasını çalıştırır. Bu program bekleyen notu `turns/<id>/news` klasöründen alır ve modele ek bağlam olarak verir. |
| Yerel modeller | Araçlarını Mehteran'ın kendisi çalıştırır ve notu çağrının sonucuna ekler. |
| Codex, Antigravity CLI, eklediğiniz ajanlar | Yanıt sırasında değil, sonraki mesajla öğrenir. |

Claude Code'da kanca her araç çağrısından sonra küçük bir program başlatır; başka sohbet yokken de. Birkaç araç çağrısı aynı anda bitse de her not bir kez verilir: notun dosyasını yeniden adlandıran süreç notu alır. Claude Code'un başlattığı bir yardımcı notu almaz.

Model başka araç çağırmazsa dosyaları sonraki mesaj söyler. Kopyada çalışan sohbet yanıtı sırasında not almaz, çünkü kopyası değişmez; dosyaların uyumunu sondaki birleştirme sağlar.

### Notta ne bulunmaz?

Notta öteki sohbetin başlığı, metni ve modeli ile dosyaların içeriği hiçbir zaman bulunmaz. Dosya adları veri etiketleri arasında ve satır sonu olmadan verilir; böylece bir ad, talimat gibi davranamaz.

Bilgisayarınızın dışındaki bir model şu durumlarda dosyaların adlarını değil, yalnızca sayısını alır ("and 2 more"):

- öteki sohbet yalnızca yerel modellere izin veriyorsa ya da o turda yerel bir model çalıştıysa;
- öteki sohbet silinmişse, çünkü ne olduğu artık bilinemez;
- adları bu konuşmada daha önce yerel bir model öğrendiyse ve şimdi dış model sürdürüyorsa.

Bağlantıları olan ya da dış modellere görev veren yerel bir model adları dışarı iletebilir. Bu yüzden, [bellekte](memory.md#her-çağrı-ne-alır) olduğu gibi, burada o da dış model sayılır.

### Neyi kapsamaz?


- sizin ya da başka bir programın yaptığı değişiklikler;
- ikinci sohbetin kopyası çıkarıldıktan sonra klasörde çalışan sohbetin kaydettikleri: ikinci sohbet bunları sonraki mesajıyla öğrenir;
- bu klasörün içindeki ya da onu içeren bir klasördeki sohbetler: onların günlüğü ayrıdır;
- Mehterbaşı'nın görevleri: sonuçları, dosyalarını Mehterbaşı'na zaten söyler.

## Sayfadaki kuyruk

Kuyruk sayfada tutulur, her sohbetin kuyruğu ayrıdır. Sayfa yenilenirse silinir.

1. 423 alan mesaj, **Yeniden dene** ya da **Düzenle** kuyruğa girer. Yeniden deneme bütün mesajların önüne geçer, çünkü onlardan önce söylenenle ilgilidir. Bir sohbette en çok bir yeniden deneme bekler; yenisi eskisinin yerini alır.
2. Kayıt, ancak sunucu onu aldıktan sonra kuyruktan çıkar. Sayfa kaydın sırasına değil kendisine bakar, çünkü bu arada önüne başka bir kayıt gelmiş olabilir.
3. Yeniden deneme `last` alanını taşır: sayfanın gösterdiği son mesajın kimliği. O sırada sohbetin son mesajı başkaysa (zamanlanmış mesaj, ikinci pencere) sunucu isteği reddeder ve hiçbir şeyi değiştirmez. Böylece eski bir düzenleme yeni bir metnin üzerine yazılmaz.
4. Kullanıcı yeniden dener ve sunucu bunu hemen alırsa, hâlâ bekleyen yeniden deneme silinir. Silinmeseydi yeni yanıtı atardı.

423 ve 409 dışındaki bir hata kaydı durdurur. Kuyruk o zaman nedeni ve bir **Yeniden dene** düğmesi gösterir.

## Kopyadaki değişiklikler nasıl gelir?

![Farklı satırlardaki değişiklikler birleşir; aynı satır değiştiyse klasör olduğu gibi kalır ve değişiklik yanıta gider](../../assets/figures/three-way-tr.svg)
*İki durum, örnek olarak bir fiyat listesiyle.*

`copies.py` bir görev ya da ikinci sohbet için klasörün iki kopyasını tutar: biri değişir, öteki ilk hâliyle kalır. İş bitince değişen her dosyaya bakar:

| Klasördeki dosya | Ne olur? |
|---|---|
| Kopyanın aldığı hâlde duruyor | Görevin dosyası onun yerine geçer |
| Başka satırları değişmiş | İki değişiklik satır satır birleşir |
| Aynı ya da komşu satırları değişmiş, metin değil ya da bir taraf silmiş | Hiçbir şey eklenmez; değişikliği Mehterbaşı, ikinci sohbette ise siz fark (diff) olarak alırsınız |

Her dosya önce geçici bir dosyaya yazılır, sonra yerine taşınır. Bundan hemen önce yeniden okunur; arada değiştiyse adım en çok üç kez yinelenir. Yeni dosya izinleri (`chmod`) de Windows dışında klasöre gelir.

Son bakış ile taşıma arasındaki çok kısa anda bir araç aynı dosyayı yine de kaydedebilir ve o kayıt kaybolur. Bunu ancak bütün araçların uyduğu bir kilit önleyebilirdi.

### Süreç ortada zorla kapatılırsa

![Zorla kapanan süreç dosyaların bir bölümünü yazmıştır; sonraki açılış planı okur ve kalanını yazar](../../assets/figures/crash-tr.svg)
*Plan ilk dosyadan önce yazılır; bu yüzden hangi anda durursa dursun tamamlanabilir.*

Bu durumda bazı dosyalar gelmiş, bazıları gelmemiş olur. Bu yüzden `land()` önce ne yapacağını yazar (`landing.json`; içerikler geri alma deposundadır). Mehteran'ın sonraki açılışı işi tamamlar: `checkpoints.py` içindeki `finish()`.

Kapanmadan sonra sizin değiştirdiğiniz dosya aynı biçimde birleşir ya da olduğu gibi kalır. Kaydı zaten kapanmış bir plan yeniden uygulanmaz: süreç son adımdan sonra kapanmıştır.

300 dosya ve rastgele anlarda 30 zorla kapatmayla yapılan denemede 30'u da klasörü yarım bıraktı, sonraki açılış 30'unu da tamamladı. Elektrik kesintisi denenmedi: dosyalar diske zorla yazdırılmaz.

## Geri alma günlüğü

`checkpoints.py` bir dizin (her dosya ve özeti) ile kayıtlardan oluşan bir günlük tutar. Bir kayıt, her dosyanın önceki ve sonraki hâlini taşır.

![Değişiklik gelirken her dosyanın en çok üç adımı olur; her adım onu yapan sohbete yazılır](../../assets/figures/three-steps-tr.svg)
*B sohbetinin değişiklikleri gelirken bir dosyanın adımları.*

### Kayıtlar

- `begin()` kayıt açar, `end()` kapatır. İkisi de klasöre bakar; son bakıştan beri değişenler, en son başlayan açık kayda yazılır.
- **Aynı anda birden çok kayıt açık olabilir.** Görevlerin değişiklikleri gelirken Mehterbaşı'nın kaydı açık kalır. Her bakışta, o ana kadarki değişiklikleri kapalı bir parça olur; parçanın `of` alanı açık kaydın kimliğidir. Böylece günlük her zaman değişikliklerin sırasındadır.
- **Kopyanın değişikliklerini `land()` getirir.** İlk bakıştan son bakışa kadar klasörün kilidini tutar. `copies.py` bir dosyayı yazmadan hemen önce orada ne bulduğunu ve ne yazdığını bildirir. Böylece her dosya için en çok üç adım oluşur, şu sırayla:

  1. son bakıştan bulunan hâle kadar: klasörde çalışan turun değişikliği;
  2. bulunan hâlden yazılan hâle kadar: gelen değişiklik;
  3. yazılan hâlden sonraki bakışa kadar: yine klasörde çalışan turun değişikliği.

  Bu sayede Mehterbaşı'nın aynı dosyaya aynı anda kaydettiği bir düzenleme göreve yazılmaz ve onunla birlikte geri alınmaz. Dosya izinleri (`chmod`) de Windows dışında aynı kurala uyar. Hiçbir şey yazmayan bir denemede okunan içerikler birleştirmenin sonunda silinir.
### Bir şey ters giderse

- **Yarıda hata veren birleştirme**, o ana kadar yazdıklarını kendi mesajı altında tutar.
- **Çökmeden sonra** kayıt açık kalmıştır. `begin()` kendi sürecinin açık kayıtlarını bilir; ötekiler biten bir süreçten kalmıştır ve o zamandan beri değişenlerle kapatılır. Burada üç adım bilinmez: her şey en son başlayan kayda yazılır.
- **Sınır**, bir klasörün son 50 turu ya da görevidir. Birinin parçaları tek sayılır ve birlikte kalır ya da birlikte gider. Böylece uzun bir tur başlangıcını kaybetmez.

### Geri alma neleri kapsar?

1. Mesajın kendisi ve aynı sohbetin sonraki mesajları.
2. Başka bir sohbetin, bu dosyalardan birini sonradan değiştiren mesajı. Bu mesaj bütünüyle geri alınır ve onun dosyaları da bu kurala girer.
3. Başka hiçbir şey. Kurulu paketler mesajları birbirine bağlamaz, çünkü geri konmazlar.

Her dosya, seçilen kayıtlardan ona ilk dokunanın öncesindeki hâline döner. Geri alma satırlara değil dosyalara bakar: bir dosyanın farklı satırlarını değiştiren iki sohbetten önceki geri alınırsa ikisi birlikte gider. Geri almadan önceki liste kaç mesajın etkileneceğini yazar. Ortak dosyası olmayan bir bağımlılığı göremez; örneğin bir sohbetin programı, ötekinin eklediği bir dosyayı kullanıyor olabilir.

### Kilitler

- Her klasörün, günlüğe yazan her şey için tek kilidi vardır. Kilit tutulurken sohbetlerin kilidi ya da bir model beklenmez; bu yüzden ikisi birbirini kilitleyemez.
- Kilitler sürecin belleğindedir. Aynı veri klasörünü kullanan iki Mehteran süreci birbirinden korunmaz.
- Başka bir klasörün içindeki klasörün günlüğü ve kilidi ayrıdır. Böyle bir klasörde başka bir sohbet çalışırken mesajın beklemesinin nedeni budur.

## Çağrı yerleri

![Eskiden iki Mehterbaşı birbirinin yerini sonsuza kadar bekleyebilirdi; şimdi görev, bekleyenlerin yanında yer alır](../../assets/figures/places-tr.svg)
*İki Mehterbaşı'nı da bekleten durum ve onu bitiren kural.*

Her aracın, bütün sohbetler ve çalıştırmalar için ortak bir eşzamanlı çağrı sınırı vardır (`concurrency`: Antigravity CLI ve yerel modellerde 1, ötekilerde 2; değiştirebilirsiniz).

Mehterbaşı, görevlerini beklerken bile yerini tutar. Bu sonsuza kadar kilitlenebilirdi: Claude Code'daki Mehterbaşı'nın Codex'e, Codex'teki Mehterbaşı'nın Claude Code'a ihtiyacı vardır ve ikisi de ötekinin beklediği yeri tutar. Bu kuraldan önce beklemeyi yalnızca görevin süre sınırı (15 dakika) bitiriyordu.

1. Mehterbaşı'nın kendi aracına verilen görevin, onun yanında kendi yeri vardır.
2. Başka bir araca verilen görev boş bir yer alır; boş yer yoksa bekler.
3. Bütün yerleri, bekleyen ya da çalışan görevi olan Mehterbaşılar tutuyorsa görev onların yanında bir yer alır. Bu yerlerin sayısı aracın sınırından bir eksiktir, ama en az birdir.

Görev başka görev veremez; bu yüzden yer tutarken başka bir görevi beklemez ve her yer yeniden boşalır. Bunun bedeli, bir aracın sınırından çok çağrısının açık olabilmesidir; ama aralarındaki Mehterbaşılar yalnızca bekler. Görevi olmayan Mehterbaşı sayılmaz: ya bitecektir ya da görev verecektir.

Kullanım sınırına ulaşmış bir araç, görev yer beklemeden hemen reddedilir. Görev izin varsa başka bir modele geçer ve o model kendi aracının yerini bekler ([Devir](handover.md#takımda)). Süresi içinde yer bulamayan görev "… başka çağrılarla meşgul" hatasıyla biter ve Mehterbaşı onsuz devam eder.

## Mehterbaşı hangi modelleri seçebilir?

- Listede kurulu, oturumu açık ve kullanım sınırına ulaşmamış her aracın modelleri bulunur; bir araç için en çok 6 model. Bunlar aracın kendi listesinden (Kurulum) ve Mehteran'ın listesinden gelir. Bir araç için seçtiğiniz varsayılan model (`providers.toml` içindeki `model`) her zaman ilk sıradadır.
- Aracın yalın adı (`codex`) ancak hiçbir modeli bilinmiyorsa listede durur. Eskiden modellerin yanında dururdu ve bir ölçümde Mehterbaşı, Antigravity CLI'a verdiği 17 görevin 15'inde onu seçti. O zaman hangi modelin çalıştığı söylenemiyordu.
- `opus` ve `sonnet`, Claude Code'da en yeni sürümün kısa adıdır. Claude Code her çağrının başında gerçek modeli bildirir. Mehteran bunu görevle birlikte saklar (`ran`) ve gösterir, örneğin `claude-opus-5-6`. Öteki araçlara Mehteran zaten tam model adını verir.

## Nasıl test edilir?

Bu testler sahte araçlar kullanır:

| Dosya | Ne dener? |
|---|---|
| `tests/test_mehteran_projects.py` (`CheckpointTests`) | Örtüşen kayıtlar, aynı dosyada iki taraf, yarıda hata veren birleştirme, çökme, başka biri yazarken 8 iş parçacığından 40 birleştirme |
| Aynı dosya (`ProjectChatTests`) | Kopyada ikinci sohbet, aynı satırlar, hata veren yanıt, yarıda hata veren birleştirme, mesajın ne zaman beklediği, yanıttan önce kapanan süreç, öteki sohbetlerle ilgili notlar |
| `tests/test_mehteran_copies.py` | Birleştirmenin beş ayrı anında kapanan süreç |
| `tests/test_mehteran_chat_providers.py` | Aynı anda gelen sekiz çağrıyla kanca |
| `tests/test_mehteran_asks.py` | Birbirinin aracına ihtiyaç duyan iki Mehterbaşı, çağrı yerleri, aynı anda yazan görevler |
| `tests/mehteran_projects_browser.py` | Yeniden deneme ve düzenlemeyle kuyruk, kopyadan gelen yanıt |

İki denemede macOS'ta gerçek Claude Code sohbetleri (Haiku) kullanıldı; komutlar korumalı alandaydı:

1. İki sohbet aynı dosyayı aynı anda değiştirdi. İki değişiklik de geldi.
2. Bir sohbet bir fiyatı okudu ve bekledi. Kanca ona başka bir sohbetin dosyayı değiştirdiğini söyledi. Sohbet dosyayı yeniden okudu ve yeni fiyatı kullandı.

Codex, Antigravity CLI, Windows ve Linux denenmedi.
