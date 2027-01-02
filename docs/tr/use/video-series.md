# Sosyal medya video serisi

**Sosyal medya video serisi** şablonu her konu için Instagram, YouTube, TikTok ya da WhatsApp'a uygun, seslendirmeli ve altyazılı bir video üretir. Deneyseldir ve kendi API anahtarlarınızla ücretli hizmetler kullanır.

| Biçim | Videonun süresi |
|---|---|
| **Reels / Shorts / Durum** | Yaklaşık 20 saniye |
| **Standart video** | Yaklaşık 40 saniye |

## Başlamadan önce

1. **Kurulum** → **Resim ve video servisleri** bölümünü açın.
2. OpenAI API anahtarınızı (sahnelerin resimleri) ve ElevenLabs API anahtarınızı (seslendirme) yapıştırın.
3. İsterseniz bir ElevenLabs ses kimliği girin; örneğin seslendirme dilini ana dili olarak konuşan bir anlatıcı.
4. Bu bilgisayara FFmpeg ve Pango kurun. İş akışının ilk adımı, model çağrılmadan önce bunları kontrol eder.

## Videoları üretmek

1. Şablonu **İş akışları** sekmesinde açın.
2. Satır başına bir konu olmak üzere en fazla 8 konu yazın. Platformu, biçimi ve dili seçin.
3. Çalıştırmayı başlatın.
4. Senaryoyu okuyup onaylayın.
5. İlk cümleyi dinleyip sesi onaylayın. Videolar ancak bundan sonra üretilir.

## Ne kadar tutar, bilgisayarınızdan ne çıkar

- **Senaryoyu** Claude Code yazar; başka bir model seçmezseniz Opus ile.
- **Resimler ve seslendirme** OpenAI'dan ve ElevenLabs'tan gelir. İstekler sizin anahtarlarınızla onlara gider ve ücretli olabilir.
- **Anahtarlar** bu bilgisayarda kalır. Sayfa kayıtlı bir anahtarı hiçbir zaman göstermez. Kayıtlı anahtar yoksa Mehteran, başlatma ortamındaki `OPENAI_API_KEY` ve `ELEVENLABS_API_KEY` değişkenlerini kullanır.

## Komut satırında

```bash
./mehter run topic-video-series --input "topics=Zeytin ağacı nasıl büyür?" --input language=tr
./mehter approve <run> review
./mehter approve <run> listen
```

## Ayrıca bakın

- [İş akışı çalıştırma](run-a-workflow.md)
- [Kendi modelleriniz (ComfyUI)](own-models.md): ücretli hizmet olmadan video
