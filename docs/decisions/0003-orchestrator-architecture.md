# Orkestratör mimarisi: istek, tek politika, üç kayıt, çözümleyici, olaylar ve çıktılar

Tarih: 2026-12-31 · Durum: Kabul edildi, 1. aşama, 2. aşamanın ComfyUI bölümü, 3. ve 4. aşama uygulandı

## Bağlam

Mehteran'ın sözü şu: **yeni bir yapay zekâ çıkınca eklenir ve eldekilerle birlikte çalışır.** Bugünkü kod bunu üç yerde zorlaştırıyor:

- **Yeni parça kod istiyor.** Ajanlar `providers/__init__.py:37` içindeki sabit listede. Adları `providers/` dışında 17 Python ve 7 arayüz
  dosyasında geçiyor. Yerelde tek görsel modeli var ve koda yazılı (`imagegen.py`).
- **Yetenekler iki kapıda eşit değil.** Görsel ve video üretimi yalnızca iş akışında var; sohbetteki bir model bunları kullanamıyor.
- **Kurallar dağınık.** "Yalnızca yerel", "gözetimsiz" ve "ücretli" denetimleri `chat.py`, `engine.py`, `nodes.py` ve `schedules.py` içinde
  ayrı ayrı yazılı. Yeni bir yetenek her kuralı yeniden yazmak zorunda.

Uzmanların ortamlarını başkalarına sunması (Service, Connect, Marketplace) **rafta**. Bu karar onları geliştirmez, yalnızca önlerini kapatmaz.

## Karar

```text
  ARAYÜZ         Sohbet · Proje · İş akışı · Zamanlama
                               │
  İSTEK          Request: kim, kimin adına, nereden, hangi sınırlarla
                               │
  POLİTİKA 1     istek kabul edilir mi?
                               │
  ORKESTRASYON   sohbet turu · iş akışı · ekip · onay · yedek
                               │
  ÇÖZÜMLEYİCİ    bu işi hangi kurulu kaynak yapabilir?
                    ┌──────────┼──────────┐
  KAYITLAR        Ajan       Model     Yetenek      (kimlik kartları)
                    └──────────┼──────────┘
  POLİTİKA 2     bu kaynak, bu istek için, şu anda çalışabilir mi?
                               │
  YUVALAR        ACP · CLI │ Ollama · OpenAI uyumlu │ MCP · ComfyUI · yerleşik
                               │
  SONUÇ          Olaylar (ilerleme, onay, bitti) · Çıktılar (Artifact)
```

### 1. İstek kaydı (`Request`)

Her yürütme değişmez bir kayıt taşır:

| Alan | Anlamı | Bugünkü değerler |
|---|---|---|
| `actor_id` | İşi başlatan | `user`, `schedule:<id>`, `agent:<kart>` |
| `owner_id` | Verinin ve izinlerin sahibi | her zaman `local` |
| `origin` | İşin ilk çıktığı yer | `chat`, `run`, `schedule`, `batch` |
| `workspace_id` | Proje kimliği | proje kimliği ya da boş |
| `memory_scopes` | Okunabilecek hafıza | `personal`, `project` |
| `privacy` | Gizlilik sınırı | boş ya da `local` |
| `access` | Klasör erişimi | `chat`, `read`, `edit` |
| `allow_paid` | İzin verilen ücretli kaynaklar | kart kimlikleri kümesi, varsayılan boş |
| `timeout` | Tek bir yürütmenin üst sınırı (saniye) | adımın ya da turun bugünkü süresi |

- **`actor_id` ile `owner_id` ayrıdır.** Claude, Codex'e görev verince `actor_id` değişir, `owner_id` ve `origin` değişmez. Böylece zamanlanmış
  bir işin alt görevi de gözetimsiz sayılır.
