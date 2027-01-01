# Geliştirme

- Testler: `python3 -m unittest discover tests` (Mehteran testleri `tests/test_mehteran_*.py` dosyalarıdır; sahte araç `tests/mehteran_fake_llm.py` ile çalışır, `MEHTERAN_HOME` değişkenini geçici bir klasöre ayarlar ve ağa bağlanmaz). CI (`.github/workflows/checks.yml`), `ruff check mehteran tests`, Markdown gösterici testi (`node --test tests/mehteran_markdown_test.mjs`) ve birim testlerini Ubuntu (Python 3.11 ve 3.14), macOS ve Windows (Python 3.12) üzerinde çalıştırır. CI `mehter eval` komutunu çalıştırmaz: o gerçek model çağrıları yapar.
- Kod: `mehteran/` (yalnızca standart kitaplık). Burada önemli parçalar: `mehteran/common/` (ortak kod, [Ortak kod](shared-code.md) bölümüne bakın), `mehteran/update.py` (`mehter update` ve kitap çevirisini koruma), `mehteran/doctor.py` (`mehter doctor`), `mehteran/evals.py` (`mehter eval`), `mehteran/settings.py` (sağlayıcılar ve ayar dosyası), `mehteran/providers/` (bağdaştırıcılar). Değerlendirme seti `evals/` içindedir (`cases.json`, `docs/`). YAML: PyYAML 6.0.2, saf Python, `mehteran/_vendor/yaml/` içinde (MIT lisansı orada); yalnızca güvenli yükleyici ve güvenli yazıcı ile kullanılır.
- Yeni bir düğüm türü: `mehteran/nodes.py` dosyasına başlığı, açıklaması ve etiketli ayar alanlarıyla bir `NodeType` ekleyin (`register(...)`). Şema ve motor onu kendiliğinden tanır. `GET /api/node-types`, düzenleyicinin formları için her türü anlatır : `[{type, label, description, outputs: [{name, kind}], outputs_from (document.export için "formats", yoksa null), joins, branches, takes_retries, default_retries, default_timeout, timeout_per_call, config: [{name, kind (template | localized | int | bool | choice | formats | id), widget ("area", "provider" ya da ""), required, default, label, help, options: [{value, label}], min, max (yalnızca int), item_fields ({{item.*}} alan alanlar)}]}]`; başlıklar ve yardım metinleri `{tr, en}` biçimindedir.
- Arayüz: `mehteran/ui/` (saf JavaScript, derleme adımı yok): `app.js` (sekmeler, kitaplık, Çalıştır bölümü, Çalıştırmalar, Kurulum), `editor.js` (görsel düzenleyici), `canvas.js` (tuval; çalıştırma izleme de kullanır). Her öğe DOM çağrıları ve metin düğümleriyle yapılır, hiçbir zaman HTML metninden değil.

## Belgeler ve web sitesi

Belgeler `docs/en/` ve `docs/tr/` içindeki Markdown dosyalarıdır; dosya adları iki dilde aynıdır. Grupları, sayfaların sırasını ve her grubun bölümünü (`section`: `guide`, `technical` ya da `reference`) `docs/sidebar.json` tutar. Aynı dosyaları üç yer gösterir: GitHub, web sitesi ve Mehteran'ın kendi kılavuzu (`GET /api/docs`, `mehteran/ui/guide.js`). Yeni bir sayfa için iki dilde birer dosya ve `docs/sidebar.json` içinde bir satır gerekir; bunu `tests/test_mehteran_web.py` denetler.

Web sitesi `website/` klasöründedir ve [Docusaurus](https://docusaurus.io) ile yapılır. Node.js 20 ya da daha yenisi gerekir:

```
cd website
npm ci
npm start                        # İngilizce, değişiklikler anında görünür
npm start -- --locale tr         # Türkçe
npm run build                    # iki dil birden website/build içine; bozuk bir bağlantı ya da başlık derlemeyi durdurur
```

- Üç bölüm, üst çubuktaki ilk bağlantılardır ve her birinin kendi menüsü vardır (`website/scripts/sidebars.mjs`). GitHub ve Mehteran'ın içindeki kılavuz bütün grupları tek listede gösterir.
- Belgelerin web sitesindeki ilk sayfası `website/src/components/DocsHome.js` dosyasıdır. GitHub'ın ve Mehteran'ın içindeki kılavuzun gösterdiği `docs/<dil>/README.md` dosyasının yerini alır. Belge sayfalarının biçimi `website/src/css/docs.css` içindedir.
- **Eski sürümler.** Adları `website/older-versions.json` içindedir. `npm run build`, `here` listesindeki her sürümün sayfalarını git etiketinden alır (`website/scripts/versions.mjs`) ve `/docs/<sürüm>/` altında, en yeni sürüme bağlantı veren bir notla gösterir. Kopyalar depoda durmaz; bu yüzden etiketler bilgisayarda olmalıdır: `git fetch --tags`. `github` listesindeki bir sürüm, GitHub'daki dosyalarına bağlantıdır.
- Giriş sayfası `website/src/pages/index.js`, alt bilgi `website/src/theme/Footer/`, renkler `website/src/css/custom.css` içindedir.
- Başvuru sayfalarının çizimlerini `scripts/docs_figures.py` üretir: her çizim bir işlevdir ve metinleri iki dilde oradadır. `python3 scripts/docs_figures.py`, `docs/assets/figures/<ad>-<en|tr>.svg` dosyalarını yazar. Dosyaları değil, betiği değiştirin. Çizim, kendi stilini ve CSS animasyonlarını taşıyan düz bir SVG'dir; bu yüzden aynı dosya GitHub'da, web sitesinde ve Mehteran'ın kılavuzunda çalışır. Açık ya da koyu renklere uyar, daha az hareket isteyen okurda durur. `tests/mehteran_figures_browser.py` (Playwright) dosyaların güncel olduğunu ve hiçbir metnin kutusundan taşmadığını denetler.
- Sayfada çizim, altındaki satırda iki `*` arasında açıklaması olan bir resimdir. Alternatif metin çizimin ne gösterdiğini söyler. Aynı bilgiler sayfanın metninde de bulunur: arama ve modeller yalnızca metni okur.
- Resimler ve videolar `docs/assets/` içinde durur; `website/scripts/assets.mjs` onları derlemeden önce kopyalar. Site başka sunuculardan hiçbir şey yüklemez.
- `.github/workflows/website.yml`, siteyi değiştiren her pull request için derler ve `main` dalından yayımlar.
- `website/static/docs.html`, eski tek sayfalık belgelerin adreslerini yeni sayfalara yönlendirir.

## Kapsam dışı

Bilerek dışarıda bırakılanlar: arayüzden herhangi bir komut satırı aracını kaydetme, kabuk komutu çalıştıran adımlar ve iş akışlarını paylaşmak için çevrimiçi bir yer (paylaşım bir dosyadır: "Paylaş" ve "İçe aktar").
