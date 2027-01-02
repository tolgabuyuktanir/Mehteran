# Zamanlama ve arka plan

Bir iş akışı kendiliğinden, otomatik olarak çalışabilir: örneğin her sabah 08.00'de ya da bir klasöre dosya geldiğinde. Bunu zamanlama yapar. Bir sohbete mesaj da gönderebilir ([Zamanlanmış mesajlar](scheduled-messages.md)).

**Mimarideki yeri:** sayfa ve komut satırının yanında bir giriş yolu. Zamanlama, sizin yaptığınız **İsteğin** aynısını `schedule` kökeniyle yapar ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/schedules.py`, `mehteran/background.py`. **Kullanımı:** [İş akışı çalıştırma](../use/run-a-workflow.md).

Çalıştırmalar yalnızca Mehteran açıkken başlar. Mehteran'ı penceresiz açık tutmak için [arka planda çalıştırın](#arka-planda-çalıştırmak).

## Bir çalıştırmayı zamanlamak

1. Bir iş akışının sayfasını açın ve Çalıştır bölümünde girdileri doldurun.
2. **Şimdi değil, zamanlayarak çalıştır** kutusunu seçin.
3. Ne zaman çalışacağını seçin.
4. **Zamanlamayı kaydet** düğmesine basın.

| Seçenek | Ne zaman başlar? |
|---|---|
| **Bu günlerde, şu saatte** | Seçtiğiniz günlerde, tek bir saatte (yerel saat) |
| **Birkaç saatte bir** | 1 ile 168 saat arasında bir aralıkla |
| **Bir kez, şu zamanda** | İleri bir tarih ve saatte |
| **Bir klasöre dosya geldiğinde** | Her yeni dosya için ([aşağıda](#bir-klasöre-dosya-geldiğinde)) |

Zamanlama; girdileri, model seçimlerini, **Yalnızca bu bilgisayardaki modeller** ve **Sonuçları şu klasöre de kaydet** seçeneklerini saklar. Yalnızca metin değerlerini tutar. Bu yüzden dosya isteyen bir iş akışı ancak bir klasörle zamanlanabilir.

**Arka planda çalıştır** kapalıyken form bunu söyler ve tek tıkla açar.

## Zamanlamalarınızı görmek ve değiştirmek

Zamanlamalar **Çalıştırmalar** sekmesinde, **Zamanlanmış** grubundadır. Bir iş akışının zamanlamaları kendi sayfasında, Çalıştırmalar bölümünde de görünür. Her satır kuralı, sonraki zamanı ve son çalıştırmanın durumunu gösterir.

| Düğme | Ne yapar? |
|---|---|
| **Duraklat**, **Sürdür** | Zamanlamayı durdurur ya da şu andan sürdürür. Arada geçen zamanlar başlatılmaz |
| **Şimdi çalıştır** | Hemen bir çalıştırma başlatır |
| **Düzenle** | Adı ve kuralı, zamanlanmış mesajda metni ve modeli de değiştirir |
| **Sil** | Zamanlamayı kaldırır. Geçmiş çalıştırmaları geçmişte kalır |

Bir zamanlamaya tıklamak son çalıştırmasını açar. Zamanlanmış bir mesaja tıklamak sohbetini açar. Komut satırında `mehter schedules` onları listeler.

## Zamanı gelince ne olur?

1. Mehteran, zamanı gelen bir zamanlama var mı diye yaklaşık 20 saniyede bir bakar.
2. İş akışını o anki hâliyle okur. Değiştirilen bir iş akışı sonraki çalıştırmadan itibaren geçerlidir.
3. Girdileri ve modelleri yeniden denetler, sonra çalıştırmayı başlatır.
4. Onay adımı, her çalıştırmada olduğu gibi sizi bekler.
5. Çalıştırma onay beklediğinde, hazır olduğunda, tamamlanamadığında ya da başlayamadığında bir masaüstü bildirimi gelir.

Bir çalıştırma başlayamazsa, örneğin iş akışı silinmişse ya da bir girdi eksikse, zamanlama nedenini gösterir.

Bildirimler macOS'ta (Bildirim Merkezi) ve Linux'ta (`notify-send`) gelir. Windows'ta henüz yoktur.

### Zaman uymazsa

| Ne olur? | Sonuç |
|---|---|
| O sırada Mehteran kapalıydı | Açılınca tek bir çalıştırma başlar; kaçan her zaman için ayrı çalıştırma başlamaz |
| Son çalıştırma hâlâ sırada ya da çalışıyor | Bu zaman atlanır |
| Son çalıştırma onay bekliyor | Sonraki çalıştırma yine de başlar |
| Tek seferlik zamanlama başladı | "bitti" olarak görünür, **Sürdür** olmaz. **Düzenle** ona yeni bir zaman verir |
| Tek seferlik zamanlama zamanında başlamadı | "zamanı geçti" olarak görünür |

## Bir zamanlama hangi modelleri kullanabilir?

Zamanlanmış bir çalıştırmayı kimse izlemez. Bu yüzden politika onun için daha sıkıdır: yalnızca yerel modelleri ve API anahtarına izin verdiğiniz araçları kullanabilir.

Abonelik ya da ücretsiz hesap reddedilir, çünkü sağlayıcıların koşulları otomatik kullanıma açıkça izin vermez. Kurulum → **Sıra ve izinler** → **Zamanlanmış ve toplu çalıştırmalar** bölümünde izin verebilirsiniz. Bkz. [Başında durulmayan çalıştırmaların kuralı](provider-terms.md).

Politika; zamanlamayı kaydettiğinizde, bir çalıştırma başlarken ve her çağrıdan hemen önce sorulur. Çalışamayacak bir zamanlama, kaydederken reddedilir. Denetimin neye baktığı: [İstek ve politika](requests-and-policy.md).

## Bir klasöre dosya geldiğinde

Zamanlama, bir klasördeki her yeni dosya için bir çalıştırma başlatabilir; örneğin `~/Faturalar` klasörüne bıraktığınız faturalar için.

1. Zamanlama formunda **Bir klasöre dosya geldiğinde** seçeneğini seçin.
2. Klasörün tam yolunu yazın.
3. İsterseniz `*.pdf` gibi bir dosya deseni yazın. Varsayılan `*` değeridir. Desen yalnızca dosya adıdır, klasör yolu içermez.

İş akışının bir dosya girdisi olmalıdır. Yeni dosya ilk dosya girdisine girer. Öteki girdiler zamanlamadaki değerlerini korur.

### Hangi dosyalar çalıştırma başlatır?

- Kuralı koyduğunuzda klasörde bulunan dosyalar çalıştırma başlatmaz.
- Mehteran gördüğü dosyaları hatırlar; yeniden başlayınca eski dosyaları tekrar çalıştırmaz. Mehteran kapalıyken gelen bir dosya, açılınca çalıştırma başlatır.
- Yeni bir dosya, boyutu ve zamanı iki bakışta aynı kalınca çalıştırma başlatır. Böylece hâlâ kopyalanan ya da indirilen bir dosya bekler.
- Şunlara dokunulmaz: gizli dosyalar (adı `.` ile başlayanlar), `~$*`, `.part`, `.crdownload` ve `.tmp` dosyaları, klasörler, bağlantılar ve alt klasörler.
- İlk dosya girdisinin kabul etmediği dosyalara (`formats`) da dokunulmaz.

Çalıştırma dosyanın yalnızca bir kopyasını okur. Mehteran izlenen klasöre hiçbir şey yazmaz.

### Sınırlar

| Ne | Değer |
|---|---|
| İki bakış arasındaki süre | yaklaşık 15 saniye |
| Bir bakışta başlayan çalıştırmalar | en çok 5; öteki yeni dosyalar sonraki bakışı bekler |
| Bir dosyanın boyutu | en çok 500 MB; daha büyüğü çalıştırma başlatmaz ve bir bildirim bunu söyler |

- Klasör bulunamazsa zamanlama "klasör bulunamadı" der ve bir bildirim sizi bir kez uyarır. Klasör geri gelince izleme sürer.
- Bir çalıştırma başlayamazsa, örneğin iş akışı silinmişse, dosya bekler ve zamanlama nedenini gösterir.
- Böyle bir zamanlamanın sonraki zamanı ve **Şimdi çalıştır** düğmesi yoktur.
- Zamanlama duraklatılmışken gelen dosyalar **Sürdür** düğmesinden sonra çalıştırma başlatır.

## Arka planda çalıştırmak

Kurulum → **Arka planda çalışma** bölümünde **Aç** düğmesine basın. Komut satırında: `mehter background on`. Mehteran bundan sonra bilgisayarda oturum açtığınızda, pencere ve tarayıcı açmadan başlar. İstediğiniz zaman `http://127.0.0.1:8766/` adresinden ya da `./mehter ui` ile açabilirsiniz.

