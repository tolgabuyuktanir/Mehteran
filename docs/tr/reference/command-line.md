# Komut satırı başvurusu

Sosyal medya videosu akışını aşağıdaki komutla başlatın. Web arayüzü, CLI ve zamanlayıcı aynı iş akışı motorunu kullanır. CLI senaryo onayında çalıştırma kimliğini, ses onayında önizleme dosyasının yolunu ve tamamlandığında ZIP yolunu gösterir.

Kurulum → Resim ve video servisleri bölümünde OpenAI ve ElevenLabs API anahtarlarını kaydedin. Kayıtlı anahtarları değiştirmek için yeni değerleri girin veya Kayıtlı anahtarı kaldır düğmesini kullanın. Başlatma ortamındaki `OPENAI_API_KEY` ve `ELEVENLABS_API_KEY` değerleri, yerel kayıt yoksa kullanılır. Varsayılan senaryo modeli Claude Code ile Opus’tur. Türkçe telaffuzu iyileştirmek için ElevenLabs hesabınızda erişebildiğiniz Türkçe bir sesin kimliğini aynı ekranda girebilirsiniz. Ortam değişkeni olarak `MEHTERAN_VIDEO_VOICE_ID` de kullanılabilir.

```sh
./mehter run builtin:topic-video-series --input "topics=Zeytin ağacı nasıl büyür?" --input language=tr
./mehter approve RUN_ID review
./mehter approve RUN_ID listen
```

```bash
./mehter templates                               şablonları listeler
./mehter validate akisim.yaml                    bir iş akışı dosyasını denetler; sorunların hepsini listeler
./mehter run document-comparison \
    --input documents=eski.docx --input documents=yeni.docx \
    --input model=claude/opus@high --input language=tr
./mehter run document-comparison \
    --input mode=set --input documents=a.pdf --input documents=b.docx --input documents=c.md
./mehter runs                                    çalıştırma geçmişi
./mehter resume <çalıştırma> [--node <id>]       bir çalıştırmayı sürdürür ya da başarısız bir düğümü yeniden dener
./mehter cancel <çalıştırma>                     bir çalıştırmayı durdurur
./mehter approve <çalıştırma> <düğüm> [--comment ...]   bekleyen bir onay düğümünü onaylar (reject: reddeder)
./mehter schedules                               zamanlanmış çalıştırmalar
./mehter background on|off|status                Mehteran'ı oturum açılınca arka planda başlatır
./mehter update                                  git kopyasını günceller ("Güncellemeler" bölümüne bakın)
./mehter doctor                                  kurulu yapay zekâ araçlarının Mehteran'ın seçeneklerini hâlâ aldığını denetler
./mehter eval [--model m] [--case id ...] [--out klasör]   değerlendirme setini çalıştırır
./mehter eval --compare once.json sonra.json     iki değerlendirme raporunu karşılaştırır
```

`run`, bir şablon kimliği (`builtin:<id>`, `user:<id>` ya da yalnızca id) veya bir `.yaml` dosyasının yolunu alır. `multiple: true` olan bir girdi, her dosya için bir kez `--input <id>=<dosya>` alır. `--every-step <model>` tüm adımları tek bir modelle çalıştırır (`codex`, `claude/opus@high`, `auto`). Çalıştırma bitene kadar her düğümün durumunu gösterir. Ctrl+C çalıştırmayı iptal eder. Çıkış kodu: 0 bitti, 3 onay bekliyor, aksi hâlde 1.

Çok eski kurulumlarda bir kitap çevirisi uygulaması vardı. Artık Mehteran'ın parçası değildir. Onu kullanmış bir bilgisayarda komutlar, çalışmaya devam etsin diye dosyalarını git geçmişinden bir kez geri koyar (`mehteran/update.py` içinde `keep_translation`).

## `mehter doctor`

`mehteran/doctor.py`. Mehteran araçları sabit seçeneklerle çağırır (`mehteran/providers/`) ve bazılarının kullanım sınırları hakkında bildirdiklerini okur (`mehteran/usage.py`). Bir aracın güncellemesi bir seçeneği kaldırabilir ya da bir raporu değiştirebilir. Kurulu her komut satırı aracı için, model çağrısı yapmadan:

- Mehteran'ın komutundaki her `--` seçeneği aracın `--help` çıktısında geçmelidir (komut bir alt komutla başlıyorsa onunkinde, örneğin `codex exec`);
- Claude Code: `/usage` raporu okunabilmelidir (model çağrısı yapmadan hesaptan yanıtlar);
- Codex: en yeni oturum günlüğünde okunabilen bir kullanım kaydı var mı (Codex bir kez etkileşimli kullanılana kadar yoktur; bu bir hata sayılmaz).

Her denetim için bir satır yazar (`✓` ya da `✗`, araç, mesaj). Bir denetim başarısız olursa ya da hiçbir yapay zekâ aracı kurulu değilse çıkış kodu 1'dir.

## `mehter eval`

`mehteran/evals.py` değerlendirme setini çalıştırır: sabit girdilerle, gerçek modellerle çalışan ve kurallarla denetlenen hazır şablonlar. Durumlar `evals/cases.json` içinde, belgeleri `evals/docs/` içindedir. 6 temel şablon üzerinde 7 durum vardır: `summary-tr` (`document-summary`), `minutes-en` (`meeting-minutes-actions`), `contract-tr` (`contract-risk-review`), `email-en` (`email-reply-draft`), `code-review-tr` (`code-review`), `ask-answered-tr` ve `ask-missing-tr` (`ask-your-documents`; ikincisinde cevap belgede yoktur). Bir belge gizli, içine yerleştirilmiş bir talimat taşır.

- Bir durumun denetimleri: `language` (`tr` ya da `en`: sonuç o dilde olmalıdır; sık kelimelerden ve Türkçe harflerden sayılır); `any_of: [[a, b], ...]` (her grubun metinlerinden biri sonuçta geçmelidir; büyük-küçük harf ve aksanlar yok sayılır); `not_contains` / `not_regex` (geçmemesi gereken metinler ya da kalıplar; örneğin uydurulmuş bir bilgi ya da gizli talimat); `min_chars` / `max_chars`.
- Sonuç, iş akışının dışa aktarma adımının Markdown metnidir (yoksa son model adımının metni). Bir onay adımı yorumsuz onaylanır.
- `--model`, her durumun her adımı için tek bir model seçer (örneğin `claude/haiku`; varsayılan: şablonların kendi modelleri). `--case <id>` yalnızca o durumu çalıştırır (yinelenebilir). `--out` raporun klasörünü seçer.
- Her çalıştırma Kurulum sekmesindeki araçlarla gerçek model çağrıları yapar: onların kullanım sınırlarından harcar. Çalıştırmalar, Kurulum sekmesinin ayarlarının bir kopyasıyla geçici bir veri klasörü kullanır; çalıştırma geçmişi temiz kalır.
- Rapor (JSON, `report-<tarih>-<saat>.json`) `<veri>/evals/` klasörüne (ya da `--out`) yazılır. `--compare once.json sonra.json` iki rapor arasında neyin değiştiğini gösterir; örneğin talimatlar değişmeden önce ve sonra.
- Her durum geçtiyse çıkış kodu 0, aksi hâlde 1, hatalı bir bağımsız değişkende 2'dir.
- Denetimler kuraldır, bir değerlendirici değildir: geçen bir durum yine de kötü okunabilir. CI değerlendirme setini çalıştırmaz.
