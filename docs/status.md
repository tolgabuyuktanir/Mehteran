# Durum

Son güncelleme: 2027-01-02 · Dal: `main`

## Bitti

- 0.3.0 yayımlandı (30 Aralık): GitHub `v0.3.0` ve npm.
- 0.4.0 yayımlandı (31 Aralık): GitHub `v0.4.0`. İçindekiler:
  - Sohbette komut çalıştırma, onay kartı ve modlar. "Otomatik", Claude Code'un kendi otomatik modunu kullanır. Karar: [0001](decisions/0001-shell-access-in-chat.md).
  - Komutlar için korumalı alan (macOS). Gerçek Claude Code ile denendi. Karar: [0002](decisions/0002-command-sandbox.md).
  - Mesaj, klasörü kullanan başka bir sohbet bitene kadar sırada bekler.
  - Sohbette yerel resim, kullanıcının kendi ComfyUI modelleri ve ACP ajanları. Bir modelin ne yapabileceğine tek kural karar verir (`policy.py`). Karar: [0003](decisions/0003-orchestrator-architecture.md), 1., 3. ve 4. aşama ile 2. aşamanın ComfyUI bölümü.
  - Klasöre dosya gelince çalışan iş akışı, web adresinden iş akışı ekleme, sorun raporu.
  - Belge sitesi ve README (iki dil): sohbet ve projeler iş akışlarıyla eşit düzeyde.
  - GitHub testleri dal başına bir kez çalışır. Dependabot uyarılarının hepsi kapandı.
- 0.4.1 yayımlandı (1 Ocak): GitHub `v0.4.1` ve npm (0.4.0 npm'e çıkmadı). İçindekiler:
  - Korumalı alan bir komutu durdurunca sohbette kart ve kapatma düğmesi.
  - Mesaj kutusu dar ekranda taşmıyor.
  - Antigravity gerçek araçla denendi. Korumalı alanın dışında çalışma isteği artık reddediliyor; önceden sıradan bir komut gibi soruluyordu.
  - Mimari sayfası (iki dil) ve 0003'ün kodla karşılaştırılması.
  - Takım: her görevde modelin neden seçildiği yazar. Codex'in modelleri Mehterbaşı'nın listesine artık giriyor; eski adla (`chatgpt`) saklandıkları için girmiyordu.
- 0.5.0 yayımlandı (2 Ocak): GitHub `v0.5.0`. İçindekiler:
  - Paralel çalışma, 0-4. aşamalar ([0006](decisions/0006-parallel-changes.md)): "Yeniden dene" ve "Düzenle" de sırada bekler; Mehterbaşı araç değil, model seçer; geri alma aynı anda çalışan sohbet ve görevleri ayırır; iki Mehterbaşı birbirini artık kilitlemez; aynı klasördeki ikinci sohbet beklemez, kopyada çalışır ve değişiklikleri yanıt bitince gelir; zorla kapatma klasörü yarım bırakmaz ve kopyadaki işi kaybettirmez; sohbetler birbirinin değiştirdiği dosyaları öğrenir. İç yapısı: [Paralel çalışmanın iç yapısı](tr/reference/parallel-work.md).
  - Kullanım sınırında devir ([0007](decisions/0007-handover-at-a-usage-limit.md)): bir araç sınırına ulaşınca yanıtı, takım görevini ya da Mehterbaşı'nın işini sıradaki sonraki model sürdürür. Adıyla seçilen model için Kurulum'da ayrı bir ayar vardır. Kuralları ve iç yapısı: [Kullanım sınırında devir](tr/reference/handover.md). Gerçek bir kullanım sınırıyla denenmedi.
  - Başvuru sayfalarında iki dilde 16 hareketli çizim (`scripts/docs_figures.py`); uygulamadaki kılavuz da gösterir. Mimari sayfası genişledi: bir mesajın yolu, süreçler, durumun yeri, erken bitişler, haklar. Güvenlik sayfasında komut kararının sırası.
  - Mehteran'la gelen 4 beceri, 2 eklenti ve 10 hazır kanca.
  - Belge sitesi yeniden düzenlendi: üst çubukta üç bölüm (Kılavuz, Nasıl çalışır?, Başvuru), çizimli bir ilk sayfa ve sürüm menüsü; 0.4.1 belgeleri sitenin içinde. Kaldırılan kitap çevirisi uygulamasını anlatan metinler belgelerden çıktı.
- Belgeler baştan yazıldı (2 Ocak, 0.5.0'dan sonra): 67 sayfa, iki dilde, mimariye göre. Teknik bölüm bir isteğin yolunu izler; "İstek ve politika" ile "Model seçimi" yeni sayfalardır. Web sitesinde bir isteğin yolunu oynatan animasyon var; araçların sırasını ve ret nedenlerini `tests/test_mehteran_website.py` kodla karşılaştırır. Giriş sayfasında bir de paralel çalışmanın kaydı var: aynı klasörde beş yazar ve yarıda durdurulan bir iş; aynı test ikisini de koda yeniden yaptırır.

## Sırada

- Paralel çalışma Codex ve Antigravity ile, Windows ve Linux'ta da denenmeli.

- 0003'ün kalanı: konuşma kartları, sohbette video, bellek kapsamları (5. aşama).
- Mehterbaşı'nın görevleri benchmark sonuçlarına bakarak dağıtması ([0004](decisions/0004-benchmarks-for-the-lead.md)): çekirdeği yazıldı, ölçümde belirgin bir kazanç çıkmadı, kapalı duruyor. `codex` kurulunca yeniden ölçülebilir.
- Klasörsüz bir takım görevinde Antigravity bir komut çalıştırmak isterse görev yanıt vermeden biter (ölçümün 34 çalıştırmasında iki kez).
- Mimari denetiminden kalanlar: `memory_scopes`, üretilen dosyanın gizliliği ve `reads` saklanıyor ama denetlenmiyor (0003, "Kodla karşılaştırma").
- Gerçek araçlarla denemek: Codex ile komut onayı ve korumalı alan (`codex` komutu bu bilgisayarda kurulu değil); gerçek bir ComfyUI ve tanınmayan bir ACP ajanı; aynı klasörde iki gerçek sohbetle mesaj sırası.
- README'ye bir proje sohbetini gösteren video. Afiş ve videolar hâlâ yalnızca iş akışlarını gösteriyor.
- Antigravity kalan kullanım göstergesi: `agy usage --json` çıktısının biçimi bekleniyor.
- Proje belleği iyileştirmeleri (öneri): durum dosyasının yaşını göstermek, oturum yeniden başlayınca kaybolan bilgileri düzeltmek, araç başına kuralların tekrarını önlemek.
- Çeviriler: Türkçe ve İngilizce dışındaki 16 dildeki yeni metinler gözden geçirilmeli.

## Açık sorular

- Korumalı alan varsayılan olarak açık ve ağı kapatıyor: `git push` ve `npm install` için kullanıcının onu kapatması gerekiyor. Bir komut durunca sohbet bunu söylüyor ve kapatma düğmesini veriyor. Varsayılan böyle kalsın mı?
- Kuyruk, başka bir sohbete geçince duruyor. Arka planda ilerlemeli mi?
- Araç adımları ekran okuyucuya duyurulsun mu?
- Yerel model ve Gemini CLI komut çalıştırmıyor. Gerekli mi?
- "Bu yanıta ekle" canlı bir Claude hesabıyla doğrulanmadı.
- Ortak bellekte etkin kayıt var mı? Antigravity oturumuna hiç kayıt gelmedi; nedeni doğrulanmadı.
