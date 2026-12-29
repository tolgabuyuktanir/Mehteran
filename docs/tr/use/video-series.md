# Sosyal medya video serisi

**Sosyal medya video serisi** şablonu her konu için Instagram, YouTube, TikTok ya da WhatsApp'a uygun, seslendirmeli ve altyazılı bir video üretir. Yaklaşık 20 saniye için **Reels / Shorts / Durum**, yaklaşık 40 saniye için **Standart video** seçin.

1. **Kurulum** sekmesinin en altındaki **Resim ve video servisleri** bölümünü açın. OpenAI API anahtarınızı (sahne görselleri) ve ElevenLabs API anahtarınızı (seslendirme) yapıştırın. İsterseniz bir ElevenLabs ses kimliği girin; örneğin seslendirme dilinin anadili konuşanı olan bir anlatıcı.
2. Bu bilgisayara FFmpeg ve Pango kurun. İş akışının ilk adımı, model çağrılmadan önce bunları kontrol eder.
3. Satır başına bir konu olmak üzere en fazla 8 konu yazın ve çalıştırmayı başlatın.
4. Senaryoyu onaylayın. Sonra ilk cümleyi dinleyip sesi onaylayın. Bütün videolar ancak bundan sonra üretilir.

> Senaryoyu Claude Code yazar (varsayılan Opus). Görsel ve ses istekleri anahtarlarınızla OpenAI'a ve ElevenLabs'a gider ve ücretli olabilir. Anahtarlar bu bilgisayarda kalır; sayfa kayıtlı bir anahtarı hiçbir zaman göstermez. Kayıtlı anahtar yoksa Mehteran başlatma ortamındaki `OPENAI_API_KEY` ve `ELEVENLABS_API_KEY` değişkenlerini kullanır.

```bash
./mehter run topic-video-series --input "topics=Zeytin ağacı nasıl büyür?" --input language=tr
./mehter approve <run> review
./mehter approve <run> listen
```
