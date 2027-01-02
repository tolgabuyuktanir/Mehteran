# Komut satırı başvurusu

Komut satırı, iş akışlarıyla ilgili her şeyi sayfa olmadan yapar: çalıştırma başlatır, onayları yanıtlar, kurulumu denetler. Terminal, betikler ve ekranı olmayan bir sunucu için uygundur. Sohbetler ve projeler yalnızca sayfadadır.

**Mimarideki yeri:** Giriş yollarından biri. Komut bir **İsteğe** dönüşür ve sayfayla zamanlamaların geçtiği yoldan geçer ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/cli.py`, `mehteran/doctor.py`, `mehteran/evals.py`. **Kullanımı:** [Komut satırı](../help/command-line.md).

Windows'ta `./mehter` yerine `mehter`, npm ile `npx mehteran` yazın. `./mehter -h` komutları listeler.

## Komutlar

### İş akışları ve çalıştırmalar

| Komut | Ne yapar? |
|---|---|
| `templates` | İş akışlarını listeler |
| `validate <dosya.yaml>` | Bir [iş akışı dosyasını](workflow-file.md) denetler ve bütün sorunları listeler |
| `run <iş akışı> [--input <kimlik>=<değer>]` | Bir çalıştırma başlatır ve bitene kadar gösterir |
| `runs` | Çalıştırmaları listeler |
| `resume <çalıştırma> [--node <adım>]` | Bir çalıştırmayı sürdürür ya da başarısız bir adımı yineler |
| `cancel <çalıştırma>` | Bir çalıştırmayı durdurur |
| `approve <çalıştırma> <adım> [--comment <metin>]` | Sizi bekleyen bir adımı onaylar ve sürdürür |
| `reject <çalıştırma> <adım> [--comment <metin>]` | Onu reddeder |
| `schedules` | Zamanlamaları listeler |

### Mehteran'ın kendisi

| Komut | Ne yapar? |
|---|---|
| `ui [--port 8766] [--no-browser]` | [Web arayüzünü](web-interface.md) başlatır |
| `background on\|off\|status` | Oturum açtığınızda Mehteran'ı arka planda başlatır ([Zamanlama ve arka plan](schedules.md)) |
| `update` | git kopyasını günceller ([Başlatma ve güncelleme](launch.md#güncellemeler)) |
| `install <araç>…` | `claude`, `codex`, `antigravity`, `gemini` ya da `pdf` (PDF okuyucu) kurar |
| `install-local <hedef> [<ad>…]` | Bir [yerel araç](local-tools.md) kurar: `ollama`, `ocr`, `ocr-languages`, `typst`, `pandoc`, `speech`, `speech-models`, `qpdf`, `browser`, `image`, `codex-acp`, `code-map`, `programs`, `python`. Adlar OCR dilleri ya da konuşma modelleridir. |
| `browser-signin [<adres>]` | Bir siteye oturum açabilmeniz için Chrome'u [ajan adımlarının](browser-agent.md) profiliyle açar |
| `doctor` | Kurulu yapay zekâ araçlarını denetler ([aşağıda](#doctor)) |
| `eval` | Değerlendirme setini çalıştırır ([aşağıda](#eval)) |

Komuttan önce yazılan `--lang <kod>` mesajların dilini seçer. Yazmazsanız Mehteran [Başlatma ve güncelleme](launch.md#dil) sayfasındaki sırayı izler.

## İş akışı çalıştırma

```bash
./mehter run document-comparison \
    --input documents=eski.docx --input documents=yeni.docx \
    --input model=claude/opus@high --input language=tr
./mehter run document-comparison \
    --input mode=set --input documents=a.pdf --input documents=b.docx --input documents=c.md
