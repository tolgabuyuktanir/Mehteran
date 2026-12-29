# Kullanım sınırları ve model değiştirme

Bir araç kullanım ya da hız sınırı bildirdiğinde adım başarısız olmaz:

- `auto` adımı, sıranızdaki bir sonraki modele geçer.
- **Yedek model** tanımlı bir adım hemen ona geçer.
- Aksi hâlde adım "kullanım sınırını bekliyor" gösterir ve sınır sıfırlanınca yeniden dener. Bekleme başarısız deneme sayılmaz.

Çalıştırma sayfasında bekleyen ya da başarısız bir adım **Bekle** ve **Başka modelle devam et** seçeneklerini sunar. Döngü elindeki parçaları korur. Bir çalıştırmanın gördüğü sınırı diğerleri de bilir; o araç sıfırlanana kadar onu çağırmazlar.

Yan panelin altı her sekmede araçların kullanım sınırından ne kadar kaldığını gösterir: her araç için, sınırına en yakın pencerenin çubuğu ve yüzdesi. Bu pencere bütün araçlarda aynıysa adı **Kalan** sözcüğünün yanındadır. Tıklayınca her pencereyi (5 saat, haftalık) ve sıfırlanmasına kalan süreyi görürsünüz. Bu değerleri Claude Code ve Codex bildirir; Mehteran Claude Code'a birkaç dakikada bir, model çağrısı yapmadan sorar. Araçlar belirteç (token) sayısı değil, yüzde bildirir. Kurulum sekmesinde her aracın kartı tek bir çubuk gösterir (sınırına en yakın pencere). Kartın **Ayrıntılar** bölümü bütün pencereleri ve Mehteran'ın kendi sayımlarını (bugün, son 5 saat, son 7 gün) gösterir. İlk çalıştırmadan itibaren Mehteran bilgisayarın uyumasını engeller; gece boyunca bekleyen bir çalıştırma da devam eder.
