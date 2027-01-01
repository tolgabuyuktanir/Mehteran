# Mehteran ürün yol haritası

2027-01-01 · [Ürün kararı](../decisions/0005-product-direction.md) · [Güncel durum](../status.md)

İlk hedef, kullanıcının bir işi sohbette güvenle tamamlayıp aynı yöntemi başka girdilerle tekrarlayabilmesi.
Bu plan ürünün geliştirme sırasını gösterir. [ROADMAP.md](../../ROADMAP.md) katkıda bulunmak isteyenler için somut işleri listeler.

Faz numaraları önerilen sırayı gösterir. Her faz kendi kabul ölçütleriyle ayrı yayımlanabilir.
Önkoşullar, önceki fazlardan hangi sonuçlara ihtiyaç duyulduğunu belirtir.
P0 ilk teslimleri, P1 bunları izleyen ürün özelliklerini, P2 gelişmiş kullanımı, P3 gönüllü açık veri çalışmasını kapsar.

## Faz 0 · Gizlilik, yetkiler ve gerçek araç testleri · P0

[0003'ün kod incelemesinde](../decisions/0003-orchestrator-architecture.md) kalan üç denetimi tamamla.
Sohbet, iş akışı, takım ve yedek model yollarında aynı kuralları uygula.

- [ ] `Request.memory_scopes` kişisel belleği kapsam dışında bırakırsa modele kişisel bilgi gitmez. Bir proje diğerinin belleğini okuyamaz.
- [ ] `Artifact.privacy` yerel bir çıktının sonraki adımda buluta gitmesini engeller. `Card.reads` girdi türünü desteklemeyen modeli eler.
- [ ] Gerçek Codex ile komut onayını ve macOS korumalı alanını, ComfyUI ile üretimi ve yeni bir ACP ajanıyla yetki sınırlarını doğrula.
- [ ] Aynı klasörü kullanan iki gerçek sohbette ikinci düzenleme beklemez, kopyada çalışır ([0006](../decisions/0006-parallel-changes.md)); iki değişiklik de kaybolmaz. Klasörsüz Antigravity görevinde reddedilen komut yanıtsız kalmaz.

## Faz 1 · Doğrulama, bütçe ve güvenli görev devri · P0

Faz 0'ın denetimlerini her denemede çalıştır. İş akışındaki denetle ve düzelt adımından yararlan.
Sohbet ve takım görevlerinde de başarı ölçütlerini başlamadan belirle. [Ölçüm kayıtlarını](mehteran-bench.md) burada başlat.

- [ ] Her ölçüt için doğrulandı, başarısız veya doğrulanamadı sonucu ve dayanağı görünür. Son denetimde sorun kaldığında teknik tamamlanma bunu gizlemez.
- [ ] İlk atama, her deneme, işi tamamlayan model ve kullanıcı kabulü ayrı kaydedilir. Kota nedeniyle devirde tek görev ve iki deneme görünür. (Kota bölümü yazıldı: [0007](../decisions/0007-handover-at-a-usage-limit.md).)
- [ ] Yeniden denemeler aynı süre, çağrı ve maliyet bütçesini tüketir. Sınır dolunca yeni çağrı başlamaz. Maliyeti bilinmeyen çağrı ücretsiz sayılmaz.
- [ ] Dosya yazan, komut çalıştıran, dış sistemi değiştiren veya ücret doğuran işlem otomatik tekrarlanmaz. Sonucu belirsiz işlem kullanıcıya gösterilir. (Kullanım sınırındaki devir için yazıldı.)
- [ ] Bağlantı kesilince yalnızca izin verilen ve işi yapabilen yerel yedek kullanılabilir. Adıyla seçilen kaynak sessizce değişmez.

## Faz 2 · Sohbetten iş akışı oluşturma · P0

Faz 1'deki ölçütleri ve başarılı adımları kullan. Tekrarlanan işleri saptayıp kullanıcıya düzenleyebileceği bir taslak öner.

- [ ] Taslak değişken girdileri, adım sırasını, model tercihlerini, kullanıcı düzeltmelerini, denetimleri ve çıktı biçimini içerir.
- [ ] Kullanıcı taslağı inceleyip düzenleyebilir veya vazgeçebilir. Taslak hazırlamak önceki işlemleri yeniden çalıştırmaz.
- [ ] Bir makale incelemesinden türetilen akış ikinci makaleyle çalışır. İlk makalenin metni, kişisel bilgiler ve eski onaylar taşınmaz.

## Faz 3 · Orkestrasyon kontrol merkezi ve kullanım paneli · P1

Faz 1'in kayıtlarını mevcut kullanım ve canlı etkinlik verileriyle birleştir. Kullanıcı özetten tek bir denemeye kadar inebilir.

- [ ] Günlük, haftalık ve aylık görünümde görev türü, model, ajan ortamı ve yerel veya bulut kullanımı filtrelenebilir.
- [ ] Görev sayısı, çağrılar, süre, doğrulama ve kabul oranları ayrı görünür. Sağlayıcının bildirmediği token, maliyet ve kota değerleri “bilinmiyor” olarak gösterilir.
- [ ] Canlı görev haritası ajanları, bağımlılıkları, bekleyen onayları ve hataları gösterir. Kullanıcı ara sonucu inceleyebilir, görevi durdurabilir, yönlendirebilir veya devredebilir.
- [ ] Kullanıcı bir görevden erişilen kaynaklara ve yapılan işlemlere ulaşabilir. Özet sayıları tekil kayıtlarla tutarlıdır.

## Faz 4 · Yerel RAG, bellek ve bağlam · P1

Faz 0'ın kapsam denetimlerini mevcut yerel belge indeksine, anahtar kelime ve anlamsal aramaya uygula.
Kullanıcı koleksiyonları projelere, ajanlara ve iş akışlarına bağlayabilir.

- [ ] Kişisel, proje, ajan, takım, görev ve deneyim belleği ayrı yönetilir. Bağlam sıkıştırıldığında kaynak, karar ve gizlilik sınırları korunur.
- [ ] Kullanıcı yerel embedding modelini seçebilir, indeksi yenileyebilir ve silebilir. Hibrit arama çevrimdışı çalışır ve kaynak dosyayı, varsa sayfayı gösterir.
- [ ] Kullanıcı gönderilecek bağlamı önceden görebilir. İzin dışı koleksiyon aramada görünmez. Yerel indeksleme buluta gönderim izni vermez.

## Faz 5 · Deneyimden öğrenen Mehterbaşı · P1

Faz 1'in yerel verilerini [0004'teki](../decisions/0004-benchmarks-for-the-lead.md) seçim gerekçesine ekle.
Görev türü, yetenekler, kullanıcı düzeltmeleri, geri alınan değişiklikler, doğrulama, kota ve maliyeti birlikte değerlendir.

