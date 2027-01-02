# Başlatma ve güncelleme

Mehteran, kendi bilgisayarınızda küçük bir web sunucusu olan tek bir programdır. Bu sayfa onu başlatmanın yollarını, sayfa açılmadan önce başlatıcının ne yaptığını ve bir güncellemenin nasıl geldiğini anlatır.

**Mimarideki yeri:** Sunucunun ve komut satırının başlangıcı, her **İstek**ten önce ([parçalar](architecture.md#parçalar)). **Kod:** `scripts/mehter.sh`, `scripts/mehter.cmd`, `npm/bin/mehteran.js`, `mehteran/web.py`, `mehteran/update.py`. **Kullanımı:** [Kurulum](../start/install.md).

## Başlatma yolları

| | macOS ve Linux | Windows |
|---|---|---|
| Web arayüzü, çift tıklamayla | `Open Mehteran.command` | `Open Mehteran.bat` |
| Web arayüzü, terminalde | `./mehter ui` | `mehter ui` |
| Komut satırı | `./mehter <komut>` | `mehter <komut>` |
| npm ile (Node.js 18 ya da üstü) | `npx mehteran [<komut>]` | `npx mehteran [<komut>]` |

Arayüz `http://127.0.0.1:8766/` adresinde açılır. Bu adrese yalnızca bu bilgisayardaki programlar ulaşabilir. `--port <sayı>` başka bir port seçer, `--no-browser` sunucuyu tarayıcı açmadan başlatır. Mehteran, terminal penceresi açık kaldıkça çalışır. Penceresiz çalıştırmak için [Zamanlama ve arka plan](schedules.md) sayfasına bakın.

## Başlarken ne olur?

1. Başlatıcı Python 3.11 ya da üstünü arar. macOS'in `/usr/bin/python3` programını kullanmaz. Bulamazsa yönetici yetkisi istemeden `uv` ve yalnızca Mehteran'a ait bir Python 3.12 kurar.
2. `ui` öncesinde `mehter update` komutunu çalıştırır ([Güncellemeler](#güncellemeler)).
3. Sunucu portu alır ve sayfayı tarayıcınızda açar.
4. Bir toplu çalıştırmanın sırada bekleyenleri sürer. Yarıda kalmış çalıştırmalar yalnızca `<veri>/configurations/engine.toml` içinde `resume_interrupted = true` varsa sürer ([Bir çalıştırma nasıl işler](how-a-run-works.md)).

### Port doluysa

Mehteran o portta zaten çalışıyorsa ikinci bir `mehter ui` bunu söyler ve tarayıcıyı çalışanın adresinde açar. Çalışanın kodu eskiyse mesaj onu yeniden başlatmanızı ister ve tarayıcı açılmaz. Bilgisayarın arka planda başlattığı sunucu ise bekler ve 30 saniyede bir yeniden dener.

### npm ile

İlk başlatma Mehteran'ı `~/Mehteran` klasörüne ya da `MEHTERAN_DIR` değişkenindeki klasöre kopyalar. Kopyalama `tar` programını ister. Boş olmayan ve içinde Mehteran bulunmayan bir klasör reddedilir. Komut yazılmazsa `npx mehteran` arayüzü başlatır.

### Zip dosyasının içinden

Windows Gezgini, `Open Mehteran.bat` dosyasını zip dosyasının içinden başlatabilir. O zaman yalnızca bu dosyayı kopyalar, `scripts\mehter.cmd` eksik kalır. Pencere, zip dosyasının önce açılması gerektiğini ("Tümünü Ayıkla...") Türkçe ve İngilizce yazar, bir tuş bekler ve kapanır.

## Güncellemeler

`mehter update`, kod klasörünün git kopyasını günceller. `git fetch` çalıştırır, sonra dalı üst akışına (upstream) kadar ileri sarar (yalnızca fast-forward).

- Hiçbir zaman kullanıcı adı ya da parola sormaz.
- Ağ ya da oturum yoksa veya kod bu bilgisayarda değiştirildiyse hiçbir şeyi değiştirmez ve nedenini yazar. Mehteran o zaman olduğu gibi başlar.
- Çıkış kodu her zaman 0'dır.
- git'i olmayan bir kopya (zip dosyası ya da npm paketi) güncellenmez. Yeni sürümün nasıl alınacağı [Kurulum](../start/install.md) sayfasındadır.

Arayüz çalışırken kod değişirse sayfanın üstünde bir mesaj çıkar. **Yeniden başlat**, sunucuyu yeni kodla başlatır. Bir çalıştırma, sohbet yanıtı ya da taslak sürerken reddedilir. Elle yapmak için sunucunun terminal penceresini kapatın ve Mehteran'ı yeniden başlatın.

## Dil

Sayfanın sağ üstündeki düğme arayüzün dilini değiştirir. Terminalde komuttan önce yazılan `--lang <kod>` mesajların dilini seçer, örneğin `./mehter --lang de runs`.

`--lang` yoksa Mehteran şunlardan ilk bulduğunu alır: `MEHTERAN_LANG`, bilgisayarın dili, İngilizce. 18 dilin hepsi [Diller ve çeviriler](languages.md) sayfasındadır.

## Ayrıca bakın

- [Komut satırı başvurusu](command-line.md)
- [Web arayüzü](web-interface.md)
- [Veri klasörü](data.md)
