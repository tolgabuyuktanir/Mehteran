# Mehteran belgeleri

[İlk iş akışınızı çalıştırın](use/run-a-workflow.md) · [Kendi akışınızı oluşturun](build/build-a-workflow.md) · [Sorun giderin](help/troubleshooting.md)

Mehteran'ı kurmak, yapay zekâ araçlarınızı bağlamak, iş akışlarını çalıştırmak ve oluşturmak için gereken her şey. Bütün ayrıntılar, API ve iç yapı [ayrıntılı başvuru belgesinde](reference/web-interface.md).

## Neden Mehteran?

**Mehteran, yapay zekâ işlerinizi sizin yerinize, her seferinde aynı şekilde yapar.**

Claude, ChatGPT ya da Gemini'yi zaten kullanıyorsunuz. Ama her seferinde belgeyi yapıştırıyor, istemi yeniden yazıyor, cevabı kendiniz kontrol ediyor ve Word'e kopyalıyorsunuz. Mehteran'da bu adımları bir kez, iş akışı olarak kurarsınız. Sonrası: dosyalarınızı seçin, **Çalıştırmayı başlat**'a tıklayın ve hazır dosyayı alın.

|  | Sohbet penceresinde | Mehteran'da |
|---|---|---|
| **Tekrarladığınız iş** | İstemi her seferinde yeniden yazarsınız | Tek tıklama aynı adımları çalıştırır |
| **Çok sayıda dosya** | Tek tek, elle | Paralel okunur; tek seferde 50 dosyaya kadar |
| **Cevap doğru mu?** | Kendiniz kontrol edersiniz | Ayrı bir adım cevabı kaynakla karşılaştırır; önemli adımlar onayınızı bekler |
| **Sonuç** | Kopyalayacağınız bir metin | Word, PDF ya da HTML dosyası; her çalıştırma saklanır |
| **Talimatlar** | Eski bir sohbette kalır | Okuyup değiştirebileceğiniz düz metin |

- **Ek fatura yok.** Mehteran ücretsizdir. Zaten ödediğiniz yapay zekâ aboneliğini ya da bilgisayarınızdaki ücretsiz bir modeli kullanır.
- **Dosyalarınız sizde kalır.** Mehteran hesabı yok, Mehteran sunucusu yok. Metin yalnızca sizin seçtiğiniz yapay zekâ aracına gider.
- **Kullanıma hazır.** Belge, araştırma, sınav, iş ve yazılım için 78 iş akışı. Ya da kendinizinkini tek cümleyle anlatın.

## Genel bakış

Mehteran yapay zekâ iş akışlarını bilgisayarınızda çalıştırır. İş akışı, birbirine bağlı adımlardan oluşur: bir belgeyi okumak, bir modele sormak, cevabı kontrol etmek, bir kişiye sormak, bir dosya kaydetmek. Mehteran yapay zekâyı mevcut aboneliklerinizin komut satırı araçlarıyla (Claude Code, Codex, Antigravity CLI) ya da bu bilgisayardaki modellerle (Ollama, LM Studio, llama.cpp) çağırır. Kendi anahtarı ve hesabı yoktur.

- **İş akışı**: Tek bir YAML dosyası olarak saklanan adımlar çizimi. Tuvalde kurulur ya da elle yazılır.
- **Adım**: İş akışındaki bir kutu: belge okuma, modele sorma, koşul, döngü, onay, birleştirme ya da dışa aktarma.
- **Şablon**: Mehteran'la gelen hazır bir iş akışı (78 tane). Değiştirmek için açıp kendi akışınız olarak kaydedin.
- **Çalıştırma**: Bir iş akışının sizin girdilerinizle bir kez yürütülmesi. İş akışının dondurulmuş kopyasını, her istemi ve her sonucu saklar.
- **Yapay zekâ aracı**: Modeli çağıran program: Claude Code, Codex, Antigravity CLI, Gemini CLI, Ollama ya da yerel bir sunucu.

