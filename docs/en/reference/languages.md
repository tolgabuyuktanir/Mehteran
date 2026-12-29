# Languages and translations

One list holds every language: `mehteran/languages.json` (the language registry). An entry has the code, the language's own name, its English name, the country code of its flag and its direction: `{"code": "ar", "native": "العربية", "english": "Arabic", "flag": "sa", "dir": "rtl", "ui": true}`. The Mehteran page and the workflows use this list (`mehteran/languages.py`, `GET /api/languages`).

- **Interface languages** (`"ui": true`): Türkçe, English, العربية, Deutsch, Français, Español, Português, Italiano, Русский, فارسی, اردو, Bahasa Indonesia, Bahasa Melayu, Azərbaycanca, Bosanski, Shqip, 简体中文, 日本語. Choose one with the language button at the top right: a list with flags and a search field (type a name in any language, or the code). The keyboard works: Enter, Space or ↓ opens the list, ↑ ↓ move, Enter chooses, Esc closes. The choice is kept in the browser. Arabic, Persian and Urdu turn the page right to left (`<html dir="rtl">`); the workflow drawing, code and logs stay left to right.
- **Complete and partial languages**: Turkish and English have every text. Another language may have only some of the texts; a text that it lacks is shown in English (the page and the server messages both). Today all 18 languages have every text of the interface and of the server messages; `coverage` shows it. The labels and help texts of the step settings in the editor are Turkish and English only.
- **Flags**: a flag is a country's, a language is not: the flag only helps to find the row, the language's own name is always written beside it. The flags are SVG files of this program (`mehteran/ui/flags/<country>.svg`, from flag-icons 7.2.3, MIT; the license is in that folder), because emoji flags do not show on Windows. Nothing is loaded from the internet.
- **Output language of a workflow**: an input of type `language` offers every language of the registry in the same flag list. A `choice` input whose options are all language codes (and whose id contains `lang`) is shown as the flag list too, with only its options. The Run section starts at the interface language when the workflow offers it; else at the workflow's default.

## Where the texts are

| Texts | Turkish and English | Other languages |
|---|---|---|
| Mehteran's page (`S("key")` in `mehteran/ui/*.js`) | `mehteran/locales/tr.json`, `en.json`: `"ui"` | `mehteran/locales/<code>.json`: `"ui"` |
| Server and command-line messages (`i18n.t("key")`) | the same files: `"messages"` | the same files: `"messages"` |

These are the only two groups of texts (`"ui"` and `"messages"`), each with English as the reference.

- A text added in `mehteran/i18n.py` as `MESSAGES.update({...})` or `UI.update({"key": {"tr": ..., "en": ...}})` still works: it is merged into the loaded texts and does not remove the other languages of that key. `python3 -m mehteran.i18n_tools absorb` moves such blocks into the locale files (run it when nobody else edits `i18n.py`).
- The server reads the locale files when it starts: restart it after a change (the page says so).
- A text keeps the `{name}` placeholders of the English text.

```text
python3 -m mehteran.i18n_tools coverage              how many texts each language has
python3 -m mehteran.i18n_tools missing de            the keys German lacks, with the English text
python3 -m mehteran.i18n_tools missing de --json     the same as {"ui": {...}, "messages": {...}}
python3 -m mehteran.i18n_tools merge de done.json    adds a translated file of that form to the locale files
python3 -m mehteran.i18n_tools validate [de]         complete tr and en, known keys, equal placeholders
```

A new interface language: set `"ui": true` on its entry in `mehteran/languages.json`, then `missing <code> --json`, translate the values, `merge`, `validate`.