- **`access` sonradan eklendi.** "İzinler genişleyemez" kuralı onsuz denetlenemez.
- **`allow_paid` evet/hayır değil, kümedir.** Bir görsel servisine verilen izin başka bir ücretli servise geçmez. Kullanıcının adıyla seçtiği ya da
  iş akışında adıyla yazılı kaynak izin sayılır; `auto`, yedek ve alt ajan seçimi sayılmaz. Abonelikler ücretli çağrı değildir.
- **`timeout` bütün koşunun süresi değildir.** Bir koşu onay ya da kota için günlerce bekleyebilir.
- `owner_id` için kullanıcı tablosu, oturum açma ya da ayar yapılmaz.

### 2. Üç kayıt, tek kart biçimi

**Ajan**, **Model** ve **Yetenek** kayıtları ayrıdır; üçü de aynı temel kartı kullanır:

| Kart alanı | Örnek |
|---|---|
| `id`, `kind`, `name`, `version` | `comfyui-flux`, `capability` |
| `socket`, `connect` | `acp` ve başlatma komutu; `comfyui` ve akış dosyası |
| `runs` | `local`, `cloud`, `unknown` |
| `cost` | `free`, `subscription`, `paid`, `unknown` |
| `needs` | bellek, disk, gereken yerel araç |
| `trust` | `builtin`, `verified`, `unverified` |
| Ajana özgü | desteklediği erişim düzeyleri, komut, MCP |
| Modele özgü | hangi sunucuda, bağlam uzunluğu, araç çağırabilir mi |
| Yeteneğe özgü | sağladığı tür, ne üretir |
| `reads` | neyi girdi olarak okuyabildiği: `text`, `image`, `audio`, `video` |

- **Bilinmeyen değer en dar biçimde yorumlanır:** `runs: unknown` buluttur, `cost: unknown` ücretlidir.
- **Model kartı "şu sunucudaki şu model" demektir.** Ollama, LM Studio, vLLM ve LiteLLM model değil, modele ulaşılan sunucudur. Sunucu bir kez
  tanımlanır, modelleri ondan keşfedilir. Aynı model iki sunucuda iki karttır: sıkıştırma ve bağlam farklı olabilir, birindeki deneme öbürü için
  geçmez. Claude ve GPT gibi yalnızca bir ajan üzerinden ulaşılan modeller ajan kartının içinde kalır.
- **`reads` olmadan denetim yapılmış sayılmaz.** Videoyu okuyamayan bir modele "videoyu doğrula" görevi verilmez.
- Yerleşik parçaların kartı bugünkü `Adapter` alanlarından üretilir; aynı bilgi iki yerde tutulmaz.
- Kullanıcının eklediği kartlar veri klasöründe JSON dosyasıdır. Anahtar içermezler; anahtarlar bugünkü yerlerinde kalır.
- Yetenek türleri kodda kısa, kapalı bir listedir: `image.generate`, `video.generate`, `speech.synthesize`, `speech.transcribe`. **Var olan bir türe yeni
  kaynak eklemek kod istemez; yeni bir tür eklemek ister.**
- Mevcut `provider/model@effort` yazımı değişmez.

### 3. Çözümleyici (`Resolver`)

İstenen ajanı, modeli ya da yetenek türünü alır; kullanılabilecek kartları sıralı döndürür. Elenen her kart için nedenini de verir.

1. Kullanıcı bir kaynağı adıyla seçtiyse yalnızca o döner. Kullanılamıyorsa neden gösterilir, sessizce değiştirilmez.
2. Politikaya uymayanlar ve kurulu olmayanlar elenir.
3. Kalanlar kullanıcının sırasıyla döner.

Puanlama yapmaz, model çağırmaz ve hiçbir şey çalıştırmaz. Aynı girdiye aynı sonucu verir.

### 4. Politika iki kez çalışır

Tek işlev vardır (`policy.py`): `check(request, card)`. Boş ya da kullanıcıya gösterilecek bir neden döndürür.

