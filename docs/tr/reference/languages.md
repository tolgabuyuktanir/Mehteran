# Diller ve çeviriler

Bütün diller tek bir listededir: `mehteran/languages.json` (dil kaydı). Bir kayıtta dilin kodu, kendi adı, İngilizce adı, bayrağının ülke kodu ve yazı yönü vardır: `{"code": "ar", "native": "العربية", "english": "Arabic", "flag": "sa", "dir": "rtl", "ui": true}`. Mehteran sayfası ve iş akışları bu listeyi kullanır (`mehteran/languages.py`, `GET /api/languages`).

- **Arayüz dilleri** (`"ui": true`): Türkçe, English, العربية, Deutsch, Français, Español, Português, Italiano, Русский, فارسی, اردو, Bahasa Indonesia, Bahasa Melayu, Azərbaycanca, Bosanski, Shqip, 简体中文, 日本語. Sağ üstteki dil düğmesiyle seçilir: bayraklı bir liste ve bir arama alanı açılır (dilin adını herhangi bir dilde ya da kodunu yazın). Klavye çalışır: Enter, Boşluk ya da ↓ listeyi açar, ↑ ↓ gezdirir, Enter seçer, Esc kapatır. Seçim tarayıcıda saklanır. Arapça, Farsça ve Urduca sayfayı sağdan sola çevirir (`<html dir="rtl">`); iş akışı çizimi, kod ve günlükler soldan sağa kalır.
- **Tam ve kısmi diller**: Türkçe ve İngilizcede her metin vardır. Başka bir dilde metinlerin yalnızca bir bölümü olabilir; o dilde olmayan metin İngilizce gösterilir (sayfada da sunucu mesajlarında da). Bugün 18 dilin hepsinde arayüzün ve sunucu mesajlarının her metni vardır; `coverage` bunu gösterir. Düzenleyicideki adım ayarlarının etiketleri ve yardım metinleri yalnızca Türkçe ve İngilizcedir.
- **Bayraklar**: bayrak bir ülkenindir, dil değildir: bayrak yalnızca satırı bulmaya yardım eder, yanında her zaman dilin kendi adı yazar. Bayraklar bu programın SVG dosyalarıdır (`mehteran/ui/flags/<ülke>.svg`, flag-icons 7.2.3, MIT; lisans o klasördedir), çünkü emoji bayraklar Windows'ta görünmez. İnternetten hiçbir şey yüklenmez.
- **Bir iş akışının çıktı dili**: `language` türündeki bir girdi, kayıttaki bütün dilleri aynı bayraklı listede sunar. Bütün seçenekleri dil kodu olan (ve kimliğinde `lang` geçen) bir `choice` girdisi de bayraklı liste olarak görünür, yalnızca kendi seçenekleriyle. Çalıştır bölümü, iş akışı arayüz dilini sunuyorsa o dille açılır; sunmuyorsa iş akışının varsayılanıyla.

## Metinler nerede

| Metinler | Türkçe ve İngilizce | Öteki diller |
|---|---|---|
| Mehteran sayfası (`mehteran/ui/*.js` içinde `S("anahtar")`) | `mehteran/locales/tr.json`, `en.json`: `"ui"` | `mehteran/locales/<kod>.json`: `"ui"` |
| Sunucu ve komut satırı mesajları (`i18n.t("anahtar")`) | aynı dosyalar: `"messages"` | aynı dosyalar: `"messages"` |

Yalnızca bu iki metin grubu vardır (`"ui"` ve `"messages"`); ikisinde de İngilizce başvuru metnidir.

- `mehteran/i18n.py` içine `MESSAGES.update({...})` ya da `UI.update({"anahtar": {"tr": ..., "en": ...}})` olarak eklenen bir metin çalışmaya devam eder: yüklenen metinlerle birleştirilir ve o anahtarın öteki dillerini silmez. `python3 -m mehteran.i18n_tools absorb` böyle blokları dil dosyalarına taşır (`i18n.py` dosyasını başka kimse düzenlemiyorken çalıştırın).
- Sunucu dil dosyalarını başlarken okur: bir değişiklikten sonra yeniden başlatın (sayfa bunu söyler).
- Bir metin, İngilizce metindeki `{ad}` yer tutucularını korur.

```text
python3 -m mehteran.i18n_tools coverage              her dilde kaç metin var
python3 -m mehteran.i18n_tools missing de            Almancada eksik anahtarlar, İngilizce metinleriyle
python3 -m mehteran.i18n_tools missing de --json     aynısı, {"ui": {...}, "messages": {...}} olarak
python3 -m mehteran.i18n_tools merge de bitti.json   bu biçimdeki çevrilmiş bir dosyayı dil dosyalarına ekler
python3 -m mehteran.i18n_tools validate [de]         tr ve en tam mı, anahtarlar biliniyor mu, yer tutucular aynı mı
```

Yeni bir arayüz dili: `mehteran/languages.json` içindeki kaydına `"ui": true` yazın; sonra `missing <kod> --json`, değerleri çevirin, `merge`, `validate`.
