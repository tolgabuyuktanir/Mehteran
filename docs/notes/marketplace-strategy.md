# Uzmanlık paketleri ve pazar yeri

2027-01-01 · Strateji notu · [Ürün kararı](../decisions/0005-product-direction.md)

Bir uzman kendi çalışma yöntemini nasıl paylaşabilir ve bundan gelir elde edebilir?
Temel koşul, dağıtım hizmeti kapansa bile kullanıcının edindiği paketi kendi bilgisayarında kullanabilmesidir.

## Üç parçanın sorumlulukları

| Parça | Sorumluluk | Bağımlılık |
|---|---|---|
| Mehteran çekirdeği | Sohbetleri, ajanları ve iş akışlarını kullanıcının izinleriyle çalıştırır. | Mehteran hesabı veya pazar yeri gerektirmez. |
| Uzmanlık paketi | Ajanlar, takımlar, beceriler, model tercihleri, akışlar, şablonlar ve değerlendirme örneklerini taşır. | Dosya olarak çevrimdışı aktarılabilir. |
| İsteğe bağlı pazar yeri | Paket keşfi, dağıtımı, güncelleme ve olası satış hizmetlerini sunar. | Ayrı ürün kararı gerekir. |

[0003](../decisions/0003-orchestrator-architecture.md) uyarınca Service, Connect ve Marketplace çekirdeğin kapsamı dışında kalır.
[Yol haritasının 10. fazı](master-roadmap.md) paket biçimini kapsar. Pazar yeri için sürüm veya yayın kararı alınmadı.

## Önce çevrimdışı paylaşım

1. Uzman örnek bir işi, gerekli araçları ve başarı ölçütlerini seçer. Dışa aktarmadan önce paketin tam içeriğini görür.
2. Paket kişisel belleği, özel belgeleri, sohbet geçmişini, kimlik bilgilerini ve önceki izinleri dışarıda bırakır.
3. Alıcı sürümü, yayıncıyı, bütünlük denetimini, gerekli modelleri, dış bağlantıları ve izinleri kurulumdan önce görür.
   İçe aktarma işlemi paketin komutlarını çalıştırmaz.
4. Alıcı kendi araçlarını bağlar ve örnek görevi çalıştırır. Eksik bağımlılıklar açıkça gösterilir.
   Paket, alıcının proje izinlerini genişletemez.

**Kabul denemesi.** Bir uzman yapay bir makale ve değerlendirme ölçütleriyle örnek paket hazırlar.
İkinci bilgisayarda yerel bağımlılıklar kuruluyken ağ kapatılır. Alıcı paketi dosyadan yükler, örneği çalıştırır ve sonucu doğrular.
Bulut gerektiren başka bir pakette eksik hizmet açıkça gösterilir. Çevrimdışı aktarım, bulut hizmetinin çevrimdışı çalışacağını garanti etmez.

## Talep doğrulanırsa değerlendirilecek seçenekler

| Seçenek | Nasıl sınanır? | Açık konu |
|---|---|---|
| Doğrudan dosya paylaşımı | Başka bir kullanıcı paketi uzman yardımı olmadan çalıştırabilir mi? | Sürüm ve güncelleme takibi |
| Ücretsiz katalog | Kullanıcı uygun paketi bulup örneği başarıyla tamamlayabiliyor mu? | Yayıncı doğrulama, inceleme ve zararlı paket bildirimleri |
| Ücretli dağıtım | Kullanıcı hangi uzmanlık için ödeme yapmak istiyor? | Lisans, çevrimdışı kullanım, gelir paylaşımı, iade ve destek |

Yerel paketin içeriğinin kopyalanmasını kesin olarak engelleme sözü verilemez.
Uzmanın hangi içeriği dağıtacağı, alıcının hangi hakları edineceği ve güncellemelere nasıl erişeceği açıkça belirtilmeli.

## Ayrı karara bırakılanlar

- Katalog ve satış hizmeti çekirdek projeyle nasıl ilişkilendirilecek?
- Yayıncı kimliğini, paket güvenliğini ve güncellemeleri kim denetleyecek?
- Hizmet kapanırsa kullanıcı hangi dosyalarla yeniden kurulum yapabilecek?
- Lisanslama, gelir paylaşımı, iade ve destek sorumlulukları nasıl bölüşülecek?
