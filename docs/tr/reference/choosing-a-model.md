# Model seçimi

Mehteran her modeli, ajanı ve yeteneği bir **kartla** anlatır. **Çözümleyici** kartları okur; bir işi yapabilecek parçaları sizin sıranızla, yapamayacak olanları nedenleriyle verir.

**Mimarideki yeri:** Çözümleyici ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/cards.py`, `mehteran/agents.py`, `mehteran/resolver.py`. **Kullanımı:** [Kullanım sınırları ve model değiştirme](../use/usage-limits.md).

## Önce sizin seçiminiz

| Seçiminiz | Ne olur? |
|---|---|
| **Adıyla bir model** | Yalnızca o modele bakılır. Kullanılamıyorsa nedenini okursunuz. Siz söylemeden yerine başka model geçmez |
| **Otomatik** | İşi, sıranızda kullanılabilecek ilk model yapar |
| **Takım** | Mehterbaşı kullanılabilecek modellerin listesini alır. Her görev için birini seçer ve nedenini söyler |

Dört otomatik seçim vardır: `auto`, `auto:fast`, `auto:strong` ve `auto:local`. Her araçtan neyi aldıkları [Yapay zekâ araçları](providers.md) sayfasındadır.

İlk satırın tek istisnası sizin bir ayarınızdır: Kurulum → Sıra ve izinler bölümünde, modeli adıyla seçtiğinizde de sohbetin [devredilmesine](handover.md) izin verebilirsiniz.

## Kartlar

Kart yalnızca anlatır. Hiçbir şeyi başlatmaz.

| Alan | Ne söyler? | Değerleri |
|---|---|---|
| `kind` | Parça nedir | `agent`, `model`, `capability` |
| `socket` | Ona nasıl ulaşılır | `builtin`, ajan için `acp`, resim ve video için `comfyui` |
| `runs` | Metin nereye gider | `local`, `cloud`, `unknown` |
| `cost` | Bir çağrının ücreti | `free`, `subscription`, `paid`, `unknown` |
| `access` | Ajan ya da model klasörde ne yapabilir | `chat`, `read`, `edit` |
| `trust` | Denendi mi | `builtin`, `verified`, `unverified` |
| `reads` | Girdi olarak neyi alır | `text`, `image`, `audio`, `video` |

**Bilinmeyen değer en sıkı değer sayılır.** `runs: unknown` bulut gibi, `cost: unknown` ücretli gibi ele alınır.

Claude Code, Codex, Antigravity CLI, Gemini CLI ve yerel modellerin kartları [uyarlayıcılarından](providers.md) gelir. Onlarla ilgili hiçbir bilgi iki yerde yazılmaz.

## Sıra nasıl kurulur?

Otomatik seçimde:

1. Mehteran sıranızdaki modelleri alır. Kendi sıranız yoksa sıra Claude Code, Codex, Antigravity, Ollama ve ardından OpenAI API'li yerel sunucudur.
2. Kurulu olmayan, oturumu açılmamış ya da API anahtarıyla ücretlendirilecek araçlar dışarıda kalır.
3. Kalanların her biri için [politika](requests-and-policy.md#politika-neyi-denetler) sorulur. Ya hiçbir şey söylemez ya da bir neden verir.
4. Kullanım sınırına ulaştığı önceki bir çağrıdan bilinen araç sona gider. Sohbetteki [devirde](handover.md) böyle bir araç tümüyle sıranın dışında kalır.
5. İşi ilk model yapar. Ötekiler bu sırayla yedek kalır.

Çözümleyici puan vermez ve model çağırmaz: aynı girdiye her zaman aynı yanıtı verir. `privacy: local` taşıyan bir istekte her otomatik seçim `auto:local` olur.

Resim ve videoda çözümleyici `image.generate` gibi bir yeteneği arar ve bu bilgisayardaki parçaları internettekilerin önüne koyar.

## Yeni bir yapay zekâ eklemek

Mehteran'ın bildiği bir yuvayı konuşan yeni bir yapay zekâ kod değil, kart ister:

| Ne eklersiniz? | Yuva | Nasıl? |
|---|---|---|
| Bir ajan | `acp`, Agent Client Protocol | [Kendi ajanlarınız](../use/own-agents.md) |
| Resim ya da video modeli | `comfyui` | [Kendi modelleriniz](../use/own-models.md) |
| Bu bilgisayarda bir metin modeli | Ollama ya da OpenAI API'si sunan bir sunucu | [Yerel modeller](../use/local-models.md) |

**Ajan ve ComfyUI kartı önce denenir.** Kart `unverified` olarak başlar. Deneme küçük bir sonuç üretir ve hiçbir dosyanın kanıtlayamayacağını öğrenir:

- Ajanda: dosya değiştirmeden ya da komut çalıştırmadan önce soruyor mu. Sormayan ajana klasör verilmez.
- Modelde: nerede çalışıyor ve ücreti ne.

Kartın dosyaları ya da ajanın sürümü değişince deneme geçerliliğini yitirir. Deneme, parçanın nasıl davrandığını gösterir. Programın güvenli olduğunu kanıtlamaz: ajan sizin haklarınızla çalışır.

Eklenen bir ajanın metni nereye gönderdiği bilinemez. Bu yüzden yalnızca adıyla seçtiğiniz yerde çalışır: `auto` ile, takım görevinde ya da yalnızca bu bilgisayara izin verilen yerde çalışmaz.

## Ne saklanır?

| Veri klasöründeki dosya | İçeriği |
|---|---|
| `configurations/cards/<id>.json` | Kart: ad, yuva, nasıl ulaşılacağı. Hiçbir zaman anahtar içermez |
| `configurations/cards/<id>.workflow.json` | ComfyUI için: çalıştırdığı iş akışı |
| `configurations/card-states.json` | Denemenin sonucu ve kartın kapalı olup olmadığı |

## Ayrıca bakın

- [İstek ve politika](requests-and-policy.md): karar veren sorular
- [Yapay zekâ araçları](providers.md): uyarlayıcılar ve otomatik seçim
- [Takım](team.md): Mehterbaşı görevleri nasıl dağıtır
