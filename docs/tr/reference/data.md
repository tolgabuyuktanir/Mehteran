# Veri klasörü

Mehteran verilerini kod klasörünün dışında tutar:

| Sistem | Klasör |
|---|---|
| macOS | `~/Library/Application Support/Mehteran` |
| Windows | `%LOCALAPPDATA%\Mehteran` |
| Linux | `$XDG_DATA_HOME/mehteran`, yoksa `~/.local/share/mehteran` |

`MEHTERAN_HOME` ortam değişkeni bu klasörün yerine geçer. Alt klasörler:

- `templates/`: sizin şablonlarınız (her biri bir `<id>.yaml`).
- `executions/<çalıştırma>/`: her çalıştırma için bir klasör: `workflow.yaml` (dondurulmuş kopya), `inputs/` (yüklenen dosyalar; birden çok dosya alan bir girdide her dosya `inputs/<id>/<n>/` içinde), `nodes/<düğüm>/` (her düğümün çıktıları, her model çağrısının istemi; bir döngü her parçanın istemini ve cevabını `nodes/<düğüm>/parts/` içinde tutar), `edited/` (sonuçların düzenlenmiş sürümleri ve dışa aktarımları; yalnızca kullanıcı bir sonucu düzenlerse).
- `configurations/connections.json` ve `connection-keys.json`: sohbetin bağlantıları ve gizli bilgileri.
- `configurations/hooks.json`: kancalarınız ve izin verdikleriniz.
- `configurations/projects.json`: projelerin listesi; dosyaları kendi klasörlerindedir. `checkpoints/<klasör>/`: bir sohbetin değiştirebileceği klasörün saklanan hâlleri ([Dosya değişikliklerini geri alma](undo.md) bölümüne bakın).
- `conversations/<id>/`: Sohbet sekmesindeki her sohbet için bir klasör: `conversation.json`, `messages.jsonl`, `files/<mesaj>/` (ekler ve bir yanıtın kodunun ürettiği dosyalar), `turns/<mesaj>/` (her yanıtın istemi, cevabı ve canlı günlüğü) ve `work/<araç>/` (aracın boş çalışma klasörü).
- `databases/mehteran.sqlite3`: her çalıştırmanın ve düğümün durumu (SQLite, WAL kipi).
- `databases/documents/<proje>.sqlite3`: bir projenin belgelerinin dizini. Metinlerinin bir kopyasını tutar.
- `databases/code/<proje>/`: bir projenin kodunun haritası.
- `configurations/`: Kurulum sekmesinin sakladıkları: `providers.toml` (Kurulumun ilk sorusundaki hesap, model sırası, aynı anda çağrı sayısı, "API anahtarı (ücretli)", Ollama modeli ve seçenekleri; gizli bilgi yok), `models.json` (araçlardan okunan model listeleri), `quota.json` (bir model denemesinin karşılaştığı son kullanım sınırı), `memory.json` (Sohbet sekmesindeki belleğin bilgileri), `schedules.json` ve `usage.json` (Claude Code'un sınırları hakkında son bildirdiği).
- `jobs/`: Kurulum sekmesinden başlatılan kurulumların günlükleri.
- `evals/`: `mehter eval` raporları.
- `workflows/`: sonraki sürümler için ayrıldı; şimdilik boş.

İş akışları Mehteran'ın kendi bağdaştırıcılarını kullanır (`mehteran/providers/`, [İş akışlarının yapay zekâ araçları](providers.md) bölümüne bakın). Komutuyla verilen sağlayıcılar (`command = [...]` içeren `[providers.<ad>]`) ve `[general]` süre sınırları (`timeout`, `retries`, `quota_wait_minutes`, `quota_max_hours`) tek bir TOML ayar dosyasından gelir (`mehteran/settings.py`):

1. ayarlanmışsa `MEHTERAN_CONFIG`;
2. yoksa `<veri>/configurations/config.toml`;
3. o da yoksa kod klasöründeki, kitap çevirili eski bir Mehteran'ın okuduğu `config.toml` (eski kurulumlar için yalnızca okunur; `<veri>/configurations/config.toml` varsa o önceliklidir).

Mehteran bu dosyalara hiçbir zaman yazmaz. Bir bağdaştırıcıyla aynı adı taşıyan bölüm (`claude`, `chatgpt`, `antigravity`, `gemini`) atlanır; yalnızca `MEHTERAN_CONFIG` içinde bir sağlayıcı aynı adlı bağdaştırıcıdan önceliklidir (testler sahte bir araç için kullanır). Eksik ya da bozuk bir dosya yalnızca bağdaştırıcıları ve varsayılanları verir (`timeout` 1200, `retries` 1, `quota_wait_minutes` 30, `quota_max_hours` 24). Oturumları araçlar kendi klasörlerinde tutar.
