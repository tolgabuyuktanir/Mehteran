# Mehteran'ın ürün yönü

Tarih: 2027-01-01 · Durum: Kabul edildi

**Multi-Harness & Workflow Orchestration Platform**

*Local-first. Open-source. Model-agnostic.*

## Bağlam

Kullanıcı aynı işte birden çok yapay zekâ aracından yararlanabilir. Örneğin bir araç raporu hazırlar, başka biri
kaynakları denetler. Kullanıcı sonucu düzelttikten sonra aynı yöntemi yeni belgelerle tekrarlamak isteyebilir.

Burada *harness*, bir modelin araçlarını, çalışma döngüsünü ve oturumunu yöneten ajan ortamıdır.
Mehteran bu ortamları ve yerel modelleri birlikte çalıştırır. Kullanıcı sohbetten başlayabilir,
bir projede çalışabilir ve tekrarlanan işi düzenlenebilir bir iş akışına dönüştürebilir.

## Karar

Mehteran açık kaynaklı, yerel öncelikli ve belirli bir modele bağlı olmayan bir orkestrasyon platformu olarak gelişir.
Kod yazmayan kullanıcı temel işi tek bir araçla da bitirebilmelidir. Takım, strateji ve ölçüm ayarları isteğe bağlıdır.

1. **Çekirdek bağımsız çalışır.** Mehteran hesabı, merkezi hizmet veya yeni bir zorunlu altyapı bağımlılığı gerekmez.
   Bulut aracı kendi hesabını isteyebilir. Kurulu yerel kaynaklarla yapılabilen işler çevrimdışı da çalışır.
2. **İzinleri tek politika belirler.** İstek başlarken ve her çağrıdan hemen önce denetim yapılır.
   Alt görev, yedek model, yeniden deneme ve geçmişten başlatılan dal ilk isteğin sınırlarını genişletemez.
   [Komut onayı](0001-shell-access-in-chat.md) ve [korumalı alan](0002-command-sandbox.md) kuralları geçerlidir.
3. **Gizlilik veriyle birlikte taşınır.** Yalnızca yerel bir görevin belgesi, arama sonucu, özeti ve çıktısı yerelde kalır.
   Uygun yerel kaynak kalmazsa görev durur ve kullanıcı nedenini görür.
4. **Kullanıcının seçimi korunur.** Adıyla seçilen kaynak kullanılamıyorsa Mehteran bunu açıklar.
   Otomatik seçimde çözümleyici uygun adayları verir. Mehterbaşı görev dağılımına karar verir ve gerekçesini gösterir.
   [0004](0004-benchmarks-for-the-lead.md) uyarınca ölçümler tavsiye niteliğindedir.
5. **Sonuçlar ayrı izlenir.** Çalıştırmanın bitmesi, ölçütlerin doğrulanması ve kullanıcının sonucu kabul etmesi ayrı kaydedilir.
   Kullanıcı hangi ajanın hangi kaynağa eriştiğini ve hangi işlemi yaptığını görebilir.
   Performans verileri yerelde kalır. Paylaşım her seferinde kullanıcının incelemesini ve açık onayını gerektirir.

## Sonuçlar ve sınırlar

[0003'teki mimari](0003-orchestrator-architecture.md) korunur. Önce gizlilik denetimleri ve güvenilir çalıştırma
tamamlanır. Ölçüm kayıtları bu aşamada başlar. Sohbetten iş akışı oluşturma, kontrol merkezi arayüzünden önce gelir.

[Ürün yol haritası](../notes/master-roadmap.md) aşamaları ve kabul ölçütlerini tanımlar. Aşamalar sürüm taahhüdü değildir.
[Mehteran Bench](../notes/mehteran-bench.md) için ilk hedef yerel ölçümdür. Genel benchmark desteği,
karşılaştırmalı deneyde belirgin yarar görülene kadar varsayılan olarak kapalı kalır.

Uzmanlık paketleri çevrimdışı taşınabilir. Service, Connect, hesap, ödeme ve pazar yeri çekirdeğin kapsamı dışındadır.
[Pazar yeri seçenekleri](../notes/marketplace-strategy.md) ayrı bir ürün kararı gerektirir.