- [ ] Kullanıcı seçimin gerekçesini, örnek sayısını ve ölçüm tarihini görür. Sürüm değişince eski sonuçların geçerliliği yeniden değerlendirilir.
- [ ] Kişisel değerlendirme setleriyle yerel modeller de karşılaştırılabilir. Ölçüm eksikliği düşük başarı sayılmaz.
- [ ] Genel benchmark verisini görüntüleme ve isteğe bağlı yenileme, [karşılaştırmalı deneyde](mehteran-bench.md) belirgin kazanç gösterilirse açılır. Çözümleyici puanlama yapmaz.

## Faz 6 · Ses, video ve görsel görevleri · P1

Faz 0'ın girdi ve çıktı denetimleriyle 0003'ün kalan medya işlerini tamamla.

- [ ] Konuşma tanıma ve seslendirme yetenek kartlarıyla kullanılabilir. Görsel ve video hem sohbetten hem iş akışından üretilebilir.
- [ ] Bir çıktıyı yalnızca türünü okuyabilen ve gizlilik koşulunu sağlayan model denetleyebilir. Uzun üretim iptal edilince kaynaklar serbest kalır.

## Faz 7 · Uzman ajanlar ve kalıcı takımlar · P1

Faz 4'ün bellek ve koleksiyon izinlerini ajanlara bağla. Rolü, talimatları, araçları, tercih edilen modelleri, yedekleri ve başarı ölçütlerini kaydet.

