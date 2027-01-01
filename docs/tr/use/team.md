# Takım

**Takım** açıkken bir mesajda birden çok model çalışır. Seçtiğiniz model Mehterbaşı, yani takımın başı olur. İşe hemen başlar ve çalışırken diğer modellerinize görev verir; projede de böyle çalışır. Örneğin kodu Claude yazar, Codex gözden geçirir, yerel bir model metinleri denetler.

- **En çok 4 görev aynı anda çalışır**, dosya değiştirenler de. Bunların her biri klasörün kendi kopyasında çalışır ve değişiklikleri Mehteran birleştirir.
- **Mehterbaşı her görev için bir model seçer**, yalnızca bir araç değil: örneğin zor kısma Opus, basit işe Haiku. Mesajınızda bir model adı verirseniz onu kullanır.
- **Mehterbaşı yeniden sorabilir.** Aynı modele yeni bir soru sorabilir ya da işini düzelttirebilir; o model ne yaptığını bilir.
- **Görev ne alır**: belleğinizi ve Mehterbaşının onun için seçtiği ekli dosyaları.
- **Ne görürsünüz**: yanıtın üstünde her görevin modelini, sonucunu ve değiştirdiği dosyaları. Tek bir **Geri al**, mesajın değiştirdiği her şeyi geri alır.
- **Maliyet**: her görev bir model çağrısıdır ve kullanım sınırınızdan düşer. Bir mesajda en çok 8 görev olur.
- **Görevde kullanım sınırı**: otomatik seçimde görevi ya da Mehterbaşı'nın işini başka bir model sürdürür. [Ayrıntılar](usage-limits.md#sohbette-ve-takımda).
- **Araç kullanamayan bir model** takımı planla yönetir: en çok 4 görev, yalnızca **Yalnızca sohbet** ile, ve siz **Planı başlat**'ı seçene kadar hiçbir şey gönderilmez.
- Takım, kullanabileceğiniz en az iki model gerektirir. Zamanlanmış bir mesajın takımı olmaz.

## Örnek: üç araçla bir uygulama

Bu videoda tarayıcıda çalışan bir mehter ritim makinesi yapılıyor. Önce Codex planı yazar. Sonra aynı sohbette Claude Code seçilir ve **Takım** açılır. Claude Code işi yönetir, ses motorunu Codex'e, hareketli sahneyi Antigravity CLI'ye verir. Video ayrıca bir komutun onaylanmasını, değişikliklerin geri alınmasını ve bir cümleden iş akışı kurulmasını gösterir.

[![Claude Code, Codex ve Antigravity CLI'nin birlikte yaptığı mehter ritim makinesi](../../assets/video/team-tr.jpg)](https://tolgabuyuktanir.github.io/Mehteran/assets/video/team-tr.mp4)
*Plandan çalışan uygulamaya (77 saniye, kısaltılmış; takımın yanıtı aslında yaklaşık 12 dakika sürdü).*

Ayrıntılar [ayrıntılı başvuru belgesinde](../reference/team.md).
