# Verileriniz nerede

| Sistem | Klasör |
|---|---|
| macOS | `~/Library/Application Support/Mehteran` |
| Windows | `%LOCALAPPDATA%\Mehteran` |
| Linux | `$XDG_DATA_HOME/mehteran`, yoksa `~/.local/share/mehteran` |

- `templates/`: kendi iş akışlarınız, her biri bir YAML dosyası.
- `executions/<run>/`: her çalıştırma için bir klasör: dondurulmuş iş akışı, yüklenen dosyalar, her adımın çıktıları ve istemleri, düzenlenmiş sonuçlar.
- `databases/mehteran.sqlite3`: her çalıştırmanın ve adımın durumu. `databases/documents/`: her projenin belgelerinin dizini.
- `conversations/<id>/`: Sohbet sekmesindeki her sohbet için bir klasör: mesajları ve dosyaları.
- `configurations/`: Kurulum sekmesinin ayarları (model sırası, aynı anda çağrı, API anahtarı izni), zamanlamalar ve Sohbet sekmesinin belleği. Gizli bilgi yoktur.

Başka bir klasör kullanmak için `MEHTERAN_HOME` değişkenini ayarlayın. Oturumları yapay zekâ araçları kendi klasörlerinde saklar.