- [ ] Model değişince ajanın rolü, bilgisi ve izin sınırları korunur. Takım şablonu yeni bir projede eski proje verilerini açmaz.
- [ ] Takım görev bağımlılıklarını tanımlar. Ajanlar yalnızca alıcının erişebildiği bilgileri paylaşır. Kullanıcı takımın performans geçmişini görebilir.

## Faz 8 · Stratejiler, simülasyon ve arka plan görevleri · P1

Faz 1'in bütçelerini ve Faz 3'ün canlı görünümünü kullan. Faz 7'deki takımlara otomatik, hızlı, ekonomik, titiz,
münazara, yarışma, uzlaşma ve yalnızca yerel çalışma seçenekleri sun.

- [ ] Simülasyon hiçbir adımı çalıştırmadan görevleri, modelleri, tahmini çağrıları, izinleri ve dışarı çıkabilecek verileri gösterir.
- [ ] Çoklu ajan değerlendirmesinde bağımsız görüşler, doğrulama, çelişkiler ve nihai sonuç görünür. Kullanıcı hangi modelin hangi önerisinin neden kabul veya reddedildiğini görebilir.
- [ ] Bağımsız kuyruk önceliği, bağımlılıkları, klasör kilidini, RAM ve GPU kapasitesini gözetir. Arka planda süren görev başka sohbete geçince onay sınırlarını korur.

## Faz 9 · Çalıştırma geçmişinde dallanma ve sürümleme · P2

Faz 1'in güvenli tekrar kurallarını ve Faz 2'nin iş akışlarını kullan. Mevcut sürdürme ve ara sonuç saklama
özelliklerini genişlet. LangGraph Time Travel'daki kayıt noktasından sürdürme, tekrar ve dallanma yaklaşımını örnek al.

- [ ] Kullanıcı iş akışının sürümünü ve kayıt noktasını seçip başka bir modelle yeni dal başlatabilir. İlk çalıştırma korunur.
- [ ] Uyumlu önceki sonuçlar yeniden kullanılır. Değişen girdiye bağlı adımlar yeniden değerlendirilir. Eski onaylar yeni dala geçmez.
- [ ] İki dalın çıktıları, doğrulama sonuçları ve harcadıkları kaynaklar karşılaştırılabilir.

## Faz 10 · Taşınabilir uzmanlık paketleri · P2

Faz 7'nin ajanlarını ve takımlarını, Faz 9'un sürümlü iş akışlarını, becerileri, şablonları ve örnek değerlendirmeleri tek pakette taşı.

- [ ] İçe aktarmadan önce sürüm, bağımlılıklar, izinler, dış bağlantılar, bütünlük ve yayıncı doğrulama durumu görünür.
- [ ] İki bilgisayar arasında çevrimdışı aktarım kişisel belleği, gerçek proje verilerini ve kimlik bilgilerini taşımaz.
- [ ] Yerel bağımlılıkları kurulu örnek paket [pazar yerine](marketplace-strategy.md) bağlanmadan çalışır.

## Faz 11 · Mehteran Bench ve gönüllü açık veri · P3

Faz 1'in ölçüm biçimini ve Faz 5'in deney yöntemini [açık değerlendirme setine](mehteran-bench.md) uygula.

- [ ] Aynı sürümdeki yapay görevler farklı bilgisayarlarda aynı ölçütlerle çalıştırılabilir.
- [ ] Paylaşılacak alanlar önceden görünür. Kullanıcı onay vermediğinde hiçbir sonuç gönderilmez. Özel çalışma içeriği dışa aktarılan sonuçta bulunmaz.

## Bütün fazlarda

- Yerel çalışma, izinler ve kullanıcı tercihleri strateji, devir ve tekrar sırasında korunur.
- Kullanıcı belleğini, indekslerini, görev geçmişini ve performans kayıtlarını dışa aktarabilir ve silebilir.
- Temel işlem kod yazmadan yapılabilir. Gelişmiş seçenekler gerektiğinde açılır.

## Açık kararlar

- Performans kayıtları varsayılan olarak ne kadar saklanacak?
- Başka sohbete geçildiğinde kuyruk varsayılan olarak ilerleyecek mi?
- [Pazar yeri ve uzman ekonomisi](marketplace-strategy.md) çekirdekle nasıl ilişkilendirilecek? Bu çalışma fazların dışında yürütülür.