```

- **İş akışı**, bir şablon kimliği (`builtin:<kimlik>`, `user:<kimlik>` ya da yalnızca kimlik) veya bir `.yaml` dosyasının yoludur.
- **`--input`** (kısası `-i`) tek bir değer verir. `multiple: true` olan bir girdi için onu her dosyada bir kez yazın.
- **`--every-step <model>`** bütün adımları tek bir modelle çalıştırır, örneğin `codex`, `claude/opus@high` ya da `auto`. Yazmazsanız iş akışının modelleri geçerlidir.

Komut her adımın durumunu, çalıştırmanın klasörünü ve sonda sonuç dosyalarının yollarını yazar. Ctrl+C çalıştırmayı iptal eder. Bir adım onay bekliyorsa çalıştırmanın kimliğini, adımı ve bakılacak dosyaları yazar, sonra biter. Onayı daha sonra terminalde ya da sayfada verirsiniz.

| `run`, `resume` ve `approve` çıkış kodu | Anlamı |
|---|---|
| 0 | Çalıştırma bitti |
| 1 | Bitmedi ya da başlayamadı |
| 2 | Bir `--input` değerinde `=` yok |
| 3 | Onay bekliyor |

## Onaylı bir örnek

[Sosyal medya video serisi](../use/video-series.md) iki kez durur: senaryo (`review`) ve ses (`listen`) için.

```sh
./mehter run builtin:topic-video-series --input "topics=Zeytin ağacı nasıl büyür?" --input language=tr
./mehter approve RUN_ID review
./mehter approve RUN_ID listen
```

İlk komut çalıştırmanın kimliğini yazar. İkincisi ses önizlemesinin yolunu, sonuncusu ZIP dosyasının yolunu yazar.

Bu iş akışı resim için OpenAI'ı, ses için ElevenLabs'i çağırır ve ikisi de sizden ücret alır. Başka bir model seçmezseniz senaryoyu Claude Code üzerinden Opus yazar.

Anahtarları ve ses kimliğini **Kurulum** → **Resim ve video servisleri** altında kaydedin; **Kayıtlı anahtarı kaldır** bir anahtarı siler. ElevenLabs hesabınızda videonun dilini konuşan bir sesin kimliğini verin. Kayıtlı değer yoksa Mehteran `OPENAI_API_KEY`, `ELEVENLABS_API_KEY` ve `MEHTERAN_VIDEO_VOICE_ID` değerlerini başlatıldığı ortamdan okur.

## `doctor`

Mehteran her yapay zekâ aracını sabit seçeneklerle çağırır ve bazılarının sınırları hakkında bildirdiklerini okur. Bir aracın güncellemesi bir seçeneği kaldırabilir ya da bir raporu değiştirebilir. `doctor` bunu model çağırmadan bulur. Kurulu her araç için şunlara bakar:

- Mehteran'ın kullandığı her `--` seçeneği aracın `--help` çıktısında ya da `codex exec` gibi bir alt komutunun yardımında geçmelidir.
- Claude Code'un `/usage` raporu okunabilmelidir. Rapor hesaptan gelir.
- Codex'in en yeni oturum günlüğünde okunabilen bir kullanım kaydı olmalıdır. Codex'i bir kez kendi başına kullanana kadar bu kayıt yoktur; bu bir hata sayılmaz.

Her denetim için bir satır yazar: `✓` ya da `✗`, araç ve mesaj. Bir denetim başarısızsa ya da hiçbir yapay zekâ aracı kurulu değilse çıkış kodu 1'dir.

## `eval`

`eval`, hazır şablonları sabit girdilerle ve gerçek modellerle çalıştırır, sonuçları kurallarla denetler. Talimatlardaki ya da modeldeki bir değişikliğin sonuçları iyileştirip iyileştirmediğini onunla görürsünüz.

| Seçenek | Ne yapar? |
|---|---|
| `--model <model>` | Her durumun her adımı için tek bir model, örneğin `claude/haiku`. Yazılmazsa şablonların modelleri geçerlidir. |
| `--case <kimlik>` | Yalnızca bu durum; birden çok kez yazılabilir |
| `--out <klasör>` | Raporun klasörü. Yazılmazsa `<veri>/evals/`. |
| `--compare <önce.json> <sonra.json>` | Hiçbir şey çalıştırmaz, iki rapor arasında neyin değiştiğini gösterir |

Her çalıştırma gerçek çağrılar yapar ve sınırlarınızdan harcar. Çalıştırmalar, Kurulum ayarlarınızın bir kopyasıyla geçici bir veri klasöründe yapılır; geçmişiniz temiz kalır. Bütün durumlar geçtiyse çıkış kodu 0, biri kaldıysa 1, hatalı bir bağımsız değişkende 2'dir.

### Durumlar

7 durum `evals/cases.json` dosyasında, belgeleri `evals/docs/` klasöründedir. Belgelerden biri, modelin uymaması gereken gizli bir talimat taşır.

| Şablon | Durumlar |
|---|---|
| `document-summary` | `summary-tr` |
| `meeting-minutes-actions` | `minutes-en` |
| `contract-risk-review` | `contract-tr` |
| `email-reply-draft` | `email-en` |
| `code-review` | `code-review-tr` |
| `ask-your-documents` | `ask-answered-tr`, `ask-missing-tr` (yanıt belgede yoktur) |

### Denetimler

Sonuç, dışa aktarma adımının Markdown metnidir; yoksa son model adımının metni. Onay adımı yorumsuz onaylanır.

| Denetim | Sonuçtan beklenen |
|---|---|
| `language` | `tr` ya da `en` olması; sık kelimelerden ve Türkçe harflerden sayılır |
| `any_of: [[a, b], …]` | Her gruptan bir metnin geçmesi. Büyük-küçük harf ve aksan fark etmez. |
| `not_contains`, `not_regex` | Bu metinlerin ya da kalıpların geçmemesi, örneğin uydurulmuş bir bilgi ya da gizli talimat |
| `min_chars`, `max_chars` | Uzunluğunun bu sınırlar arasında olması |

Bunlar kuraldır, bir değerlendirici değil: geçen bir durum yine de kötü okunabilir. Rapor `report-<tarih>-<saat>.json` dosyasıdır. Deponun otomatik testleri bu seti çalıştırmaz.

## Ayrıca bakın

- [Bir çalıştırma nasıl işler](how-a-run-works.md)
- [Başlatma ve güncelleme](launch.md)
- [Geliştirme](development.md)