- **Başlangıçta:** yapılamayacak iş başlamadan reddedilir.
- **Yürütmeden hemen önce:** arada değişmiş olabilecek her şey yeniden okunur (sunucu artık buluta iletiyor mu, araç oturumu açık mı, kart
  kapatıldı mı).

Alt görev ve yedek, yeni bir `Request` kuramaz; yalnızca `request.narrow(...)` ile türetir. `narrow` bir alanı genişletme isteğini hata sayar.

Politika, bugünkü uygulayıcıların yerine geçmez. Klasör sınırını `folder_guard.py`, komutları `command_guard.py`, anahtar ayıklamayı `guarded_env`
uygulamaya devam eder.

### 5. Yeni parça ekleme

**Bul → kart taslağı → kullanıcı onayı → deneme → kullanım.**

| Yuva | Yetenekler nereden öğrenilir | Deneme |
|---|---|---|
| ACP ajanı | `initialize` yanıtı | kısa yanıt; dosya değiştirmeden ve komut çalıştırmadan önce sorma |
| Ollama, OpenAI uyumlu sunucu | model listesi, `/api/show` | kısa yanıt, araç çağrısı |
| MCP | `tools/list` | bağlantı ve araç listesi |
| ComfyUI | dışa aktarılan akış dosyası | küçük bir çıktı |

- Yeni parça `unverified` başlar. **Denenmemiş bir ajan hiçbir yerde çalışmaz**, sohbette de. (İlk yazımda `chat` düzeyinde çalışabiliyordu; onay tek yerde,
  denemede kalsın diye daraltıldı.)
- Ajan denemede dosya değiştirmeden önce sorduysa klasör düzeylerini (`read`, `edit`) birlikte alır, sormadıysa yalnızca `chat` kalır. Komut için ayrıca
  komuttan önce sorması gerekir. Denemede görülmeyen sayılmaz.
- 0002'nin korumalı alanı eklenen ajanı kapsamaz. Bu yüzden sohbetin korumalı alanı açıkken ajanın komutları reddedilir; yalnızca kullanıcı onu
  kapatırsa çalışır.
- İptal ayrıca denenmez: Mehteran durdurulan ajanın sürecini her zaman kendisi sonlandırır.
- Sürüm her oturumdan önce karşılaştırılır. Değiştiyse çağrı metin gönderilmeden reddedilir ve kart yeniden `unverified` olur.
- Kullanıcının ajanı `runs: unknown`, `cost: unknown` kalır; bunu ne kart ne deneme değiştirir. Bu yüzden yalnızca adıyla seçildiği yerde çalışır.
- Kart güncellenebilir, kapatılabilir ve kaldırılabilir. Kaldırılan karta bağlı bir iş akışı hangi parçanın eksik olduğunu söyler.
- **Deneme güven kanıtı değildir.** Yerel bir ajan, kullanıcının haklarıyla çalışan bir programdır. İlk başlatmadan önce komutun tamamı gösterilir.

### 6. Sonuç: olaylar ve çıktılar

**Olaylar.** Yeni yetenekler beş tür bildirir: `progress`, `text`, `artifact`, `approval`, `done` (`ok`, `failed` ya da `cancelled`; varsa kullanım).
Bu bir veri biçimidir; olay veri yolu ya da yeni bir depo değildir. İş akışının `events` tablosu ve sohbetin adım dosyaları kalır.

**Çıktılar (`Artifact`).** Üretilen her dosyanın türü ve kaynağı yanında taşınır: `kind` (`image`, `audio`, `video`, `document`, `data`), dosya, MIME türü,
üreten kart, isteğin gizliliği. Bugün bir adımın çıktısı yalnızca "metin" ya da "dosya"dır; video adımı görselleri çıkış adının `.image` ile bitmesinden
tanır (`nodes.py:1799`). **Gizlilik çıktıyla birlikte gider:** `local` bir isteğin görseli sonradan bulut modeline verilemez.

### 7. Yerel ajan döngüsü

