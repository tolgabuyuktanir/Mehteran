# Projeler

Proje, diskinizdeki bir klasör ve onun sohbetleridir. Projenin her sohbeti o klasörde çalışır ve içindeki her model aynı kuralları, aynı durumu alır. Böylece bir model, başka bir modelin verdiği kararın üzerinden devam edebilir.

**Mimarideki yeri:** İstek ve Orkestrasyon ([parçalar](architecture.md#parçalar)). Projenin ayarları, sohbetlerinden çıkan bir isteğin en geniş yetkisini belirler. **Kod:** `mehteran/projects.py`, `mehteran/project_chats.py`, `mehteran/doc_search.py`, `mehteran/code_map.py`, `mehteran/folders.py`. **Kullanımı:** [Projeler](../use/projects.md).

## Proje oluşturma ve kaldırma

Soldaki listede **Yeni proje** iki yol sunar:

| | Yeni klasör | Var olan klasör |
|---|---|---|
| **Yeri** | İlk öneri `~/Projects`, sonra son projeyi oluşturduğunuz yer | Seçtiğiniz klasör |
| **Adı** | Klasör, projenin adını alır | Siz bir ad yazana kadar proje, klasörün adını alır |
| **AGENTS.md (kurallar) ve docs/status.md (durum) dosyalarını oluştur** | Başta açık | Başta kapalı |

Mehteran var olan bir dosyanın üzerine hiçbir zaman yazmaz. Projenin sohbetleri onun altında listelenir; orada açılan her yeni sohbet o klasörde çalışır.

**Listeden kaldır** klasöre ve dosyalarına dokunmaz. Sohbetler klasörsüz olarak kalır. Belgelerin dizini ve kodun haritası silinir.

### Klasör seçme

Klasörün yolunu yazmaz, klasörü seçersiniz. Projelerde, klasörle çalışan sohbetlerde ve bir çalıştırmanın sonuçlarında aynı seçici açılır. Seçici ev klasörünüzden, Masaüstü, Belgeler ya da İndirilenler klasöründen ya da projelerinizin klasöründen başlar. Bir klasörü tek basışla açar, yeni klasör oluşturur ve yapıştırılan bir yolu kabul eder.

Yalnızca klasörleri listeler, gizli olanları göstermez. Gizli bir klasörü açmak için yolunu yapıştırın. Mac'te macOS, Mehteran'ın Masaüstü, Belgeler ya da İndirilenler klasörünü açıp açamayacağını bir kez sorabilir.

### Reddedilen klasörler

Bir proje şu klasörleri kullanamaz; dosya değiştiren bir moddaki sohbet de kullanamaz:

- bir sistem klasörü;
- ev klasörünüzün tamamı;
- macOS'ta `~/Library`;
- Mehteran'ın veri klasörü, onun içindeki ya da onu içeren bir klasör.

Bir klasör yalnızca bir proje olabilir.

## Ayarlar

Bir sohbete projesinden daha azı verilebilir, daha fazlası verilemez. **Proje ayarları**'ndaki bir değişiklik bütün sohbetleri için geçerlidir. Sohbetlerinden birinde yanıt yazılırken yetkiler değiştirilemez.

| Ayar | Neyi belirler? |
|---|---|
| **Araçların yapabilecekleri** | **Proje dosyalarını okur**, **Proje dosyalarını düzenler** ya da **Dosyaları düzenler ve komut çalıştırır**. Bir sohbetin bununla hangi modları kullanabildiği: [Modlar](chat.md#projede) |
| **Komutları sormadan çalıştır**, **Komutları korumalı alanda çalıştır** | Komutların nasıl çalıştığını ([Komutlar](chat.md#komutlar), [Korumalı alan](chat.md#korumalı-alan)) |
| **Her zaman izin verilen komutlar** | Kartta izin verdiğiniz kalıplar; birini kaldırabilirsiniz |
| **Yeni sohbetlerin modeli** | Yeni bir sohbetin başladığı model |
| **Yalnızca bu bilgisayardaki modeller** | Projenin hiçbir sohbeti bu bilgisayarın dışındaki bir modeli kullanmaz |
| **Modeller projenin diğer sohbetlerini okuyabilir** | [Diğer sohbetler](#diğer-sohbetler); başta açık |
| **Modeller projenin belgelerinde arama yapabilir** | [Belgelerde arama](#belgelerde-arama); başta açık |
| **Modeller kodun haritasını kullanabilir** | [Kodun haritası](#kodun-haritası); başta açık |
| Bağlantılar | Sohbetlerinin hangi [bağlantılarınızı](connections.md) kullanabildiği |

## Dosyaları hangi model açabilir?

| Model | Ne alır? |
|---|---|
| Claude Code, Antigravity CLI | Dosyaları açar |
| Codex CLI | Mesaj kutusunun önerdiği küçük bir kurulumdan sonra dosyaları açar |
| Araç çağırabilen yerel bir model | Dosyaları onun için Mehteran açar |
| Gemini CLI, araç çağıramayan yerel bir model | Yalnızca `AGENTS.md` ve `docs/status.md`; mesaj kutusu bunu söyler |

Model olarak **Otomatik**, dosyaları açabilen bir modeli seçer.

## Projenin belleği

Proje için önemli olan bilgiler onun klasöründe, her insanın ve her aracın okuyabildiği dosyalarda durur.

| Dosya | İçinde ne var? | Sohbet ne alır? |
|---|---|---|
| `AGENTS.md` | Projenin amacı ve kurallar | Metni, en çok 20.000 karakter |
| `docs/status.md` | İşin durumu | Metni, en çok 20.000 karakter |
| `docs/decisions/0001-short-title.md` | Her karar için bir dosya | Son 40 dosyanın adları ve ilk başlıkları |
| `docs/notes/` | Notlar | Son 20 dosyanın adları ve ilk başlıkları |

Bunlar projenin her sohbetine gider, dosya açamayan bir modele de; değişince yeniden gönderilir. Model başlıklardan neye karar verildiğini ve hangi dosyayı açacağını anlar. Sizinle ilgili bilgiler burada değil, [ortak bellektedir](memory.md).

### Bu dosyaları kim değiştirir?

Modellere metni önce önermeleri ve `AGENTS.md` dosyasını yalnızca siz isteyince değiştirmeleri söylenir. Mehteran bunu zorla uygulatmaz. Her değişikliği yanıtın altında gösterir, `AGENTS.md` değiştiyse ayrıca uyarır; **Geri al** değişikliği geri alır.

Projenin sayfası kuralların yazılı olup olmadığını, durumun en son ne zaman değiştiğini ve kaç karar olduğunu tek satırda söyler. İki düğme yardımcı olur:

- **Kuralları hazırla**, dosyaları değiştirilebilen bir projede `AGENTS.md` yokken ya da hâlâ boş şablonken görünür. Mesaj kutusuna bir istek yazar; modeli siz seçer, mesajı siz gönderirsiniz. Model dosyaları okur ve size bir taslak gösterir. Ona ancak siz onaylayınca yazması söylenir.
- **Durumu güncelle**, son yanıt projenin dosyalarını değiştirip `docs/status.md` dosyasını değiştirmediyse o yanıtın altında görünür. Mesaj kutusunda görünen modele bir istek gönderir.

### Başkasından gelen klasör

`AGENTS.md`, işin nasıl görünmesi gerektiğini söyleyen veri olarak gönderilir. Modellere, içinde daha fazlasını isteyen bir satırı yok saymaları söylenir; örneğin bir web adresine metin göndermeyi. Bir model yine de yanıltılabilir. Başkasından gelen bir klasörü eklemeden önce o dosyaya bakın.

## Diğer sohbetler

Model, projenin diğer sohbetlerinde arama yapabilir ve uygun bölümü okuyabilir; o bölümü hangi modelin yazdığı fark etmez. Böylece bir sohbette Claude ile aldığınız kararı başka bir sohbette Codex bulabilir.

- **Ne zaman?** Model bunu gerektiğinde yapar. Öncesinde başka bir sohbetten hiçbir şey gönderilmez. Küçük bir yerel model bunu çoğu zaman kendiliğinden yapmaz: ona diğer sohbetlere bakmasını söyleyin.
- **Bilgisayardan ne çıkar?** Modelin okuduğu bölüm, o modelin sağlayıcısına gider. Sohbetler veri olarak verilir; eski bir sohbet güncelliğini yitirmiş olabilir.
- **Ne görürsünüz?** Yanıtta "Kullandı: Projenin diğer sohbetleri" yazar.

Bazı sohbetler kapalı kalır:

| Sohbet | Kim okuyabilir? |
|---|---|
| **Yalnızca bu bilgisayardaki modeller** seçili olan | Yalnızca aynı seçimi yapılmış sohbetler |
| Son yanıtını yerel bir modelin yazdığı | Yalnızca bağlantısı olmayan ve bu bilgisayarın dışındaki modellere görev vermeyen yerel bir model |

Zamanlanmış mesajlar, takımın görevleri ve Mehteran'ın araçlarını kullanamayan modeller diğer sohbetleri almaz.

## Belgelerde arama

Model, klasördeki bütün belgelerde tek seferde arama yapabilir ve uygun bölümü okuyabilir. Yanıtın hangi dosyadan geldiğini yazar; yanıtta "Kullandı: Projenin belgeleri" görünür. Sohbetin klasörü okuyabilmesi gerekir.

| | |
|---|---|
| **Aranır** | PDF, Word, Excel, PowerPoint, CSV, EPUB, OpenDocument, RTF, Markdown ve metin dosyaları |
| **Araç ister** | Taranmış bir PDF için Tesseract; OpenDocument ve RTF için Pandoc gerekir |
| **Dışarıda kalır** | Kaynak kod (araçlar onu kendi yollarıyla bulur), gizli dosya ve klasörler, bağlantılar (link), `node_modules`, git'in klasörleri |
| **Sınırlar** | Bir projede 5.000 belge; bir dosya için 100 MB, düz metin için 5 MB |

### Arama nasıl çalışır?

1. Mehteran ilk aramada bir dizin çıkarır. Sonraki her aramada yalnızca değişen dosyaları okur.
2. Büyük bir klasör birkaç arama sürer. Modele kaç dosyanın henüz okunmadığı söylenir ve Mehteran yanıttan sonra okumayı sürdürür.
3. Sorunun sözcükleri her zaman sayılır. Ollama'da bir gömme (embedding) modeli varsa (Kurulum'daki `bge-m3:567m` ya da `embeddinggemma`) arama, aynı şeyi başka sözlerle anlatan metni de bulur. "Paramız ne zaman geri gelir?" sorusu o zaman depozito maddesini bulur.
4. Küçük bir yerel model kendiliğinden pek arama yapmaz. Bu yüzden onun yerine Mehteran arar ve en uygun bölümleri mesajınızla birlikte gönderir.

Dizin de gömme modeli de bu bilgisayarda kalır; Ollama'nın bulut modelleri bunun için kullanılmaz. Modelin sağlayıcısına yalnızca modelin istediği bölümler gider. Aramayı proje ayarlarından kapatırsanız dizin silinir.

## Kodun haritası

Harita sayesinde model şunları sorabilir: bir işlevi kim çağırıyor, onu değiştirmek nereleri etkiler, bir işlevden ötekine nasıl gidiliyor, bir dosyada neler var, o dosyayı hangi dosyalar kullanıyor ve hangi parçalar merkezde. Yanıtlar, dosya ve satır içeren kısa satırlardır. Modelin yanıtında "Kullandı: Kodun haritası" yazar.

- **Kurulum.** **Kodunuzun haritası**'nı bir kez kurun: Kurulum → **Yerel araçlar** ya da Kurulum → **Ekle**. Python 3.11.5 ya da daha yenisi gerekir. Bundan sonra harita, kod içeren ve sohbetin dosyalarını okuyabildiği her projede çalışır.
- **Çıkarma.** Haritayı [graphify](https://github.com/Graphify-Labs/graphify) bu bilgisayarda, model kullanmadan, kodun kendisinden çıkarır. 235 dosyalı bir projenin ilk haritası 5 saniye sürdü. Bir değişiklikten sonraki ilk soruda harita önce güncellenir.
- **Yeri.** Harita Mehteran'ın veri klasöründe durur. Projeye hiçbir şey yazılmaz. Modelin sorduğu bölüm, okuduğu her dosya gibi o modelin sağlayıcısına gider.
- **Göremedikleri.** Harita kodu çalıştırarak değil, okuyarak çıkar. Yalnızca çalışma anında adıyla yapılan bir çağrı haritada eksik olabilir.

Haritayı proje ayarlarından kapatırsanız silinir.

## Klasörü açma

**VS Code'da aç** klasörü ya da değişen bir dosyayı değişen satırında açar. VS Code yoksa dosya yöneticisi klasörü gösterir. Mehteran projedeki bir dosyayı hiçbir zaman çalıştırmaz.

## Ne saklanır?

| Ne | Nerede |
|---|---|
| Projelerin listesi ve ayarları | [Veri klasöründe](data.md) `configurations/projects.json` |
| Belgelerin dizini | Veri klasöründe `databases/documents/<proje>.sqlite3` |
| Kodun haritası | Veri klasöründe `databases/code/<proje>/` |
| Kurallar, durum, kararlar, notlar | Projenin klasöründe |

En çok 100 proje olabilir.

## Ayrıca bakın

- [Sohbetler](chat.md): modlar, komutlar ve korumalı alan
- [Dosya değişikliklerini geri alma](undo.md)
- [Paralel çalışmanın iç yapısı](parallel-work.md): bir projede iki sohbet
- [Takım](team.md): bir mesajda birden çok model
