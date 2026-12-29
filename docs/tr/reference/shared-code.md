# Ortak kod

Mehteran'ın kendi kodu kitap çevirisi uygulamasına bağlı değildir. Parçalarının paylaştığı kod `mehteran/common/` içindedir (yalnızca Python standart kitaplığı):

| Modül | Ne için kullanılır |
|---|---|
| `mehteran.common.system` | süreç grupları, bir süreç ağacını durdurma, çalıştırma kilidi, bilgisayarı uyanık tutma |
| `mehteran.common.runtime` | bir aracı `.runtime` içine kurma (`install_tool`; `mehter install`, Kurulum sekmesi başlatır), PDF okuyucu (Poppler) ve micromamba |
| `mehteran.common.tools` | kurulu araçları bulma; durumları, oturumları ve model listeleri (Kurulum sekmesi) |
| `mehteran.common.documents` | PDF, Word, EPUB, Markdown ve metin dosyalarının metni (`read_blocks`); uzunluğa göre bölünen döngü parçaları (`segment`, `split_long`); .xlsx dosyasını güvenle okuma (`_parse_xml`, `_zip_read`) |
| `mehteran.common.export` | Word ve HTML raporları (`to_docx`, `to_html`, `inlines`; `mehteran/tables.py` tabloları ekler) |
| `mehteran.common.calls` | araçların kullanım sınırı mesajları (`is_quota_message`, `quota_wait_seconds`, `QuotaError`), `parse_json`, `stream_json_answer` ve komutuyla verilen bir sağlayıcının tek çağrısı (`call_command`) |
| `mehteran.common.core` | bu modüllerin yolları ve dosya yardımcıları |
