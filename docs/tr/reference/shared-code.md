# Ortak kod

`mehteran/common/`, Mehteran'ın birden çok parçasının kullandığı kodu tutar: süreçler, kurulumlar, belgeler ve dışa aktarma. İstekleri, modellerin haklarını ve iş akışlarını bilmez.

**Mimarideki yeri:** parçaların altında. Uyarlayıcılar, işçi ve adımlar onu çağırır ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/common/`. Yalnızca Python standart kitaplığını kullanır.

## Modüller

| Modül | Ne yapar? | Başlıca işlevler |
|---|---|---|
| `system` | Süreç grupları, bir süreç ağacını durdurma, dosya kilitleri, bilgisayarı uyanık tutma, terminal açma | `stop_tree`, `try_lock`, `keep_awake` |
| `runtime` | Bir komut satırı aracını, taşınabilir Node.js'i, PDF okuyucuyu (Poppler) ve micromamba'yı `.runtime` içine kurar | `install_tool`, `install_poppler` |
| `tools` | Kurulu yapay zekâ araçlarını bulur; durumları, oturumları ve model listeleri | `status`, `login`, `list_models` |
| `documents` | PDF, Word, EPUB, Markdown ve metin dosyalarının metni; uzunluğa göre bölünen döngü parçaları; `.xlsx` dosyalarını güvenle okuma | `read_blocks`, `segment`, `split_long` |
| `pdfglyphs` | Sağdan sola yazılan metin için PDF sayfasındaki harf biçimleri ve yerleri | `read` |
| `figure` | Bir sonuçtaki çizimleri verilerinden SVG olarak çizer | `svg`, `standalone` |
| `export` | Word ve HTML raporları | `to_docx`, `to_html`, `inlines` |
| `calls` | Araçların kullanım sınırı mesajları, yanıttaki JSON ve komutuyla verilen bir aracın tek çağrısı | `is_quota_message`, `quota_wait_seconds`, `parse_json`, `call_command` |
| `core` | Bu modüllerin yolları ve dosya yardımcıları | `write_text`, `read_json` |

## Kim kullanır?

| Parça | Modüller |
|---|---|
| Uyarlayıcılar (`providers/`) | `system`, `tools`, `calls` |
| İşçi (`worker.py`) | `calls`, `tools` |
| Adımlar ve sonuçlar (`nodes.py`, `tables.py`, `typst.py`, `office.py`, `pictures.py`) | `documents`, `export`, `figure` |
| Kurulum (`web.py`, `mehter install`) | `runtime`, `tools` |

`mehteran/tables.py`, `export` raporlarına tabloları ekler.

## Ayrıca bakın

- [Geliştirme](development.md)
- [Yapay zekâ araçları](providers.md)
