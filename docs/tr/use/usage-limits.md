# Kullanım sınırları ve model değiştirme

Her yapay zekâ aracının kendi kullanım sınırı vardır. Bir aracın sınırı dolunca Mehteran işi sıranızdaki sonraki modele verebilir. Bunu yalnızca izin verdiğiniz kadar yapar: adıyla seçtiğiniz bir model sessizce değiştirilmez.

## Sıranızı belirleyin

**Kurulum** → **Sıra ve izinler** bölümünü açın. **Model sırası**, **Otomatik** (`auto`) seçimin yukarıdan başlayarak geçtiği listedir. Otomatik seçim, işi yapabilen ve sınırı dolmamış ilk modeli alır. Siz değiştirene kadar sıra, kurulu araçlardan oluşur.

## Sohbette ve takımda

**Otomatik** seçiliyse yanıtı sıranızdaki sonraki model sürdürür.

- **Ne alır.** Konuşmayı, o ana kadarki metni ve adımları ve değişen dosyaların adlarını alır. Aynı klasörde, aynı ya da daha az yetkiyle çalışır.
- **Ne görürsünüz.** Yanıtın üstündeki bir satır, işi kimin kimden devraldığını söyler. Satırı açınca ilk modelin yazdıklarını okursunuz.
- **Takımda.** Görevler ve Mehterbaşının işi de aynı biçimde devredilir.

Bazen kimse devralmaz:

| Durum | Ne olur | Ne yapabilirsiniz |
|---|---|---|
| Modeli adıyla seçtiniz | Yanıt biter ve sınırın ne zaman sıfırlanacağını söyler. | **Kurulum** → **Sıra ve izinler** bölümünde izin verin: **Sohbette, modeli adıyla seçtiğimde de işi devret** |
| Bir komut sonuç vermeden çalışmış olabilir | Yanıt o komutu söyler; böylece komut iki kez çalışmaz. | Komutun ne yaptığına bakın. Sonra **Başka modelle yeniden dene…** seçeneğini kullanın. |
| Geriye yalnızca ücretli bir model kaldı | Devir hiçbir zaman ücretli bir şey kullanmaz. | Modeli kendiniz seçin. |
| İş üzerinde bu bilgisayardaki bir model çalıştı | İş, bu bilgisayarın dışındaki bir modele gitmez. | Modeli kendiniz seçin. |

## İş akışında

Bir araç kullanım ya da hız sınırı bildirdiğinde adım başarısız olmaz:

- Otomatik seçimli bir adım, sıranızdaki sonraki modele geçer.
- **Yedek model** tanımlı bir adım hemen ona geçer.
- Başka her adım "kullanım sınırı bekleniyor" gösterir ve sınır sıfırlanınca yeniden dener. Bekleme başarısız deneme sayılmaz.

Çalıştırmanın sayfasında, bekleyen ya da başarısız bir adım **Bekle** ve **Başka modelle devam et** seçeneklerini sunar. Döngü elindeki parçaları korur. Bir çalıştırmanın gördüğü sınırı diğerleri de bilir ve sınır sıfırlanana kadar o aracı çağırmaz.

İlk çalıştırmadan itibaren Mehteran bilgisayarın uyumasını engeller. Böylece gece boyunca bekleyen bir çalıştırma devam eder.

## Ne kadar kaldığını görün

Yan panelin altı, her sekmede araçların kullanım sınırından ne kadar kaldığını gösterir. Çubuk ve yüzde, sınırına en yakın pencere içindir. Tıklayınca her pencereyi (5 saat, haftalık) ve sıfırlanmasına kalan süreyi görürsünüz.

- **Kim bildirir.** Bu değerleri Claude Code ve Codex bildirir; belirteç (token) sayısı değil, yüzde olarak. Mehteran Claude Code'a birkaç dakikada bir, model çağrısı yapmadan sorar. Gemini CLI ve Antigravity CLI sınır bildirmez.
- **Kurulum'da.** Her aracın kartı tek bir çubuk gösterir. **Ayrıntılar** bölümünde bütün pencereler ve Mehteran'ın kendi sayımları vardır: bugün, son 5 saat ve son 7 gün.

## Ayrıca bakın

- [Kullanım sınırında devir](../reference/handover.md)
- [Kullanım, model değiştirme ve günlükler](../reference/usage-and-logs.md)
- [Yerel modeller ve araçlar](local-models.md): kullanım sınırı olmayan modeller
