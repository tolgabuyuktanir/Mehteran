# Kurulum: ayrıntılar ve diğer yollar

Windows ve Mac'te çoğu kişiye [hızlı başlangıç](quick-start.md) yeter. Bu sayfada diğer kurulum yolları, güncellemeler ve neyin nereye kurulduğu var.

## Mehteran nasıl çalışır

- **Sistemler:** macOS, Windows ve Linux.
- **Python:** Mehteran Python 3.11 ya da üstünü kullanır. Bilgisayarda yoksa ilk açılışta kendine özel bir Python kurar (uv ile).
- **Sayfa:** arayüz tarayıcınızda `http://127.0.0.1:8766/` adresinde açılır. Tarayıcı kendiliğinden açılmazsa bu adresi açın.
- **Pencere:** Mehteran, terminal penceresi açık kaldıkça çalışır. Durdurmak için o pencereyi kapatın ya da içinde Ctrl+C tuşlarına basın.

macOS dosyayı yine de başlatmazsa [Sorun giderme](../help/troubleshooting.md) sayfasına bakın.

## Başlatma yolları

|  | macOS / Linux | Windows |
|---|---|---|
| Arayüz (çift tıklama) | `Open Mehteran.command` (macOS) | `Open Mehteran.bat` |
| Arayüz (terminal) | `./mehter ui` | `mehter ui` |
| Komut satırı | `./mehter <komut>` | `mehter <komut>` |
| npm ile (Node.js 18+) | `npx mehteran [<komut>]` | `npx mehteran [<komut>]` |

Hepsi aynı programı aynı verilerle başlatır. Komutlar [Komut satırı](../help/command-line.md) sayfasındadır.

## Diğer kurulum yolları

- **GitHub sayfasından:** **Code**, sonra **Download ZIP** düğmesine tıklayın. Bu, hızlı başlangıçtaki zip dosyasının aynısıdır.
- **Linux:** zip dosyasını açın (ya da `git clone` kullanın, bir sonraki satıra bakın). Sonra o klasörde bir terminalde `./mehter ui` komutunu çalıştırın.
- **git ile:** `git clone https://github.com/tolgabuyuktanir/Mehteran.git` komutunu çalıştırın. Böyle bir kopya güncel kalır (bkz. [Güncellemeler](#güncellemeler)).
- **npm ile:** sonraki bölüme bakın.

## npm ile

Bilgisayarda Node.js 18 ya da daha yenisi varsa şunu çalıştırın:

```sh
npx mehteran
```

İlk çalıştırma, npm sürümüyle gelen kaynak kodu `~/Mehteran` klasörüne kurar ve arayüzü açar. Sonraki seferlerde yine `npx mehteran` yazın: o kopyayı başlatır.

- **Komutlar** aynı şekilde çalışır: `npx mehteran templates`, `./mehter templates` ile aynıdır.
- **Dosya yolları:** komutlar Mehteran klasöründe çalışır; dosya yollarını tam yol olarak verin.
- **Başka bir klasör:** `MEHTERAN_DIR` değişkenini ayarlayın. Klasör boş, yeni ya da bir Mehteran kopyası olmalıdır.

## Güncellemeler

Güncelleme iş akışlarınıza, çalıştırmalarınıza ve sohbetlerinize dokunmaz. Bunlar kod klasöründe değildir (bkz. [Verileriniz nerede](../help/your-data.md)).

| Nasıl kurdunuz | Nasıl güncellenir |
|---|---|
| git ile | Her başlangıçta kendiliğinden ya da `mehter update` ile |
| npm ile | Elle, yeni bir klasöre |
| Zip dosyasından | Elle: yeni zip'i indirip açın |

### git ile alınan kopya

Mehteran, arayüzü her başlattığınızda GitHub'da güncelleme arar. Yalnızca ileri sarma (fast-forward) birleştirmesi uygular. İnternet ya da GitHub girişi yoksa veya kod bu bilgisayarda değiştirildiyse güncellemeyi bir mesajla atlar ve olduğu gibi açılır.

### npm ile alınan kopya

Yeni sürüm için yeni bir klasör seçin:

```sh
MEHTERAN_DIR=~/Mehteran-yeni npx mehteran@latest
```

Windows PowerShell'de:

```powershell
$env:MEHTERAN_DIR = "$HOME\Mehteran-yeni"; npx mehteran@latest
```

Her başlatmada `MEHTERAN_DIR` değişkenini bu klasöre ayarlayın. Ayarlamazsanız `~/Mehteran` klasöründeki eski kopya başlar.

### Güncellemeden sonra

- Yeni bir klasörde Kurulum, Typst gibi araçları yeniden kurmanızı isteyebilir: bu araçlar kod klasöründe durur.
- Arayüz çalışırken kod değişirse sayfada bir mesaj çıkar. Mesajdaki **Yeniden başlat**'a tıklayın (bkz. [Sorun giderme](../help/troubleshooting.md#sayfa-kodun-değiştiğini-söylüyor)).

## Araçlar nereye kurulur

Yönetici yetkisi gerekmez. Mehteran bir aracı yalnızca siz Kurulum'da istediğinizde ya da bir iş akışının veya sohbetin ihtiyacını onayladığınızda kurar.

| Araç | Klasör |
|---|---|
| Codex CLI, Gemini CLI, bunların Node.js'i, PDF okuyucu ve yerel araçlar | Kod klasörü: `.runtime/` |
| Claude Code ve özel Python (uv) | Kullanıcı klasörünüz: `~/.local/bin` |
| Antigravity CLI | `~/.local/bin`; Windows'ta `%LOCALAPPDATA%\agy\bin` |
