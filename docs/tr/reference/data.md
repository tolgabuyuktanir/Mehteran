# Veri klasörü

Mehteran bütün durumunu bu bilgisayarda, kod klasörünün dışındaki tek bir klasörde tutar. Bu sayfa oradaki her klasör ve dosya için ne tuttuğunu ve kimin yazdığını söyler.

**Mimarideki yeri:** bir parça değil, bütün parçaların durumunu tuttuğu yer ([durum nerede saklanır](architecture.md#durum-nerede-saklanır)). **Kod:** `mehteran/paths.py`, `mehteran/settings.py`. **Kullanımı:** [Verileriniz nerede](../help/your-data.md).

## Nerede?

| Sistem | Klasör |
|---|---|
| macOS | `~/Library/Application Support/Mehteran` |
| Windows | `%LOCALAPPDATA%\Mehteran` |
| Linux | `$XDG_DATA_HOME/mehteran`, yoksa `~/.local/share/mehteran` |

`MEHTERAN_HOME` ortam değişkeni bu klasörün yerine geçer. Mehteran klasörü ilk açılışta oluşturur. Belgelerde adı `<veri>` olarak geçer.

Mehteran hesabı ve sunucusu yoktur; bu yüzden buradan öyle bir yere hiçbir şey kopyalanmaz. Bir model yalnızca isteğin ona verdiğini alır.

## İş akışları ve çalıştırmalar

| Yol | Ne tutar? | Kim yazar? |
|---|---|---|
| `templates/<id>.yaml` | Kendi iş akışlarınız | Düzenleyici, içe aktarma, **Anlat, oluşturayım** |
| `workflows/used-builtins/<id>.yaml` | Çalıştırdığınız her hazır iş akışının bir kopyası; sonraki bir sürümde bulunmasa da sizde kalır | Çalıştırmanın ve Mehteran'ın başlaması |
| `executions/<çalıştırma>/` | Her çalıştırma için bir klasör ([aşağıda](#bir-çalıştırmanın-klasörü)) | Motor ve işçiler |
| `executions/.uploads/` | Sayfada seçtiğiniz dosyalar; bir çalıştırma ya da mesaj alana kadar | Sunucu |
| `databases/mehteran.sqlite3` | Her çalıştırmanın ve adımın durumu, model çağrılarının sayısı (SQLite, WAL kipi) | Sunucu |
| `databases/.purge.lock` | Çalıştırma silmenin kilidi | Sunucu |
| `evals/report-<zaman>.json` | Değerlendirme setinin raporları | `mehter eval` |

### Bir çalıştırmanın klasörü

| Yol | Ne tutar? | Kim yazar? |
|---|---|---|
| `workflow.yaml` | İş akışının başlangıçtaki hâli. Sonraki değişiklikler ona dokunmaz | Motor |
| `inputs/<id>/` | Verdiğiniz dosyalar. Birden çok dosya alan bir girdide her dosya `inputs/<id>/<n>/` içindedir | Motor |
| `nodes/<adım>/` | Bir adımın çıktıları, her model çağrısının istemi ve canlı günlük `log.txt` | Motor ve işçi |
| `nodes/<adım>/parts/` | Döngüde her parçanın istemi ve yanıtı | Motor ve işçi |
| `edited/` | Sonuçların düzenlediğiniz sürümleri ve dışa aktarımları. Yalnızca bir sonucu düzenlerseniz | Sunucu |
| `.lock` | Çalıştırmayı şu anda kimin yürüttüğü | Yürüten süreç |

## Sohbetler ve projeler

| Yol | Ne tutar? | Kim yazar? |
|---|---|---|
| `conversations/<id>/` | Her sohbet için bir klasör ([aşağıda](#bir-sohbetin-klasörü)) | Sunucu ve işçiler |
| `checkpoints/<klasör>/` | Bir sohbetin değiştirebileceği klasörün saklanan hâlleri ([Dosya değişikliklerini geri alma](undo.md)) | Sunucu |
| `copies/` | Takım görevlerinin dosya değiştirdiği klasör kopyaları. Görevden sonra ve açılışta silinir | Sunucu ve araçlar |
| `databases/documents/<proje>.sqlite3` | Bir projenin belgelerinin dizini, metinlerinin bir kopyasıyla | Belge araması |
| `databases/code/<proje>/` | Bir projenin kodunun haritası | Kod haritası |

Bir projenin dosyaları burada değil, projenin kendi klasöründedir. Aynı klasördeki ikinci sohbet `chat-copies-…` içinde çalışır; bu klasör veri klasörünün yanında durur.

### Bir sohbetin klasörü

| Yol | Ne tutar? | Kim yazar? |
|---|---|---|
| `conversation.json` | Başlık, model, haklar ve araçların oturumları | Sunucu |
| `messages.jsonl` | Mesajlar, her satırda bir tane | Sunucu |
| `files/<mesaj>/` | Ekler ve bir yanıtın kodunun ürettiği dosyalar | Sunucu |
| `turns/<mesaj>/` | Her yanıtın istemi, metni ve canlı günlüğü | Sunucu ve işçi |
| `work/<araç>/` | Bir aracın boş çalışma klasörü | Sunucu |

## Ayarlar: `configurations/`

| Dosya | Ne tutar? | Kim yazar? |
|---|---|---|
| `providers.toml` | Kurulum'un ilk sorusundaki hesap, model sırası, aynı anda çağrı sayısı, API anahtarı izni, izlenmeyen çalıştırmaların izni, Ollama ayarları. Gizli bilgi yok | Kurulum |
| `models.json` | Araçlardan okunan model listeleri | Kurulum |
| `quota.json` | Bir model denemesinin karşılaştığı son kullanım sınırı | Kurulum |
| `usage.json` | Claude Code'un sınırları hakkında son bildirdiği | Kullanım göstergesi |
| `library.json` | Favori iş akışlarınız ve karşılamayı kapatıp kapatmadığınız | Kütüphane |
| `output_folders.json` | Sonuçlar için onayladığınız klasörler | Çalıştırma formu |
| `schedules.json` | Zamanlamalar ve zamanlanmış mesajlar | Çalıştırma formu, sohbet, zamanlayıcı |
| `memory.json` | Belleğin bilgileri | Sohbet ve bellek penceresi |
| `projects.json` | Projelerin listesi | Sohbet |
| `connections.json` | Bağlantılar, gizli bilgileri olmadan | Kurulum |
| `connection-keys.json` | **Gizli:** bağlantıların anahtarları ve oturumları | Kurulum; oturumu yenilerken araç sunucusu |
| `workflow-connections.json` | Her iş akışının hangi bağlantıları kullanabileceği | Çalıştırmanın başlaması |
| `skills.json`, `plugins.json` | Becerilerinizin ve eklentilerinizin listesi | Kurulum ve sohbet |
| `hooks.json` | Kancalarınız ve izin verdikleriniz | Kurulum |
| `cards/<id>.json`, `cards/<id>.workflow.json` | Eklediğiniz modeller ve ajanlar, bir modelin ComfyUI iş akışı | Kurulum |
| `card-states.json` | Bunlardan hangilerinin açık olduğu ve denemelerinin sonuçları | Kurulum |
| `video-media.json` | **Gizli:** resim, ses ve video hizmetlerinin API anahtarları | Kurulum |
| `engine.toml` | Motorun ayarları, örneğin `resume_interrupted` ([Bir çalıştırma nasıl işler](how-a-run-works.md)) | Siz |
| `config.toml` | Komutuyla verilen araçlar ([aşağıda](#komutuyla-verilen-araçlar)) | Siz |

Mehteran buradaki bir dosyayı önce geçici bir adla yazar, sonra yerine taşır. Bu yüzden okuyan hiçbir zaman yarım dosya görmez.

## Ekledikleriniz

| Yol | Ne tutar? | Kim yazar? |
|---|---|---|
| `skills/<ad>/` | Bir becerinin dosyaları, `SKILL.md` ile | Kurulum ve sohbet |
| `plugins/<id>/files/` | Bir eklentinin dosyaları | Kurulum ve sohbet |
| `plugins/<id>/data/` | Eklentinin bir programının sakladıkları | O program |
| `plugins/lists.json` | Aramanın eklenti ve beceri aradığı listeler | Arama |
| `connections/<id>/` | Program olan bir bağlantının çalışma klasörü | O program |
| `browser/profile/` | Ajan adımlarının Chrome profili, oturumlarıyla ([Tarayıcı ajanı adımları](browser-agent.md)) | Chrome |

## Günlükler

| Yol | Ne tutar? | Kim yazar? |
|---|---|---|
| `jobs/install-<araç>.log` | Bir kurulumun günlüğü | Kurulum sekmesinden başlatılan kurulum |
| `jobs/ollama-serve.log` | Mehteran'ın başlattığı Ollama'nın çıktısı | Ollama |
| `jobs/editor/` | Taslakların ve adım denemelerinin dosyaları. Açılışta boşaltılır | Düzenleyici |
| `logs/background.log` | Arka plan sunucusunun çıktısı | Arka plan sunucusu |
| `background.pid` | Arka plan sunucusunun süreç kimliği | Arka plan sunucusu |

## Bu klasörde olmayanlar

- **Yapay zekâ araçlarının oturumları.** Her araç kendi klasöründe tutar.
- **Kurulan programlar.** `<kod klasörü>/.runtime` içindedir.
- **Projelerinizin dosyaları.** Oldukları yerde kalır.

## Komutuyla verilen araçlar

Yapay zekâ araçları Mehteran'ın kendi [uyarlayıcılarından](providers.md) gelir. Bir TOML dosyası komutuyla araç ekleyebilir ve bütün araçların süre sınırlarını ayarlayabilir. Mehteran tek bir dosya okur; şunlardan ilk uygun olanı:

1. `MEHTERAN_CONFIG` değişkeninin gösterdiği dosya;
2. `<veri>/configurations/config.toml`;
3. eski kurulumlar için kod klasöründeki `config.toml`.

| Bölüm | Ne ayarlar? |
|---|---|
| `command = [...]` içeren `[providers.<ad>]` | Bir aracı, onu başlatan komutla |
| `[general]` `timeout` | Bir çağrının süresi, saniye. Varsayılan 1200 |
| `[general]` `retries` | Varsayılan 1 |
| `[general]` `quota_wait_minutes` | Kullanım sınırında bekleme. Varsayılan 30 |
| `[general]` `quota_max_hours` | Toplamda en uzun bekleme. Varsayılan 24 |

- Mehteran bu dosyalara hiçbir zaman yazmaz.
- Bir uyarlayıcının adını taşıyan bölüm (`claude`, `chatgpt`, `antigravity`, `gemini` ve ötekiler) atlanır. Yalnızca `MEHTERAN_CONFIG` dosyasında uyarlayıcıdan önceliklidir; testler bunu sahte bir araç için kullanır.
- Dosya eksik ya da bozuksa uyarlayıcılar ve varsayılan değerler kalır.

## Ayrıca bakın

- [Mimari](architecture.md)
- [Çalıştırma geçmişi, toplu çalıştırma, paylaşma](run-history.md)
- [Güvenlik tasarımı](security.md)
