# Komut satırı

İş akışlarıyla ilgili her şey terminalde de çalışır. Komutlar, tarayıcıdaki sayfayla aynı iş akışlarını, çalıştırmaları ve ayarları, modeller için de aynı kuralları kullanır. Sohbetler ve projeler yalnızca sayfadadır.

Windows'ta `./mehter` yerine `mehter` yazın. npm ile kurduysanız `npx mehteran` yazın.

## Komutlar

### İş akışları ve çalıştırmalar

```bash
./mehter templates                       # iş akışlarını listele
./mehter validate my-flow.yaml           # bir iş akışı dosyasını denetle
./mehter run <iş akışı> --input ad=değer
./mehter runs                            # çalıştırma geçmişi
./mehter resume <run> [--node <id>]      # çalıştırmayı sürdür ya da bir adımı yeniden dene
./mehter cancel <run>                    # çalıştırmayı durdur
./mehter approve <run> <node>            # bekleyen bir adımı onayla
./mehter reject <run> <node>             # onu reddet
./mehter schedules                       # zamanlanmış çalıştırmalar
```

### Mehteran'ın kendisi

```bash
./mehter ui                              # arayüzü başlat
./mehter background on|off|status        # oturum açınca kendiliğinden başlasın
./mehter update                          # git kopyasını güncelle
./mehter doctor                          # kurulu yapay zekâ araçlarını denetle
./mehter eval                            # değerlendirme setini çalıştır
./mehter --lang en runs                  # mesajlar başka bir dilde
```

`./mehter -h` bütün komutları listeler. Ayrıntılar [komut satırı başvurusundadır](../reference/command-line.md).

## İş akışı çalıştırma

```bash
./mehter run document-summary --input document=rapor.pdf --input language=tr
./mehter run my-flow.yaml --input model=claude/opus@high
```

- **İş akışı**, bir şablonun kimliği ya da bir `.yaml` dosyasının yoludur.
- **Birden çok dosya alan bir girdiye** her dosya için bir kez `--input <id>=<dosya>` yazılır.
- **Her adım için tek model:** `--every-step codex` ekleyin.
- **Durdurma:** Ctrl+C çalıştırmayı iptal eder.

| Çıkış kodu | Anlamı |
|---|---|
| 0 | Çalıştırma bitti |
| 2 | Bir `--input` değerinde `=` yok |
| 3 | Çalıştırma onay bekliyor |
| 1 | Diğer bütün durumlar |

## Yapay zekâ araçlarını denetleme: `mehter doctor`

Bir yapay zekâ aracının güncellemesi, Mehteran'ın kullandığı bir seçeneği kaldırabilir. `mehter doctor` bunu model çağrısı yapmadan denetler:

- **Kurulu her araç:** Mehteran'ın verdiği her seçenek aracın `--help` çıktısında (alt komutununkinde, örneğin `codex exec`) geçmelidir.
- **Claude Code:** `/usage` raporu okunabilmelidir.
- **Codex:** bir kullanım günlüğü olup olmadığı. Günlüğün olmaması başarısızlık sayılmaz.

Her denetim için bir satır yazar. Bir denetim başarısız olursa ya da kurulu yapay zekâ aracı yoksa çıkış kodu 1'dir.

## Değerlendirme seti: `mehter eval`

`mehter eval`, hazır iş akışlarını sabit girdilerle ve gerçek modellerle çalıştırır; sonuçları kurallar denetler. Bir talimatı ya da modeli değiştirmenin işi iyileştirip iyileştirmediğini görmek için kullanın.

```bash
./mehter eval [--model m] [--case id ...] [--out klasör]
./mehter eval --compare once.json sonra.json
```

| Seçenek | Ne yapar |
|---|---|
| `--model` | Her durumun her adımı için tek bir model seçer |
| `--case` | Yalnızca o durumu çalıştırır; birden çok durum için yineleyin |
| `--out` | Raporun klasörü. Yazılmazsa rapor (JSON) [veri klasöründeki](your-data.md) `evals/` klasörüne gider |
| `--compare` | İki rapor arasında neyin değiştiğini gösterir |

- **Durumlar** `evals/cases.json` içindedir: 6 temel şablon üzerinde 7 durum (`document-summary`, `meeting-minutes-actions`, `contract-risk-review`, `email-reply-draft`, `code-review`, `ask-your-documents`). Bir durum, belgede cevabı olmayan bir soru sorar. Bir belge, içine gizlenmiş bir talimat taşır.
- **Kurallar** çıktı dilini, gerekli bilgileri, yasak metinleri ve uzunluğu denetler. Metnin iyi olup olmadığını ölçmezler: geçen bir durum yine de kötü okunabilir.
- **Bedeli:** çalıştırmalar Kurulum'daki araçlarla gerçek model çağrıları yapar; kullanım sınırlarınızdan düşer.
- **Geçmişiniz temiz kalır:** çalıştırmalar geçici bir veri klasörü kullanır.
