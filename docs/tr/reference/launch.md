# Başlatma ve güncelleme

| | macOS / Linux | Windows |
|---|---|---|
| Web arayüzü (çift tıklama) | `Open Mehteran.command` | `Open Mehteran.bat` |
| Web arayüzü | `./mehter ui` | `mehter ui` |
| Komut satırı | `./mehter <komut>` | `mehter <komut>` |
| npm ile (Node.js 18+): ilk çalıştırmada `~/Mehteran` klasörüne (ya da `MEHTERAN_DIR`) kurar | `npx mehteran [<komut>]` | `npx mehteran [<komut>]` |

Arayüz `http://127.0.0.1:8766/` adresinde açılır. Arayüz çalışırken kod değişirse (bir güncelleme) sayfa bunu bir uyarıyla söyler: sunucunun terminal penceresini kapatıp yeniden başlatın. Port doluyken `mehter ui` ikinci kez başlatılırsa, çalışan sunucu eskiyse aynı şeyi söyler. Terminal penceresi açık kaldıkça çalışır. `Open Mehteran.bat` zip dosyasının içinden başlatılırsa (Gezgin yalnızca bu dosyayı geçici bir klasöre kopyalar, `scripts\mehter.cmd` eksik kalır) zip dosyasının önce açılması gerektiğini ("Tümünü Ayıkla...") Türkçe ve İngilizce yazar, bir tuşa basılmasını bekler ve durur. Başlatıcı (`scripts/mehter.sh`, `scripts/mehter.cmd`) Python 3.11 veya üstünü kullanır; bilgisayarda yoksa ayrı bir Python (uv) kurar. `ui` öncesinde `mehter update` komutunu çalıştırır (`python -m mehteran update`, [Güncellemeler](#güncellemeler) bölümüne bakın).

## Güncellemeler

`mehter update` (`mehteran/update.py`), kod klasörünün git kopyasını günceller: `git fetch`, sonra dalın üst akışından (upstream) ileri sarma (fast-forward) birleştirmesi. Hiçbir zaman kullanıcı adı ya da parola sormaz. Ağ ya da oturum yoksa, ya da kod bu bilgisayarda değiştirildiyse (ileri sarma olanaksızsa) güncellemeyi bir mesajla atlar; Mehteran o zaman olduğu gibi açılır. Çıkış kodu her zaman 0'dır. git'i olmayan bir kopya (zip dosyası, npm paketi) güncellenmez.

## Arayüzün dili

Dil düğmesi (bir bayrak ve dilin adı) sağ üsttedir: 18 arayüz dili vardır, [Diller](languages.md) bölümüne bakın. Komut satırında komuttan önce `--lang <kod>` (`tr`, `en`, `de`, `ar`...) yazın.
