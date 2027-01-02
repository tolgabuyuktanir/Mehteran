# İstek ve politika

Mehteran'da her iş, sınırlarını yanında taşır: buna **istek** denir. Bir isteğin bir modeli ya da yeteneği kullanıp kullanamayacağını tek bir işlev, **politika**, söyler. Bu sayfa ikisini anlatır.

**Mimarideki yeri:** İstek, Politika ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/request.py`, `mehteran/policy.py`.

## Bir istekte neler bulunur?

Sohbet turunun isteği siz mesajı gönderince oluşur. Çalıştırmanın bir adımı isteğini, çalıştırma başlarken saklanan ayarlardan alır. İstek sonra değişmez.

Bir adımda iki şey her denemede yeniden okunur: abonelik ayarınız ve adıma modeli elle verip vermediğiniz. Elle verdiyseniz işin başında biri vardır ve adım başında durulmayan iş sayılmaz.

| Alan | Anlamı | Değerleri |
|---|---|---|
| `actor_id` | İşin bu parçasını kim başlattı | `user` ya da Mehterbaşı'nın verdiği görevde `agent:<araç>` |
| `owner_id` | Kimin verisini ve izinlerini kullanıyor | her zaman `local` |
| `origin` | İşin tamamı nerede başladı | `chat`, `run`, `schedule`. Toplu çalıştırma `schedule` sayılır; `batch` değeri henüz kullanılmaz |
| `workspace_id` | Proje | proje dışında boş |
| `privacy` | Metin nereye gidebilir | boş: her model; `local`: yalnızca bu bilgisayardaki modeller |
| `access` | Model klasörde ne yapabilir | `chat` (klasör yok), `read`, `edit` |
| `allow_paid` | Adıyla seçtiğiniz ücretli parçalar | ad kümesi, başta boş |
| `subscriptions` | Başında kimsenin durmadığı iş abonelik kullanabilir mi | Kurulum → Sıra ve izinler bölümündeki ayarınız |
| `memory_scopes` | Bellekteki hangi bilgiler okunabilir | `personal`, `project` |
| `timeout` | Tek bir yürütmenin süre sınırı, saniye | günlerce bekleyebilen bir çalıştırmanın tamamı için değildir |

`origin` hiç değişmez: zamanlanmış bir çalıştırmanın içindeki görev de zamanlanmış sayılır. Böylece işi başkasına vermek, gözetimsiz işin kurallarını aşmanın yolu olmaz.

## Haklar yalnızca daralır

![Bir isteğin hakları kullanıcının mesajından göreve giderken yalnızca daralır](../../assets/figures/rights-tr.svg)
*Mehterbaşı bir göreve kendisinde olandan fazlasını veremez. Görev hiçbir zaman ücretli model kullanmaz.*

Takım görevi ve işi devralan model kendi isteğini kurmaz. İsteğini `narrow()` ile alır; bu işlev her alanı eskisiyle karşılaştırır:

| Alan | Ne olabilir? |
|---|---|
| `privacy` | daha sıkı: "her model" yerine "yalnızca bu bilgisayardaki modeller" |
| `access` | daha az: düzenlemeden okumaya, okumadan sohbete |
| `allow_paid`, `memory_scopes` | daha küçük bir küme |
| `timeout`, `subscriptions` | daha küçük bir değer |
| `owner_id`, `origin`, `workspace_id` | başka bir şey olamaz: aynı kalır |

Daha geniş bir değer hata verir. Yani takım kodundaki bir yanlışlık görevi durdurur, ona fazladan hak vermez.

## Politika neyi denetler?

`check(request, card)`, isteği modelin ya da yeteneğin [kartıyla](choosing-a-model.md#kartlar) karşılaştırır. Soruları şu sırayla sorar ve ilk "hayır" yanıt olur:

1. **Gizlilik.** Yalnızca bu bilgisayara izin var, ama kartta parçanın burada çalıştığı yazmıyor.
2. **Ücret.** Parça ücretli ya da ücretli olup olmadığı bilinmiyor ve siz onu adıyla seçmediniz.
3. **Başında kimsenin durmadığı iş.** Zamanlanmış ya da toplu bir iş abonelik kullanacak ve siz buna izin vermediniz ([Başında durulmayan çalıştırmaların kuralı](provider-terms.md)).
4. **Erişim.** Model, isteğin klasörde istediğini yapamıyor.
5. **Güven.** İş gözetimsiz ve parça hiç denenmedi.

Yanıt size yazılmış bir cümledir, örneğin "'Codex CLI (codex)' bu bilgisayarda çalışmıyor; bu sohbet yalnızca bu bilgisayardaki modelleri kabul eder." Hiçbir şey sessizce dışarıda bırakılmaz.

Ayar dosyasına kendi yazdığınız bir komut, ücret ve gözetimsiz iş sorularını geçer: hangi hesabı kullandığını yalnızca siz bilirsiniz.

## Ne zaman sorulur?

Politika iki kez sorulur:

- **İş kabul edilirken.** Yapılamayacak iş, hiçbir şey başlamadan reddedilir; sohbet ya da çalıştırma değişmez.
- **Çağrıdan hemen önce.** Bu arada bir ayar değişmiş, yerel bir sunucu buluta iletmeye başlamış ya da bir kart kapatılmış olabilir. Kart o anki duruma göre yeniden oluşturulur. Resim gibi bir yetenekte, işin başladığı kart da geçmelidir.

## Politika neyi yapmaz?

Modellere ve yeteneklere karar verir, tek tek dosyalara ve komutlara değil. Bu, korumaların işidir ve onlar çağrı sırasında karar verir:

- `folder_guard.py` modelin dosya araçlarını klasörün içinde tutar;
- `command_guard.py` her komuta karar verir ya da size sorar;
- işçi, aracı hesabınızı ücretlendirecek API anahtarları olmadan başlatır.

Bunları [Güvenlik tasarımı](security.md) anlatır.

## Ayrıca bakın

- [Model seçimi](choosing-a-model.md): kartlar ve sıra
- [Devir](handover.md): sonraki model nasıl aynı hakları ya da daha azını alır
- [Paralel çalışma](parallel-work.md): bir klasöre kim yazabilir
