# Yerel modeller ve araçlar

Bunlar isteğe bağlıdır. Mehteran her birini yalnızca siz isteyince kurar: Kurulum → **Yerel araçlar** altında ya da komut satırında. Her biri sabitlenmiş bir sürümdür ve SHA-256 özetiyle doğrulanır. Bilgisayarda zaten kurulu olan bir kopya bulunur ve kullanılır.

**Yerel araçlar** altında küçük araçlar, ne işe yaradıklarını söyleyen başlıklarla bir listede durur: önce PDF okuyucu (kurulu değilken **Gerekli**), sonra Tesseract OCR, Typst, Pandoc, konuşmayı yazıya çevirme, qpdf ve ajan adımları için tarayıcı. OCR aracı kurulu dillerini **Ayrıntılar** altında tek satırda gösterir; **Dil ekle** ötekilerin listesini açar. Önce kurulu olmayan araçlar, sonra kurulu olanlar gelir. **Yerel modeller** altında Ollama kartının üç sekmesi vardır: **Kurulu modeller (N)**, **Ollama'dan indir** (her önerilen modelin boyutu, belleği ve dilleriyle; bu bilgisayar için büyük ya da sohbet için olmayan modeller **Diğer modeller (N)…** altına katlanmıştır) ve **Hugging Face'ten indir**.

| Araç | Ne kazandırır |
|---|---|
| Ollama | Bu bilgisayarda çalışan modeller. Kurun, sonra önerilen modelleri boyutları ve bellek ihtiyaçlarıyla indirin. Adımda `ollama/<model>` yazılır. |
| Yerel sunucu | Bu bilgisayardaki OpenAI uyumlu herhangi bir sunucu: LM Studio, llama.cpp'nin `llama-server`'ı, vLLM. Yalnızca `127.0.0.1` / `localhost` adresleri kabul edilir. Adımda `openai-local/<model>` yazılır. |
| Tesseract OCR | Taranmış PDF'leri ve görselleri okur. |
| Typst | PDF çıktısını üretir (Arap harfli bir yazı tipiyle). |
| Pandoc | EPUB çıktısı, gerçek denklemli Word dosyaları ve `.odt` / `.rtf` okuma. |
| Konuşmayı yazıya çevirme | whisper.cpp ve ffmpeg: ses ve video dosyalarını bu bilgisayarda metne çevirir. |
| qpdf | Bozuk PDF'leri okunmadan önce onarır. |
| graphify | Bir projenin kodunun haritasını çıkarır: her model bir işlevi kimin çağırdığını ve bir değişikliğin nereleri etkilediğini sorabilir. |
| uv, Node.js | Birçok MCP sunucusunu başlatır (`uvx`, `npx`). Bir bağlantı için gerekince Mehteran kurmayı önerir. |

```bash
./mehter install-local ollama
./mehter install-local ocr tur eng
./mehter install-local typst
./mehter install-local pandoc
./mehter install-local speech base
./mehter install-local qpdf
./mehter install-local code-map
./mehter install-local programs
./mehter install-local python
```

> Mehteran her Ollama çağrısının bağlam boyutunu isteme göre ayarlar. Belge model için yine de çok uzunsa adım, kesilmiş bir metinden cevap vermek yerine açık bir mesajla başarısız olur. Bir döngü adımı (`ai.map`) ya da bağlamı daha büyük bir model kullanın.
