# Yerel modeller ve araçlar

Yerel model kendi bilgisayarınızda çalışır. Metniniz bilgisayardan çıkmaz; modelin hesabı ve kullanım sınırı yoktur; indirdikten sonra internet olmadan da çalışır. Yerel modeller Claude Code, Codex ve ötekilerle yan yana durur: sohbette ve iş akışı adımında onları aynı biçimde seçersiniz.

Özet, sınıflandırma ve taslak için iyidirler. Uzun ya da hassas metinlerde Claude ve Codex modellerinden zayıftırlar.

## Yerel model kurmak

1. **Kurulum** → **Yerel modeller** bölümünü açın ve **Ollama**'yı kurun.
2. **Ollama'dan indir**'i açın. Önerilen her modelin boyutu, istediği bellek ve dilleri yazar.
3. Bir model indirin. Bilgisayarınızın belleği az gelirse Mehteran sizi uyarır.
4. Modeli sohbette ya da bir iş akışı adımının modeli olarak seçin. Adı `ollama/<model>` biçimindedir.

Ollama kartının üç sekmesi vardır:

| Sekme | İçinde ne var |
|---|---|
| **Kurulu modeller** | Bu bilgisayardaki modeller |
| **Ollama'dan indir** | Önerilen modeller. Bu bilgisayar için büyük ya da sohbet için olmayan modeller **Diğer modeller** altına katlanmıştır. |
| **Hugging Face'ten indir** | Bağlantı, ad ya da arama sözcüğüyle başka modeller. Yazdığınız metin huggingface.co'ya gönderilir. |

**araçlar** işaretli bir model klasörde de çalışabilir: dosyaları okur ve değiştirir, ama komut çalıştırmaz.

### Zaten olan bir sunucuyu kullanmak

Mehteran, bu bilgisayardaki OpenAI uyumlu bir sunucuyu da kullanabilir: LM Studio, llama.cpp (`llama-server`) ya da vLLM gibi. Adresini **Yerel sunucu (OpenAI uyumlu)** altına yazın. Yalnızca `127.0.0.1` ve `localhost` kabul edilir. Adımda adı `openai-local/<model>` biçimindedir.

### Belge çok uzunsa

Mehteran her Ollama çağrısının bağlamını metne göre ayarlar. Belge model için yine de çok uzunsa adım açık bir mesajla başarısız olur. Kesilmiş bir metinden yanıt vermez. Bir döngü adımı (`ai.map`) ya da bağlamı daha büyük bir model kullanın.

## Yalnızca bu bilgisayarda çalışmak

Bir sohbette ya da bir çalıştırmanın seçeneklerinde **Yalnızca bu bilgisayardaki modeller**'i açın. Mehteran o zaman başka her modeli reddeder, kullanım sınırında devralacak model olarak da. Sohbet bağlantıları da kullanmaz.

İki şey yerel görünür ama değildir; onlar da reddedilir:

- Ollama'nın bir bulut modeli;
- metni internetteki bir hizmete ileten yerel sunucu. Onu **Bu sunucu metni internetteki bir hizmete iletiyor** ile işaretleyin.

## Yerel araçlar

Bilgisayarınızdaki küçük araçlar Mehteran'a yeni yetenekler kazandırır. PDF okuyucu dışında isteğe bağlıdırlar; PDF okuyucu kurulana kadar **Gerekli** işaretiyle en önde durur. Araçları **Kurulum** → **Yerel araçlar** altında kurun: kurulu olmayanlar önce gelir.

| Listede | Araç | Ne kazandırır |
|---|---|---|
| **Taranmış PDF ve resimleri okuma** | Tesseract OCR | Taranmış sayfaların metnini okur. **Ayrıntılar** dillerini listeler; ötekiler **Dil ekle** altındadır. |
| **PDF olarak kaydetme** | Typst | PDF çıktısını üretir, Arap harfli bir yazı tipiyle. |
| **EPUB kaydetme, .odt ve .rtf okuma** | Pandoc | Gerçek denklemli Word dosyaları da üretir. |
| **Konuşmayı metne çevirme** | whisper.cpp, ffmpeg | Ses ve video dosyalarını bu bilgisayarda metne çevirir. |
| **Bozuk PDF'leri onarma** | qpdf | Bir PDF'i okunmadan önce onarır. |
| **Ajan adımları için tarayıcı** | Playwright MCP | Bir iş akışı adımının siteleri Google Chrome ile okumasını sağlar. |
| **Bu bilgisayarda resim** | stable-diffusion.cpp | Sohbet ve iş akışları için resim çizer. 12 GB bellek gerekir. |
| **Codex klasörlerinizde çalışsın** | Codex ACP | Codex CLI'nin bir sohbetin klasöründe çalışmasını sağlar. |
| **Kodunuzun haritası** | graphify | Her model, bir işlevi kimin çağırdığını ve bir değişikliğin nereleri etkilediğini sorabilir. |
| **Daha çok MCP sunucusu çalıştırın** | uv, Node.js | `uvx` ve `npx` ile sunucu başlatır. Bir bağlantı için gerekince Mehteran kurmayı önerir. |
| **Python kodu çalıştırma** | Pyodide, Deno | Korumalı alanda hesap yapar, tabloları işler ve grafik çizer. |

- **Yalnızca siz isteyince.** Mehteran önce sürümü, kaynağı ve boyutu gösterir; siz onaylayınca kurar.
- **Denetlenir.** Mehteran sabit bir sürüm kurar ve indirileni denetler. Yalnızca Node.js, uzun süreli destek alan en yeni sürümüyle gelir.
- **İkinci kopya yok.** Bilgisayarda zaten olan bir araç bulunur ve kullanılır.

## Komut satırında

```bash
./mehter install-local ollama
./mehter install-local ocr tur eng
./mehter install-local typst
./mehter install-local pandoc
./mehter install-local speech base
./mehter install-local qpdf
./mehter install-local browser
./mehter install-local image
./mehter install-local codex-acp
./mehter install-local code-map
./mehter install-local programs
./mehter install-local python
```

## Ayrıca bakın

- [Yerel modeller ve yerel araçlar](../reference/local-tools.md): sürümler, boyutlar ve sınırlar
- [Araç kullanan yerel modeller](../reference/local-models-with-tools.md)
- [Kendi modelleriniz (ComfyUI)](own-models.md)
