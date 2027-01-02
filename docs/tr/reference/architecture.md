# Mimari

Mehteran, tek bir bilgisayarda birkaç yapay zekâ aracını birlikte çalıştırır: Claude Code, Codex, Antigravity CLI, yerel modeller ve sizin eklediğiniz ajanlar. Her araç kendi bildiği gibi çalışır. Hangisinin bir işi yapabileceğine Mehteran karar verir, onu başlatır, izler ve sonucu saklar. Yanıtı kendisi yazmaz.

Sohbet, proje, iş akışı ve zamanlama, iş istemenin dört yoludur. Hepsi bir **isteğe** dönüşür ve her istek aynı yoldan iner. Bu yüzden gizlilik ya da ücretle ilgili bir kural bir kez yazılır ve her yerde geçerli olur. [Yuvalardan](choosing-a-model.md#kartlar), yani bir parçayı bağlama yollarından birine uyan yeni bir yapay zekâ da onu kullanabilecek her yerde çalışır. Arkasındaki kararlar [0003](https://github.com/tolgabuyuktanir/Mehteran/blob/main/docs/decisions/0003-orchestrator-architecture.md) ve [0005](https://github.com/tolgabuyuktanir/Mehteran/blob/main/docs/decisions/0005-product-direction.md) numaralı kayıtlardır.

![İstek; orkestrasyon, çözümleyici, politika, uyarlayıcı ve işçiden geçip sonuca iner; çözümleyici ve politika dışarıda bıraktıklarının nedenini söyler](../../assets/figures/request-path-tr.svg)
*Bir isteğin yolu. Her kutuda kodunun bulunduğu dosya yazar.*

## Parçalar

Her parça tek bir soruyu yanıtlar ve kodu tek bir yerdedir.

| Parça | Sorusu | Kod | Ayrıntısı |
|---|---|---|---|
| **İstek** | Bunu kim, kimin adına başlattı ve en çok neyi kullanabilir? | `request.py` | [İstek ve politika](requests-and-policy.md) |
| **Orkestrasyon** | Ne yapılacak, hangi sırayla? | `chat.py`, `engine.py`, `asks.py` | [Bir çalıştırma nasıl işler](how-a-run-works.md), [Paralel çalışma](parallel-work.md), [Devir](handover.md), [Takım](team.md) |
| **Çözümleyici** | Bunu hangi modeller yapabilir, kullanıcının sırasıyla? | `resolver.py`, `cards.py`, `agents.py` | [Model seçimi](choosing-a-model.md) |
| **Politika** | Bu istek bu modeli şu anda kullanabilir mi? | `policy.py` | [İstek ve politika](requests-and-policy.md) |
| **Uyarlayıcı** | Bu araç nasıl başlatılır, çıktısı nasıl okunur? | `providers/`, `sockets.py`, `connections.py` | [Yapay zekâ araçları](providers.md), [Bağlantılar](connections.md) |
| **Korumalar** | Model bu dosyaya dokunabilir mi, bu komutu çalıştırabilir mi? | `providers/folder_guard.py`, `providers/command_guard.py` | [Güvenlik tasarımı](security.md) |
| **İşçi** | Tek bir model çağrısı nasıl yürütülür, izlenir ve durdurulur? | `worker.py` | [Süreçler nasıl konuşur?](#süreçler-nasıl-konuşur) |
| **Sonuç** | Ne çıktı ve nereden geldi? | `toolstream.py`, `artifacts.py` | [Sonuçları okuma](reading-results.md), [Geri alma](undo.md) |

İki şey bu yolun yanında durur ve bütün parçalar onları kullanır: her çağrının, modelinin bilebileceği kadarını aldığı [bellek](memory.md) ve durumu saklayan [veri klasörü](data.md).

## İki çalışma biçimi

Orkestrasyonun iki biçimi vardır. Altlarındaki her şey ortaktır.

| | Sohbet turu | Çalıştırma |
|---|---|---|
| **Neyle başlar?** | Mesajınızla ya da zamanlanmış bir mesajla | Çalıştırma formu, toplu çalıştırma, zamanlama ya da komut satırıyla |
| **Kim yönetir?** | Araçlarıyla tek bir model. **Takım** açıkken öteki modellere görev verir | İş akışı: adımları ve bağlantıları |
| **Sıra** | Sonra ne yapılacağına model karar verir | Başlamadan bellidir; birbirine bağlı olmayan adımlar aynı anda çalışır |
| **Durum** | Sohbetin klasöründeki metin dosyaları | Veritabanı, her adım için bir satır |
| **Yeniden başlatınca** | Mesaj yanıtsız kalır ve **Yeniden dene** düğmesini bekler | **Devam ettir** eksik adımlarla sürdürür |
| **Kod** | `chat.py`, `asks.py`, `copies.py` | `engine.py`, `nodes.py` |

## Baştan sona bir mesaj

![Sayfa, sunucu, işçi, araç ve araç sunucusu ayrı süreçlerdir; veri klasöründeki dosyalarda buluşurlar](../../assets/figures/processes-tr.svg)
*Süreçler ve aralarındaki dosyalar. Mavi noktalar istemin gidişini, yeşiller yanıtın dönüşünü gösterir.*

Dosya değiştirebilen bir sohbet mesajı şu yoldan geçer. Ayraç içindeki sözcükler yukarıdaki tablonun parçalarıdır.

### Model başlamadan önce

1. **Sayfa mesajı gönderir** (`POST /api/chat/<id>/messages`). Sunucu oturum anahtarını, modeli ve sohbetin haklarını denetler (İstek, Çözümleyici, Politika). Bu modele gidemeyecek bir mesaj burada reddedilir ve sohbet değişmez.
2. **Sunucu mesajı saklar** (`messages.jsonl`) ve tur için bir iş parçacığı başlatır (Orkestrasyon). Bir sohbette aynı anda bir tur, sunucuda en çok üç tur olur.
3. **Geri alma için klasörün hâlini saklar** ya da orada başka bir sohbet çalışıyorsa bir kopya çıkarır ([Paralel çalışmanın iç yapısı](parallel-work.md)).
4. **İstemi kurar**: bellekteki bilgiler, aracın kendi oturumunun görmediği önceki mesajlar ve yeni mesaj. Dosyalardan ve önceki yanıtlardan gelenler veri etiketlerinin arasında durur; böylece model onları talimat sanmaz.
5. **Yer bekler.** Her aracın aynı anda yapabileceği çağrı sayısı sınırlıdır. Sonra `policy.check()` yeniden sorulur, çünkü bu arada bir ayar değişmiş olabilir (Politika).

### Model çalışırken

6. **Bir işçi başlatır**: `python -m mehteran.worker <job.json>`, kendi süreç grubunda (İşçi). Siz izin vermediyseniz ortam değişkenlerinde hesabınızı ücretlendirecek bir API anahtarı bulunmaz.
7. **İşçi, aracı uyarlayıcıyla başlatır** ve istemi stdin üzerinden verir (Uyarlayıcı). Gelen metni `stream.txt` dosyasına, aracın adımlarını `result.json` dosyasına yazar.
8. **Sayfa 150 ms'de bir yenilik sorar** ve elinde kaç bayt olduğunu söyler. Böylece yalnızca yeni kısmı alır; yeniden yüklenen sayfa metni baştan alır.
9. **Kuralların karar vermediği bir komut yanıt bekler** (Korumalar, bkz. [Güvenlik tasarımı](security.md)). Soru ve yanıt, turun klasöründe küçük dosyalardır.

### Sonunda

10. **Önce araç, sonra işçi biter.** Sunucu klasörü 3. adımdaki hâliyle karşılaştırır, geri alma kaydını kapatır ve yanıtı dosya listesiyle birlikte `messages.jsonl` dosyasına ekler (Sonuç).

"Durdur" bütün süreç grubunu bitirir: işçiyi, aracı ve aracın o grupta başlattıklarını. O ana kadar yazılanlar durdurulmuş bir yanıt olarak kalır.

## Süreçler nasıl konuşur?

| Kimden, kime | Nasıl | Neden |
|---|---|---|
| Sayfa, sunucu | `127.0.0.1` üzerinde HTTP, oturum anahtarıyla | Başka bir web sitesi istek gönderemez |
| Sunucu, işçi | Turun ya da adımın klasöründeki dosyalar | Biri kapanınca bir şey kaybolmaz; bir insan da okuyabilir |
| İşçi, araç | stdin ve stdout; varsa aracın kendi JSON biçimiyle | Resmî program, değiştirilmeden |
| Araç, Mehteran'ın araçları | Aracın başlattığı, stdio üzerinden MCP (`tool_server.py`) | Başka bir programın kullanabileceği port ya da anahtar yok |
| Araç sunucusu, sunucu | Turun klasöründe `<n>.request.json` ve `<n>.reply.json` | Görevin sınırları modelin sürecinde değil, sunucuda denetlenir |
| İşçi, yerel model | Bu bilgisayarda HTTP, örneğin Ollama'ya | Bu çağrı da işçidedir; "Durdur" aynı biçimde çalışır |

Başka bir sürecin okuduğu dosya önce geçici bir adla yazılır, sonra yerine taşınır. Bu yüzden okuyan yarım dosya görmez. `stream.txt` gibi yalnızca uzayan metinler son konumdan okunur.

## Durum nerede saklanır?

Her durum türünün tek bir yeri vardır. Projelerinizin dosyaları dışında hepsi [veri klasöründedir](data.md).

| Durum | Yeri | Kim yazar | Çökmeden sonra |
|---|---|---|---|
| Sohbetin mesajları | `conversations/<id>/messages.jsonl` | Sunucu; satır ekler. Yeniden deneme dosyayı geçici bir dosya üzerinden baştan yazar | Tamamlanmış bütün mesajlar durur |
| Yazılmakta olan yanıt | `conversations/<id>/turns/<n>/` | İşçi | Yeniden okunmaz. Tek istisna kopyada çalışan turdur: `copy.json` ve o ana kadar yazılan metin durdurulmuş bir yanıta dönüşür |
| Çalıştırmalar ve adımlar | `databases/mehteran.sqlite3` (WAL) | Sunucu | Son saklanan durum; "Devam ettir" oradan sürdürür |
| Adımların çıktıları | `executions/<run>/nodes/<adım>/` | Motor ve işçi | Biten adımlar korunur |
| Çalıştırmayı kimin yürüttüğü | `executions/<run>/.lock` | İşletim sistemi | Kilit süreciyle birlikte kalkar |
| Geri alma | `checkpoints/<klasör>/` | Sunucu, klasörün kilidi altında | Açık kalan kayıt sonraki kullanımda kapanır |
| İkinci sohbetin kopyası | Veri klasörünün yanındaki `chat-copies-…` | Araç | Değişiklikleri sonraki açılışta gelir |
| Bellekteki bilgiler | `configurations/memory.json` | Sunucu | Eski ya da yeni liste; hiçbir zaman yarısı değil |

Veritabanında yalnızca bir çalıştırmanın sürmesi için gerekenler vardır. Sohbetler düz metin dosyalarıdır: Mehteran olmadan da okuyabilir, kopyalayabilir ve içlerinde arama yapabilirsiniz.

## Bir şey erken biterse

| Ne biter? | Ne görürsünüz? | Ne sürer? |
|---|---|---|
| Sayfa | Hiçbir şey kaybolmaz | Yanıt ve çalıştırmalar sunucuda sürer; sayfanın kuyruğunda bekleyen mesajlar gider |
| Araç, hatayla | Yanıt ya da adım, aracın metniyle başarısız olur | Adım, `retries` değeri kadar yeniden denenir |
| Araç, kullanım sınırında | `auto` ile sohbette de adımda da sıradaki model sürdürür ([Devir](handover.md)) | Adıyla seçilen modelde yanıt biter ve sınırın ne zaman kalkacağını söyler; adım bekler |
| İşçi | Yanıt ya da adım, çıkış koduyla başarısız olur | Araçtaki gibi |
| Sunucu, yanıt yazılırken | Açılıştan sonra mesajın yanıtı yoktur | macOS ve Linux'ta işçi bunu bir saniye içinde görür ve aracı bitirir; Windows'ta bunu bir iş nesnesi yapar. **Yeniden dene** mesajı yanıtlatır. Klasördeki değişiklikler kalır |
| Sunucu, ikinci sohbet kopyada çalışırken | Kopyadaki değişiklikleri gösteren durdurulmuş bir yanıt | Değişiklikler her zamanki kurallarla ve geri almasıyla klasöre gelir |
| Sunucu, değişiklikler gelirken | Sonraki açılışa kadar dosyaların bir bölümü değişmiştir | `landing.json` planı tamamlanır |
| Sunucu, çalıştırma sırasında | Çalıştırma "yarıda kaldı" olur | "Devam ettir" biten adımları korur; `resume_interrupted = true` bunu her açılışta yapar |

Bu tablonun arkasında iki kural vardır: kimsenin okumayacağı bir model çağrısı sürüp sınırınızı tüketmemeli, bitmiş bir iş ikinci kez ödenmemelidir.

## Değişiklik kuralları

- Beş ortak modülde (`request.py`, `policy.py`, `cards.py`, `resolver.py`, `artifacts.py`) ürün adı geçmez. Bir araca özgü olan, onun uyarlayıcısına yazılır.
- Gizlilik ya da ücret kuralı yalnızca `policy.py` içine yazılır.
- Yalnızca Python standart kütüphanesi kullanılır; sunucu yalnızca `127.0.0.1` dinler.
- Kullanıcının onayı tek yerde sorulur: yeni parçanın Kurulum'daki denemesinde ya da sohbetteki komut kartında.

## Bitmemiş olanlar

- İsteğin `memory_scopes` alanı saklanıyor ama henüz kullanılmıyor: daraltmak bir şeyi engellemez.
- Üretilen dosyanın gizliliği saklanıyor, ama sonraki bir mesaj bulut modeline giderken denetlenmiyor.
- Mehterbaşı görev verirken modelin neyi okuyabildiği (`reads`) denetlenmiyor.
