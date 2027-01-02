# Mehteran belgeleri

[Sohbet başlatın](use/chat.md) · [Proje oluşturun](use/projects.md) · [İlk iş akışınızı çalıştırın](use/run-a-workflow.md) · [Sorun giderin](help/troubleshooting.md)

Belgeler üç bölümdür:

- **Kılavuz**: Mehteran'ı kurmak, yapay zekâ araçlarınızı bağlamak, sohbet etmek, projelerinizi yürütmek, iş akışlarını çalıştırmak ve oluşturmak.
- **Teknik**: Mehteran içeride nasıl çalışır? [Mimari](reference/architecture.md) ile başlar ve bir isteği, mesajınızdan sonucuna kadar izler.
- **Başvuru**: bütün ayarlar, alanlar, komutlar ve sınırlar; örneğin [web arayüzü](reference/web-interface.md) ve [iş akışı dosyası](reference/workflow-file.md).

**0.5.0 sürümünde yeni:** [işin sonraki modele devri](reference/handover.md), [aynı klasörde birkaç sohbet](reference/parallel-work.md), [hazır beceri, eklenti ve kanca kitaplığı](use/toolbox.md#mehteranla-gelenler) ve [hareketli çizimlerle mimari](reference/architecture.md). Bu sayfalar en yeni sürümü anlatır; eskileri [web sitesinin](https://tolgabuyuktanir.github.io/Mehteran/tr/docs/) sürüm menüsündedir.

## Neden Mehteran?

**Bütün yapay zekâ araçlarınız tek bir yerde, kendi bilgisayarınızda.**

Claude, ChatGPT ya da Gemini'yi zaten kullanıyorsunuz, her birini kendi uygulamasında. Mehteran'da hepsi, zaten sahip olduğunuz aboneliklerle birlikte çalışır:

- **Bütün modellerle tek bir sohbette konuşun.** Claude Code ile başlayın, Codex'ten ikinci görüş isteyin, bu bilgisayardaki bir modelle devam edin. Her biri önce konuşulanları alır. → [Sohbet](use/chat.md)
- **Projelerinizi yürütün.** Proje, diskinizdeki bir klasör ve onun sohbetleridir. Kuralları, durumu ve kararları, her modelin okuduğu düz dosyalardır. Modeller klasörde sizin seçtiğiniz modda çalışır ve her değişikliği geri alabilirsiniz. → [Projeler](use/projects.md)
- **Tekrarladığınız işi iş akışına çevirin.** Adımları bir kez kurun: belgeleri oku, modele sor, cevabı kontrol et, onayla, Word dosyası kaydet. Sonrasında işi tek tıklama yapar. → [İş akışı çalıştırma](use/run-a-workflow.md)

|  | Ayrı yapay zekâ uygulamaları | Mehteran |
|---|---|---|
| **Modeller** | Her sağlayıcı için ayrı uygulama | Claude Code, Codex, Antigravity CLI ve yerel modeller aynı sohbette |
| **Modelin bildikleri** | Her uygulamanın kendi belleği | Her model için tek bellek ve projenin dosyaları |
| **Araçlar** | Her uygulamada yeniden kurulur | Bağlantılar, beceriler, eklentiler ve kancalar her model için bir kez eklenir |
| **Tekrarladığınız iş** | İstemi her seferinde yeniden yazarsınız | İş akışı aynı adımları çalıştırır, tek seferde 50 dosyaya kadar, ve cevabı kontrol eder |
| **Sonuç** | Kopyalayacağınız bir metin | Geri alabileceğiniz dosya değişiklikleri ya da Word, PDF veya HTML dosyası |

- **Ek fatura yok.** Mehteran ücretsizdir. Zaten ödediğiniz yapay zekâ aboneliğini ya da bilgisayarınızdaki ücretsiz bir modeli kullanır.
- **Dosyalarınız sizde kalır.** Mehteran hesabı yok, Mehteran sunucusu yok. Metin yalnızca sizin seçtiğiniz yapay zekâ aracına gider.
- **Kullanıma hazır.** Belge, araştırma, sınav, iş ve yazılım için 78 iş akışı. Ya da kendinizinkini tek cümleyle anlatın.

## Nasıl çalışır?

Mehter, Osmanlı askerî bandosudur. Mehteran yapay zekâ araçlarınızı böyle bir takım gibi yönetir: kendisi çalmaz, işareti verir. İşi yapay zekâ araçları yapar, her biri kendi yöntemiyle. Mehteran hangisinin çalabileceğine karar verir, onu başlatır, izler ve sonucu saklar.

Ne başlatırsanız başlatın, bir mesaj, bir çalıştırma ya da bir zamanlama, hepsi bir **istek** olur ve aynı yoldan geçer: aracı sizin sıranız ve kurallarınız seçer, uyarlayıcısı başlatır, sonuç kaynağıyla birlikte geri gelir. Böylece gizlilik ya da ücretle ilgili bir kural her yerde geçerlidir. → [Mimari](reference/architecture.md)

## Genel bakış

Mehteran, mevcut aboneliklerinizin komut satırı araçlarıyla (Claude Code, Codex, Antigravity CLI) ya da bu bilgisayardaki modellerle (Ollama, LM Studio, llama.cpp) çalışır. Kendi anahtarı ve hesabı yoktur.

- **Sohbet**: Modellerle bir konuşma. Model her mesajda değişebilir.
- **Proje**: Diskinizdeki bir klasör ve onun sohbetleri. `AGENTS.md` (kurallar) ve `docs/status.md` (işin durumu) projenin her modeline gider.
- **Mod**: Modelin klasörde neler yapabileceği: yalnızca okumak, plan yapmak, dosyaları değiştirmek ya da onayınızla komut da çalıştırmak.
- **İş akışı**: Tek bir YAML dosyası olarak saklanan adımlar çizimi: bir belgeyi okumak, bir modele sormak, cevabı kontrol etmek, bir kişiye sormak, bir dosya kaydetmek. Tuvalde kurulur ya da bir cümleyle anlatılır.
- **Şablon**: Mehteran'la gelen hazır bir iş akışı (78 tane). Değiştirmek için açıp kendi akışınız olarak kaydedin.
- **Çalıştırma**: Bir iş akışının sizin girdilerinizle bir kez yürütülmesi. İş akışının dondurulmuş kopyasını, her istemi ve her sonucu saklar.
- **Yapay zekâ aracı**: Modeli çağıran program: Claude Code, Codex, Antigravity CLI, Gemini CLI, Ollama ya da yerel bir sunucu.

Arayüzde dört sekme var: **İş akışları** (kitaplık ve düzenleyici), **Çalıştırmalar** (geçmiş ve canlı çalıştırmalar), **Sohbet** (sohbetler ve projeler; bkz. [Sohbet](use/chat.md)) ve **Kurulum** (yapay zekâ araçları, araç kutusu ve yerel araçlar).

## Bütün sayfalar

### Başlangıç

- [Hızlı başlangıç](start/quick-start.md)
- [Kurulum: ayrıntılar ve diğer yollar](start/install.md)
- [Yapay zekâ araçlarını bağlama](start/connect-ai.md)
- [Abonelikler ve sağlayıcı koşulları](start/provider-terms.md)

### Sohbet ve projeler

- [Sohbet](use/chat.md)
- [Projeler](use/projects.md)
- [Araç kutusu: bağlantılar, beceriler, eklentiler ve kancalar](use/toolbox.md)
- [Takım](use/team.md)
- [Ortak bellek](use/memory.md)

### İş akışı çalıştırma

- [İş akışı çalıştırma](use/run-a-workflow.md)
- [Sonuçlar ve geçmiş](use/results.md)
- [Sosyal medya video serisi](use/video-series.md)

### İş akışı oluşturma

- [Kendi iş akışınızı oluşturma](build/build-a-workflow.md)
- [Adım türleri](build/step-types.md)
- [İş akışı dosyası](build/workflow-file.md)

### Modeller ve diller

- [Kullanım sınırları ve model değiştirme](use/usage-limits.md)
- [Yerel modeller ve araçlar](use/local-models.md)
- [Kendi modelleriniz (ComfyUI)](use/own-models.md)
- [Kendi ajanlarınız (ACP)](use/own-agents.md)
- [Diller](use/languages.md)

### Yardım

- [Sorun giderme](help/troubleshooting.md)
- [Verileriniz nerede](help/your-data.md)
- [Gizlilik ve güvenlik](help/security.md)
- [Komut satırı](help/command-line.md)

### Teknik: bir isteğin yolu

- [Mimari](reference/architecture.md)
- [İstek ve politika](reference/requests-and-policy.md)
- [Model seçimi](reference/choosing-a-model.md)

### Teknik: işin yürütülmesi

- [Bir çalıştırma nasıl işler](reference/how-a-run-works.md)
- [Paralel çalışmanın iç yapısı](reference/parallel-work.md)
- [Kullanım sınırında devir](reference/handover.md)

### Teknik: bağlam ve güvenlik

- [Bellek: nasıl çalışır](reference/memory.md)
- [Güvenlik tasarımı](reference/security.md)

### Teknik: kod

- [Geliştirme](reference/development.md)
- [Ortak kod](reference/shared-code.md)
- [Sohbet yolları](reference/chat-api.md)

### Başvuru: uygulama

- [Başlatma ve güncelleme](reference/launch.md)
- [Web arayüzü](reference/web-interface.md)
- [Komut satırı başvurusu](reference/command-line.md)
- [Diller ve çeviriler](reference/languages.md)

### Başvuru: sohbet ve projeler

- [Sohbetler](reference/chat.md)
- [Projeler](reference/projects.md)
- [Takım](reference/team.md)
- [Zamanlanmış mesajlar](reference/scheduled-messages.md)
- [Öneriler](reference/suggestions.md)
- [Dosya değişikliklerini geri alma](reference/undo.md)

### Başvuru: iş akışları

- [İş akışı dosyası başvurusu](reference/workflow-file.md)
- [Uygulamada iş akışı kurma](reference/building-workflows.md)
- [Hazır şablonlar](reference/templates.md)
- [Mehter takımı: her adımın bir çalanı](reference/the-band.md)
- [Tarayıcı ajanı adımları](reference/browser-agent.md)
- [Python kodu adımları](reference/python-steps.md)
- [Yapay zekâ adımlarında bağlantılar ve beceriler](reference/step-connections.md)
- [Zamanlama ve arka plan](reference/schedules.md)

### Başvuru: sonuçlar ve veriler

- [Sonuçları okuma ve düzenleme](reference/reading-results.md)
- [Çalıştırma geçmişi, toplu çalıştırma, paylaşma](reference/run-history.md)
- [Veri klasörü](reference/data.md)

### Başvuru: yapay zekâ araçları ve modeller

- [Yapay zekâ araçları (sağlayıcılar)](reference/providers.md)
- [Yerel modeller ve yerel araçlar](reference/local-tools.md)
- [Araç kullanan yerel modeller](reference/local-models-with-tools.md)
- [Kullanım, model değiştirme ve günlükler](reference/usage-and-logs.md)
- [Başında durulmayan çalıştırmaların kuralı](reference/provider-terms.md)

### Başvuru: araç kutusu

- [Ekleme ve arama](reference/adding.md)
- [Bağlantılar](reference/connections.md)
- [Beceriler](reference/skills.md)
- [Eklentiler](reference/plugins.md)
- [Kancalar](reference/hooks.md)
