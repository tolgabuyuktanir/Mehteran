# Kullanım, model değiştirme ve günlükler

Mehteran model çağrılarını sayar, yapay zekâ araçlarının sınırlarınız hakkında bildirdiklerini gösterir ve her adım için canlı bir günlük yazar. Bir adımın modeli durursa işi başka bir model devralabilir.

**Mimarideki yeri:** Orkestrasyon sayar, bekler ve model değiştirir; günlük, çalıştırmanın Sonuç parçasındandır ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/usage.py`, `engine.py`, `failures.py`, `livelog.py`, `toolstream.py` ve `ui/live.js`. **Kullanımı:** [Kullanım sınırları](../use/usage-limits.md).

## Bir adımın modeli durunca

Bu bölüm iş akışı adımları içindir. Sohbet beklemez: sonraki model yanıtın içinde devralır ya da yanıt biter ([Kullanım sınırında devir](handover.md)).

### Kullanım sınırında

1. Yedek modeli olmayan adım, sınır sıfırlanana kadar bekler. Araç bir saat bildirmezse adım `quota_wait_minutes` (30) dakika sonra yeniden dener. `quota_max_hours` (24) saat sonra vazgeçer.
2. Yedek modeli olan adım hemen ona geçer ve olay günlüğü bunu yazar (`event_switched_auto`).
3. Yedek model de sınır bildirirse adım bekler.

Adım beklerken siz de başka bir model seçebilirsiniz.

### Bir hatadan sonra

Model tümüyle başarısız olursa, yani son denemesi de hata verir ya da süresi dolarsa, yedek model adımı bir kez dener (`event_switched_failed`). `auto` kullanan bir adım da aynı biçimde model sıranızdaki sonraki araca geçer.

İki durumda başka model denenmez: bir sitede işlem yapmış olabileceği için ajan adımı (`ai.agent`) ve bir modele sormadan başarısız olan adım.

### Yinelenmeyen hatalar

Bazı hatalar aynı modelle yine çıkar (`mehteran/failures.py`):

- Oturum kapanmıştır.
- Hesapta kredi kalmamıştır. Bu bir kullanım sınırı değildir: adım sıfırlanmayı beklemez.
- Metin çok uzundur.
- Araç modeli tanımıyordur.
- Araç kurulu değildir.

Mehteran böyle bir çağrıyı yinelemez. Öteki model hemen devralır ya da adım başarısız olur. Çalıştırma sayfası o zaman bu hata türü için ne yapılacağını söyler.

### Yedek model

Adım onu `retries` yanında adlandırır; yazılmadıkça kapalıdır: `fallback_provider: gemini/gemini-2.5-pro` ya da `provider` türünde bir girdi, `"{{inputs.backup}}"`. Düzenleyicide, adımın gelişmiş ayarlarındaki **Yedek model** alanıdır. Onu yalnızca yapay zekâ adımları ve modele soran koşullar alır. İş akışının denetimi, öteki adımlarda onu, ayrıca sağlayıcı adı olmayan adları reddeder.

### Elle değiştirme

Kullanım sınırı bekleyen, başarısız olan, iptal edilen ya da yarıda kalan bir adım **Bekle** (varsayılan) ve **Başka modelle devam et** seçeneklerini sunar. `POST /api/runs/<çalıştırma>/nodes/<düğüm>/switch` aynı işi yapar.

- Yeni model yapılandırılmış olmalıdır. "Yalnızca bu bilgisayardaki modeller" ile başlayan bir çalıştırma yalnızca yerel modelleri sunar. Adım yerel bir modelden buluttaki bir modele geçecekse sayfa önce size sorar.
- Bekleyen adım yeni modelle hemen yeniden çalışır. Ötekiler yeniden denenir.
- Çalıştırma yeni modeli saklar (çalıştırmanın `providers` alanı) ve olaylarda "Model değiştirildi: {old} → {new}" yazar.

Model nasıl değişirse değişsin, döngü elindeki parçaları korur; çünkü bir parçanın yanıtı modele göre değil, istemine göre saklanır. Politika her denemeden ve her çağrıdan önce yeniden sorulur; model değiştirmek yeni bir hak vermez.

## Mehteran neyi sayar?

Bir çalıştırmanın ya da sohbetin her model çağrısı `calls` tablosunda bir satırdır: sağlayıcı, model, başlangıç, saniye ve sonuç. Sonuç `ok`, `failed`, `quota` ya da `aborted` olur; sınırda ne zamana kadar sürdüğü de yazılır. `GET /api/usage` her sağlayıcının sayılarını verir:

```text
{generated, refreshing, providers: [{provider, tool ("claude"|"codex"|"gemini"|"antigravity"|"ollama"|null), configured,
  calls, ok, failed, quota, aborted, seconds, last_call,
  windows: {today|5h|7d: {calls, ok, failed, quota, aborted, seconds}}, models: {<model>: {...aynı sayılar}},
  last_quota: {at, until, message}|null, resets_at (until, gelecekte olduğu sürece)|null,
  tool_reported: {...}|null,
  setup_quota: <Kurulum'daki son model denemesinin sınırı>|null}]}
```

## Araçlar ne bildirir?

`tool_reported` yalnızca bir aracın sınırlarınız hakkında kendi söylediğidir. Araçlar token sayısı değil, yüzde bildirir. `null` bilinmiyor demektir; arayüz o zaman Mehteran'ın kendi sayılarını gösterir.

| Araç | Değer nereden gelir? |
|---|---|
| Codex | Oturum günlüklerinde sınır içeren en yeni kayıttan (`~/.codex/sessions/**/rollout-*.jsonl` ya da `$CODEX_HOME` altı) |
| Claude Code | Yazdırma kipinde `/usage` komutuna verdiği, model çağrısı gerektirmeyen yanıttan; ayrıca her iş akışı çağrısının `rate_limit_event` olayından |
| Gemini CLI, Antigravity CLI, Ollama | Bir şey bildirmez (`null`) |

### Codex

```text
{source: "codex-session-log", observed_at, plan, limit_reached,
 windows: [{name: "primary"|"secondary", used_percent, window_minutes, resets_at, expired}]}
```

`primary` 5 saatlik, `secondary` haftalık penceredir. `expired`, pencerenin o zamandan beri sıfırlandığını söyler. Mehteran'ın kendi `codex exec` çağrıları `--ephemeral` ile çalışır ve oturum günlüğü yazmaz. Bu yüzden değer, Codex'i son etkileşimli kullanışınızdan gelir. Kimlik bilgisi dosyası okunmaz.

### Claude Code

```text
{source: "claude-usage-command" | "claude-rate-limit-event", observed_at,
 windows: [{name: "five_hour"|"seven_day"|"seven_day_model", model, utilization (0–1), resets_at}]}
```

- `model`, tek bir modelin haftalık penceresi olan `seven_day_model` içindir.
- Son yanıt 5 dakikadan eskiyse `GET /api/usage`, Claude Code'a arka planda yeniden sorar ve `refreshing: true` der.
- **Kullanımı kontrol et** hemen sorar (`POST /api/usage/probe/<sağlayıcı>`, yalnızca bir Claude sağlayıcısı için).
- `/usage` komutunu bilmeyen bir Claude Code'a, yalnızca siz **Kullanımı kontrol et** ile sorunca, en küçük modelle tek kelimelik bir çağrı yapılır.

## Ne kadar kaldığını nerede görürsünüz?

Arayüz bir pencereden ne kadar kaldığını gösterir: yüzde 100 eksi aracın bildirdiği kullanılan pay.

| Yer | Ne gösterir? |
|---|---|
| Yan panelin altı | Her araç için, sınırına en yakın pencerenin çubuğu ve yüzdesi. Tıklayınca bütün pencereler ve **Yenile** açılır |
| Kurulum'da bir yapay zekâ aracının kartı | Sıfırlanmaya kalan süreyle tek bir çubuk; bütün pencereler **Ayrıntılar** altında |
| **Ayrıntılar** → **Kullanım** | Mehteran'ın kendi sayıları (bugün, son 5 saat, son 7 gün), geri sayımıyla son kullanım sınırı ve Claude Code için **Kullanımı kontrol et** |
| Çalıştırma formu ve bir adımın model seçimi | Aracın yanında kısa bir ipucu: "5 saat: %54 kaldı" |

- Renk, kullanılan pay %80 olunca uyarır. %95'ten sonra ya da sınırda hata rengi olur.
- Pencerenin adı, yalnızca bütün araçlarda aynıysa **Kalan** sözcüğünün yanında durur. 5 saatlik pay ile haftalık pay tek bir ölçek değildir.

## Canlı günlük

Bir adım çalışırken `nodes/<düğüm>/log.txt` dosyasına, çalıştırmanın dilinde yazar:

- denemeleri, beklemeleri ve model değişikliklerini,
- her model çağrısını ve yanıtını,
- 30 saniyede bir "hâlâ çalışıyor" satırını,
- bir döngünün parçalarını, her satırı etiketiyle (`part 3: `).

Bir günlük en çok 2 MB olur. Açıkça gizli olan değerlerin yerine `[hidden]` yazılır: `sk-…` ve `Bearer …` ile Google, GitHub, GitLab, Slack, AWS, Hugging Face ve Stripe anahtarları ve JWT'ler. Metin bütün satırlar hâlinde yazılır; böylece gizli değer bütün olarak maskelenir. Uzun bir satır, sondan bir önceki kelimesine kadar yazılır.

### Her araç çalışırken ne gösterir?

| Araç | Günlükte |
|---|---|
| Ollama | Yanıt, model yazdıkça |
| Antigravity CLI | Yanıt, yazıldıkça; başarısız bir sonucun hata satırı da |
| Claude Code | Her mesajın metni geldikçe; her araç kullanımı kısa bir satır olarak (`· tool: Read`) |
| Codex | Yanıt, sonda. Klasörde çalışan bir sohbette yazıldıkça görünür |
| Gemini CLI | Yanıt, sonda |
| Sizin eklediğiniz bir ajan | Metni ve araç kullanımları, geldikçe |
| Komutuyla verilen bir sağlayıcı | Yanıt, sonda |

Uyarlayıcı, aracın çalışırken standart çıktıya yazdığını iletir (`mehteran/providers/base.py` içinde `on_output`); `mehteran/toolstream.py` olayları metne çevirir. Ham JSON ve Codex'in standart hataya yazdıkları gösterilmez. Adımın aldığı yanıt, günlük olmasa da aynı olurdu. Akan metin zaten yanıtla bitiyorsa yanıt ikinci kez yazılmaz.

## Arayüz ne gösterir?

Kodu `mehteran/ui/live.js` dosyasıdır.

### Çalıştırma sayfası

- Bütün çalıştırma için bir ilerleme çubuğu; her adım için süresi, denemeleri ve neden beklediği.
- Seçili adımın, yoksa o anda çalışan adımın canlı günlüğü. Sona kendiliğinden kayar, yukarı kaydırınca durur (**Duraklatıldı · sona git**). **Kopyala** onu kopyalar.
- Adımın paneli, model değişikliklerini listeler.

### Üst çubuk

Üst çubuk o anda çalışanları, yani çalıştırmaları ve sohbet yanıtlarını gösterir ("2 çalışıyor"); bir şey kullanım sınırı beklerken uyarı rengindedir. Tıklayınca listelenirler; her birinin bir bağlantısı ve bir durdurma düğmesi (■) vardır. Bir şey çalışırken 4 saniyede bir, yoksa 20 saniyede bir sorar; pencere gizliyken dört kat seyrek sorar.

### Akışlarım

- **Son çalıştırmalar** son 5 çalıştırmayı gösterir; bir toplu çalıştırmanınkiler bir kez sayılır. Her birinde adı ya da ana girdisi, iş akışı, zamanı ve durumu, başarısız olanda hatanın ilk satırı da yazar. Biri bitmemişken liste, sayfa görünürse 5 saniyede bir yenilenir.
- **Sonuçlar** bitmiş, **Aç** bitmemiş bir çalıştırmayı açar. **Yeniden çalıştır**, çalıştırma formunu aynı değerlerle açar. **Tüm çalıştırmalar**, Çalıştırmalar sekmesini açar.
- **Favoriler** yıldızlı iş akışlarıdır. `<veri>/configurations/library.json` içinde saklanırlar.
- Çalıştırma formundaki **Geçen seferki gibi**, bu iş akışının son değerlerini doldurur: modeller, seçimler ve metinler. Bunlar bu tarayıcıda saklanır. Dosyalar ve adı anahtar ya da parola gibi olan hiçbir şey saklanmaz.
- `/` tuşu imleci arama kutusuna koyar.

## API

| Yol | Yanıt |
|---|---|
| `GET /api/usage` | Yukarıdaki sayılar ve araçların bildirdikleri |
| `POST /api/usage/probe/<sağlayıcı>` | Claude Code'a hemen sorar |
| `POST /api/runs/<çalıştırma>/nodes/<düğüm>/switch` `{provider: "gemini/<model>", review?: true}` | `{ok}`. `review: true`, bir `ai.refine` adımının denetleyen modelini değiştirir |
| `GET /api/runs/<çalıştırma>/log?node=<düğüm>&offset=<bayt>` | `{text, offset, size, done, status}`, en çok 64 KB. `offset` 0'dan başlayın, sonra dönen `offset` değerini verin. `done`: adım bitti ve her şey okundu |
| `GET /api/activity` | `{runs, chats, time}`: çalışan, sırada duran ya da bekleyen çalıştırmalar ve yazılmakta olan sohbet yanıtları |
| `PUT /api/templates/<kaynak>/<id>/favorite` `{on}` | Yıldızı koyar ya da kaldırır. İş akışları listesinde `favorite` alanı vardır |

`/api/activity` içindeki bir çalıştırmanın alanları `id`, `workflow_name`, `status`, `started`, `elapsed`, `done`, `total`, `waiting_quota` ve `nodes` olur. `nodes` yalnızca çalışan ya da bekleyen adımları içerir; her birinde `id`, `status`, `started`, `elapsed`, `attempts`, `waiting_reason` ve `progress` vardır.

## Ayrıca bakın

- [Kullanım sınırları](../use/usage-limits.md): bir sınıra ulaşınca ne yapılır
- [Kullanım sınırında devir](handover.md): sohbette ve takımda aynı durum
- [Yapay zekâ araçları](providers.md): uyarlayıcılar ve otomatik seçim
- [Bir çalıştırma nasıl işler](how-a-run-works.md): adımların sırası, yeniden denemeler ve bekleme
