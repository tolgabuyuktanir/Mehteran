# Python kodu adımları

**Python kodu çalıştır** adımı (`code.python`), bir modelin kötü yaptığı kesin işleri yapar: bir tablodaki toplamlar, CSV ve Excel dosyalarını birleştirme, sayıların grafiği. Model çağrılmaz. Sohbette ise bir model aynı korumalı alanda Python çalıştırabilir.

**Mimarideki yeri:** Orkestrasyon, Sonuç ([parçalar](architecture.md#parçalar)). Adım bir uyarlayıcıdan geçmez, çünkü model çağırmaz. **Kod:** `mehteran/pycode.py`, `mehteran/pycode_run.mjs`, `mehteran/chat_code.py`. **Kullanımı:** [Adım türleri](../build/step-types.md).

## Korumalı alanı kurun

Kurulum → **Yerel araçlar** bölümünde **Python kodu çalıştırma** aracını kurun (yaklaşık 50 MB) ya da `mehter install-local python` komutunu çalıştırın. Her şey `<kod klasörü>/.runtime/python` içine gelir.

| Parça | Nereden gelir? |
|---|---|
| Deno 2.9.10 | GitHub'daki sürümünden |
| Pyodide 314.0.8 (Python 3.14) | GitHub'daki sürümünden |
| Paketler | cdn.jsdelivr.net ve PyPI'den |

Her dosya bir SHA-256 özetiyle denetlenir. Yalnızca hazır paketler kullanılır: hiçbir kurulum betiği çalışmaz.

## Bir adım yazın

Görev gerektiriyorsa **Anlat, oluşturayım** böyle bir adımı koduyla birlikte yazar. Kodu düzenleyicide kendiniz de yazabilir ya da değiştirebilirsiniz.

```yaml
- id: toplam
  type: code.python
  label: Satışları topla
  config:
    packages: |
      pandas
      matplotlib
    code: |
      import pandas as pd
      tablo = pd.read_csv(inputs["veri"])
      toplam = tablo.groupby("sehir")["tutar"].sum()
      print(toplam.to_string())
      toplam.plot.bar().figure.savefig("grafik.png")
```

### Kod neleri bulur?

| Ad | Ne tutar? |
|---|---|
| `text` | Bağlı adımların metni |
| `texts` | Aynı metinler, adımın kimliğine göre |
| `inputs` | Çalıştırma formunun alanları. Dosya alanı dosyanın adıdır ya da bir ad listesidir |
| `files` | Bütün dosyaların adları |

Dosyaların kopyaları geçerli klasördedir: çalıştırma formundan ve bağlı adımlardan gelenler.

Kodun içine hiçbir şey yazılmaz. `{{...}}` orada bir gönderme değildir; bu yüzden bir belgenin metni hiçbir zaman koda dönüşemez.

### Ne çıkar?

| Çıktı | Ne tutar? |
|---|---|
| `text` | Kodun yazdırdığı metin ve bir defterde olduğu gibi son satırının değeri |
| `image` | İlk PNG ya da JPEG |
| `file` | Kodun geçerli klasöre kaydettiği öteki dosya. Birden çoğu tek bir `.zip` olarak gelir |

Adımı **Belge olarak kaydet** adımına bağlarsanız metni ve grafiği belgede yer alır.

## Paketler

- Her satıra bir paket yazın; isterseniz sürümünü de ekleyin (`openpyxl>=3.1`).
- **Çalıştırmayı başlat**, eksik paketleri adıyla söyler ve siz onaylayınca kurar. Bir çalıştırma kendisi hiçbir şey indirmez; bu yüzden paketler eksikse zamanlanmış bir çalıştırma başarısız olur.
- Adım, ilk kurulumdaki sürümleri kullanmayı sürdürür.
- Korumalı alan için yaklaşık 350 paket hazırdır; örneğin NumPy, pandas, SciPy, scikit-learn, Matplotlib, Polars, DuckDB ve OpenCV.
- Öteki paketler yalnızca Python ile yazılmışsa çalışır. PyTorch ve TensorFlow çalışmaz.

## Korumalı alan

Kod başkasının şablonundan ya da bir modelden gelebilir. Bu yüzden bu bilgisayardan hiçbir şey almaz.

1. Mehteran, kodun görebileceği dosyaları geçici bir klasöre kopyalar.
2. Bu tek çağrı için bir [Deno](https://deno.com) süreci başlatır. Python bu süreçte WebAssembly olarak çalışır ([Pyodide](https://pyodide.org)).
3. Süreç paketleri ve kopyaları yükler. Sonra dosya okuma iznini geri verir.
4. Kod başlar.
5. Kodun yazdırdıkları ve kaydettikleri veri olarak geri gelir. Geçici klasör silinir.

Sürecin internete, başka programlara, ortam değişkenlerine ve dosya yazmaya izni yoktur. Kod başlamadan önce yalnızca korumalı alanı ve kopyaları okuyabilir.

## Bir adımın sınırları

| Ne | Sınır |
|---|---|
| Süre | 300 saniye ya da adımın `timeout` değeri |
| Bellek | yaklaşık 4 GB |
| İçeri giren dosyalar | birlikte 200 MB |
| Dışarı çıkan dosyalar | 20 dosya, birlikte 60 MB |
| Yazdırılan metin | 2.000.000 karakter |
| Paketler | listede 30 |

Bir adım bunlardan birini aşınca durur. Bilgisayardaki Python'dan yavaştır: bir adımın başlaması yaklaşık 1 saniye, pandas ya da Matplotlib ile 3-6 saniye sürer.

## Kod hata verirse

Kodun bir hatası adımı başarısız yapar. Python'un iletisini ve satırı görürsünüz. Kodu düzeltip **Devam ettir** düğmesine basın: biten adımlar korunur.

## Sohbette

Korumalı alan kuruluysa sohbetteki bir model orada `run_python` aracıyla Python çalıştırabilir. Bunu Claude Code, Codex (Codex ACP ile), Antigravity CLI ve araç çağırabilen yerel modeller kullanabilir. Bir toplam, bir grafik ya da değiştirilmiş bir tablo isteyin. Python'un adını anmanız gerekmez.

### Kod ne alır?

- Bu sohbete eklediğiniz dosyaların kopyaları.
- Sohbetteki önceki kodun ürettiği dosyaların kopyaları.
- Sohbet bir klasörde çalışıyorsa modelin o klasörden adını verdiği dosyaların kopyaları. Kod klasörde hiçbir şeyi değiştirmez.

### Ne görürsünüz?

- Resimler yanıtın altında durur. Excel ve CSV gibi öteki dosyaları oradan indirirsiniz.
- Kodun yalnızca gösterdiği bir grafik `chart.png` olarak kaydedilir.
- **Yeniden dene**, yanıtın dosyalarının yerine yenilerini koyar.

### Bir şey eksikse

Model hiçbir şey indirmez. Kodu, kurulu olmayan paketler isterse yanıtın altındaki bir kart bunları söyler. Siz kurar ve **Yeniden dene** düğmesine basarsınız.

Korumalı alanın kendisi eksikse ve **İş akışı ve araç öner** açıksa yanıt onu matplotlib, numpy, openpyxl ve pandas ile birlikte önerir.

### Sohbetteki sınırlar

- Bir çağrı en çok 50 saniye çalışır.
- Bir yanıt en çok 20 dosya ve 100 MB gösterir.
- Hiçbir çağrı öncekinin değişkenlerini hatırlamaz. Dosyaları bulur.
- Başka bir modelin verdiği görevi yapan model bu aracı almaz.
- Yerel bir model bu aracı yalnızca mesajda bir tablo ya da "hesapla", "grafik" gibi sözcükler varsa veya zaten başka araçları varsa alır. Araçlar, modelin bağlamında yer kaplar.
- Küçük yerel modeller aracı daha zayıf kullanır. qwen2.5 bazen kodu çalıştırmaz, yanıtına yazar.

## Bilgisayardan ne çıkar?

Korumalı alanın ağı yoktur. Bir adımda kod çalışırken bilgisayardan hiçbir şey çıkmaz. Sohbette seçtiğiniz model, kodun yazdırdıklarını ya da hatasını alır. Kodun kendisi hiçbir şey göndermez. Eklediğiniz bir dosyanın metni zaten mesajınızla birlikte modele gider. **Yalnızca bu bilgisayardaki modeller** açıksa bu model yereldir.

## Ayrıca bakın

- [İş akışı dosyası başvurusu](workflow-file.md)
- [Yerel modeller ve yerel araçlar](local-tools.md)
- [Güvenlik tasarımı](security.md)