Arayüzde dört sekme var: **İş akışları** (kitaplık ve düzenleyici), **Çalıştırmalar** (geçmiş ve canlı çalıştırmalar), **Sohbet** (modellerle sohbetler; bkz. [Sohbet, bellek ve zamanlanmış mesajlar](use/chat.md)) ve **Kurulum** (yapay zekâ araçları ve yerel araçlar).

## Bütün sayfalar

### Başlangıç

- [Hızlı başlangıç](start/quick-start.md)
- [Kurulum: ayrıntılar ve diğer yollar](start/install.md)
- [Yapay zekâ araçlarını bağlama](start/connect-ai.md)
- [Abonelikler ve sağlayıcı koşulları](start/provider-terms.md)

### Mehteran'ı kullanma

- [İş akışı çalıştırma](use/run-a-workflow.md)
- [Sonuçlar ve geçmiş](use/results.md)
- [Sohbet](use/chat.md)
- [Ortak bellek](use/memory.md)
- [Kullanım sınırları ve model değiştirme](use/usage-limits.md)
- [Yerel modeller ve araçlar](use/local-models.md)
- [Sosyal medya video serisi](use/video-series.md)
- [Diller](use/languages.md)

### İş akışı oluşturma

- [Kendi iş akışınızı oluşturma](build/build-a-workflow.md)
- [Adım türleri](build/step-types.md)
- [İş akışı dosyası](build/workflow-file.md)

### Yardım

- [Sorun giderme](help/troubleshooting.md)
- [Verileriniz nerede](help/your-data.md)
- [Gizlilik ve güvenlik](help/security.md)
- [Komut satırı](help/command-line.md)

### Başvuru: uygulama

- [Başlatma ve güncelleme](reference/launch.md)
- [Web arayüzü](reference/web-interface.md)
- [Uygulamada iş akışı kurma](reference/building-workflows.md)
- [Mehter takımı: her adımın bir çalanı](reference/the-band.md)
- [Sonuçları okuma ve düzenleme](reference/reading-results.md)
- [Çalıştırma geçmişi, toplu çalıştırma, paylaşma](reference/run-history.md)
- [Diller ve çeviriler](reference/languages.md)

### Başvuru: sohbet

- [Sohbetler](reference/chat.md)
- [Projeler](reference/projects.md)
- [Bağlantılar](reference/connections.md)
- [Beceriler](reference/skills.md)
- [Eklentiler](reference/plugins.md)
- [Kancalar](reference/hooks.md)
- [Ekleme ve arama](reference/adding.md)
- [Bellek](reference/memory.md)
- [Takım](reference/team.md)
- [Araç kullanan yerel modeller](reference/local-models-with-tools.md)
- [Öneriler](reference/suggestions.md)
- [Zamanlanmış mesajlar](reference/scheduled-messages.md)
- [Dosya değişikliklerini geri alma](reference/undo.md)
- [Sohbet yolları](reference/chat-api.md)

### Başvuru: yapay zekâ araçları

- [Yapay zekâ araçları (sağlayıcılar)](reference/providers.md)
- [Yerel modeller ve yerel araçlar](reference/local-tools.md)
- [Kullanım, model değiştirme ve günlükler](reference/usage-and-logs.md)
- [Başında durulmayan çalıştırmaların kuralı](reference/provider-terms.md)

### Başvuru: iş akışları

- [İş akışı dosyası başvurusu](reference/workflow-file.md)
- [Bir çalıştırma nasıl işler](reference/how-a-run-works.md)
- [Hazır şablonlar](reference/templates.md)
- [Tarayıcı ajanı adımları](reference/browser-agent.md)
- [Yapay zekâ adımlarında bağlantılar ve beceriler](reference/step-connections.md)
- [Python kodu adımları](reference/python-steps.md)
- [Zamanlama ve arka plan](reference/schedules.md)

### Başvuru: sistem

- [Komut satırı başvurusu](reference/command-line.md)
- [Veri klasörü](reference/data.md)
- [Güvenlik tasarımı](reference/security.md)
- [Ortak kod](reference/shared-code.md)
- [Geliştirme](reference/development.md)
- [Kitap çevirisi](reference/book-translation.md)
