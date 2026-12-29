# Komut satırı

```bash
./mehter templates                          # şablonları listele
./mehter validate my-flow.yaml              # bir iş akışı dosyasını denetle
./mehter run document-summary --input document=rapor.pdf --input language=tr
./mehter run my-flow.yaml --input model=claude/opus@high
./mehter runs                               # çalıştırma geçmişi
./mehter resume <run> [--node <id>]         # çalıştırmayı sürdür ya da bir adımı yeniden dene
./mehter cancel <run>                       # çalıştırmayı durdur
./mehter approve <run> <node>               # bekleyen bir onay adımını onayla
./mehter update                             # git kopyasını güncelle
./mehter doctor                             # kurulu yapay zekâ araçlarını denetle (model çağrısı yok)
./mehter eval [--model m] [--case id ...] [--out klasör]   # değerlendirme setini çalıştır
./mehter eval --compare once.json sonra.json   # iki değerlendirme raporunu karşılaştır
./mehter --lang en runs                     # mesajlar başka bir dilde
```

`run` bir şablon kimliği ya da bir `.yaml` dosyasının yolunu alır. Birden çok dosya alan bir girdiye her dosya için bir kez `--input <id>=<dosya>` yazılır. Ctrl+C çalıştırmayı iptal eder. Çıkış kodu: 0 bitti, 3 onay bekliyor, diğer durumlarda 1. Windows'ta `./mehter` yerine `mehter` yazın.

## Yapay zekâ araçlarını denetleme: `mehter doctor`

Bir yapay zekâ aracının güncellemesi, Mehteran'ın kullandığı bir seçeneği kaldırabilir. `mehter doctor` kurulu her aracı model çağrısı yapmadan denetler: Mehteran'ın verdiği her seçenek aracın `--help` çıktısında (alt komutununkinde, örneğin `codex exec`) geçmelidir. Ayrıca Claude Code'un `/usage` raporunun okunabildiğini ve Codex'in bir kullanım günlüğü olup olmadığını denetler. Her denetim için bir satır yazar. Bir denetim başarısız olursa çıkış kodu 1'dir.

## Değerlendirme seti: `mehter eval`

`mehter eval`, `evals/cases.json` içindeki durumları çalıştırır: 6 temel şablon üzerinde 7 durum (`document-summary`, `meeting-minutes-actions`, `contract-risk-review`, `email-reply-draft`, `code-review`, `ask-your-documents`). Bir durum, belgede cevabı olmayan bir soru sorar; bir belge gizli, içine yerleştirilmiş bir talimat taşır. Her sonucu kurallar denetler: çıktı dili, gerekli bilgiler, yasak metinler ve uzunluk.

- Çalıştırmalar Kurulum sekmesindeki araçlarla gerçek model çağrıları yapar; bu yüzden kullanım sınırlarınızdan harcar.
- `--model`, her durumun her adımı için tek bir model seçer. `--case` yalnızca o durumu çalıştırır (birden çok durum için yineleyin).
- Çalıştırmalar geçici bir veri klasörü kullanır; çalıştırma geçmişiniz temiz kalır. Rapor (JSON) `<veri>/evals/` klasörüne ya da `--out` ile verilen klasöre yazılır.
- `--compare` iki rapor arasında neyin değiştiğini gösterir; örneğin bir talimatı değiştirmeden önce ve sonra.
- Denetimler kuraldır, bir değerlendirici değildir: geçen bir durum yine de kötü okunabilir.