`local_agent.py` korunur ve Ajan kaydında yerleşik bir kart alır. Yeni özellik eklenmez. Kaldırılması ancak aynı modelle ölçülmüş daha iyi bir
seçenek çıkarsa ayrı bir kararla konuşulur.

### 8. Görsel, ses ve video önceliklidir

Modeli Mehteran çalıştırmaz, var olan açık kaynak çalıştırıcılara bağlanır: stable-diffusion.cpp ve whisper.cpp (bugün var), ComfyUI (yeni). Uzun
işler `asks.py` kalıbını kullanır: araç işi başlatır, sonra sonucu bekler. İş ana Mehteran sürecinde yürür; böylece servis anahtarı araç sürecine
girmez ve bellek isteyen iki iş aynı anda başlamaz.

### 9. Core bağımsız kalır

LiteLLM, DeepSeek Harness ve ComfyUI birer karttır; katman ya da zorunlu bağımlılık değildir. Hiçbiri kurulu değilken Mehteran bugünkü gibi çalışır.
Python tarafı yalnızca standart kütüphaneyi kullanır, sunucu yalnızca `127.0.0.1` dinler.

## Mevcut kod ile hedef arasındaki fark

| Konu | Bugün | Hedef | Fark |
|---|---|---|---|
| İstek kaydı | `chat.Turn.request`, `Engine.step_request` | Tek `Request` | Yapıldı |
| Alt görevin hakkı | `chat._given` | `narrow` | Yapıldı |
| Başlangıç denetimi | `Engine.refusal` | `check` | Yapıldı |
| Yürütme öncesi denetim | Her model çağrısından önce `Ctx.refusal`; görsel ve ses adımlarında `check` | `check` | Yapıldı |
| Ajan ve model | `agents.card()` araçtan ajan, yerel modelden model kartı yapar; ayarlar `ADAPTERS`'ta | İki kayıt | Yapıldı; ayarların yeri değişmedi |
| Yetenek | Görsel ve video için `cards.py` ve `sockets.py`; ses adım türü olarak kalır | Yetenek kaydı | Konuşma kartları kaldı |
| Seçim | `Engine.choose` → `resolver.models` | Çözümleyici | Yapıldı |
| Yeni ajan ekleme | `agents.py`: kart ve deneme | Kart ve deneme | Yapıldı |
| Hafıza | Kişisel bilgiler tek listede ve bütün sohbetlere gidebilir (yalnızca `local` ayrımı var); proje hafızası proje klasöründe | `memory_scopes` | Depolar var, istek düzeyinde kapsam yok |
| Olaylar | İş akışında `events` tablosu ve canlı kayıt; sohbette tur dosyaları | Ortak beş tür | Yeni yetenekler kullanır, eskiler taşınırken geçer |
| Çıktılar | `text` ya da `file`; sohbette yanıtın dosyaları | `Artifact` | Yeni yetenekler `Artifact` verir; metin ve dosya adımları eskisi gibi |
| Ücret | `BILLED_KEYS`, "API key (billed)" ayarı; `auto` ücretli aracı seçmez | `allow_paid` | Yapıldı |

## Taşınacak sorumluluklar

| Sorumluluk | Nereden | Nereye |
|---|---|---|
| İşin sınırlarını taşımak | `Turn`, `Engine.start` parametreleri | `request.py` |
| Gizlilik, ücret ve gözetimsiz kuralı | `chat.py`, `engine.py`, `nodes.py` | `policy.py` |
| Aday bulmak ve sıralamak | `providers/__init__.py`, `chat.py`, `engine.py` | `resolver.py` |
| Bir parçanın ne yapabildiği | `Adapter` alanları, adla yazılmış dallanmalar | `cards.py` |
| Çıktının türü ve kaynağı | çıkış adları, dosya uzantıları | `artifacts.py` |
| Görsel üretme mantığı | `nodes._image` | `images.make()`; adım ve sohbet aracı aynısını çağırır |

