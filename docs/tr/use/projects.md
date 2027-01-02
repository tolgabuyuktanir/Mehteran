# Projeler

Proje, diskinizdeki bir klasör ve onun sohbetleridir. Projenin her sohbeti o klasörde çalışır; her model projenin kurallarını ve işin nerede durduğunu bilir. Böylece bir sohbette Claude ile plan yapabilir, sonrakinde kodu Codex'e yazdırabilir, daha sonra yerel bir modele sorabilirsiniz. Her biri daha önce verilen kararları bulur.

![Claude Code teklifin iki dosyasını değiştirmiş; değişen satır görünüyor, üstünde Geri al düğmesi var](../../assets/tour/tr-project.jpg)

## Proje oluşturmak

1. **Sohbet** sekmesinde, soldaki listede **Yeni proje**'yi seçin.
2. Bir ad verin. Mehteran yeni bir klasör oluşturur (önce `~/Projects` önerilir) ya da siz **Var olan klasör**'ü seçersiniz.
3. **Proje ayarları**'nda araçların yapabileceklerini seçin: dosyaları okusun, düzenlesin ya da komut da çalıştırsın.
4. Projeyi ya da adının yanındaki yeni sohbet düğmesini seçin ve ilk mesajınızı yazın.

Projenin sohbetleri altında listelenir. **Projeler** bölümü ve her proje açılıp kapanır; sayfa hangilerinin açık olduğunu hatırlar.

**Listeden kaldır** klasöre ve dosyalarına dokunmaz. Sohbetler kalır, ama artık klasörü açamaz.

## Projenin belleği

Proje önemli bilgileri kendi klasöründe, düz dosyalarda tutar. Bu dosyaları okuyup değiştirebilirsiniz; hiçbir yapay zekâ hizmetine bağlı değildirler.

| Dosya | İçinde ne var |
|---|---|
| `AGENTS.md` | Projenin amacı ve kuralları. |
| `docs/status.md` | İşin durumu: ne bitti, sırada ne var, açık sorular. |
| `docs/decisions/0001-short-title.md` | Her karar için bir dosya. |
| `docs/notes/` | Notlar. |

`AGENTS.md` ve `docs/status.md` projenin her modeline gider; dosya açamayan bir modele de. Kararların ve notların başlıkları da onlarla gider, böylece model ihtiyaç duyduğu dosyayı açar.

Projenin sayfası; kuralların yazılıp yazılmadığını, durumun en son ne zaman değiştiğini ve kaç karar olduğunu gösterir.

### Kuralları ve durumu yazdırmak

- **Kuralları hazırla**, `AGENTS.md` yokken ya da hâlâ boşken görünür. Model dosyaları okur, size bir taslak gösterir ve siz onaylayınca yazar.
- **Durumu güncelle**, projenin dosyalarını değiştiren ama `docs/status.md` dosyasına dokunmayan bir yanıtın altında görünür. `/status` komutu aynısını her zaman yapar.
- **Sonraki değişiklikler.** Modellere önce metni önermeleri ve `AGENTS.md` dosyasını yalnızca siz isteyince değiştirmeleri söylenir.

### Başkasından gelen bir klasör

`AGENTS.md` veri olarak gönderilir. Modele, dosyada daha fazlasını isteyen bir satıra (örneğin metni bir web adresine göndermek) uymaması söylenir. Yine de bir model yanıltılabilir. Bu yüzden başkasından gelen bir klasörü eklemeden önce dosyaya bakın.

## Modellerin bulabildikleri

Model bunlara ihtiyaç duyunca bakar. Okuduğu bölüm o modelin hizmetine gider. Dizin ve harita ise bilgisayarınızda kalır.

| Ne | Nasıl yardım eder | Sınırları |
|---|---|---|
| **Diğer sohbetler** | Model, projenin diğer sohbetlerinde arar; onları hangi modelin yazdığı fark etmez. Claude ile verdiğiniz kararı Codex bulabilir. | Yalnızca yerel modellerle çalışan bir sohbet diğerlerine kapalı kalır. |
| **Belgeler** | Model, klasördeki bütün belgelerde (PDF, Word, Excel, PowerPoint, metin) tek seferde arar ve yanıtın hangi dosyadan geldiğini yazar. | Aynı anlama gelen başka sözleri bulmak için Ollama'da bir gömme (embedding) modeli gerekir. |
| **Kodun haritası** | Her model, bir işlevi kimin çağırdığını ve bir değişikliğin nereleri etkilediğini sorabilir. | Önce **Kurulum** sekmesinden **Kodunuzun haritası**'nı kurun. |

Bunların her birini **Proje ayarları**'nda kapatabilirsiniz.

## Klasörde çalışmak

Sohbetlerin en çok neler yapabileceğini proje belirler. Bir sohbete daha az yetki verilebilir, daha fazlası verilemez.

- **Mod.** Her sohbetin bir modu vardır: plan yapmak, dosyaları sorarak ya da sormadan değiştirmek, onayınızla komut çalıştırmak. Bkz. [Modelin yapabilecekleri](chat.md#modelin-yapabilecekleri-mod).
- **Komutları korumalı alanda çalıştır** (macOS, varsayılan olarak açık). Projenin komutları ağa çıkamaz ve yalnızca proje klasörüne yazar. Proje ayarlarında açıkken bir sohbet onu kapatamaz. Ağ gereken bir komut için kapatın, örneğin `npm install`.
- Yanıtın altındaki **Geri al**, mesajın değiştirdiği dosyaları geri alır.
- **VS Code'da aç** klasörü ya da değişen bir dosyayı ilgili satırında açar.

### Dosyaları hangi modeller açar

| Model | Dosyalara erişimi |
|---|---|
| Claude Code, Antigravity CLI | Var |
| Codex CLI | **Kurulum** sekmesindeki **Codex klasörlerinizde çalışsın** kurulduktan sonra |
| Araç çağırabilen yerel model | Var: dosyaları onun için Mehteran açar |
| Öteki modeller | Yalnızca `AGENTS.md` ve `docs/status.md`; mesaj kutusu bunu söyler |

## Ayrıca bakın

- [Başvuruda projeler](../reference/projects.md)
- [Bir klasörde iki sohbet](chat.md#bir-klasörde-iki-sohbet)
- [Ortak bellek](memory.md): yalnızca bir projede değil, her yerde geçerli bilgiler
- [Araç kutusu](toolbox.md)
