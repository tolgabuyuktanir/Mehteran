# Projeler

Proje, diskinizdeki bir klasör ve onun sohbetleridir. Projenin her sohbeti o klasörde çalışır. Projenin her modeli projenin kurallarını ve işin nerede durduğunu bilir. Böylece bir sohbette Claude ile plan yapabilir, sonrakinde kodu Codex'e yazdırabilir, daha sonra da yerel bir modele sorabilirsiniz: her biri diğerlerinin verdiği kararları bulur.

![Claude Code teklifin iki dosyasını değiştirmiş; değişen satır görünüyor, üstünde Geri al düğmesi var](../../assets/tour/tr-project.jpg)

## Proje oluşturmak

1. Soldaki listede **Yeni proje**'yi seçin.
2. Bir ad verin. Mehteran yeni bir klasör oluşturur (önce `~/Projects` önerilir) ya da var olan bir klasörü seçersiniz.
3. **Proje ayarları**'nda araçların neler yapabileceğini seçin: dosyaları okusun ya da değiştirebilsin. Projenin bir sohbetine daha az yetki verilebilir, daha fazlası verilemez.

Projenin sohbetleri altında listelenir. ChatGPT'de olduğu gibi **Projeler** bölümü ve her proje açılıp kapanır; sayfa hangilerinin açık olduğunu hatırlar. Bir projede yeni sohbet başlatmak için projeyi ya da adının yanındaki yeni sohbet düğmesini seçin.

**Listeden kaldır** klasöre ve dosyalarına dokunmaz. Sohbetler klasörsüz olarak kalır.

## Projenin belleği

Proje önemli bilgileri kendi klasöründe, okuyup değiştirebileceğiniz düz dosyalarda tutar:

| Dosya | İçinde ne var |
|---|---|
| `AGENTS.md` | Projenin amacı ve kuralları. |
| `docs/status.md` | İşin durumu: ne bitti, sırada ne var, açık sorular. |
| `docs/decisions/0001-short-title.md` | Her karar için bir dosya. |
| `docs/notes/` | Notlar. |

`AGENTS.md` ve `docs/status.md` projenin her modeline gider; dosya açamayan bir modele de. Kararların ve notların başlıkları da onlarla gider, böylece model ihtiyaç duyduğu dosyayı açar. Modellere önce metni önermeleri ve `AGENTS.md` dosyasını yalnızca siz isteyince değiştirmeleri söylenir.

- **Projenin sayfası belleğinde ne olduğunu söyler**: kuralların yazılıp yazılmadığını, durumun en son ne zaman değiştiğini ve kaç karar olduğunu.
- **Kuralları hazırla**, `AGENTS.md` yokken ya da hâlâ boşken görünür. Model dosyaları okur, size bir taslak gösterir ve siz onaylayınca yazar.
- **Durumu güncelle**, projenin dosyalarını değiştiren ama `docs/status.md` dosyasına dokunmayan bir yanıtın altında görünür. `/status` komutu aynısını her zaman yapar.

`AGENTS.md` veri olarak gönderilir. Modele, dosyada daha fazlasını isteyen bir satıra (örneğin metni bir web adresine göndermek) uymaması söylenir. Yine de bir model yanıltılabilir. Bu yüzden başka birinden gelen bir klasörü eklemeden önce dosyaya bakın.

## Modellerin bulabildikleri

- **Diğer sohbetler.** Model, projenin diğer sohbetlerinde arama yapabilir ve uygun bölümü okuyabilir; onları hangi modelin yazdığı fark etmez. Bir sohbette Claude ile verdiğiniz bir kararı sonraki sohbette Codex bulabilir. Yalnızca yerel modellerle çalışan bir sohbet diğerlerine kapalı kalır.
- **Belgeler.** Model, klasördeki bütün belgelerde (PDF, Word, Excel, PowerPoint, metin) tek seferde arama yapabilir ve yanıtın hangi dosyadan geldiğini yazar. Dizin bilgisayarınızda kalır; Ollama'da bir gömme (embedding) modeli varsa arama aynı anlama gelen başka sözleri de bulur.
- **Kodun haritası.** **Kodunuzun haritası** kuruluysa her model, bir işlevi kimin çağırdığını ve bir değişikliğin nereleri etkilediğini sorabilir.

**Proje ayarları** bunların her birini kapatabilir.

## Klasörde çalışmak

- Her sohbetin **modu** aracın neler yapabileceğini belirler: plan yapmak, dosyaları sorarak ya da sormadan değiştirmek ve onayınızla komut çalıştırmak. Bkz. [Modelin yapabilecekleri](chat.md#modelin-yapabilecekleri-mod).
- **Komutları korumalı alanda çalıştır** (macOS; varsayılan olarak açık, proje ayarlarında komutların yanında): projenin sohbetlerindeki komutlar ağa çıkamaz ve yalnızca proje klasörüne yazar. Açıkken projenin bir sohbeti onu kapatamaz. Ağ gereken bir komut için kapatın, örneğin `npm install`.
- Her yanıtın altındaki **Geri al**, mesajın değiştirdiği dosyaları geri alır.
- **VS Code'da aç** klasörü ya da değişen bir dosyayı ilgili satırında açar.
- Dosyaları Claude Code ve Antigravity CLI açabilir; Codex CLI da küçük bir kurulumdan sonra açar. Öteki modeller yalnızca `AGENTS.md` ve `docs/status.md` dosyalarını alır; mesaj kutusu bunu söyler.

Ayrıntılar [ayrıntılı başvuru belgesinde](../reference/projects.md).