Ortak modül beş tanedir ve hepsi küçüktür: `request.py`, `policy.py`, `cards.py`, `resolver.py`, `artifacts.py` (olay türleri de burada).
(`registry.py` adı MCP kayıt listesi için kullanımda.) Yuvaya özgü kod, örneğin
`comfyui.py`, yalnızca kendi aşamasında eklenir. Yuvaların adını bilen tek yer `sockets.py` dosyasıdır: işi sıraya koyar, politikayı yürütmeden
hemen önce sorar ve kartın yuvasına verir.

**Yerinde kalanlar:** iş akışı motoru, `asks.py`, `tool_server.py`, `connections.py`, `checkpoints.py`, `memory.py` deposu, koruma betikleri ve
araçların kendi çağrı kodları.

## Aşamalar ve kabul kriterleri

Her aşama ayrı bir PR'dır ve tek başına yayımlanabilir. (1. aşama ile 2. aşamanın ComfyUI bölümü, kullanıcının isteğiyle `next-features` ile birlikte
birleşti.) İşaretli maddeler testle doğrulandı; ComfyUI ve ACP testleri sahte bir sunucu ve sahte
bir ajan kullanır; gerçek ComfyUI ve tanınmayan gerçek bir ajanla sohbet denenmedi.

**0. Önkoşul.**
- [x] `next-features` birleşir.
- [ ] [0002](0002-command-sandbox.md) içindeki korumalı alan gerçek Claude Code ve Codex ile denenir. *(Claude Code ve Antigravity CLI ile denendi, Codex kaldı.)*

**1. İlk dikey dilim: sohbette yerel görsel.** `Request`, `check`, yetenek kaydı ve çözümleyici yalnızca bu yolun gerektirdiği kadar yazılır.
- [x] Sohbetteki bir model yerel görsel üretir; dosya yanıtın altında görünür ve sonraki mesajlarda Python aracı onu adıyla açar.
- [x] Aynı `images.make()` iş akışı adımında da çalışır; mevcut görsel testleri değişmeden geçer.
- [x] Codex'in çağrı sınırından (yaklaşık 60 saniye) uzun süren bir üretim tamamlanır.
- [x] İkinci bir sohbetin görsel isteği sırada bekler; iptal edilen iş süreci bırakmaz.
- [x] Sohbette ücretli kaynak, `allow_paid` içinde olmadan çalışmaz.

31 Aralık 2026'da bu bilgisayarda (24 GB bellek) sohbetin araç yolu gerçek stable-diffusion.cpp ile denendi: bir görsel 88 saniyede çıktı, ikinci istek
sırada bekledi, durdurulan işten süreç kalmadı. Gerçek bir ajanın aracı kendisinin çağırması denenmedi.

**2. ComfyUI, sonra ses.** Görsel ve video ComfyUI kartlarıyla; konuşma tanıma ve seslendirme bugünkü araçların kartlarıyla gelir.
- [x] ComfyUI'da çalışan ikinci bir model yalnızca kart ve akış dosyasıyla eklenir; **kod farkı sıfırdır.**
- [ ] Bir görsel ve bir video modeli hem sohbette hem iş akışında çalışır. *(Görsel ikisinde de, video yalnızca iş akışında çalışıyor.)*
- [ ] Üretilen görsel, `reads` alanında `image` olan bir modele görev olarak verilebilir; olmayana verilmez.
- [ ] `local` bir isteğin çıktısı bulut modeline ya da servisine gitmez.
- [x] ComfyUI kapalıyken ya da kurulu değilken Mehteran'ın geri kalanı etkilenmez.
- [x] Yalnızca bu bilgisayardaki ComfyUI adresi kabul edilir. Ücretli servis düğümü olan akış `cloud`, yabancı düğümü olan akış `unknown` sayılır.
- [ ] Konuşma tanıma ve seslendirme kartları.

