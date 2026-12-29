# Sonuçlar ve geçmiş

**Yeniden çalıştır**, şablon sonradan değişse veya kaldırılsa bile seçilen çalıştırmanın kaydettiği YAML’ı kullanır. Metin alanları geçmişten doldurulur. Dosyaları yeniden seçin. Model çağrıları mevcut araçlarla yapılır.

Mehteran kullanılan hazır şablonların yerel kopyasını saklar. Kaldırılmış bir şablonu kayıtlı çalıştırmadan da kurtarabilir. Yeni zamanlamalar oluşturuldukları sürümü korur. Eski zamanlamalar için önce kaydedilmiş son çalıştırma, o yoksa güncel şablon kullanılır.

- **Sayfada**: çalıştırma bitince ilk metin sonucu çalıştırmanın sayfasında biçimli olarak görünür; iş akışının kaydettiği her dosya için bir indirme vardır ("↓ Word", "↓ Markdown"). **Tamamını aç** okuyucuyu açar. **Yeniden çalıştır**, Çalıştır bölümünü aynı değerlerle açar (dosyalar yeniden seçilir).
- **Okuma**: Markdown sonuç biçimlendirilmiş açılır (başlıklar, listeler, tablolar, bağlantılar). **Biçimli / Düz metin** görünümü değiştirir. Arapça, Farsça ya da Urduca paragraflar sağdan sola okunur.
- **Karşılaştırma**: sonucu, aynı iş akışının bitmiş başka bir çalıştırmasının aynı sonucuyla yan yana koyar. Farklı paragraflar vurgulanır.
- **Düzenleme**: metni canlı önizlemeyle değiştirip kaydedin. Asıl çıktı hiç değişmez; okuyucu bundan sonra "Özgün" ve "Düzenlenmiş" seçeneklerini sunar.
- **Dışa aktarma**: düzenlenmiş hâli Markdown, Word, HTML, PDF ya da EPUB olarak dışa aktarın.

![Sonuç okuyucu](../../assets/screens/tr-reader.png)
*Okuyucuda açık bir sonuç: Biçimli / Düz metin, Düzenle, İndir.*

## Örnek: grafikli bir alıştırma seti

**Sınav alıştırma seti (SAT, LGS, YKS)** şablonu cevap anahtarıyla özgün sorular yazar. Bir model anahtarı yazar, ikinci bir adım her soruyu anahtara bakmadan çözer, üçüncüsü ikisini karşılaştırıp uyuşmayan soruları işaretler; işaretli sorular siz seti onaylamadan önce düzeltilir. Zor seviyede matematik sorularının yaklaşık yarısında bir grafik, her geometri sorusunda bir şekil vardır. Grafikleri modelin yazdığı verilerden (bir `figure` bloğu) Mehteran kendisi çizer; model çizim kodu yazmaz. Set, cevap seçenekleri yan yana dizilmiş biçimli bir HTML dosyası olarak kaydedilir.

[![Mehteran ile yazılan, denetlenen ve kaydedilen grafikli altı zor SAT Matematik sorusu](../../assets/video/sat-tr.jpg)](https://tolgabuyuktanir.github.io/Mehteran/assets/video/sat-tr.mp4)
*Grafikli altı zor SAT Matematik sorusu: yazıldı, adım adım denetlendi ve HTML olarak kaydedildi (52 saniye, kısaltılmış).*

## Çalıştırma geçmişi

**Çalıştırmalar** sekmesi her çalıştırmayı iş akışına göre gruplar. Arama; iş akışı adını, çalıştırmanın adını ve notunu, ana girdisini ve durumunu bulur (büyük-küçük harf ve aksanlar fark etmez). **Adlandır**, çalıştırmaya bir ad ve not verir. **Sil**, bitmiş bir çalıştırmayı klasörüyle birlikte kaldırır. **Eski çalıştırmaları sil…**, 30, 90 ya da 365 günden eski bitmiş çalıştırmaları kaldırır, çalışanları korur.
