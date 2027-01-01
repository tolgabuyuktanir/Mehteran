# Kullanım sınırları ve model değiştirme

## İş akışında

Bir araç kullanım ya da hız sınırı bildirdiğinde adım başarısız olmaz:

- `auto` adımı, sıranızdaki bir sonraki modele geçer.
- **Yedek model** tanımlı bir adım hemen ona geçer.
- Aksi hâlde adım "kullanım sınırını bekliyor" gösterir ve sınır sıfırlanınca yeniden dener. Bekleme başarısız deneme sayılmaz.

Çalıştırma sayfasında bekleyen ya da başarısız bir adım **Bekle** ve **Başka modelle devam et** seçeneklerini sunar. Döngü elindeki parçaları korur. Bir çalıştırmanın gördüğü sınırı diğerleri de bilir; o araç sıfırlanana kadar onu çağırmazlar.

## Sohbette ve takımda

Otomatik seçimde (`auto`) yanıtı sıranızdaki sonraki model sürdürür. Konuşmayı, o ana kadarki metni ve adımları ve değişen dosyaların adlarını alır; aynı klasörde çalışır. Yanıtın üstünde işi kimin kimden devraldığını görürsünüz; satırı açınca ilk modelin yazdıklarını okursunuz. Takım görevleri de aynı biçimde devredilir.

- **Adıyla seçtiğiniz model değiştirilmez.** Yanıt biter ve sınırın ne zaman sıfırlanacağını söyler. Buna izin verebilirsiniz: Kurulum → Sıra ve izinler → **Sohbette, modeli adıyla seçtiğimde de işi devret**.
- **Bir komut sonuç vermeden çalışmış olabilirse** kimse devralmaz; böylece komut iki kez çalışmaz. Yanıt o komutu söyler. Ne yaptığına bakın, sonra **Başka modelle yeniden dene…** seçeneğini kullanın.
- **Devir ücretli bir şey kullanmaz** ve bu bilgisayardaki bir modelin işi dışarıdaki bir modele gitmez.

Kurallar ve teknik ayrıntılar [Kullanım sınırında devir](../reference/handover.md) sayfasındadır.

## Ne kadar kaldı?

Yan panelin altı her sekmede araçların kullanım sınırından ne kadar kaldığını gösterir: her araç için, sınırına en yakın pencerenin çubuğu ve yüzdesi. Bu pencere bütün araçlarda aynıysa adı **Kalan** sözcüğünün yanındadır. Tıklayınca her pencereyi (5 saat, haftalık) ve sıfırlanmasına kalan süreyi görürsünüz. Bu değerleri Claude Code ve Codex bildirir; Mehteran Claude Code'a birkaç dakikada bir, model çağrısı yapmadan sorar. Araçlar belirteç (token) sayısı değil, yüzde bildirir. Kurulum sekmesinde her aracın kartı tek bir çubuk gösterir (sınırına en yakın pencere). Kartın **Ayrıntılar** bölümü bütün pencereleri ve Mehteran'ın kendi sayımlarını (bugün, son 5 saat, son 7 gün) gösterir. İlk çalıştırmadan itibaren Mehteran bilgisayarın uyumasını engeller; gece boyunca bekleyen bir çalıştırma da devam eder.
