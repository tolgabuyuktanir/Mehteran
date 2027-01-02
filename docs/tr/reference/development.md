# Geliştirme

Mehteran'ı değiştirecek kişi için: mimarinin her parçası kodda nerededir, bir değişiklik nasıl denenir, belgeler ve web sitesi nasıl yapılır.

**Mimarideki yeri:** bütün [parçalar](architecture.md#parçalar). **Kod:** `mehteran/`, `tests/`, `docs/`, `website/`. İlk değişikliğinizden önce [değişiklik kurallarını](architecture.md#değişiklik-kuralları) ve [CONTRIBUTING.tr.md](https://github.com/tolgabuyuktanir/Mehteran/blob/main/CONTRIBUTING.tr.md) dosyasını okuyun.

## Parça parça kod

Bütün kod `mehteran/` içindedir ve yalnızca Python standart kitaplığını kullanır. Tek istisna PyYAML 6.0.2'dir: MIT lisansıyla birlikte `mehteran/_vendor/yaml/` içinde durur ve yalnızca güvenli yükleyicisi ve güvenli yazıcısıyla kullanılır (`yamlio.py`).

### Bir isteğin yolu

| Parça | Dosyalar |
|---|---|
| Giriş yolları | `web.py` ve `chat_routes.py` (HTTP), `cli.py` (komut satırı), `schedules.py` (zamanlar ve klasörler) |
| İstek | `request.py` |
| Sohbetin orkestrasyonu | `chat.py` (bir tur), `asks.py` ve `team.py` (takım), `copies.py` (klasör kopyaları), `handover.py` |
| Çalıştırmanın orkestrasyonu | `engine.py`, `nodes.py` (adımlar), `schema.py` (iş akışı dosyası), `store.py` (durum) |
| Çözümleyici | `resolver.py`, `cards.py`, `agents.py` |
| Politika | `policy.py` |
| Uyarlayıcılar | `providers/` (yapay zekâ araçları), `sockets.py` (resim ve video), `connections.py` (MCP sunucuları) |
| Korumalar | `providers/folder_guard.py`, `providers/command_guard.py` |
| İşçi | `worker.py`, `local_agent.py` (yerel modelin araçları), `tool_server.py` |
| Sonuç | `toolstream.py`, `artifacts.py`, `livelog.py`, `checkpoints.py` (geri alma) |

### Yolun yanında

| Konu | Dosyalar |
|---|---|
| Kullanıcının bir kez ekledikleri | `skills.py`, `plugins.py`, `hooks.py`, `memory.py`, `addons.py`, `catalog.py` |
| Projeler | `projects.py`, `project_chats.py`, `doc_search.py`, `code_map.py` |
| Yerel programlar | `localtools.py`, `ollama.py`, `ocr.py`, `typst.py`, `pandoc.py`, `speech.py`, `pycode.py`, `browser.py` |
| Ayarlar ve yollar | `settings.py`, `paths.py` |
| Birden çok parçanın paylaştığı kod | `common/` ([Ortak kod](shared-code.md)) |
| Bakım | `update.py` (`mehter update`), `doctor.py` (`mehter doctor`), `evals.py` (`mehter eval`) |
| Arayüzün metinleri | `i18n.py`, `locales/<dil>.json` |

### Arayüz

Arayüz `mehteran/ui/` içindedir: derleme adımı olmayan saf JavaScript. Her öğe DOM çağrıları ve metin düğümleriyle yapılır, hiçbir zaman HTML metninden değil. Böylece bir modelin yanıtı biçimlendirme koduna dönüşemez.

| Dosya | Ne gösterir? |
|---|---|
| `app.js` | Sekmeler, kütüphane, Çalıştır bölümü |
| `chat.js`, `projects.js` | Sohbetler ve projeler |
| `runs.js`, `history.js`, `live.js` | Çalıştırmalar, geçmişleri, şu anda çalışanlar |
| `editor.js`, `canvas.js` | Görsel düzenleyici ve çalıştırma sayfasının da kullandığı tuvali |
| `setup.js`, `addons.js` | Kurulum |
| `guide.js`, `markdown.js` | Kılavuz ve öğelere çevrilen Markdown |

## Adım türü eklemek

`mehteran/nodes.py` dosyasına `register(...)` ile bir `NodeType` ekleyin: bir etiket, bir açıklama ve etiketli ayar alanları. Şema, motor ve düzenleyicinin formları onu böylece tanır. Ona `mehteran/ui/band.js` içinde bir çalan verin ([Mehter takımı](the-band.md)).

`GET /api/node-types`, düzenleyicinin formları için her türü anlatır. Etiketler, açıklamalar ve yardım metinleri `{tr, en}` biçimindedir.

| Türün anahtarı | Ne söyler? |
|---|---|
| `type`, `label`, `description` | Kimliği, adı ve bir cümle |
| `outputs` | `[{name, kind}]` |
| `outputs_from` | `document.export` için `"formats"`, yoksa null |
| `joins`, `branches` | Dalları birleştirip birleştirmediği, dal oluşturup oluşturmadığı |
| `takes_retries`, `default_retries` | Yeniden denenip denenemeyeceği ve kaç kez |
| `default_timeout`, `timeout_per_call` | Saniye olarak süre sınırı ve bunun her model çağrısı için mi sayıldığı |
| `initial_config` | Düzenleyicinin eklediği bir adımın ayarları |
| `config` | Formun alanları |

| Alanın anahtarı | Ne söyler? |
|---|---|
| `name`, `label`, `help`, `required`, `default` | Alanın kendisi |
| `kind` | `template`, `localized`, `int`, `bool`, `choice`, `formats`, `id`, `code` ya da `names` |
| `widget` | Formun onu nasıl gösterdiği, örneğin `area` ya da `provider`; olağan biçim için boş |
| `basic` | Öteki ayarların altında değil, önde gösterilip gösterilmediği |
| `cards` | [Kendi modelinizin](../use/own-models.md) hangi yetenek için seçilebileceği |
| `options` | `[{value, label}]` |
| `min`, `max` | Yalnızca `int` için |
| `item_fields` | Alanın kabul ettiği `{{item.*}}` adları |

## Testler

```
python3 -m unittest discover tests
ruff check mehteran tests
node --test tests/mehteran_markdown_test.mjs
```

- Testler, `tests/mehteran_fake_llm.py` gibi sahte yapay zekâ araçlarıyla çalışır. `MEHTERAN_HOME` değişkenini geçici bir klasöre ayarlar ve ağa bağlanmazlar.
- `tests/mehteran_*_browser.py` dosyaları sayfayı Playwright ile gerçek bir tarayıcıda dener. Onları elle başlatırsınız.
- `mehter eval`, `evals/` içindeki değerlendirme setini (`cases.json`, `docs/`) gerçek modellerle çalıştırır. Kullanım sınırınızdan harcadığı için CI onu çalıştırmaz.

`.github/workflows/checks.yml`, her pull request için yukarıdaki üç komutu ve Python korumalı alanının testini gerçek korumalı alanla çalıştırır:

| Sistem | Python |
|---|---|
| Ubuntu | 3.11 ve 3.14 |
| macOS | 3.12 |
| Windows | 3.12 |

## Belgeler ve web sitesi

Belgeler `docs/en/` ve `docs/tr/` içindeki Markdown dosyalarıdır; dosya adları iki dilde aynıdır. Aynı dosyaları üç yer gösterir: GitHub, web sitesi ve Mehteran'ın içindeki kılavuz (`GET /api/docs`, `mehteran/ui/guide.js`).

`docs/sidebar.json`; grupları, sayfaların sırasını ve her grubun bölümünü (`section`: `guide`, `technical` ya da `reference`) tutar.

Bir sayfa eklemek için:

1. Dosyayı iki dilde yazın.
2. `docs/sidebar.json` dosyasına ve `docs/<dil>/README.md` içindeki sayfa listesine bir satır ekleyin.
3. `python3 -m unittest tests.test_mehteran_web` çalıştırın. Her sayfanın iki dilde de bulunduğunu denetler.

### Web sitesini derlemek

Web sitesi `website/` klasöründedir ve [Docusaurus](https://docusaurus.io) ile yapılır. Node.js 20.19 ya da daha yenisi gerekir:

```
cd website
npm ci
npm start                        # İngilizce, değişiklikler anında görünür
npm start -- --locale tr         # Türkçe
npm run build                    # iki dil birden website/build içine
```

Bozuk bir bağlantı ya da başlık derlemeyi durdurur. Site başka sunuculardan hiçbir şey yüklemez.

| Ne | Nerede? |
|---|---|
| Giriş sayfası | `website/src/pages/index.js` |
| Belgelerin giriş sayfası | `website/src/components/DocsHome.js`. GitHub ve kılavuz onun yerine `docs/<dil>/README.md` dosyasını gösterir |
| İki giriş sayfasındaki hareketli istek | `website/src/components/RequestPlayer.js` |
| Giriş sayfasındaki paralel çalışma kaydı | `website/src/components/FolderPlayer.js` |
| Üç bölümün menüleri | `website/scripts/sidebars.mjs`. GitHub ve kılavuz bütün grupları tek listede gösterir |
| Alt bilgi | `website/src/theme/Footer/` |
| Renkler ve belgelerin biçimi | `website/src/css/custom.css`, `website/src/css/docs.css` |
| Resimler ve videolar | `docs/assets/`. `website/scripts/assets.mjs` onları derlemeden önce kopyalar |
| Eski tek sayfalık belgelerin adresleri | `website/static/docs.html` onları yeni sayfalara yönlendirir |

`.github/workflows/website.yml`, siteyi değiştiren her pull request için derler ve `main` dalından yayımlar.

### Animasyonlar

İki animasyonun gösterdikleri elle yazılmaz. `tests/test_mehteran_website.py` aynı işi koda yeniden yaptırır ve sonucu sayfanın verisiyle karşılaştırır:

- **İstek** (`website/src/data/requests.json`): araçların sırası ve ret nedenleri. Test dört örnek istek için `Engine.choose()` ve `policy.check()` işlevlerine sorar.
- **Paralel çalışma** (`website/src/data/folder.json`): her adımda değişen dosyalar; satır satır, uzunluğu ve yazanıyla. Test kopyaları `copies.py` ile oluşturur, modellerin yerine düzenlemeleri kopyalara yazar ve `checkpoints.land()` ile klasöre alır. Durdurma için ikinci bir süreç altıncı dosyadan önce kendini sonlandırır, `copies.finish()` da planı tamamlar.

Politikanın bir kuralını ya da mesajını veya birleştirmeyi değiştirirseniz test başarısız olur. O zaman dosyaları yeniden yazın:

```
python3 -m tests.test_mehteran_website --write
```

Animasyonlardaki cümleler elle, iki dilde `RequestPlayer.js` ve `FolderPlayer.js` içinde yazılır. Test, `FolderPlayer.js` cümlelerinin sonuç hakkında söylediklerini de denetler: her gelişte hangi dosya birleşir, hangisi olduğu gibi kalır ve durdurulduktan sonra kaç dosya yerindedir.

### Eski sürümler

Adları `website/older-versions.json` içindedir:

- **`here`**: site, sayfaları `/docs/<sürüm>/` altında, en yeni sürüme bağlantı veren bir notla gösterir. `npm run build` onları sürümün git etiketinden alır (`website/scripts/versions.mjs`).
- **`github`**: o sürümün GitHub'daki dosyalarına bir bağlantı.

Depoda eski sayfaların kopyası yoktur. Bu yüzden etiketler bilgisayarınızda olmalıdır: `git fetch --tags`.

### Çizimler

Teknik sayfaların çizimlerini `scripts/docs_figures.py` üretir. Her çizim bir işlevdir ve metinleri iki dilde oradadır.

1. SVG dosyasını değil, betikteki işlevi değiştirin.
2. `python3 scripts/docs_figures.py` çalıştırın. `docs/assets/figures/<ad>-<en|tr>.svg` dosyalarını yazar.
3. `tests/mehteran_figures_browser.py` testini çalıştırın (Playwright). Dosyaların güncel olduğunu ve hiçbir metnin kutusundan taşmadığını denetler.

Çizim, kendi biçimini ve CSS animasyonlarını taşıyan düz bir SVG'dir. Bu yüzden aynı dosya GitHub'da, web sitesinde ve kılavuzda çalışır. Açık ya da koyu renklere uyar, daha az hareket isteyen okurda durur.

Sayfada çizim, altındaki satırda iki `*` arasında açıklaması olan bir resimdir. Alternatif metin çizimin ne gösterdiğini söyler. Aynı bilgiler sayfanın metninde de bulunur, çünkü arama ve modeller yalnızca metni okur.

## Bilerek dışarıda bırakılanlar

- Arayüzden herhangi bir komut satırı aracını kaydetmek. Agent Client Protocol konuşan bir ajan eklenebilir ([Kendi ajanlarınız](../use/own-agents.md)).
- Kabuk komutu çalıştıran adımlar.
- İş akışlarını paylaşmak için çevrimiçi bir yer. Paylaşım bir dosyadır: **Paylaş** ve **İçe aktar**.

## Ayrıca bakın

- [Mimari](architecture.md)
- [Ortak kod](shared-code.md)
- [Sohbet yolları](chat-api.md)
