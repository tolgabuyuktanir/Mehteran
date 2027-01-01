# Kurulum: ayrıntılar ve diğer yollar

## Mehteran nasıl çalışır

Mehteran macOS, Windows ve Linux'ta çalışır. Python 3.11 ya da üstünü kullanır; bilgisayarda yoksa ilk açılışta kendine özel bir Python (uv) kurar. Arayüz tarayıcınızda `http://127.0.0.1:8766/` adresinde açılır; tarayıcı kendiliğinden açılmazsa bu adresi açın. Terminal penceresi açık kaldıkça çalışır. Durdurmak için o pencereyi kapatın ya da içinde Ctrl+C tuşlarına basın. macOS dosyayı yine de başlatmazsa [Sorun giderme](../help/troubleshooting.md) bölümüne bakın.

|  | macOS / Linux | Windows |
|---|---|---|
| Arayüz (çift tıklama) | `Open Mehteran.command` | `Open Mehteran.bat` |
| Arayüz (terminal) | `./mehter ui` | `mehter ui` |
| Komut satırı | `./mehter <komut>` | `mehter <komut>` |
| npm ile (Node.js 18+) | `npx mehteran [<komut>]` | `npx mehteran [<komut>]` |

## Diğer kurulum yolları

- **GitHub sayfasından:** **Code**, sonra **Download ZIP** düğmesine tıklayın. Bu, hızlı başlangıçtaki zip dosyasının aynısıdır.
- **Linux:** zip dosyasını açın (ya da `git clone https://github.com/tolgabuyuktanir/Mehteran.git` kullanın), sonra o klasörde bir terminalde `./mehter ui` komutunu çalıştırın.
- **git ile:** `git clone` ile alınan bir kopya güncel kalır (bkz. [Güncellemeler](#güncellemeler)).

## npm ile

Bilgisayarda Node.js 18 ya da daha yenisi varsa (Claude Code, Codex ve Gemini CLI onunla kurulur) `npx mehteran` komutunu çalıştırın. İlk çalıştırma npm sürümündeki kaynak kodu `~/Mehteran` klasörüne kurar ve arayüzü açar. Sonraki seferlerde yine `npx mehteran` yazın. Her komut aynı şekilde çalışır: `npx mehteran templates`, `./mehter templates` ile aynıdır. Komutlar Mehteran klasöründe çalışır; dosya yollarını tam yol olarak verin. Başka bir klasör için `MEHTERAN_DIR` değişkenini ayarlayın.

## Güncellemeler

Mehteran'ı `git clone` ile aldıysanız, `mehter update` onu günceller. Başlatıcı bunu arayüz başlamadan önce çalıştırır. GitHub'dan çeker ve yalnızca ileri sarma (fast-forward) birleştirmesi uygular. İnternet ya da GitHub girişi yoksa, ya da kod bu bilgisayarda değiştirildiyse güncellemeyi bir mesajla atlar ve Mehteran olduğu gibi açılır.

`npx mehteran` ile kurulan kopya kendiliğinden güncellenmez. Yeni npm sürümünü kurmak için yeni bir klasör seçin:

```sh
MEHTERAN_DIR=~/Mehteran-yeni npx mehteran@latest
```

Windows PowerShell'de: `$env:MEHTERAN_DIR = "$HOME\Mehteran-yeni"; npx mehteran@latest`. Her başlatmada `MEHTERAN_DIR` değişkenini bu klasöre ayarlayın: ayarlamazsanız `~/Mehteran` klasöründeki eski kopya başlar. Typst gibi yerel araçlar kod klasöründe durur, bu yüzden Kurulum onları yeniden kurmanızı isteyebilir.

Zip dosyası indirdiyseniz yeni zip'i indirin. İş akışlarınız ve çalıştırmalarınız kod klasöründe değildir, oldukları yerde kalırlar (bkz. [Verileriniz nerede](../help/your-data.md)). Arayüz çalışırken kod değişirse sayfada bir uyarı çıkar: uyarıdaki **Yeniden başlat**'a tıklayın (bkz. [Sorun giderme](../help/troubleshooting.md#sayfa-kodun-değiştiğini-söylüyor)).

## Araçlar nereye kurulur

Mehteran'ın kurduğu araçlar kod klasörüne (`.runtime/`) ya da kullanıcı klasörünüze gider (Claude Code, Antigravity CLI ve özel Python: `~/.local/bin`; Windows'ta `%LOCALAPPDATA%` altı). Yönetici yetkisi gerekmez.