**3. ACP ajanı ekleme.**
- [x] Mehteran'ın bugün tanımadığı bir ACP ajanı kod değişmeden eklenir, denenir ve sohbette yanıt verir.
- [x] **Yeni ajan ile yeni bir yetenek aynı iş akışında birlikte çalışır.** Mimarinin asıl ölçütü budur.
- [x] Mod desteklemeyen ajan hata vermez; yalnızca desteklediği düzeylerde görünür.
- [x] Doğrulanmamış ajan klasör, komut ya da zamanlanmış iş alamaz.

**4. Mevcut yolların taşınması.** Ajan ve model seçimi kayıtlara ve çözümleyiciye geçer; yerel döngü Ajan kaydına girer.
- [x] Eski iş akışları, sohbetler, zamanlamalar ve `provider/model@effort` yazımı değişmeden çalışır.
- [x] Bütün mevcut testler geçer; `test_mehteran_local_agent.py` değiştirilmez. (Eski kuralın yerini taklit eden testler yeni yeri taklit eder.)
- [x] Bir kural yeni yere taşınınca eski kopyası silinir.

Uygulamadaki kararlar:
- Kural `policy.py`'de, seçim `resolver.models()`'ta, kartın kendisi `agents.card()`'dadır. Üçünü `Engine.refusal()` ve `Engine.choose()` birleştirir;
  sohbet, iş akışı, düzenleyici ve ekip listesi yalnızca bu ikisini çağırır.
- `Request`'e bir alan eklendi: `subscriptions`. Kullanıcının "zamanlanmış ve toplu çalıştırmalar aboneliklerimi kullanabilir" yanıtını taşır; `narrow` onu açamaz.
- `config.toml`'daki bir komutun ücretini Mehteran bilmez, ama komutu kullanıcı yazmıştır: adıyla seçilmiş sayılır (`trust: builtin`, `cost: unknown`).
- Bir çalıştırma, her adım için adıyla seçilen modeli (`named`) ve kullanıcının sonradan elle verdiği modeli (`by_hand`) kaydeder. `auto` ile gelen bir araç iş başladıktan
  sonra ücretli olursa çağrıdan önce reddedilir. Eski çalıştırmalarda bu kayıt yoktur; onların modelleri adıyla seçilmiş sayılır.
- Başka bir modelin verdiği görev ücretli araç kullanamaz; ana yanıt için adıyla seçilmiş olması göreve geçmez.

**5. Hafıza kapsamları.**
- [ ] `personal` kapsamı olmayan istek kişisel bilgi almaz; proje hafızası başka projeye gitmez.
- [ ] Mevcut sohbetlerin davranışı, kullanıcı kapsamı değiştirmedikçe aynı kalır.