| Sistem | Ne eklenir? |
|---|---|
| macOS | Bir LaunchAgent: `~/Library/LaunchAgents/com.mehteran.ui.plist` |
| Linux | Bir systemd kullanıcı hizmeti: `~/.config/systemd/user/mehteran.service` |
| Windows | Başlangıç klasöründe `Mehteran.vbs` betiği (Windows'ta denenmedi) |

Hizmet, bu Mehteran'ın Python'uyla `python -m mehteran ui --no-browser` komutunu çalıştırır.

- **Ne alır?** Yapay zekâ araçlarını bulabilmesi için açtığınız andaki `PATH` değerini, ayarlanmışsa `MEHTERAN_HOME` ve `MEHTERAN_LANG` değerlerini alır. Başka hiçbir değişken kopyalanmaz: API anahtarları hizmet dosyasına hiç girmez.
- **Yeni bir klasördeki araç.** Sonradan böyle bir araç kurarsanız arka planı kapatıp yeniden açın.
- **Mehteran bir terminalde açık.** Arka plan sunucusu bekler. Siz ötekini kapattıktan sonra yaklaşık 30 saniye içinde devralır.
- **Kod güncellendikten sonra.** Arka plan sunucusu yeniden başlayana kadar eski kodu kullanır. Bilgisayarda oturumu kapatıp açın ya da arka planı kapatıp açın.

**Kapat**, arka plan sunucusunu durdurur ve hizmet dosyasını siler. Kullandığınız sayfayı o sunuyorsa sayfa çalışmaz hâle gelir. Süren çalıştırmalar durur; onları sonra sürdürebilirsiniz.

## Ne saklanır?

| Yer | Ne tutar? |
|---|---|
| `<veri>/configurations/schedules.json` | Bütün zamanlamalar, en çok 50: kural, girdiler, modeller, sonraki zaman, son çalıştırma, son hata ve izlenen klasörde görülen dosyalar |
| `<veri>/logs/background.log` | Arka plan sunucusunun çıktısı |
| `<veri>/background.pid` | Arka plan sunucusunun süreç kimliği |

Zamanlama bu bilgisayarda kalır. Çalıştırmaları bir sağlayıcıya yalnızca aynı çalıştırmayı siz başlattığınızda gidecek olanı gönderir.

## Ayrıca bakın

- [Zamanlanmış mesajlar](scheduled-messages.md)
- [Bir çalıştırma nasıl işler](how-a-run-works.md)
- [İstek ve politika](requests-and-policy.md)
