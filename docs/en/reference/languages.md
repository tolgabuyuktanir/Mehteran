# Languages and translations

Mehteran speaks 18 languages in its interface and can write results in 65. One list, `mehteran/languages.json`, holds them all. The page, the command line and the workflows use the same list.

**In the architecture:** The language of the page and of each message, beside the way of a request ([the parts](architecture.md#the-parts)). **Code:** `mehteran/languages.py`, `mehteran/i18n.py`, `mehteran/locales/`, `mehteran/ui/langpicker.js`. **How to use it:** [Languages](../use/languages.md).

## The language of the interface

Türkçe, English, العربية, Deutsch, Français, Español, Português, Italiano, Русский, فارسی, اردو, Bahasa Indonesia, Bahasa Melayu, Azərbaycanca, Bosanski, Shqip, 简体中文, 日本語.

You choose one with the button at the top right. This browser keeps the choice.

- **Search.** Type the name of a language in any interface language, or its code.
- **Keyboard.** Enter, Space or ↓ opens the list. ↑ ↓, Home and End move, Enter chooses, Esc closes.
- **Direction.** Arabic, Persian and Urdu turn the page from right to left (`<html dir="rtl">`). The drawing of a workflow, code and logs stay left to right.
- **Flags.** A flag belongs to a country, not to a language. It only helps you find the row, and the language's own name always stands beside it. The flags are SVG files of Mehteran (`mehteran/ui/flags/<country>.svg`, from flag-icons, MIT), because Windows does not show emoji flags. Nothing is loaded from the internet.

### What is translated

Turkish and English are complete. The other 16 languages have about 99 % of the texts today. A missing text is shown in English, on the page and in the messages of the server.

| Text | Languages |
|---|---|
| The page and the messages | 18 |
| The labels and help of the step settings in the editor | Turkish and English |
| The user guide | Turkish and English |
| The instructions to the models | Not translated; the output language is a part of them |

Mehteran stores the messages of a run with their key and values, not as finished sentences. So the log of a run appears in the language of the person who reads it.

## The language of a result

The language of a result does not depend on the language of the page. A workflow asks for it with an input:

| Input | What the form offers |
|---|---|
| Type `language` | Every language of the list, with flags |
| Type `choice` whose options are all language codes and whose id contains `lang` | The same flag list with only these options |

A `language` input with a default of its own starts at that default, and otherwise at the language of the page. A `choice` starts at the language of the page when it offers it, and otherwise at its default.

## The list of languages

`GET /api/languages` gives the list to the page. One entry looks like this:

```json
{"code": "ar", "native": "العربية", "english": "Arabic", "flag": "sa", "dir": "rtl", "ui": true}
```

| Field | Meaning |
|---|---|
| `code` | The language code |
| `native`, `english` | Its own name and its English name |
| `flag` | The country code of its flag |
| `dir` | `rtl` for a script from right to left |
| `ui` | `true` for a language of the interface |

## Where the texts are

Each interface language has one file, `mehteran/locales/<code>.json`, with two groups. English is the reference for both.

| Group | What it holds | In the code |
|---|---|---|
| `"ui"` | The texts of the page | `S("key")` in `mehteran/ui/*.js` |
| `"messages"` | The messages of the server and the command line | `i18n.t("key")` |

- A translation keeps each `{name}` placeholder of the English text.
- The server reads the files when it starts. Restart it after a change; the page reminds you.
- A new text can first stand in `mehteran/i18n.py`, as `MESSAGES.update({...})` or `UI.update({"key": {"tr": ..., "en": ...}})`. It is added to the loaded texts and removes no other language. `absorb` moves such blocks into the locale files. Run it when nobody else edits `i18n.py`.

## Translate

```text
python3 -m mehteran.i18n_tools coverage              how many texts each language has
python3 -m mehteran.i18n_tools missing de            the keys German lacks, with the English text
python3 -m mehteran.i18n_tools missing de --json     the same as {"ui": {...}, "messages": {...}}
python3 -m mehteran.i18n_tools merge de done.json    adds a translated file of that form to the locale files
python3 -m mehteran.i18n_tools validate [de]         complete tr and en, known keys, equal placeholders
python3 -m mehteran.i18n_tools absorb                moves new texts from i18n.py to the locale files
```

To add an interface language:

1. Set `"ui": true` on its entry in `mehteran/languages.json`.
2. Write the missing texts to a file with `missing <code> --json` and translate the values.
3. Add the file with `merge`, then check it with `validate`.

## See also

- [Start and update](launch.md#the-language)
- [Workflow file](workflow-file.md)
- [Development](development.md)
