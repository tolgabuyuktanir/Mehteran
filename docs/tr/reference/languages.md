# Diller ve çeviriler

Mehteran'ın arayüzü 18 dil konuşur, sonuçlar 65 dilde yazılabilir. Hepsi tek bir listededir: `mehteran/languages.json`. Sayfa, komut satırı ve iş akışları aynı listeyi kullanır.

**Mimarideki yeri:** Sayfanın ve her mesajın dili, isteğin yolunun yanında ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/languages.py`, `mehteran/i18n.py`, `mehteran/locales/`, `mehteran/ui/langpicker.js`. **Kullanımı:** [Diller](../use/languages.md).

## Arayüzün dili

Türkçe, English, العربية, Deutsch, Français, Español, Português, Italiano, Русский, فارسی, اردو, Bahasa Indonesia, Bahasa Melayu, Azərbaycanca, Bosanski, Shqip, 简体中文, 日本語.

Dili sağ üstteki düğmeyle seçersiniz. Seçiminizi bu tarayıcı saklar.

- **Arama.** Bir dilin adını arayüz dillerinden birinde ya da kodunu yazın.
- **Klavye.** Enter, Boşluk ya da ↓ listeyi açar. ↑ ↓, Home ve End gezdirir, Enter seçer, Esc kapatır.
- **Yön.** Arapça, Farsça ve Urduca sayfayı sağdan sola çevirir (`<html dir="rtl">`). İş akışının çizimi, kod ve günlükler soldan sağa kalır.
- **Bayraklar.** Bayrak bir dilin değil, bir ülkenindir. Yalnızca satırı bulmaya yarar; yanında her zaman dilin kendi adı yazar. Bayraklar Mehteran'ın SVG dosyalarıdır (`mehteran/ui/flags/<ülke>.svg`, flag-icons'tan, MIT), çünkü Windows emoji bayrakları göstermez. İnternetten hiçbir şey yüklenmez.

### Neler çevrildi?

Türkçe ve İngilizce eksiksizdir. Öteki 16 dilde bugün metinlerin yaklaşık %99'u vardır. Eksik bir metin, sayfada da sunucunun mesajlarında da İngilizce gösterilir.

| Metin | Diller |
|---|---|
| Sayfa ve mesajlar | 18 |
| Düzenleyicide adım ayarlarının etiketleri ve yardımı | Türkçe ve İngilizce |
| Kullanım kılavuzu | Türkçe ve İngilizce |
| Modellere giden talimatlar | Çevrilmez; çıktı dili onların bir parçasıdır |

Mehteran bir çalıştırmanın mesajlarını bitmiş cümleler olarak değil, anahtarları ve değerleriyle saklar. Bu yüzden bir çalıştırmanın günlüğü, onu okuyan kişinin dilinde görünür.

## Sonucun dili

Sonucun dili sayfanın diline bağlı değildir. İş akışı onu bir girdiyle sorar:

| Girdi | Form ne sunar? |
|---|---|
| `language` türü | Listedeki bütün dilleri, bayraklarıyla |
| Bütün seçenekleri dil kodu olan ve kimliğinde `lang` geçen `choice` türü | Aynı bayraklı listeyi, yalnızca bu seçeneklerle |

Kendi varsayılanı olan bir `language` girdisi o varsayılanla, olmayan ise sayfanın diliyle başlar. Bir `choice`, sayfanın dilini sunuyorsa onunla, sunmuyorsa kendi varsayılanıyla başlar.

## Dil listesi

Sayfa listeyi `GET /api/languages` ile alır. Bir kayıt şöyledir:

```json
{"code": "ar", "native": "العربية", "english": "Arabic", "flag": "sa", "dir": "rtl", "ui": true}
```

| Alan | Anlamı |
|---|---|
| `code` | Dilin kodu |
| `native`, `english` | Kendi adı ve İngilizce adı |
| `flag` | Bayrağının ülke kodu |
| `dir` | Sağdan sola yazılan bir dil için `rtl` |
| `ui` | Arayüz dili için `true` |

## Metinler nerede?

Her arayüz dilinin iki gruplu tek bir dosyası vardır: `mehteran/locales/<kod>.json`. İki grupta da başvuru metni İngilizcedir.

| Grup | Ne var? | Kodda |
|---|---|---|
| `"ui"` | Sayfanın metinleri | `mehteran/ui/*.js` içinde `S("anahtar")` |
| `"messages"` | Sunucunun ve komut satırının mesajları | `i18n.t("anahtar")` |

- Çeviri, İngilizce metindeki her `{ad}` yer tutucusunu korur.
- Sunucu dosyaları başlarken okur. Bir değişiklikten sonra onu yeniden başlatın; sayfa bunu hatırlatır.
- Yeni bir metin önce `mehteran/i18n.py` içinde `MESSAGES.update({...})` ya da `UI.update({"anahtar": {"tr": ..., "en": ...}})` olarak durabilir. Yüklenen metinlere eklenir ve başka hiçbir dili silmez. `absorb` böyle blokları dil dosyalarına taşır. Onu `i18n.py` dosyasını başka kimse düzenlemiyorken çalıştırın.

## Çevirme

```text
python3 -m mehteran.i18n_tools coverage              her dilde kaç metin var
python3 -m mehteran.i18n_tools missing de            Almancada eksik anahtarlar, İngilizce metinleriyle
python3 -m mehteran.i18n_tools missing de --json     aynısı, {"ui": {...}, "messages": {...}} olarak
python3 -m mehteran.i18n_tools merge de bitti.json   bu biçimdeki çevrilmiş bir dosyayı dil dosyalarına ekler
python3 -m mehteran.i18n_tools validate [de]         tr ve en tam mı, anahtarlar biliniyor mu, yer tutucular aynı mı
python3 -m mehteran.i18n_tools absorb                yeni metinleri i18n.py'den dil dosyalarına taşır
```

Yeni bir arayüz dili eklemek için:

1. `mehteran/languages.json` içindeki kaydına `"ui": true` yazın.
2. Eksik metinleri `missing <kod> --json` ile bir dosyaya alın ve değerleri çevirin.
3. Dosyayı `merge` ile ekleyin, sonra `validate` ile denetleyin.

## Ayrıca bakın

- [Başlatma ve güncelleme](launch.md#dil)
- [İş akışı dosyası başvurusu](workflow-file.md)
- [Geliştirme](development.md)
