# Kullanım sınırında iş devredilir

Tarih: 2027-01-01 · Durum: Kabul edildi ve yazıldı

## Bağlam

İş akışında `auto` adımı, aracı kullanım sınırına ulaşınca sonraki modele geçiyordu. Sohbette ise yanıt hatayla bitiyordu. Yapılmış iş klasörde
kalıyor, ama onu sürdürecek modele kimse ne yapıldığını söylemiyordu. Takımda görevin yazdıkları Mehterbaşı'na ulaşmıyordu.

## Karar

1. Devir yalnızca kullanım sınırında olur. Başka hatalarda model değiştirmek nedeni gizler.
2. `auto` seçimi devir için izin sayılır. Adıyla seçilen model sessizce değiştirilmez; bunun için ayrı bir ayar vardır ve kapalı gelir.
3. Sonucu görülmeyen bir komut ya da bağlantı aracı varsa devir olmaz. İkinci bir `npm publish`, duran bir yanıttan daha kötüdür.
4. Yanıtın tamamını yeni model yazar. İlk modelin metni yanında saklanır, yanıta eklenmez.
5. Yeni modelin hakları yeniden denetlenir. Ücretli kullanım yoktur; bu bilgisayardaki iş dışarı çıkmaz.
6. Her araç bir mesajda ya da görevde bir kez denenir. Böylece devir sonsuza kadar dönemez.

## Düşünülüp bırakılanlar

- **İki metni birleştirmek.** İlk metin cümlenin ortasında bitebilir; iki model birbirini yineler ya da birbiriyle çelişir.
- **Oturumu taşımak.** Araçların oturum biçimleri farklıdır ve belgelenmemiştir. Metin, adımlar ve dosya adları yeter; yeni model dosyalara kendisi bakar.
- **Sohbette sınırın açılmasını beklemek.** İş akışı bekleyebilir; sohbetin başında ise bir insan vardır.
- **Komut çıktılarını da vermek.** Uzundur, gizli bilgi içerebilir ve eskimiş olabilir.

## Sınırlar

- Gerçek bir kullanım sınırı beklenmedi; testler sahte araçlarla çalışır.
- "Başka modelle yeniden dene…" yarım kalan işi yeni modele anlatmaz; mesajı yeniden yanıtlatır.

Kurallar ve iç yapı: [Kullanım sınırında devir](../tr/reference/handover.md).
