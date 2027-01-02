# Takım

**Takım** açıkken bir mesajda birden çok model çalışır. Seçtiğiniz model Mehterbaşı, yani takımın başı olur. İşe hemen başlar ve çalışırken diğer modellerinize görev verir. Örneğin kodu Claude yazar, Codex gözden geçirir, yerel bir model metinleri denetler.

## Takımla çalışmak

Kullanabileceğiniz en az iki model gerekir.

1. Bir sohbette ya da projede, yönetecek modeli seçin.
2. **+** menüsünü açın ve **Takım**'ı açık duruma getirin.
3. Mesajınızı yazıp gönderin. Bir bölümü belirli bir model yapsın istiyorsanız mesajda adını verin.
4. Yanıtın üstünde görevleri izleyin. Talimatını ve sonucunu görmek için bir görevi açın.
5. Değişen dosyalara bakın. Tek bir **Geri al**, Mehterbaşının ve görevlerin bu mesajda değiştirdiği her şeyi geri alır.

## Mehterbaşı ne yapar

- **Her görev için bir model seçer**, yalnızca bir araç değil: örneğin zor kısma Opus, basit işe Haiku. Bir model adı verirseniz onu kullanır.
- **Yeniden sorabilir.** Aynı modele yeni bir soru sorabilir ya da işini düzelttirebilir. O model ne yaptığını bilir.
- **Çalışmayı sürdürür**; görevler bu sırada yürür.

## Görev ne alır

- **Metin.** Görev; talimatını, belleğinizi ve Mehterbaşının onun için seçtiği ekli dosyaları alır. Bunlar görevi yapan modelin hizmetine gider.
- **Yetki.** Bir görevin yetkisi hiçbir zaman sohbetinizinkinden fazla olmaz. Klasörü yalnızca okuyan bir sohbette hiçbir görev dosya değiştirmez.
- **Klasörün kopyası.** Dosya değiştiren görev kendi kopyasında çalışır. Bütün görevlerin değişikliklerini Mehteran birleştirir.
- **Yalnızca bu bilgisayarda.** **Yalnızca bu bilgisayardaki modeller** açık olan bir sohbette bütün görevler bu bilgisayarda kalır.

## Sınırlar ve maliyet

| | Sınır |
|---|---|
| Bir mesajdaki görev | 8 |
| Aynı anda çalışan görev | 4, dosya değiştirenler de |
| Bir görevin süresi | 15 dakika |
| Zamanlanmış mesajlar | Takım yok |

Her görev bir model çağrısıdır ve kullanım sınırınızdan düşer. Bir görev ya da Mehterbaşı kullanım sınırına gelirse işi başka bir model sürdürebilir. Bkz. [Kullanım sınırları](usage-limits.md#sohbette-ve-takımda).

## Araç kullanamayan bir Mehterbaşı

Böyle bir model takımı planla yönetir; yalnızca **Yalnızca sohbet** modunda.

1. En çok 4 görevlik bir plan yazar.
2. Planı okursunuz. Siz **Planı başlat**'ı seçene kadar öteki modellere hiçbir şey gönderilmez.
3. Modeller görevlerini yapar, Mehterbaşı sonuçlardan yanıtı yazar.

## Örnek: üç araçla bir uygulama

Bu videoda tarayıcıda çalışan bir mehter ritim makinesi yapılıyor. Önce Codex planı yazar. Sonra aynı sohbette Claude Code seçilir ve **Takım** açılır. Claude Code işi yönetir, ses motorunu Codex'e, hareketli sahneyi Antigravity CLI'ye verir. Video ayrıca bir komutun onaylanmasını, değişikliklerin geri alınmasını ve bir cümleden iş akışı kurulmasını gösterir.

[![Claude Code, Codex ve Antigravity CLI'nin birlikte yaptığı mehter ritim makinesi](../../assets/video/team-tr.jpg)](https://tolgabuyuktanir.github.io/Mehteran/assets/video/team-tr.mp4)
*Plandan çalışan uygulamaya (77 saniye, kısaltılmış; takımın yanıtı aslında yaklaşık 12 dakika sürdü).*

## Ayrıca bakın

- [Başvuruda takım](../reference/team.md)
- [Paralel çalışmanın iç yapısı](../reference/parallel-work.md)
- [Sohbet](chat.md)
