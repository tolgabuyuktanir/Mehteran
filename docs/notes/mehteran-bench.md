# Mehteran Bench

2027-01-01 · Ölçüm ve açık veri önerisi · [Ürün yol haritası](master-roadmap.md)

Mehterbaşı hangi görevde hangi ajan ortamını ve modeli seçerse daha iyi sonuç alıyor?
Bunu yanıtlamak için önce kullanıcının kendi bilgisayarındaki sonuçları ölçeriz.
Ortak bir görev kümesinde deney yapmak ve sonuçları yayımlamak ayrı adımlardır.

## Başlangıç noktası

[0004'teki 1 Ocak 2027 deneyi](../decisions/0004-benchmarks-for-the-lead.md) 17 yanıt çiftini karşılaştırdı.
Benchmark düzeyleriyle ortalama puan 8,0, düzeyler olmadan 7,9 çıktı. Her yöntem yedi çiftte üstün geldi.
Üç çift eşitti. İki yöntem de 115 kod testini geçti. Codex deneye katılmadı.
Ölçüm belirgin bir kalite kazancı göstermedi. Genel benchmark desteği varsayılan olarak kapalı kaldı.

## Faz 1 · Yerel kayıt

Bir görevin birden çok denemesi olabilir. Görev ve denemeleri ilişkilendirerek sakla.
İstemleri ve belge içeriklerini ölçüm kaydına kopyalama.

| Düzey | Kaydedilecek bilgi |
|---|---|
| Görev | Görev türü, strateji, ilk atama, işi tamamlayan ajan ortamı ve model, toplam süre, çağrı ve tekrar sayısı |
| Deneme | Ajan ortamı ve sürümü, model ve sürümü, çaba düzeyi, araçlar, süre, bildirilen kullanım ve maliyet, hata veya devir nedeni |
| Çalıştırma | Tamamlandı, başarısız oldu veya iptal edildi |
| Doğrulama | Her ölçüt için doğrulandı, başarısız veya doğrulanamadı ve dayanak |
| Kullanıcı değerlendirmesi | Açık kabul veya ret, düzeltme talebi, geri alma ve geri bildirim yokluğu |

Örneğin Claude Code kota sınırına ulaşır ve izinli bir yedek olan Antigravity görevi bitirirse panelde **bir görev ve iki deneme**
görünür. İlk denemeye kota sınırı, ikinciye teknik tamamlanma yazılır. Doğrulama son çıktıya bağlanır.
İki denemenin de kullanımı hesaba katılır. Birinin maliyeti bilinmiyorsa toplam eksik gösterilir.
Kullanıcı geri bildirim vermemişse kabul durumu bilinmez.

Panel her oranla birlikte payı ve paydayı gösterir. Doğrulanamayan sonuçlar ve geri bildirim alınmayan görevler ayrıca sayılır.
Kullanıcı yerel kayıtları inceleyebilir, dışa aktarabilir ve silebilir. Varsayılan saklama süresi açık karardır.

## Faz 5 · Seçim yöntemlerini karşılaştırma

1. Aynı görevleri aynı izinler, araçlar ve bütçelerle çalıştır. Mevcut dağıtımı, genel benchmark bilgisini ve yerel geçmişten yararlanan dağıtımı ayrı değerlendir.
2. Görevleri türlerine göre ayır. Yerel modelleri de kapsa. Ajan ortamı, model sürümü veya çaba düzeyi değiştiğinde eski sonuçları ayrı göster.
3. Başarı ölçütlerini denemeden önce belirle. Mümkünse otomatik test kullan. Diğer sonuçları yöntem adını gizleyerek ve sunum sırasını değiştirerek karşılaştır.
4. Kalite, yanıtsız görev, süre, çağrı ve maliyeti birlikte raporla. Örnek sayısını ve belirsizliği göster. Az veriyle kesin bir üstünlük çıkarma.

Mehterbaşı yalnızca izinli adaylar arasında seçim yapar. Yeterli karşılaştırılabilir veri varsa yerel deneyime daha fazla ağırlık verir.
Kullanıcı seçim gerekçesini görebilir. Belirgin kazanç gösterilmeden varsayılan yöntem değişmez.

## Faz 11 · Açık görev kümesi ve gönüllü katkı

İlk küme yapay girdilerden, sürümlü görev tanımlarından ve yeniden çalıştırılabilir kontrollerden oluşur.
Kullanıcı herhangi bir sonuç göndermeden kümeyi çevrimdışı çalıştırabilir.

Paylaşım yalnızca açık kümenin sonuçları için önerilir. Kullanıcı gönderilecek kaydı görür ve her gönderimi açıkça onaylar.

- **Paylaşılabilecek alanlar** görev kümesi sürümü, görev kimliği, yayımlanabilir ajan ortamı ve model sürümü, strateji, doğrulama sonucu, çağrı sayısı, süre ve düzeltme sayısıdır.
- **Kapsam dışında kalanlar** özel görevler, istemler, yanıtlar, belgeler, dosya yolları, kaynak kodu, kişisel bellek, kimlik bilgileri ve ham günlüklerdir.

İlk kabul denemesinde ağ kapalıyken değerlendirme tamamlanmalı. Paylaşım iptal edildiğinde veri gönderilmemeli.
Dışa aktarılan örnek kayıtta yalnızca izin verilen alanlar bulunmalı.