**Her aşamada geçerli olanlar:**
- [x] Alt görev ve yedek, ana isteğin hiçbir sınırını genişletemez (her alan için test: `test_mehteran_request.py`).
- [x] İş başladıktan sonra `forwards` açılırsa, "yalnızca yerel" istek yürütme öncesinde reddedilir (`test_mehteran_choice.py`).
- [x] Beş ortak modülün hiçbirinde ürün adı geçmez (31 Aralık 2026'da arandı; bunu koruyan bir test yok).
- [x] Yeni bir zorunlu bağımlılık eklenmez.

## Kodla karşılaştırma (31 Aralık 2026)

Seçim ve kural yolu karara uyuyor: sohbet, iş akışı, düzenleyici ve ekip listesi `Engine.refusal()` ile `Engine.choose()` üzerinden geçiyor; kural
`policy.py`'de, seçim `resolver.py`'de. Kapanmamış olanlar:

| Bulgu | Etkisi | Ne zaman |
|---|---|---|
| `Request.memory_scopes` tanımlı ve `narrow` onu koruyor, ama hiçbir kod okumuyor. | Kapsamı daraltmak bugün hiçbir şeyi engellemez. | 5. aşama |
| `Artifact.privacy` yazılıyor, ama hiçbir kod okumuyor. | "Yerel isteğin çıktısı buluta gitmez" kuralını kod değil, buluta geçerken çıkan soru koruyor. O soru yalnızca son yanıt yerel bir modeldense çıkıyor. | 2. aşamanın kalanı |
| `Card.reads` yalnızca ComfyUI denemesinde kullanılıyor. | Görsel okuyamayan bir modele görsel görevi verilmesi engellenmiyor. | 2. aşamanın kalanı |
| `chat.py`'de iki, motorda ve tarayıcı adımında birkaç dal hâlâ `claude` adına bakıyor (oturum kimliği, canlı mesaj, tarayıcı ajanı). | Aynı yeteneği olan yeni bir ajan bunları kullanamaz. | O koda bir sonraki dokunuşta `Adapter` alanına çevrilir |

## Yapılmayacaklar

- Service, Connect, Marketplace; kullanıcı hesabı, uzaktan erişim, kota ve ödeme.
- Kendi model çalıştırma altyapımız ya da harici araçların zaten sunduğu özellikler.
- Genel eklenti çatısı, olay veri yolu, sınıf hiyerarşisi ya da yeni veritabanı.
- Mehteran'ın kendisinin model puanlaması. (Dışarıdaki ölçümleri Mehterbaşı'na bilgi olarak vermek ayrı bir öneridir: [0004](0004-benchmarks-for-the-lead.md).)
- `local_agent.py`'nin silinmesi ya da büyütülmesi.

Kural: bir soyutlama ancak ikinci gerçek kullanıcısı ortaya çıkınca genelleştirilir.

## Değerlendirilen seçenekler

- **Bütün kodu önce yeni katmanlara taşımak:** Reddedildi. Kullanıcıya görünür bir kazanç olmadan bütün yolları aynı anda riske atar.
- **Her yetenek için ayrı bir sohbet aracı yazmak:** Reddedildi. İlk özellik için daha az kod ister, ama her yeni parça yine kod gerektirir.
- **Yalnızca MCP kullanmak:** Reddedildi. MCP araçları tanımlar; ücret, veri çıkışı, bellek ve izin bilgisini ortak biçimde vermez.

## Sonuçlar ve riskler

- **Geçiş süresince iki yol yan yana yaşar.** 4. aşama yapılmazsa kurallar iki yerde kalır ve durum bugünkünden kötü olur.
- **Eklenen ajan, denendikten sonra da işletim sistemi düzeyinde sınırlanmaz.** 0002'nin korumalı alanı ajanın sürecini değil, komutlarını sarar ve yalnızca
  macOS'tadır.
- **Kart yanlış beyan içerebilir.** Bu yüzden bilinmeyen değerler dar yorumlanır ve kullanıcı kartı onaylar.
- **ComfyUI'da özel düğümler yabancı kod çalıştırır.** Mehteran özel düğüm kurmaz. Özel düğümü olan akış denemeden sonra da `unknown` kalır: iş akışında
  adıyla seçilebilir, sohbette ve "yalnızca yerel" işlerde kullanılmaz.
- **Onay tek yerdedir.** Yerel ve ücretsiz olmayan bir kart, Kurulum'daki denemesinden önce hiçbir yerde çalışmaz; kullanıcı ücreti ve veri çıkışını orada
  onaylar. Düğümler denemeden sonra değişirse iş başlamadan reddedilir.
- **Başka bilgisayara yönlendirilen bir yerel port yerel görünür.** Mehteran bunu göremez.
- **Doğrulanmayanlar:** ComfyUI akışlarının karta ne kadar kolay bağlanacağı, gerçek bir ComfyUI ile deneme ve tanınmayan gerçek bir ACP ajanıyla
  deneme ile sohbet. (`initialize` yanıtına Antigravity CLI 1.6.6 ile bakıldı: sürümü, modu ve oturum sürdürmeyi bildiriyor.)
