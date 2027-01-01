# Mimari

Mehteran bir isteği nasıl yürütür ve hangi kural nerededir. Arkasındaki karar: [0003](https://github.com/tolgabuyuktanir/Mehteran/blob/main/docs/decisions/0003-orchestrator-architecture.md).

Bir istek bu katmanlardan aşağı iner. Her katman tek bir soruyu yanıtlar ve kodu tek bir yerdedir.

![İstek; orkestrasyon, çözümleyici, politika ve uyarlayıcıdan geçip sonuca iner; çözümleyici ve politika dışarıda bıraktıklarının nedenini söyler](../../assets/figures/request-path-tr.svg)
*Bir isteğin yolu. Her kutuda kodunun bulunduğu dosya yazar.*

## Parçalar

- **İstek** (`request.py`). Sınırları değişmez: gizlilik, klasör erişimi, ücretli parçalar, süre. Başkasına verilen iş, örneğin bir takım görevi, isteğini `narrow()` ile alır; bu yalnızca hak azaltabilir.
- **Kartlar** (`cards.py`, `agents.py`). Bir ajan, model ya da yetenek tek bir kartla anlatılır: nerede çalışır, ücreti nedir, denendi mi. Bilinmeyen değer en dar biçimde yorumlanır.
- **Çözümleyici** (`resolver.py`). Kullanılabilecek parçaları kullanıcının sırasıyla, ötekileri nedenleriyle verir. Puanlama yapmaz ve model çağırmaz.
- **Politika** (`policy.py`). Gizlilik, ücret, güven ve erişime tek işlev, `check()`, karar verir. İş kabul edilirken ve yürütmeden hemen önce olmak üzere iki kez sorulur.
- **Uyarlayıcılar** (`providers/`). Her komut satırı aracının bir uyarlayıcısı vardır: nasıl başlatılır, çıktısı nasıl okunur, ne yapabilir. `providers/acp.py` Agent Client Protocol konuşur.
- **Korumalar**. `providers/folder_guard.py` dosya araçlarını klasörün içinde tutar. `providers/command_guard.py` komutlara karar verir ya da kullanıcıya sorar. Aracın kendi korumalı alanı, izin verilen bir komutun yapabileceklerini sınırlar.
- **İşçi** (`worker.py`). Her model çağrısı ayrı bir süreçtir; böylece durdurulabilir. Çıktısı, sayfanın çalışma sırasında okuduğu dosyalara yazılır.

## Baştan sona bir mesaj

![Sayfa, sunucu, işçi, araç ve araç sunucusu ayrı süreçlerdir; veri klasöründeki dosyalarda buluşurlar](../../assets/figures/processes-tr.svg)
*Süreçler ve aralarındaki dosyalar. Mavi noktalar istemin gidişini, yeşiller yanıtın dönüşünü gösterir.*

Dosya değiştirebilen bir sohbet mesajı şu yoldan geçer:

1. **Sayfa mesajı gönderir** (`POST /api/chat/<id>/messages`). Sunucu oturum anahtarını, modeli ve sohbetin haklarını denetler. Bu modele gidemeyecek bir mesaj burada reddedilir ve sohbet değişmez.
2. **Sunucu mesajı saklar** (`messages.jsonl`) ve tur için bir iş parçacığı başlatır. Bir sohbette aynı anda bir tur, sunucuda en çok üç tur olur.
3. **Geri alma için klasörün hâlini saklar** ya da orada başka bir sohbet çalışıyorsa bir kopya çıkarır ([Paralel çalışmanın iç yapısı](parallel-work.md)).
4. **İstemi kurar**: bellekteki bilgiler, aracın kendi oturumunun görmediği önceki mesajlar ve yeni mesaj. Dosyalardan ve önceki yanıtlardan gelenler veri etiketlerinin arasında durur; böylece model onları talimat sanmaz.
5. **Yer bekler.** Her aracın aynı anda yapabileceği çağrı sayısı sınırlıdır. Sonra `policy.check()` yeniden sorulur, çünkü bu arada bir ayar değişmiş olabilir.
6. **Bir işçi başlatır**: `python -m mehteran.worker <job.json>`, kendi süreç grubunda. Siz izin vermediyseniz ortam değişkenlerinde hesabınızı ücretlendirecek bir API anahtarı bulunmaz.
7. **İşçi, aracı uyarlayıcıyla başlatır** ve istemi stdin üzerinden verir. Gelen metni `stream.txt` dosyasına, aracın adımlarını `result.json` dosyasına yazar.
8. **Sayfa 150 ms'de bir yenilik sorar** ve elinde kaç bayt olduğunu söyler. Böylece yalnızca yeni kısmı alır; yeniden yüklenen sayfa metni baştan alır.
9. **Kuralların karar vermediği bir komut yanıt bekler** ([Güvenlik tasarımı](security.md)). Soru ve yanıt, turun klasöründe küçük dosyalardır.
10. **Önce araç, sonra işçi biter.** Sunucu klasörü 3. adımdaki hâliyle karşılaştırır, geri alma kaydını kapatır ve yanıtı dosya listesiyle birlikte `messages.jsonl` dosyasına ekler.

"Durdur" bütün süreç grubunu bitirir: işçiyi, aracı ve aracın o grupta başlattıklarını. O ana kadar yazılanlar durdurulmuş bir yanıt olarak kalır.

### Süreçler nasıl konuşur?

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

## Bir isteğin hakları

![Bir isteğin hakları kullanıcının mesajından göreve giderken yalnızca daralır](../../assets/figures/rights-tr.svg)
*Mehterbaşı bir göreve kendisinde olandan fazlasını veremez. Görev hiçbir zaman ücretli model kullanmaz.*

İstek (`request.py`) sınırlarını yanında taşır ve ondan sonraki kod yalnızca isteği okur. Bir hakkın aranabileceği ikinci bir yer yoktur. `narrow()`, işin bir parçası için istek üretir ve her alanı eskisiyle karşılaştırır:

| Alan | Ne olabilir? |
|---|---|
| `privacy` | daha sıkı: "her model" yerine "yalnızca bu bilgisayardaki modeller" |
| `access` | daha az: düzenlemeden okumaya, okumadan sohbete |
| `allow_paid`, `memory_scopes` | daha küçük bir küme |
| `timeout`, `subscriptions` | daha küçük bir değer |
| `owner_id`, `origin`, `workspace_id` | başka bir şey olamaz: aynı kalır |

Daha geniş bir değer hata verir. Yani takım kodundaki bir yanlışlık görevi durdurur, ona fazladan hak vermez.

Ardından `policy.check()` isteği modelin ya da yeteneğin kartıyla şu sırayla karşılaştırır: gizlilik, ücret, başında kimse yokken çalışma, erişim, güven. İlk "hayır", kullanıcıya bir cümle olarak gösterilen yanıttır. Bu iki kez sorulur: iş kabul edilirken ve çalışmadan hemen önce. İkincisinde kart yeniden okunur.

## İki çalışma biçimi

- **Sohbet turu** (`chat.py`): bir model araçlarıyla yanıt verir. **Takım** açıkken öteki modellere `give_tasks` ile görev verir (`asks.py`); dosya değiştiren görevler kopyalarda çalışır (`copies.py`). Değişikliklerin ve çağrıların birbirine nasıl karışmadığı: [Paralel çalışmanın iç yapısı](parallel-work.md).
- **Çalıştırma** (`engine.py`, `nodes.py`): bir iş akışının adımları. Veritabanında saklanır; böylece yeniden başlatmadan sonra sürer.

## Değişiklik kuralları

- Beş ortak modülde (`request.py`, `policy.py`, `cards.py`, `resolver.py`, `artifacts.py`) ürün adı geçmez. Bir araca özgü olan, onun uyarlayıcısına yazılır.
- Gizlilik ya da ücret kuralı yalnızca `policy.py` içine yazılır.
- Yalnızca Python standart kütüphanesi kullanılır; sunucu yalnızca `127.0.0.1` dinler.
- Kullanıcının onayı tek yerde sorulur: yeni parçanın Kurulum'daki denemesinde ya da sohbetteki komut kartında.

## Bitmemiş olanlar

- İsteğin `memory_scopes` alanı saklanıyor ama henüz kullanılmıyor: daraltmak bir şeyi engellemez.
- Üretilen dosyanın gizliliği saklanıyor, ama sonraki bir mesaj bulut modeline giderken denetlenmiyor.
- Mehterbaşı görev verirken modelin neyi okuyabildiği (`reads`) denetlenmiyor.
