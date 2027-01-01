# Birden çok sohbet ve ajan aynı klasörde çalışır

Tarih: 2027-01-01 · Durum: Kabul edildi; bütün aşamalar (0-4) yazıldı

## Bağlam

Karardan önce bir klasörü aynı anda yalnızca bir sohbet değiştirebiliyordu. İkinci sohbetin mesajı sırada bekliyordu. VS Code'da iki araç aynı klasörde çalışabildiği
için bu bekleme kullanıcıya hata gibi görünüyordu. VS Code bunu korumaz: aynı dosyayı değiştiren iki araçtan sonuncusu ötekinin işini sessizce silebilir.

İstek dört parçadır:

1. Birkaç sohbet ve ajan aynı klasörü iş kaybetmeden değiştirsin.
2. Mehterbaşı araç değil, model seçsin (örneğin Opus 5.6, Sonnet 5.6, GPT-6.2 Sol).
3. Kilitlenme ve yarış durumu olmasın.
4. Hazır bir araç bunu yapıyorsa yeniden yazılmasın.

## Bakılan araçlar

| Araç | Sonuç |
|---|---|
| LangGraph, Microsoft Agent Framework, CrewAI, Temporal | Okunan sayfalarda dosya çakışması için bir çözüm yok. Akışı ve durumu yönetirler. |
| Claude Code ajan takımları | Belgesi, aynı dosyayı düzenleyen iki ajanın birbirinin üzerine yazdığını söylüyor. |
| Parallel Code, pact, layer | Git worktree ya da depo ister. |
| ovnfs | Git istemez, ama arka plan hizmeti ve bağlanan bir dosya sistemi gerektirir. |
| wit, Concord MCP, mcp_agent_mail | Yalnızca uyarır, yazmayı engellemez. |
| [agent-changeset](https://github.com/RooAGI/agent-changeset) (RooAGI, Apache-2.0) | Uygun. Kopyada çalışır, birleştirir, çakışmayı bildirir, yarıda kesilince toparlanır. |

## agent-changeset denemesi

Sürüm 0.1.2, macOS, ağ kapalı. Windows ve Linux'ta denenmedi.

| Deneme | agent-changeset | `copies.py` |
|---|---|---|
| Aynı dosyanın farklı yerleri | Birleşti | Birleşiyor |
| Aynı satırlar, ikili dosya, silme ile değiştirme | Çakışma bildirdi, üzerine yazmadı | Aynı |
| Ortak dosyayı değiştiren 12 görev | Hepsi kayıpsız, 9,2 sn | Denenmedi |
| Yazarken zorla kapatma | 30 denemede yarım kalan klasör yok | 5 denemenin 3'ünde klasör yarım kaldı |
| 735 dosyalık klasörde toplam süre | Yaklaşık 0,6 sn | Yaklaşık 0,3 sn |

Eksikleri:

- `.gitignore`'daki bir yola yazılan dosya klasöre gelmez ve bildirilmez. Belgesi bunun tersini söyler.
- Git 2.38 ya da yenisini ister. İçinde başka bir git deposu olan klasörü kabul etmez.
- Bir dosya çakışırsa hiçbir dosya gelmez. `copies.py` ötekileri getirir.
- Varsayılan ayarı kullanıcının `.git` klasörüne worktree kaydı ekler. `worktrees=False` bunu kapatır.
- Çok yenidir: tek geliştirici, 0.1.2 sürümü, değişebilecek bir API.

## Karar

1. **Çekirdek bizde kalır.** Geri alma, klasör kilidi, model seçimi ve kuyruk Mehteran'dadır. Birinci sohbet doğrudan klasöre yazdığı için hiçbir
   hazır araç onun değişikliklerini izleyemez.
2. **Birleştirmeyi kendimiz yazarız** (`copies.py`, `checkpoints.land()`). İlk karar, iki koşul tutarsa agent-changeset kullanmaktı. Koşullar 3. aşamadan
   önce denendi ve ikincisi tutmadı; bkz. [Koşulların sonucu](#koşulların-sonucu).
3. **Zorla kapatmaya dayanıklılık onlardan öğrenildi:** ne yazılacağı önce kaydedilir, sonraki açılış yarım kalanı tamamlar.
4. **Ajanlar birbirine doğrudan yazmaz.** Mehteran "başka bir sohbet şu dosyaları değiştirdi" notunu iletir. Yerel sohbetin bilgisi bulut modeline gitmez.

## Koşulların sonucu

| Koşul | Sonuç |
|---|---|
| `.gitignore` yüzünden gelmeyen dosyalar güvenilir biçimde yakalanabilmeli | Yakalanıyor: 60 rastgele klasörde 540 değişikliğin hiçbiri kaçmadı. Ama agent-changeset bunların 238'ini (%44) klasöre getirmedi. Onlar için yine kendi birleştirmemiz gerekirdi; iki ayrı birleştirme de tek adım olmazdı. |
| Git 2.38 koşulu kullanıcıların çoğunu dışarıda bırakmamalı | Gösterilemedi. Git'i Mehteran da Claude Code da zorunlu tutmuyor; Windows'ta ayrıca kurulur. Ubuntu 22.04'te git 2.34, 20.04'te 2.25 var. Alpine (musl) ve ARM Windows için hazır paket yok. Kullanıcılarımızın kaçında git olduğunu bilmiyoruz. |

## Aşamalar

| Aşama | İş | Durum |
|---|---|---|
| 0 | "Yeniden dene" ve "Düzenle" de kuyrukta bekler | Yazıldı |
| 1 | Mehterbaşı araç değil, model seçer | Yazıldı |
| 2 | Klasör başına kilit, örtüşen geri alma kayıtları, kilitlenmeyen görev sırası | Yazıldı |
| 3 | İkinci sohbet kopyada çalışır, bitince değişiklikleri klasöre gelir | Yazıldı |
| 4 | Ajanlar birbirinin değişikliklerinden haberdar olur | Yazıldı |

## Kod incelemesi

0, 1 ve 2. aşamaların kodunu iki model yalnızca okuyarak inceledi: Claude Sonnet 5.5 ve Claude Fable 5.2. İkisi de geri alma kuralını doğru buldu.
Bulunan ve düzeltilen hatalar, her biri için önce hatayı gösteren bir testle:

- Gelen değişiklikten hemen önce ya da sonra aynı dosyaya kaydedilen düzenleme yanlış sohbete yazılıyordu; geri alma onu silebilirdi.
- Yarıda hata veren birleştirme, çalışan turun dosyalarını da üstleniyordu.
- Ek çağrı yeri gereğinden kolay veriliyordu. Artık yalnızca bütün yerleri, görevi süren Mehterbaşılar tutuyorsa verilir.
- Bekleyen bir "Yeniden dene", sonradan verilmiş bir yanıtı atabilirdi.
- Düzeltmelerin ikinci okumasında (Fable 5.2): çalışan turun izin değişikliği gelen değişikliğe yazılıyordu ve yarım kalan denemelerin
  içerikleri depoda kalıyordu.

Bilinerek bırakılan: birleştirme sırasında çalışan turun açtığı klasör, içine bir dosya geldiyse gelen değişikliğe yazılır. Geri alma yalnızca
boş klasörleri sildiği için dosya kaybolmaz.

3. aşamaya eklenen kurallar: ikinci sohbetin değişiklikleri klasöre yalnızca `land()` ile girer. İç içe klasörlerin günlüğü ve kilidi ayrı olduğu için
birinde tur sürerken ötekine değişiklik getirilmez.

3. ve 4. aşamaların kodunu da aynı iki model okudu. Bulunan ve düzeltilenler:

- Mehteran kapanırsa kopyadaki sohbetin işi kayboluyordu. Artık sonraki açılış onu klasöre getirir.
- Kopyalar sistemin geçici klasöründeydi. Araçların korumalı alanları orada yazmaya izin verdiği için bir sohbet ötekinin kopyasını
  değiştirebilirdi. Kopyalar veri klasörünün yanına taşındı.
- İlk düzeltmenin kendisinde hata vardı: kopya silinirken kapanan süreç, sonraki açılışta klasörden dosya silebiliyordu.
- Kopyada başlayan sohbet, klasörde hâlâ çalışan sohbetin o ana kadar değiştirdiklerini öğrenmiyordu.
- Takım yanıtından sonra bir değişiklik hiç söylenmeyebiliyordu.
- Yerel bir modelin öğrendiği dosya adları, sohbet sonradan bulut modeliyle sürerse dışarı gidebiliyordu.

4. aşamaya eklenen kurallar: notu sohbetler değil Mehteran yazar; notta yalnızca dosya adı ve değişikliğin türü vardır. Şüphede kalınan dosya iki kez
söylenir, atlanmaz. Çalışan modele ulaşan not Claude Code'da ve yerel modellerde vardır; ötekiler sonraki mesajda öğrenir.

## Sınırlar

- Farklı dosyalardaki değişiklikler birlikte yanlış sonuç verebilir: biri bir işlevin adını değiştirir, öteki eski adı kullanır. Birleştirme bunu göremez;
  testler görebilir.
- Geri alma dosya düzeyindedir. İç yapısı [Paralel çalışmanın iç yapısı](../tr/reference/parallel-work.md) sayfasındadır.
