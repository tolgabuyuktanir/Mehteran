# Kullanım sınırında devir

Bir araç, sohbet yanıtının ya da bir takım görevinin ortasında kullanım sınırına ulaşabilir. O zaman aynı işi sıranızdaki sonraki model sürdürür. Bu sayfa bunun ne zaman olduğunu, sonraki modelin ne aldığını ve neyin birlikte gitmediğini anlatır. İş akışlarının kuralları ayrıdır: [Çalıştırma nasıl işler?](how-a-run-works.md#kullanım-sınırında).

**Mimarideki yeri:** Kimin devralabileceğine Politika karar verir, işi Orkestrasyon aktarır ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/handover.py`, `mehteran/chat.py`, `mehteran/policy.py`.

![Claude Code kullanım sınırına gelir; Mehteran dört soru sorar ve Codex eldeki metin, adımlar ve dosyalarla sürdürür](../../assets/figures/handover-tr.svg)
*Bir mesaj, iki deneme. Süreler yalnızca örnektir.*

## İşi ne zaman başka bir model devralır?

Mehteran tek bir şeye tepki verir: araç kullanım sınırı bildirmiştir ya da sınırı önceki bir çağrıdan bilinmektedir. Başka her hata, durdurma ve süre sınırı yanıtı eskisi gibi bitirir. Sonra şu kurallara bu sırayla bakılır (`mehteran/chat.py` içinde `Chats._hand_over` ve `Chats._successor`):

1. **Açık adım yok.** Başlamış ama sonuç vermemiş bir komut ya da bağlantı aracı etkisini göstermiş olabilir. Sonraki model onu ikinci kez yapabilir, örneğin `npm publish`. Bu yüzden kimse devralmaz ve yanıt o adımı söyler. Yalnızca okuyan adımlar ve dosya değişiklikleri sayılmaz: ne yaptıkları görülebilir. Mehteran'ın adını bilmediği bir adım açık sayılır. Kullanım sınırı normalde iki adımın arasında gelir; bu durum seyrektir.
2. **Siz izin verdiniz.** `auto`, `auto:fast`, `auto:strong` ya da `auto:local` seçiliyse o seçimin sırası sürer. Adıyla seçtiğiniz bir model değiştirilmez. Buna Kurulum → Sıra ve izinler → **Sohbette, modeli adıyla seçtiğimde de işi devret** ile izin verebilirsiniz. İş o zaman `auto` sırasına geçer.
3. **Boşta bir araç.** Her araç bir mesajda bir kez denenir; sırada iki modeliyle bulunsa da. Sınırı bilinen araçlar atlanır.
4. **Aynı haklar ya da daha azı.** Yeni model için `policy.check()`, sohbetin klasör erişimi ve gizliliğiyle yeniden karar verir. Yeni modeli siz seçmediğiniz için ücretli kullanıma izin yoktur. "Manuel" modda yalnızca her değişikliği sorabilen bir araç devralır. Komutların kapalı olduğu bir projede, komutları sormadan çalıştıran araç devralmaz.
5. **Bu bilgisayardaki iş burada kalır.** Bu bilgisayardaki bir model işi yalnızca bu bilgisayardaki başka bir modele devreder.

### Kimse devralmazsa

Hiçbir model bu kurallardan geçmezse yanıt eskisi gibi başarısız olur ve sınırın ne zaman sıfırlanacağını söyler. `auto` seçiliyse aynı mesajı daha sonra yeniden gönderebilir ya da **Başka modelle yeniden dene…** ile seçtiğiniz bir modele verebilirsiniz.

## Sonraki model ne alır?

Bir sohbete yeni katılan her modelin aldığını alır: konuşmayı, mesajı, belleği ve projenin kurallarını. Mesajdan sonra bir not gelir (`mehteran/handover.py`):

| Bölüm | İçerik | Sınır |
|---|---|---|
| Metin | Önceki modelin bu yanıtta yazdıkları, bellek satırları olmadan | Adımlar ve dosyalardan kalan yer; sonu korunur |
| Adımlar | Son adımlarının adı ve kısa açıklaması; sonucu görülmeyen adımda bu yazar | 60 adım ve yerin dörtte biri; son adımlar korunur |
| Dosyalar | Değiştirdiği dosyaların adları ve türü | 200 ad ve yerin dörtte biri, sonra "and … more" |
| Görevler | **Takım** açıksa: bitmiş görevler ve sonuçları | 60.000 karakter; yer daha küçükse o kadar |
| Talimat | Oradan sürdür, baştan başlama, önce dosyalara bak, klasör dışında bir şey değiştiren hiçbir işi yineleme, eksiksiz yanıtla | |

Yer, yeni modelin bağlamının yaklaşık dörtte biridir; takım görevinde en çok yarısıdır. Böylece bu bilgisayardaki küçük bir model de devralabilir. Daha önce birkaç model çalıştıysa yeri paylaşırlar.

Talimat dışındaki bütün bölümler veri etiketleri arasındadır, çünkü bir dosyadan ya da web sayfasından gelen metin içerebilirler. Komutların çıktısı notta yoktur: sonraki model kendisi bakar. Önceki model hiçbir şey yapmamışsa not da yoktur.

Claude Code yazarken ona gönderdikleriniz, Claude Code okumuş olsa da olmasa da mesajın bir parçası olarak sonraki modele gider.

Yanıtın tamamını yeni model yazar. Mehteran iki yarıyı birleştirmez: ilk yarı bir cümlenin ortasında bitmiş olabilir ve iki model birbirini yineleyebilir ya da birbiriyle çelişebilir.

## Ne olduğu gibi kalır?

- **Klasör.** Sonraki model aynı klasörde çalışır; sohbet bir kopyada çalışıyorsa aynı kopyada. Her modelin değişiklikleri geri alma günlüğünde ayrı bir kayıttır. Yanıtın altındaki **Geri al** hepsini geri alır.
- **Kancalar.** Mesajdan önceki komutlar bir kez çalışır. Yanıttan sonraki denetimler, yanıtta çalışan bütün modellerin dosyalarını görür; bir kanca için düzeltme yaparken sınırına ulaşan modelinkileri de. Sınır yanıttan sonra, bir model kanca için düzeltme yaparken gelirse o yanıt korunur.
- **Oturumlar.** Önceki aracın bu yanıt için başlattığı oturum silinir. Daha önceden olan oturumu kalır: sonraki mesajında görmediği her şeyi alır. Sonraki araç, sohbette kendi oturumu varsa onu sürdürür.
- **Yeniden başlatma.** Sonraki model bir kopyada çalışırken Mehteran kapanırsa, sonraki açılışın yazdığı yanıt o modelin adını taşır ve devir kaydını korur.
- **Süre sınırı** her model için ayrıdır. Bu yüzden devir olan bir mesaj, olmayandan uzun sürebilir.
- **Yerler.** Sonraki araç yer beklemeye başlamadan önce ilk aracın yeri boşalır ([Çağrı yerleri](parallel-work.md#çağrı-yerleri)).
- **Sayımlar.** Her çağrı kendi aracına yazılır. Sınırı zaten bilinen araç çağrılmaz ve sayılmaz.

## Takımda

- **Görev.** Görev aynı kopya ve aynı numarayla tek bir görev olarak kalır; yalnızca modeli değişir. Mehterbaşı sonuçla birlikte kimin kimden devraldığını okur ("took over from … at its usage limit"). Görev Mehterbaşı'nın modeline geçmez; onu kendisi yapabilir. Bütün denemeler bir görevin 15 dakikasını paylaşır. Takip görevi, görevi bitiren modele gider ve önceki çalışmayı metin olarak alır. Sonraki model de başarısız olursa Mehterbaşı ilk modelin yazdıklarını yine alır.
- **Aynı izin.** Mehterbaşı'nı adıyla seçtiyseniz ve ayar kapalıysa görev başarısız olur. Mehterbaşı o ana kadar yazılanı alır ve karar verir: işi başka bir modele verebilir ya da kendisi yapabilir.
- **Mehterbaşı.** Yerini, görev verebilen sonraki model alır. Sonraki model görev veremiyorsa işi tek başına bitirir.
- **Önceki Mehterbaşı'nın görevleri.** Bitmiş görevler sonuçlarıyla kalır ve yeniden verilmez. Çalışan görevler durdurulur. Yeni Mehterbaşı, bunlarda yazılanları ve sonucu henüz görülmeyen komutun adını alır. Görevleri yeniden verebilir; önce ne yapıldığına bakması söylenir. 8 görev sınırı mesajın tamamı içindir.
- **Planlı takım.** Plan, her görev ve son yanıt ayrı ayrı devredilebilir; burada her deneme sürenin tamamını alır. Yeni plan, sınırına ulaşmış araçları içermez. Takım için ikiden az model kalırsa plan devredilmez ve yanıt sınırın ne zamana kadar sürdüğünü söyler. Mesajdaki `auto` seçimi "Planı başlat"tan sonraki görevler için de geçerlidir.

## Ne görürsünüz?

Yanıtın üstünde bir satır vardır: sınıra kimin, ne kadar sonra ulaştığı ve işi kimin devraldığı. Açınca önceki modelin adımlarını, metnini ve değiştirdiği dosyaları görürsünüz. Planı başka bir Mehterbaşı yazdıysa planda da bu satır vardır. Görevde de aynı satır vardır. Yanıt yazılırken metin yeni modelle baştan başlar ve ekran okuyucu satırı okur. Yanıt, işi bitiren modelin adını taşır.

Veride, yanıtta ve görevde `handovers` bulunur; her değişim için bir kayıt:

```text
{model, to, until, at, seconds, text, steps: [{name, detail, seconds}], changed: [{path, kind}], total}
```

`total` değişen bütün dosyaları sayar. Görevde `changed` burada boştur; dosyaları görevin kendisi söyler. `unsure`, başka bir modelin devralmasını engelleyen açık adımdır; yoksa `""`.

## Nasıl test edilir?

`tests/test_mehteran_handover.py` tek bir betiği üç ayrı araç gibi kullanır; her biri sınırını seçilen bir anda bildirir. Sırayı, yukarıdaki her kuralı, geri almayı, kopyayı, kancaları, arada gönderilen mesajı, "Durdur"u, aynı anda çalışan görevleri, yeni Mehterbaşı'nı ve planlı takımı dener. `tests/mehteran_handover_browser.py` sayfayı denetler.

Claude Code, Codex CLI ya da Antigravity CLI'nin gerçek kullanım sınırı beklenmedi: bu araçların sınırı Mehteran'ın okuduğu biçimde bildirdiği, bu özellik için denenmedi.
