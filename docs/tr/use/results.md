# Sonuçlar ve geçmiş

Her çalıştırma sonuçlarını, girdilerini ve adımlarını bu bilgisayarda saklar. Bir sonucu sayfada okur, karşılaştırır, düzenler ve dışa aktarırsınız. Önceki çalıştırmaların hepsi **Çalıştırmalar** sekmesindedir.

## Sonucu almak

Çalıştırma bitince sayfası ilk metin sonucunu biçimli olarak gösterir. Üstünde, iş akışının kaydettiği her dosya için bir indirme vardır, örneğin "↓ Word" ya da "↓ Markdown". **Tamamını aç** okuyucuyu açar.

![Sonuç okuyucu](../../assets/screens/tr-reader.png)
*Okuyucuda açık bir sonuç: Biçimli / Düz metin, Düzenle, İndir.*

## Okumak, karşılaştırmak, düzenlemek, dışa aktarmak

- **Okumak.** Okuyucu başlıkları, listeleri, tabloları ve bağlantıları gösterir. **Biçimli** ve **Düz metin** görünümü değiştirir. Arapça, Farsça ya da Urduca paragraflar sağdan sola okunur.
- Çalıştırmanın sayfasındaki **Karşılaştır**, sonucu aynı iş akışının bitmiş başka bir çalıştırmasının aynı sonucuyla yan yana koyar. Farklı paragraflar vurgulanır.
- **Düzenle**, metni canlı önizlemeyle değiştirir. Asıl çıktı hiç değişmez. Kaydettikten sonra okuyucu **Özgün** ve **Düzenlenmiş** seçeneklerini sunar.
- **Dışa aktar**, düzenlenmiş hâli Markdown, Word, HTML, PDF ya da EPUB olarak kaydeder. PDF için Typst, EPUB için Pandoc gerekir. Bkz. [Yerel modeller ve araçlar](local-models.md).

## Yeniden çalıştırmak

**Yeniden çalıştır**, **Çalıştır** bölümünü önceki çalıştırmanın değerleriyle açar. Dosyaları yeniden seçin.

- **Aynı iş akışı.** Şablon sonradan değişse ya da kaldırılsa bile, iş akışının o çalıştırmada kaydedilen hâli kullanılır.
- **Bugünün araçları.** Model çağrıları şu anda var olan araçlarla yapılır.
- **Kaldırılmış şablonlar.** Mehteran kullandığınız hazır şablonların yerel kopyasını saklar; kaldırılmış bir şablonu kayıtlı çalıştırmadan da kurtarabilir.
- **Zamanlamalar** oluşturuldukları sürümü korur. Eski bir zamanlama için kaydedilmiş son çalıştırma, o yoksa güncel şablon kullanılır.

## Çalıştırma geçmişi

**Çalıştırmalar** sekmesi her çalıştırmayı iş akışına göre gruplayarak listeler.

| İstediğiniz | Yapacağınız |
|---|---|
| Bir çalıştırmayı bulmak | İş akışını, çalıştırmanın adını ya da notunu, ana girdisini ya da durumunu arayın. Büyük-küçük harf ve aksanlar fark etmez. |
| Ad vermek | **Adlandır**, çalıştırmaya bir ad ve not verir. |
| Bir çalıştırmayı silmek | Bitmiş çalıştırmanın sayfasındaki **Sil** onu **Çöp kutusu**'na taşır. Oradan geri yükleyebilirsiniz. |
| Diskte yer açmak | **Eski çalıştırmaları sil…**; 30, 90 ya da 365 günden eski bitmiş çalıştırmaları, Çöp kutusu'ndakiler dahil, kalıcı olarak siler. Çalışanlar korunur. |

Kendi klasörünüze kaydettiğiniz sonuçlar çalıştırmayla birlikte silinmez.

## Örnek: grafikli bir alıştırma seti

**Sınav alıştırma seti (SAT, LGS, YKS)** şablonu cevap anahtarıyla özgün sorular yazar.

1. Bir model soruları, ardından cevap anahtarını yazar.
2. İkinci bir adım her soruyu anahtara bakmadan çözer.
3. Üçüncü bir adım ikisini karşılaştırır ve uyuşmayan soruları işaretler. Bu sorular düzeltilir.
4. Seti siz onaylarsınız. Sonra set, cevap seçenekleri yan yana dizilmiş biçimli bir HTML dosyası olarak kaydedilir.

Zor seviyede matematik sorularının yaklaşık yarısında bir grafik, her geometri sorusunda bir şekil vardır. Grafikleri, modelin yazdığı verilerden (bir `figure` bloğu) Mehteran çizer; model çizim kodu yazmaz.

[![Mehteran ile yazılan, denetlenen ve kaydedilen grafikli altı zor SAT Matematik sorusu](../../assets/video/sat-tr.jpg)](https://tolgabuyuktanir.github.io/Mehteran/assets/video/sat-tr.mp4)
*Grafikli altı zor SAT Matematik sorusu: yazıldı, adım adım denetlendi ve HTML olarak kaydedildi (52 saniye, kısaltılmış).*

## Ayrıca bakın

- [Sonuçları okuma ve düzenleme](../reference/reading-results.md)
- [Çalıştırma geçmişi, toplu çalıştırma, paylaşma](../reference/run-history.md)
- [Verileriniz nerede](../help/your-data.md)
