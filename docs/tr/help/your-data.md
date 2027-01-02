# Verileriniz nerede

Mehteran'ın hesabı ve sunucusu yoktur. Sakladığı her şey bilgisayarınızda, kod klasörünün dışındaki tek bir klasördedir. Bu yüzden Mehteran'ın güncellenmesi bu klasöre dokunmaz.

| Sistem | Klasör |
|---|---|
| macOS | `~/Library/Application Support/Mehteran` |
| Windows | `%LOCALAPPDATA%\Mehteran` |
| Linux | `$XDG_DATA_HOME/mehteran`, yoksa `~/.local/share/mehteran` |

Başka bir klasör kullanmak için `MEHTERAN_HOME` değişkenini ayarlayın. Klasörü uygulamada görmek için yan panelin altındaki sürüm numarasına tıklayın: **Verileriniz** altında yazar.

## Klasörde neler var

| Yer | Ne tutar |
|---|---|
| `conversations/<id>/` | Her sohbet için bir klasör: mesajları ve dosyaları |
| `templates/` | Kendi iş akışlarınız, her biri bir YAML dosyası |
| `executions/<run>/` | Her çalıştırma için bir klasör: dondurulmuş iş akışı, yüklenen dosyalar, her adımın istemleri ve çıktıları, düzenlenmiş sonuçlar |
| `databases/` | Her çalıştırmanın ve adımın durumu (`mehteran.sqlite3`) ve her projenin belgelerinin dizini (`documents/`) |
| `configurations/` | Kurulum'un ayarları, zamanlamalar, bağlantılar ve bütün modellerin paylaştığı bellek |
| `checkpoints/` | **Geri al** için klasörlerinizin saklanan hâlleri |
| `browser/` | Tarayıcı ajanının Chrome profili |

[Listenin tamamı](../reference/data.md) başvuru bölümündedir.

## Klasörde neler yok

- **Projelerinizin dosyaları.** Kendi klasörlerinde kalırlar. Mehteran yalnızca yerlerini bilir.
- **Yapay zekâ araçlarındaki oturumlarınız.** Araçlar onları kendi klasörlerinde saklar.
- **Kurulan araçlar.** Kod klasöründe ya da kullanıcı klasörünüzdedir (bkz. [Araçlar nereye kurulur](../start/install.md#araçlar-nereye-kurulur)).

## Gizli bilgi tutan dosyalar

Bunları paylaşmayın ve bir hata bildirimine eklemeyin:

- `configurations/connection-keys.json`: bağlantılarınızın anahtarları ve oturum bilgileri.
- `configurations/video-media.json`: Kurulum'da kaydettiğiniz resim ve video servislerinin anahtarları.
- `browser/profile/`: ajan adımlarının tarayıcısıyla oturum açtığınız siteler.

[Sorun raporu](troubleshooting.md#sorun-bildirme) bu dosyalardan hiçbir şey almaz. Rapor bilgisayardan yalnızca siz paylaşınca çıkar; GitHub'da taslak açmak da paylaşmaktır.

## Başka bir bilgisayara taşıma

1. Mehteran'ı kapatın.
2. Veri klasörünün tamamını yeni bilgisayara kopyalayın.
3. Projelerinizin klasörlerini ayrıca kopyalayın.
4. Yeni bilgisayarda yapay zekâ araçlarında yeniden oturum açın.
