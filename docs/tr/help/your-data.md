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
- `configurations/`: Kurulum sekmesinin ayarları (model sırası, aynı anda çağrı, API anahtarı izni), zamanlamalar, bağlantılar ve Sohbet sekmesinin belleği.

Mehteran sorun raporunu bu bilgisayarda hazırlar. Rapor yalnızca siz paylaşmayı seçtiğinizde, örneğin GitHub'da taslak açtığınızda, bu bilgisayardan çıkar.

## Gizli bilgi tutan dosyalar

`configurations/` içindeki iki dosya gizli bilgi tutar. Bu dosyaları paylaşmayın ve bir hata bildirimine eklemeyin:

- `connection-keys.json`: bağlantıların anahtarları ve oturum açma bilgileri.
- `video-media.json`: Kurulum sekmesinde kaydettiğiniz medya API anahtarları.

## Başka bir bilgisayara taşımak

1. Mehteran'ı kapatın.
2. Veri klasörünün tamamını yeni bilgisayara kopyalayın.
3. Projelerinizin klasörlerini ayrıca kopyalayın. Veri klasörü yalnızca onların yerini bilir, dosyalarını içermez.
4. Yapay zekâ araçlarında yeni bilgisayarda yeniden oturum açın.

Başka bir klasör kullanmak için `MEHTERAN_HOME` değişkenini ayarlayın. Oturumları yapay zekâ araçları kendi klasörlerinde saklar.
