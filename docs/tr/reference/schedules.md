# Zamanlama ve arka plan

## Bir çalıştırmayı zamanlamak

Bir iş akışı kendiliğinden, otomatik olarak çalışabilir: örneğin her sabah 08.00'de.

Bir iş akışı sayfasının Çalıştır bölümünde girdileri doldurun ve "Şimdi değil, zamanlayarak çalıştır"ı seçin. Sonra günleri ve bir saati (yerel saat), "Birkaç saatte bir"i (1 ile 168 arası) ya da "Bir kez, şu zamanda" ile ileri bir tarih ve saati seçip "Zamanlamayı kaydet"e basın. Tek seferlik zamanlama bir kez başlar, sonra "Sürdür" olmadan "bitti" olarak gösterilir (zamanında başlamadıysa "zamanı geçti"); "Düzenle" ona yeni bir zaman verir. Mehteran kapalıyken zamanı geçtiyse Mehteran açılınca başlar. "Arka planda çalıştır" kapalıyken zamanlama formu bunu söyler ve tek tıkla açar. Girdiler, model seçimleri, "yalnızca bu bilgisayardaki modeller" ve "sonuçları bir klasöre de kaydet" zamanlamayla birlikte saklanır.

- Zamanlamalar Çalıştırmalar sekmesinde, "Zamanlanmış" grubundadır; bir iş akışının zamanlamaları kendi sayfasının Çalıştırmalar bölümünde de görünür: kural, sonraki zaman ve son çalıştırmanın durumu. Her birinde Duraklat/Sürdür, "Şimdi çalıştır", Düzenle (ad ve kural; zamanlanmış mesajda metni ve modeli de) ve Sil vardır. Bir zamanlamaya tıklamak son çalıştırmasını açar; zamanlanmış bir mesaj ([Sohbet, bellek ve zamanlanmış mesajlar](chat.md) bölümüne bakın) sohbetini açar.
- Her çalıştırma iş akışını o anki hâliyle kullanır. Değiştirilen bir şablon sonraki çalıştırmadan itibaren geçerlidir. Bir çalıştırma başlayamazsa (örneğin silinmiş bir şablon ya da eksik bir girdi), zamanlama nedenini gösterir.
- Dosya isteyen bir iş akışı zamanlanamaz, çünkü zamanlama yalnızca metin değerlerini saklar.
- Mehteran kapalıyken geçen zamanlar, Mehteran yeniden açılınca tek bir çalıştırma başlatır; kaçan her zaman için ayrı çalıştırma başlamaz.
- Bir zamanlamanın son çalıştırması hâlâ sırada bekliyor ya da çalışıyorsa, o zaman atlanır. Onay bekleyen bir çalıştırma sonrakini engellemez.
- Onay adımları sizi bekler. Zamanlanmış bir çalıştırma onay beklediğinde, hazır olduğunda ya da tamamlanamadığında bir masaüstü bildirimi gelir (macOS: Bildirim Merkezi; Linux: `notify-send`; Windows: henüz bildirim yok).
- Zamanlamalar `<veri>/configurations/schedules.json` dosyasında saklanır. Komut satırı: `mehter schedules`.

## Arka planda çalıştırmak

Çalıştırmalar yalnızca Mehteran açıkken başlar. Kurulum → "Arka planda çalışma" → Aç (komut satırı: `mehter background on`). Mehteran bundan sonra bilgisayarda oturum açtığınızda, pencere açmadan ve tarayıcıyı açmadan başlar. İstediğiniz zaman `http://127.0.0.1:8766/` adresinden ya da `./mehter ui` ile açabilirsiniz.

- macOS: bir LaunchAgent, `~/Library/LaunchAgents/com.mehteran.ui.plist`. Linux: bir systemd kullanıcı hizmeti, `~/.config/systemd/user/mehteran.service`. Windows: Başlangıç klasöründe bir betik (Windows'ta denenmedi).
- Hizmet, bu Mehteran'ın Python'uyla `python -m mehteran ui --no-browser` çalıştırır. Yapay zekâ araçlarını bulabilmesi için açıldığı andaki `PATH` değerini alır. Başka hiçbir değişken kopyalanmaz: API anahtarları hizmet dosyasına hiç girmez. Sonradan bir aracı yeni bir klasöre kurarsanız arka planı kapatıp yeniden açın.
- Mehteran bir terminalde zaten açıksa, arka plan sunucusu bekler ve siz onu kapattıktan sonra yaklaşık 30 saniye içinde devralır.
- Çıktısı `<veri>/logs/background.log` dosyasına yazılır.
- Kapat, arka plan sunucusunu durdurur ve hizmet dosyasını siler. Kullandığınız sayfayı o sunuyorsa sayfa çalışmaz hâle gelir; süren çalıştırmalar durur ve sonra sürdürülebilir.
- Kod güncellendikten sonra arka plan sunucusu yeniden başlayana kadar eski kodu kullanır (oturumu kapatıp açın ya da arka planı kapatıp yeniden açın).
