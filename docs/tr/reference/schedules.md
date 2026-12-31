# Zamanlama ve arka plan

## Bir çalıştırmayı zamanlamak

Bir iş akışı kendiliğinden, otomatik olarak çalışabilir: örneğin her sabah 08.00'de.

Bir iş akışı sayfasının Çalıştır bölümünde girdileri doldurun ve "Şimdi değil, zamanlayarak çalıştır"ı seçin. Sonra günleri ve bir saati (yerel saat), "Birkaç saatte bir"i (1 ile 168 arası) ya da "Bir kez, şu zamanda" ile ileri bir tarih ve saati seçip "Zamanlamayı kaydet"e basın. Tek seferlik zamanlama bir kez başlar, sonra "Sürdür" olmadan "bitti" olarak gösterilir (zamanında başlamadıysa "zamanı geçti"); "Düzenle" ona yeni bir zaman verir. Mehteran kapalıyken zamanı geçtiyse Mehteran açılınca başlar. "Arka planda çalıştır" kapalıyken zamanlama formu bunu söyler ve tek tıkla açar. Girdiler, model seçimleri, "yalnızca bu bilgisayardaki modeller" ve "sonuçları bir klasöre de kaydet" zamanlamayla birlikte saklanır.

- Zamanlamalar Çalıştırmalar sekmesinde, "Zamanlanmış" grubundadır; bir iş akışının zamanlamaları kendi sayfasının Çalıştırmalar bölümünde de görünür: kural, sonraki zaman ve son çalıştırmanın durumu. Her birinde Duraklat/Sürdür, "Şimdi çalıştır", Düzenle (ad ve kural; zamanlanmış mesajda metni ve modeli de) ve Sil vardır. Bir zamanlamaya tıklamak son çalıştırmasını açar; zamanlanmış bir mesaj ([Sohbet, bellek ve zamanlanmış mesajlar](chat.md) bölümüne bakın) sohbetini açar.
- Her çalıştırma iş akışını o anki hâliyle kullanır. Değiştirilen bir şablon sonraki çalıştırmadan itibaren geçerlidir. Bir çalıştırma başlayamazsa (örneğin silinmiş bir şablon ya da eksik bir girdi), zamanlama nedenini gösterir.
- Dosya isteyen bir iş akışı yalnızca "Bir klasöre dosya geldiğinde" ile zamanlanabilir (aşağıya bakın), çünkü zamanlama yalnızca metin değerlerini saklar.
- Mehteran kapalıyken geçen zamanlar, Mehteran yeniden açılınca tek bir çalıştırma başlatır; kaçan her zaman için ayrı çalıştırma başlamaz.
- Bir zamanlamanın son çalıştırması hâlâ sırada bekliyor ya da çalışıyorsa, o zaman atlanır. Onay bekleyen bir çalıştırma sonrakini engellemez.
- Onay adımları sizi bekler. Zamanlanmış bir çalıştırma onay beklediğinde, hazır olduğunda ya da tamamlanamadığında bir masaüstü bildirimi gelir (macOS: Bildirim Merkezi; Linux: `notify-send`; Windows: henüz bildirim yok).
- Zamanlamalar `<veri>/configurations/schedules.json` dosyasında saklanır. Komut satırı: `mehter schedules`.

## Bir klasöre dosya geldiğinde

Bir zamanlama, bir klasörde yeni bir dosya göründüğünde çalıştırma başlatabilir; örneğin `~/Faturalar` klasörüne bıraktığınız faturalar. Zamanlama formunda "Bir klasöre dosya geldiğinde"yi seçin, sonra klasörün tam yolunu ve isterseniz `*.pdf` gibi bir dosya desenini yazın (varsayılan `*`; yalnızca dosya adı, klasör yolu olmadan). İş akışının bir dosya girdisi olmalıdır. Yeni dosya ilk dosya girdisine girer; diğer girdiler zamanlamayla saklanan değerlerini korur.

- Mehteran açıkken (arka planda da) klasöre yaklaşık 15 saniyede bir bakar.
- Kuralı koyduğunuzda klasörde zaten bulunan dosyalar çalışmaz. Mehteran gördüğü dosyaları zamanlamada saklar; bu yüzden yeniden başlatma eski dosyaları tekrar çalıştırmaz. Mehteran kapalıyken gelen bir dosya, Mehteran açılınca çalışır.
- Yeni bir dosya, boyutu ve değişiklik zamanı iki bakışta aynı kaldığında çalışır; bu yüzden hâlâ kopyalanan ya da indirilen bir dosya bekler.
- Mehteran şunlara dokunmaz: gizli dosyalar (adı `.` ile başlayanlar), `~$*` dosyaları, `.part`, `.crdownload` ve `.tmp` dosyaları, klasörler, bağlantılar ve alt klasörler. İş akışının ilk dosya girdisinin kabul etmediği dosyalara (`formats`) da dokunulmaz.
- Bir bakışta en çok 5 çalıştırma başlar. Diğer yeni dosyalar sonraki bakışı bekler.
- Klasör bulunamazsa zamanlama "klasör bulunamadı" der ve bir bildirim sizi bir kez uyarır. Klasör geri gelince izleme sürer.
- Çalıştırma dosyanın yalnızca bir kopyasını okur. Mehteran izlenen klasöre hiçbir şey yazmaz.
- Klasör zamanlamasının "sonraki zamanı" ve "Şimdi çalıştır"ı yoktur. Bir çalıştırma başlayamazsa (örneğin iş akışı silinmişse) dosya bekler ve zamanlama nedenini gösterir.

## Arka planda çalıştırmak

Çalıştırmalar yalnızca Mehteran açıkken başlar. Kurulum → "Arka planda çalışma" → Aç (komut satırı: `mehter background on`). Mehteran bundan sonra bilgisayarda oturum açtığınızda, pencere açmadan ve tarayıcıyı açmadan başlar. İstediğiniz zaman `http://127.0.0.1:8766/` adresinden ya da `./mehter ui` ile açabilirsiniz.

- macOS: bir LaunchAgent, `~/Library/LaunchAgents/com.mehteran.ui.plist`. Linux: bir systemd kullanıcı hizmeti, `~/.config/systemd/user/mehteran.service`. Windows: Başlangıç klasöründe bir betik (Windows'ta denenmedi).
- Hizmet, bu Mehteran'ın Python'uyla `python -m mehteran ui --no-browser` çalıştırır. Yapay zekâ araçlarını bulabilmesi için açıldığı andaki `PATH` değerini alır. Başka hiçbir değişken kopyalanmaz: API anahtarları hizmet dosyasına hiç girmez. Sonradan bir aracı yeni bir klasöre kurarsanız arka planı kapatıp yeniden açın.
- Mehteran bir terminalde zaten açıksa, arka plan sunucusu bekler ve siz onu kapattıktan sonra yaklaşık 30 saniye içinde devralır.
- Çıktısı `<veri>/logs/background.log` dosyasına yazılır.
- Kapat, arka plan sunucusunu durdurur ve hizmet dosyasını siler. Kullandığınız sayfayı o sunuyorsa sayfa çalışmaz hâle gelir; süren çalıştırmalar durur ve sonra sürdürülebilir.
- Kod güncellendikten sonra arka plan sunucusu yeniden başlayana kadar eski kodu kullanır (oturumu kapatıp açın ya da arka planı kapatıp yeniden açın).
