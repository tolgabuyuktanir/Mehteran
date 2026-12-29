# Python kodu adımları

**Python kodu çalıştır** adımı (`code.python`), bir modelin kötü yaptığı kesin işleri yapar: bir tablodaki toplamlar, CSV ve Excel dosyalarını birleştirmek, sayıların grafiği. Model çağrılmaz. Görev gerektiriyorsa "Anlat, oluşturayım" böyle bir adımı koduyla birlikte yazar; kodu düzenleyicide kendiniz de yazabilir ya da değiştirebilirsiniz.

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

- **Kodun bulduğu şeyler.** `text`: bağlı adımların metni. `texts`: aynı metinler, adım kimliğine göre. `inputs`: çalıştırma formunun alanları; bir dosya alanı dosyanın adıdır ya da bir ad listesidir. `files`: bütün dosyaların adları. Dosyaların kopyaları geçerli klasördedir: çalıştırma formununkiler ve bağlı adımlarınkiler. Kodun içine hiçbir şey yazılmaz: `{{...}}` orada bir gönderme değildir; bu yüzden bir belgenin metni hiçbir zaman koda dönüşemez.
- **Çıkan şeyler.** `text`: kodun yazdırdığı metin; bir defterde olduğu gibi son satırının değeri de. `file`: geçerli klasöre kaydettiği dosya; birden çok dosya tek bir `.zip` olarak gelir. `image`: ilk PNG ya da JPEG. Adımı "Belge olarak kaydet" adımına bağlarsanız metni ve grafiği belgede yer alır.
- **Kodun bir hatası** adımı başarısız yapar; Python'un iletisi ve satırı görünür. Kodu düzeltin ve çalıştırmayı sürdürün.
- **Paketler.** Her satıra bir tane yazın, isterseniz sürümüyle (`openpyxl>=3.1`), en çok 30. "Başlat" eksik olanları söyler ve siz onaylayınca kurar; bir çalıştırma kendisi hiçbir şey indirmez, bu yüzden paketler eksikse zamanlanmış bir çalıştırma başarısız olur. Adım, ilk kurulumdaki sürümleri kullanmayı sürdürür. Yaklaşık 350 paket korumalı alan için hazırdır (NumPy, pandas, SciPy, scikit-learn, Matplotlib, Polars, DuckDB, OpenCV). Öteki paketler yalnızca Python ile yazılmışsa çalışır; PyTorch ve TensorFlow çalışmaz.
- **Korumalı alan.** Kod başkasının şablonundan ya da bir modelden gelebilir; bu yüzden bu bilgisayardan hiçbir şey almaz. Python, WebAssembly olarak ([Pyodide](https://pyodide.org), Python 3.14) kendi [Deno](https://deno.com) işleminin içinde çalışır. Bu işlemin internete, başka programlara, ortam değişkenlerine ve dosya yazmaya izni yoktur. Yalnızca korumalı alanı ve dosyaların kopyalarını okuyabilir; kod başlamadan bu izni de geri verir. Bir adım; süresi dolunca (300 saniye), yaklaşık 4 GB'den çok bellek isteyince ya da çok fazla şey yazdırınca veya kaydedince (60 MB, 20 dosya) durur. İçeri giren dosyalar birlikte en çok 200 MB olabilir.
- **Kurulum.** Kurulum → "Yerel araçlar" → "Python kodu çalıştırma" (50 MB) ya da `mehter install-local python`. Deno 2.9.10 ve Pyodide 314.0.8 GitHub sürümlerinden, paketler cdn.jsdelivr.net ve PyPI'den gelir; her dosya bir SHA-256 özetiyle denetlenir. Yalnızca hazır paketler kullanılır: hiçbir kurulum betiği çalışmaz. Her şey `<kod klasörü>/.runtime/python` içindedir.
- Bilgisayardaki Python'dan yavaştır: bir adımın başlaması yaklaşık 1 saniye, pandas ya da Matplotlib ile 3-6 saniye sürer.

## Sohbette

Korumalı alan kuruluysa sohbetteki model de orada Python çalıştırabilir: Claude Code, Codex (Codex ACP ile), Antigravity CLI ve araç çağırabilen yerel modeller. Bir toplam, bir grafik ya da değiştirilmiş bir tablo isteyin; Python'un adını anmanız gerekmez.

- **Kodun aldığı şeyler.** Bu sohbete eklediğiniz dosyaların ve sohbetteki önceki kodun ürettiği dosyaların kopyaları. Sohbet bir klasörde çalışıyorsa model o klasörden dosya adı verebilir; kod bunların kopyalarını alır. Kod klasörde hiçbir şeyi değiştirmez.
- **Gördüğünüz şeyler.** Resimler yanıtın altında durur; öteki dosyaları (Excel, CSV) oradan indirirsiniz. Kodun yalnızca gösterdiği bir grafik `chart.png` olarak kaydedilir. Bir yanıt en çok 20 dosya ve 100 MB gösterir. "Yeniden dene" bunların yerine yenilerini koyar.
- **Eksik olanlar.** Model hiçbir şey indirmez. Kodu, kurulu olmayan paketlere ihtiyaç duyarsa yanıtın altındaki bir kart bunları söyler; siz kurar ve "Yeniden dene"ye basarsınız. Korumalı alanın kendisi eksikse ve öneriler açıksa yanıt onu matplotlib, numpy, openpyxl ve pandas ile birlikte önerir.
- **Sınırlar.** Bir çağrı en çok 50 saniye çalışır. Hiçbir çağrı öncekinin değişkenlerini hatırlamaz; dosyaları bulur. Başka bir modelin verdiği görevi yapan model bu aracı almaz. Yerel bir model bu aracı yalnızca mesajda bir tablo ya da "hesapla", "grafik" gibi sözcükler varsa veya zaten başka araçları varsa alır, çünkü araçlar bağlamında yer kaplar. Küçük yerel modeller aracı daha zayıf kullanır: qwen2.5 bazen kodu çalıştırmaz, cevabına yazar.
- Korumalı alanın ağı yoktur; bu yüzden kodun okudukları bu bilgisayardan yalnızca yazdırdıkları olarak, seçtiğiniz modele gider. Bu, "Yalnızca bu bilgisayardaki modeller" seçeneği için de geçerlidir: orada model yereldir.

Kod: `mehteran/pycode.py`, `mehteran/pycode_run.mjs`, `mehteran/chat_code.py`.
