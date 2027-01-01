<div align="center">

<img src="docs/assets/icon.svg" width="80" alt="Mehteran">

# Mehteran

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/banner-tr-dark.png">
  <img src="docs/assets/readme/banner-tr.png" width="880" alt="Yapay zekâ iş akışlarınız, kendi bilgisayarınızda. Oku: PDF, Word, web, tarama. Sor: Claude, Codex, Gemini, yerel. Denetle: ikinci bir model. Onayla: karar sizde. Kaydet: Word, PDF, HTML ve fazlası. Ücretsiz ve açık kaynak, ek fatura yok, dosyalarınız sizde kalır, adımlar sırayla ya da paralel çalışır.">
</picture>

🧰 **Yeni: [bütün modelleriniz için tek araç kutusu](docs/tr/reference/adding.md).** Bir bağlantıyı, beceriyi ya da eklentiyi bir kez ekleyin. Claude Code, Codex, Antigravity CLI ve araç çağırabilen yerel modeller onu birlikte kullanır.

<a href="https://github.com/tolgabuyuktanir/Mehteran/actions/workflows/checks.yml"><img src="https://github.com/tolgabuyuktanir/Mehteran/actions/workflows/checks.yml/badge.svg" alt="Kontroller"></a>
<a href="https://www.npmjs.com/package/mehteran"><img src="https://img.shields.io/npm/v/mehteran?color=2151af&label=npm" alt="npm sürümü"></a>
<a href="LICENSE"><img src="https://img.shields.io/github/license/tolgabuyuktanir/Mehteran?color=017272" alt="MIT lisansı"></a>
<img src="https://img.shields.io/badge/çalışır-bilgisayarınızda-915c08" alt="Bilgisayarınızda çalışır">
<img src="https://img.shields.io/badge/dil-18-2151af" alt="18 arayüz dili">
<a href="https://github.com/tolgabuyuktanir/Mehteran/issues?q=is%3Aopen+label%3A%22good+first+issue%22"><img src="https://img.shields.io/github/issues/tolgabuyuktanir/Mehteran/good%20first%20issue?label=ilk%20katk%C4%B1%20i%C3%A7in&color=57b6b6" alt="İlk katkı için uygun işler"></a>

[English](README.md) · **Türkçe**

**Verin:** PDF · Word · PowerPoint · Excel · EPUB · web sayfaları · haber akışları · taranmış belgeler (OCR) · ses kayıtları (yazıya dökme)<br>
**Alın:** Word · PDF · Excel · PowerPoint · HTML · Markdown · EPUB · e-posta taslağı · JSON · CSV<br>
**Birlikte çalıştığı araçlar:** [Claude Code · Codex · Antigravity CLI · Ollama · LM Studio](#yapay-zekânızı-bağlayın)

**[Hızlı başlangıç ↓](#hızlı-başlangıç)** · [50 saniyelik videoyu izleyin ▶](https://tolgabuyuktanir.github.io/Mehteran/assets/video/literature-tr.mp4) · [Belgeler](https://tolgabuyuktanir.github.io/Mehteran/tr/docs/) · [Yenilikler ↓](#yenilikler)

</div>

## Neden Mehteran?

**Bütün yapay zekâ araçlarınız tek bir yerde, kendi bilgisayarınızda.**

Claude, ChatGPT ya da Gemini'yi zaten kullanıyorsunuz, her birini kendi uygulamasında. Mehteran'da hepsi, zaten sahip olduğunuz aboneliklerle birlikte çalışır:

- **Bütün modellerle tek bir sohbette konuşun.** Claude Code ile başlayın, Codex'ten ikinci görüş isteyin, bu bilgisayardaki bir modelle devam edin. Her biri önce konuşulanları alır. → [Sohbet](docs/tr/use/chat.md)
- **Projelerinizi yürütün.** Proje, diskinizdeki bir klasör ve onun sohbetleridir. Kuralları, durumu ve kararları, her modelin okuduğu düz dosyalardır. Modeller klasörde sizin seçtiğiniz modda çalışır ve her değişikliği geri alabilirsiniz. → [Projeler](docs/tr/use/projects.md)
- **Tekrarladığınız işi iş akışına çevirin.** Adımları bir kez kurun: belgeleri oku, modele sor, cevabı kontrol et, onayla, Word dosyası kaydet. Sonrasında işi tek tıklama yapar. → [İş akışı çalıştırma](docs/tr/use/run-a-workflow.md)

|  | Ayrı yapay zekâ uygulamaları | Mehteran |
|---|---|---|
| **Modeller** | Her sağlayıcı için ayrı uygulama | Claude Code, Codex, Antigravity CLI ve yerel modeller aynı sohbette |
| **Modelin bildikleri** | Her uygulamanın kendi belleği | Her model için tek bellek ve projenin dosyaları |
| **Araçlar** | Her uygulamada yeniden kurulur | Bağlantılar, beceriler, eklentiler ve kancalar her model için bir kez eklenir |
| **Tekrarladığınız iş** | İstemi her seferinde yeniden yazarsınız | İş akışı aynı adımları çalıştırır, tek seferde 50 dosyaya kadar, ve cevabı kontrol eder |
| **Sonuç** | Kopyalayacağınız bir metin | Geri alabileceğiniz dosya değişiklikleri ya da Word, PDF veya HTML dosyası |

- **Ek fatura yok.** Mehteran ücretsizdir. Zaten ödediğiniz yapay zekâ aboneliğini ya da bilgisayarınızdaki ücretsiz bir modeli kullanır.
- **Dosyalarınız sizde kalır.** Mehteran hesabı yok, Mehteran sunucusu yok. Metin yalnızca sizin seçtiğiniz yapay zekâ aracına gider.
- **Kullanıma hazır.** Belge, araştırma, sınav, iş ve yazılım için 78 iş akışı. Ya da kendinizinkini tek cümleyle anlatın.

<div align="center">

<img src="docs/assets/readme/hero-tr.gif" width="880" alt="Mehteran'da bir literatür sentezi: üç kısa çalışma ve bir araştırma sorusu; makaleler paralel okunur, sentezi Claude yazar; Codex onu makalelerin tam metniyle karşılaştırır; rapor Word, HTML ve Markdown olarak kaydedilir">

</div>

## Bir iş akışı nasıl çalışır

Bir iş akışı birkaç adımdan oluşur. Her adımı okuyabilirsiniz; her yapay zekâ talimatı, değiştirebileceğiniz düz bir metindir.

| | Adım | Ne yapar | Kim yapar |
|:-:|---|---|---|
| <img src="docs/assets/band/sancaktar.svg" width="48" alt="Sancaktar"> | **Oku** | PDF, Word dosyası, web sayfası, taranmış belge ya da ses kaydını metne çevirir | Mehteran, bu bilgisayarda |
| <img src="docs/assets/band/zurnaci.svg" width="48" alt="Zurnacı"> | **Sor** | bu metni bir talimatla gönderir ve cevabı alır | seçtiğiniz bir yapay zekâ modeli |
| <img src="docs/assets/band/davulcu.svg" width="48" alt="Davulcu"> | **Döngü** | uzun bir belgeyi parçalara böler ve her parçayı paralel olarak sorar | Mehteran ve model |
| <img src="docs/assets/band/nakkareci.svg" width="48" alt="Nakkareci"> | **Denetle** | cevabı kaynakla karşılaştırır, yanlış ya da eksik olanı listeler | ikinci bir model (ya da aynısı) |
| <img src="docs/assets/band/cevgenci.svg" width="48" alt="Çevgenci"> | **Dallan** | bir kurala göre ya da bir modele sorarak iki yoldan birini seçer | Mehteran ya da model |
| <img src="docs/assets/band/mehterbasi.svg" width="48" alt="Mehterbaşı"> | **Onayla** | siz metni kabul edene kadar bekler | siz |
| <img src="docs/assets/band/borucu.svg" width="48" alt="Borucu"> | **Kaydet** | Word, PDF, Excel, PowerPoint, HTML, Markdown, EPUB, e-posta taslağı, JSON ya da CSV yazar | Mehteran, bu bilgisayarda |

Bir adım, ihtiyaç duyduğu adımlar bitince başlar. Birbirine bağlı olmayan adımlar aynı anda çalışır.

**Mehteran bir takımdır.** *Mehteran*, Osmanlı'nın askerî bandosu mehterin çalgıcılarıdır. Her adım türünün bir çalanı vardır; onu düzenleyicide, talimatlarda ve çalıştırmada adımın üzerinde görürsünüz. [Bütün takımla tanışın](docs/tr/reference/the-band.md).

### Bir örnek: Literatür sentezi

Üç makale ve bir araştırma sorusu verirsiniz. İş akışının tamamı şudur:

```mermaid
flowchart LR
  q["❓ Araştırma sorusu"] --> s
  p1["📄 Makale 1"] --> r1["Oku"]
  p2["📄 Makale 2"] --> r2["Oku"]
  p3["📄 Makale 3"] --> r3["Oku"]
  r1 & r2 & r3 --> s["✦ Sentezi yaz<br><b>Claude</b>"]
  s --> c["✓ Atıfları denetle<br><b>Codex</b>"]
  r1 & r2 & r3 -.-> c
  s --> m["Raporu birleştir"]
  c --> m
  m --> e["⬇ Raporu kaydet<br>Word · HTML · Markdown"]
```

Üç makale aynı anda okunur. Claude sentezi kaynak göstererek yazar. Codex her atfı makalelerle karşılaştırır ve düzeltmeleri listeler. Tek bir rapor alırsınız: Word, HTML ve Markdown.

## Tek uygulama, beş yol

- **Bütün modellerle sohbet edin.** Sohbet sekmesinde yazın, modeli her mesajda değiştirin. Yeni model önce konuşulanları alır. [Sohbet](docs/tr/use/chat.md)
- **Bir proje yürütün.** Diskinizdeki bir klasörü seçin. Modeller klasörün kurallarını ve durumunu okur, sizin seçtiğiniz modda çalışır: yalnızca okumak, plan yapmak, dosyaları değiştirmek ya da komut da çalıştırmak. [Projeler](docs/tr/use/projects.md)
- **Hazır bir iş akışını çalıştırın.** 10 kategoride 78 şablon: bir sözleşmeyi anlatın, toplantı tutanağı yazın, üç makaleyi sentezleyin, sınav alıştırma seti hazırlayın, teklifleri karşılaştırın, ilan sitelerinde arayın. [Hızlı başlangıç ↓](#hızlı-başlangıç)
- **Kendinizinkini kurun.** Neye ihtiyacınız olduğunu bir cümleyle yazın. Uyan hazır iş akışları hemen görünür; yoksa kurulu yapay zekâ aracınız yenisini kurar. Sonra **Değişikliği anlatın**: bir cümle yazın, kaydetmeden önce "Yeni" ve "Değişti" olarak işaretlenmiş yeni adımları görün. Ya da adımları bir tuvale çizin ve tek bir adımı tek başına deneyin.
- **Sizin yerinize çalışsın.** Bir iş akışını her dosya için ayrı, bir zamanlamayla, arka planda ya da komut satırından çalıştırın: `./mehter run <iş akışı> --input ad=değer`. [Komut satırı ↓](#komut-satırı)

## Neler sunar

- 💳 **Ek fatura yok.** Mehteran zaten ödediğiniz yapay zekâ aboneliğini ya da bu bilgisayardaki ücretsiz bir modeli kullanır. Her model çağrısından API anahtarlarını çıkarır; böylece bir araç yanlışlıkla bir API hesabına ücret yazamaz. Mehteran'ın kendisi ücretsizdir.
- 🔒 **Dosyalarınız sizde kalır.** Arayüz yalnızca `127.0.0.1` üzerinde çalışır. Çalıştırmalar, sonuçlar ve ayarlar diskinizdeki klasörlerdir. "Yalnızca yerel" işaretli bir iş akışı bilgisayardan hiçbir metin göndermez.
- ✓ **Denetlenmiş cevaplar.** Birçok iş akışı kendi işini ayrı bir adımda, çoğu zaman başka bir şirketin modeliyle denetler; önemli adımlar onayınızı bekler.
- 📄 **Gerçek belgeler girer, çıkar.** Sonuçlar biçimli açılır; tablolarla ve Mehteran'ın kendi çizdiği grafiklerle. Bir sonucu düzenleyin, iki çalıştırmayı karşılaştırın ve ihtiyacınız olan biçimde indirin.
- ⏳ **Kullanım sınırları işi durdurmaz.** Adım sınırın sıfırlanmasını bekler ya da model sıranızdaki bir sonraki modelle devam eder. Sohbette ve takımda [işi sonraki model devralır](docs/tr/use/usage-limits.md).
- 🔎 **Sizin için sitelerde arar.** Ev ya da araba ilanı, tarihlerinize uygun otel; bağlantılarıyla tek bir tabloda karşılaştırılır. Bunu yalnızca okuyan bir tarayıcı yapar; rezervasyon yapmaz, kimseyle iletişime geçmez.
- 💬 **Modellerinizin hepsiyle sohbet.** Sohbet sekmesi sohbetlerinizi bu bilgisayarda saklar. Modeli her mesajda değiştirin: yeni model önceki mesajları da alır. Ortak bellek, orada tuttuğunuz sizinle ilgili bilgileri her modele verir; bir mesaj zamanlanarak da gönderilebilir. "Takım" açıkken seçtiğiniz model Mehterbaşı olur: işe hemen başlar ve çalışırken diğer modellerinize görev verir, proje klasöründe de. Modeller aynı anda okur ve yazar; yazanların her biri klasörün kendi kopyasında çalışır, değişiklikleri Mehteran birleştirir ve tek bir "Geri al" her şeyi geri alır.
- 📁 **Kendi klasörlerinizde projeler.** Proje, diskinizdeki bir klasör ve onun sohbetleridir. Modeller klasörün dosyalarını okuyup düzenleyebilir, belgelerinde arayabilir ve projenin öteki sohbetlerini okuyabilir. Her yanıt değişen dosyaları listeler; "Geri al" onları eski hâline getirir. [Projeler](docs/tr/reference/projects.md)
- 🧰 **Bütün modelleriniz için tek araç kutusu.** Kurulum'da [bağlantıları](docs/tr/reference/connections.md) (MCP sunucuları), [becerileri](docs/tr/reference/skills.md) ve [eklentileri](docs/tr/reference/plugins.md) arayın, her birini bir kez ekleyin. [Kancalar](docs/tr/reference/hooks.md), siz komutu görüp izin verdikten sonra biçimlendiricinizi ya da testlerinizi kendiliğinden çalıştırır.
- 🧮 **Kesin işler için Python.** Toplamlar, tablolar ve grafikler modelin tahmininden değil, koddan gelir. Kod, internete erişemeyen korumalı bir alanda çalışır: iş akışı adımında da sohbette de. [Python kodu](docs/tr/reference/python-steps.md)
- 🗂️ **Her çalıştırma saklanır.** Canlı izleyin, durdurup devam ettirin, aynı değerlerle yeniden çalıştırın.
- 🌍 **Sizin diliniz.** Arayüz 18 dilde; yapay zekâ seçtiğiniz dilde cevap verir.

<table>
<tr>
<td width="50%"><img src="docs/assets/readme/tr-setup.jpg" alt="Oturum açıldıktan sonra Kurulum sekmesi"></td>
<td width="50%"><img src="docs/assets/readme/tr-library.jpg" alt="İş akışları sekmesi: kullanıcının kendi sözleriyle yazdığı ihtiyaç, ona uyan hazır iş akışı ve şablonlar"></td>
</tr>
<tr>
<td align="center"><sub>Yapay zekâ hesabınızı seçin, tek düğmeyle oturum açın…</sub></td>
<td align="center"><sub>…sonra 78 iş akışından birini seçin ya da kendinizinkini anlatın.</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/assets/readme/tr-parallel.jpg" alt="Çalıştırma çizimi: paralel okunan üç makale sentez adımına bağlanır"></td>
<td width="50%"><img src="docs/assets/readme/tr-check.jpg" alt="Atıf denetimi: düzeltmelerle güvenilir; sentezden ve makaleden alıntılarla"></td>
</tr>
<tr>
<td align="center"><sub>Üç makale paralel okunur, sentezi Claude yazar…</sub></td>
<td align="center"><sub>…ardından Codex her atfı makalelerle karşılaştırır.</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/assets/readme/tr-run.jpg" alt="Onay bekleyen bir çalıştırma: çizim ve yanında Onayla ve Reddet düğmeleri"></td>
<td width="50%"><img src="docs/assets/readme/tr-result.jpg" alt="Grafikli bir çalıştırma sonucu"></td>
</tr>
<tr>
<td align="center"><sub>Her adım canlı görünür; bir şey kaydedilmeden önce siz onaylarsınız…</sub></td>
<td align="center"><sub>…ve sonuç biçimli açılır; Word, HTML ya da Markdown olarak hazırdır.</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/assets/readme/tr-chat.jpg" alt="Sohbet sekmesi: Claude Code sözler ve süreler tablosuyla yanıtlar ve belleğe bir bilgi önerir; Codex CLI aynı sohbette ikinci görüşü verir"></td>
<td width="50%"><img src="docs/assets/readme/tr-memory.jpg" alt="Bellek paneli: kaydedilmiş beş bilgi ve bir modelin önerdiği, Kaydet'i bekleyen bir bilgi"></td>
</tr>
<tr>
<td align="center"><sub>Claude Code ile sohbet edin, sonra aynı sohbette Codex'ten ikinci görüş alın…</sub></td>
<td align="center"><sub>…sizinle ilgili bilgiler, her modelin aldığı tek bir bellekte durur.</sub></td>
</tr>
</table>

## Hızlı başlangıç

Windows ya da Mac bir bilgisayar ve internet bağlantısı yeterlidir. Önceden başka bir şey kurmanız gerekmez. Linux için [Diğer kurulum yolları](#diğer-kurulum-yolları) bölümüne bakın.

1. **Mehteran'ı indirin.** Şu bağlantıya tıklayın: [Mehteran'ı indir (zip dosyası)](https://github.com/tolgabuyuktanir/Mehteran/archive/refs/heads/main.zip). Tarayıcınız `Mehteran-main.zip` dosyasını kaydeder; genellikle **İndirilenler** klasörüne.
2. **Zip dosyasını açın.**
   - **Windows:** `Mehteran-main.zip` dosyasına sağ tıklayın, **Tümünü Ayıkla…** seçeneğini seçin, sonra **Ayıkla**'ya tıklayın.
   - **Mac:** `Mehteran-main.zip` dosyasına çift tıklayın. `Mehteran-main` klasörü zaten oradaysa bu adımı atlayın.
3. **Mehteran'ı başlatın.** Açtığınız `Mehteran-main` klasörüne girin. İçinde ikinci bir `Mehteran-main` klasörü varsa ona girin.
   - **Windows:** `Open Mehteran.bat` dosyasına çift tıklayın. "Windows bilgisayarınızı korudu" uyarısı çıkarsa **Ek bilgi**'ye, sonra **Yine de çalıştır**'a tıklayın.
   - **Mac:** `Open Mehteran.command` dosyasına çift tıklayın. Mac dosyayı açamadığını söylerse **Sistem Ayarları** → **Gizlilik ve Güvenlik**'i açın, aşağı kaydırın, `Open Mehteran.command` için **Yine de Aç**'a tıklayın ve onaylayın. Eski macOS sürümlerinde: dosyaya sağ tıklayın, **Aç**'ı seçin, sonra yine **Aç**'a tıklayın.

   İçinde yazılar olan bir pencere açılır. Bu, Mehteran'ın penceresidir: Mehteran'ı kullandığınız sürece açık bırakın. İlk açılış bir-iki dakika sürebilir. Sonra Mehteran tarayıcınızda açılır.
4. **Yapay zekâ hesabınızı seçin.** Mehteran **Kurulum** sekmesinde açılır ve **Hangi yapay zekâ hesabınız var?** diye sorar. Birine tıklayın:
   - **Claude**: Claude Pro veya Max aboneliği.
   - **ChatGPT**: ChatGPT Plus veya Pro.
   - **Google**: Google hesabı.
   - **Aboneliğim yok**: bu bilgisayarda çalışan ücretsiz bir model. Daha yavaştır ve yeterli bellek ister.

   Emin değilseniz zaten ödediğiniz hesabı seçin. Mehteran sonra gerekenleri kurar. Bu birkaç dakika sürer.
5. **Giriş yapın.** Kurulum bitince bir giriş düğmesi çıkar. Ona tıklayın: **Claude ile giriş yap**, **ChatGPT ile giriş yap** ya da **Google ile giriş yap**. Bir pencere ve tarayıcınızda bir giriş sayfası açılır. Orada hesabınızla giriş yapın. Kurulum sayfası kendiliğinden güncellenir.
   - **Aboneliğim yok** seçtiyseniz bunun yerine **Önerilen modeli indir**'e tıklayın. Düğme modelin adını da gösterir.
6. **İlk çalıştırmayı başlatın.** **Kurulum tamamlandı** yazısını görünce **İş akışlarına git →** düğmesine tıklayın. **Bir belgeyle çalış** kartını bulun.
   - Kısa bir örnekle denemek için **Örnek belgeyle deneyin**'e tıklayın.
   - Kendi dosyanızı kullanmak için **Belge seç ve başla**'ya, sonra **Dosya seç**'e tıklayın ve bir PDF ya da Word dosyası seçin (örneğin bir resmî yazı ya da bir sözleşme).

   Ardından **Çalıştırmayı başlat**'a tıklayın.
7. **Sonucu alın.** Mehteran çalışırken her adımı gösterir. Çalıştırma bitince anlatım **Sonuçlar** altında görünür. Word dosyası olarak kaydetmek için **↓ Anlatım (Word)** düğmesine tıklayın.

> [!TIP]
> Mehteran'ı sonra yeniden başlatmak için aynı dosyaya çift tıklayın (`Open Mehteran.bat` ya da `Open Mehteran.command`). Mehteran'ın penceresini kapatmak Mehteran'ı durdurur. Başka bir yapay zekâ hesabı kullanmak için **Kurulum** sekmesinde **Değiştir**'e tıklayın.

Ayarlar, yerel modeller, zamanlamalar ve komut satırı gibi diğer her şey [belgelerde](https://tolgabuyuktanir.github.io/Mehteran/tr/docs/) anlatılır.

## Yapay zekânızı bağlayın

Mehteran zaten sahip olduğunuz bir yapay zekâ aracını kullanır; oluşturmanız gereken bir Mehteran hesabı yoktur. **Kurulum** sekmesi **Hangi yapay zekâ hesabınız var?** diye sorar, aracı kurar ve oturum açmanızı sağlar.

| Elinizde olan | Kurulum sekmesinde seçin | Metin nereye gider |
|---|---|---|
| Claude Pro ya da Max aboneliği | **Claude** (Claude Code) | Anthropic |
| Ücretli bir ChatGPT planı | **ChatGPT** (Codex CLI) | OpenAI |
| Bir Google hesabı | **Google** (Antigravity CLI, ücretsiz) | Google |
| Abonelik yok | **Abonelik yok**: bu bilgisayarda ücretsiz bir model (Ollama) | Bu bilgisayarda kalır |
| LM Studio, llama.cpp ya da vLLM | **Yerel sunucu (OpenAI uyumlu)** | Bu bilgisayarda kalır |
| Bir Gemini API anahtarı | **Gemini CLI** (anahtar üzerinden ücretli) | Google |

Kurulum sekmesindeki her araç kartı, o aracın kullanım sınırından ne kadar kaldığını gösterir; yan panelin altı aynısını her sekmede gösterir. Bir adımın modeli `auto` ise Mehteran, model sıranızda kurulu, oturumu açık ve API anahtarıyla ücretlendirilmeyen ilk aracı seçer. Bir adım diğerlerinden farklı bir model de kullanabilir: örneğin Claude yazar, Codex denetler.

İsteğe bağlı yerel araçlar (Ollama, Tesseract OCR, PDF için Typst, Pandoc, konuşmayı yazıya çevirmek için whisper.cpp, qpdf) yalnızca siz isteyince kurulur; sabitlenmiş sürümlerdir ve SHA-256 özetleriyle doğrulanır.

## Abonelikler ve sağlayıcı koşulları

Mehteran, sağlayıcıların kendi değiştirilmemiş komut satırı araçlarını bilgisayarınızda, kendi hesabınızla açılmış oturumla başlatır. Oturum bilgilerinizi hiçbir zaman okumaz, saklamaz ya da başka bir yere iletmez.

**Mehteran'ın varsayılan davranışı:** zamanlanmış ve toplu çalıştırmalar yalnızca yerel modelleri ve API anahtarlı araçları kullanır. Abonelik ya da ücretsiz hesap kullanacak bir adım, zamanlama oluşturulurken ya da toplu çalıştırma başlarken nedeni söylenerek reddedilir; model `auto` ise bu araçlar atlanır. Bu çalıştırmalarda aboneliklere izin vermek için Kurulum → Sıra ve izinler → Zamanlanmış ve toplu çalıştırmalar altında "Zamanlanmış ve toplu çalıştırmalarda aboneliklere ve ücretsiz hesaplara izin ver" seçeneğini açın. Kendi başlattığınız bir çalıştırma bundan etkilenmez.

<details>
<summary><b>Sağlayıcıların koşulları ne diyor</b></summary>

- Anthropic'in [Tüketici Koşulları](https://www.anthropic.com/legal/consumer-terms) (Consumer Terms), madde 3.7, hizmetlere "through automated or non-human means, whether through a bot, script, or otherwise" (otomatik ya da insan dışı yollarla; bot, betik ya da başka bir yolla) erişmeyi yasaklar. İstisnalar, Anthropic API anahtarı ve Anthropic'in açıkça izin verdiği kullanımlardır.
- Claude Code'un [hukuk sayfası](https://code.claude.com/docs/en/legal-and-compliance) şuna izin verir: "an end user [...] signing in to the unmodified Claude Code binary with their own Claude subscription" (bir son kullanıcının değiştirilmemiş Claude Code programında kendi Claude aboneliğiyle oturum açması). Sayfa şunu da söyler: "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code" (Pro, Max ve Ultra planlarının duyurulan kullanım sınırları, Claude Code'un olağan, bireysel kullanımını varsayar). Ürün geliştirenler ise "should use API key authentication" (API anahtarıyla kimlik doğrulama kullanmalıdır).
- OpenAI, `codex exec` komutunu "repeatable workflows and pipelines" (tekrarlanabilir iş akışları ve işlem hatları) için belgeler ([Codex CLI](https://developers.openai.com/codex/cli)). [ChatGPT planıyla Codex](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) makalesi otomasyondan söz etmez.
- Google'ın [Gemini CLI koşullar sayfası](https://google-gemini.github.io/gemini-cli/docs/tos-privacy.html), her oturum açma türüne hangi koşulların uygulandığını söyler. Otomasyondan söz etmez.

Bu yüzden tüketici aboneliğiyle zamanlanmış, toplu ya da arka planda çalıştırmalara izin verilip verilmediği açıkça belli değildir. Hesabınızın kullanımından siz sorumlusunuz. Yoğun ya da gözetimsiz kullanım için (zamanlamalar, toplu çalıştırmalar, arka plan) sağlayıcıların önerdiği yol API anahtarıdır: Kurulum → Sıra ve izinler → Araç başına ayarlar altında o araç için "API anahtarına izin ver (ücretli)" seçeneğini açın. Yerel bir modelin (Ollama, LM Studio) böyle koşulları yoktur.

Bu bir hukuki tavsiye değildir. 24 Kasım 2026'da denetlendi; koşullar değişebilir.

</details>

## Diğer kurulum yolları

[Hızlı başlangıç](#hızlı-başlangıç), GitHub sayfasının zip dosyasını kullanır (sayfada da var: **Code**, sonra **Download ZIP**). Her sistemde başlatıcı Python 3.11 ya da üstünü kullanır; bilgisayarda yoksa Mehteran ilk açılışta kendine ayrı bir Python (uv) kurar (bir-iki dakika). Arayüz tarayıcıda `http://127.0.0.1:8766/` adresinde açılır ve terminal penceresi açık kaldıkça çalışır. Tarayıcı kendiliğinden açılmazsa bu adresi açın.

<details>
<summary><b>Linux</b></summary>

Zip dosyasını açın (ya da `git clone https://github.com/tolgabuyuktanir/Mehteran.git`), sonra o klasörde bir terminalde `./mehter ui` komutunu çalıştırın.

</details>

<details>
<summary><b>git ile</b></summary>

`git clone` ile alınan bir kopya (macOS, Windows ya da Linux) güncel kalır: başlatıcı, arayüz açılmadan önce `mehter update` komutunu çalıştırır (bkz. [Güncellemeler](#güncellemeler)).

</details>

<details>
<summary><b>npm ile</b></summary>

Bilgisayarda Node.js 18 ya da daha yenisi varsa (Claude Code, Codex ve Gemini CLI onunla kurulur) tek komut yeterlidir:

```
npx mehteran
```

İlk çalıştırma npm sürümündeki kaynak kodu `~/Mehteran` klasörüne kurar ve arayüzü açar. Kurulum için `tar` gerekir. Sonraki seferlerde yine `npx mehteran` yazın. Her komut aynı şekilde çalışır: `npx mehteran templates`, `./mehter templates` ile aynıdır. Başka bir klasör için `MEHTERAN_DIR` değişkenini ayarlayın.

</details>

<details>
<summary><b>macOS dosyayı başlatmazsa</b></summary>

"Gerekli erişim izinleriniz yok" uyarısı çıkarsa: Terminal'i açın, `sh ` yazıp (sonunda boşluk) `Open Mehteran.command` dosyasını Terminal penceresine sürükleyin ve Enter'a basın.

</details>

## Komut satırı

<details>
<summary><b>Komutlar, <code>mehter doctor</code> ve <code>mehter eval</code></b></summary>

```
./mehter templates                                     şablonları listeler
./mehter run <şablon ya da dosya> --input ad=değer     bir iş akışını çalıştırır
./mehter runs                                          çalıştırma geçmişi
./mehter update                                        git kopyasını günceller
./mehter doctor                                        kurulu yapay zekâ araçlarını denetler (model çağrısı yok)
./mehter eval [--model m] [--case id ...] [--out klasör]   değerlendirme setini çalıştırır
./mehter eval --compare once.json sonra.json           iki değerlendirme raporunu karşılaştırır
```

Windows'ta `./mehter` yerine `mehter` yazın.

`mehter doctor` kurulu her yapay zekâ aracını model çağrısı yapmadan denetler. Mehteran'ın verdiği her seçenek aracın `--help` çıktısında (alt komutununkinde, örneğin `codex exec`) geçmelidir. Ayrıca Claude Code'un `/usage` raporunun okunabildiğini ve Codex'in bir kullanım günlüğü olup olmadığını denetler. Her denetim için bir satır yazar. Bir denetim başarısız olursa çıkış kodu 1'dir. Bir araç güncellemesinden sonra çalıştırın.

`mehter eval`, `evals/cases.json` içindeki değerlendirme setini çalıştırır: 6 temel şablon üzerinde 7 durum (`document-summary`, `meeting-minutes-actions`, `contract-risk-review`, `email-reply-draft`, `code-review`, `ask-your-documents`). Bir durum, belgede cevabı olmayan bir soru sorar; bir belge gizli, içine yerleştirilmiş bir talimat taşır. Çalıştırmalar Kurulum sekmesindeki araçlarla gerçek model çağrıları yapar; bu yüzden kullanım sınırlarınızdan harcar. Her sonucu kurallar denetler: çıktı dili, gerekli bilgiler, yasak metinler ve uzunluk. `--model`, her durumun her adımı için tek bir model seçer. Çalıştırmalar geçici bir veri klasörü kullanır; çalıştırma geçmişiniz temiz kalır. Rapor (JSON) `<veri>/evals/` klasörüne yazılır. Denetimler kuraldır, bir değerlendirici değildir: geçen bir durum yine de kötü okunabilir.

</details>

## Güncellemeler

<details>
<summary><b>git, npm ve zip kopyaları; araçların kurulduğu yerler</b></summary>

Uygulamayı git ile aldıysanız (`git clone` veya `gh repo clone`), `mehter update` onu günceller. Başlatıcı bunu arayüz her açılmadan önce çalıştırır. GitHub'dan çeker ve yalnızca ileri sarma (fast-forward) birleştirmesi uygular. İnternet ya da GitHub girişi yoksa, ya da kod bu bilgisayarda değiştirildiyse güncellemeyi bir mesajla atlar ve Mehteran olduğu gibi açılır.

Yeni npm sürümünü kurmak için `MEHTERAN_DIR` ile yeni bir klasör seçin; bkz. [Güncellemeler](docs/tr/start/install.md#güncellemeler). Sonraki `npx mehteran` çalıştırmaları mevcut kopyayı başlatır.

Zip dosyası indirdiyseniz yeni zip'i indirin. Mehteran'ın iş akışları ve çalıştırmaları kod klasörünün dışında saklanır; oldukları yerde kalırlar.

Codex, Node.js ve PDF okuyucu uygulamanın kendi klasörüne (`.runtime/`) kurulur. Claude Code, Antigravity CLI ve ayrı Python (uv) kullanıcı klasörünüze (`~/.local/bin`; Windows'ta `%LOCALAPPDATA%` altına) kurulur. Uygulamayı silmek için klasörünü ve Mehteran'ın veri klasörünü silin (bkz. belgeler).

</details>

## Çalıştırma dosyalarını saklama

<details>
<summary><b>Çöp kutusu, eski çalıştırmaları silme ve otomatik bakım</b></summary>

Silinen bir çalıştırma **Çalıştırmalar** sekmesindeki **Çöp kutusu**'na gider. Geri almak için orada **Geri yükle**'ye tıklayın. **Eski çalıştırmaları sil…** eski çalıştırmaları ve dosyalarını kalıcı olarak siler. Mehteran verilerinin boyutunu ve boş disk alanını da gösterir.

Otomatik bakım istiyorsanız veri klasöründeki `configurations/engine.toml` dosyasına şu seçenekleri ekleyebilirsiniz. Otomatik silme varsayılan olarak kapalıdır.

```toml
retain_runs_days = 90
retain_usage_days = 365
max_run_storage_gib = 10
```

Bakım arayüz açıldığında ve açık kaldığı sürece günde bir çalışır. `retain_runs_days` tamamlanmış eski çalıştırmaları çöp kutusundakiler dahil kalıcı olarak siler. `retain_usage_days` eski kullanım kayıtlarını temizler. Depolama sınırı yeni çalıştırmaların kabulünde denetlenir. Devam eden işlerin yazabileceği çıktı boyutunu sınırlamaz.

</details>

## Kitap çevirisi

<details>
<summary><b>Eski kitap çevirisi uygulamasını kullanmış bilgisayarlar için</b></summary>

Kitap çevirisi uygulaması artık Mehteran'ın bir parçası değildir. Onu kullanmış bir bilgisayar (`books/` içinde bir kitap ya da kod klasöründe bir `config.toml` varsa) onu korur: kodu eksikse Mehteran onu git geçmişinden aynı yere bir kez geri koyar. `./translate ui` (Windows'ta `translate ui`), kitaplar, ayarlar ve talimatlar çalışmayı sürdürür. Çeviri uygulaması artık güncelleme almaz. npm'den ya da zip dosyasından kurulan bir kopya değiştirilmez. Yeni kurulumlara çeviri uygulaması gelmez.

</details>

## Belgeler

Aynı belgeler üç yerdedir: aramasıyla birlikte [web sitesinde](https://tolgabuyuktanir.github.io/Mehteran/tr/docs/), GitHub'da [docs/tr](docs/tr/README.md) klasöründe ve Mehteran'ın kendisinde. Sayfanın altındaki **Kullanım kılavuzu** onları internet olmadan açar.

| | |
|---|---|
| **Başlangıç** | [Hızlı başlangıç](docs/tr/start/quick-start.md) · [Kurulum](docs/tr/start/install.md) · [Yapay zekâ araçlarını bağlama](docs/tr/start/connect-ai.md) · [Sağlayıcı koşulları](docs/tr/start/provider-terms.md) |
| **Sohbet ve projeler** | [Sohbet](docs/tr/use/chat.md) · [Projeler](docs/tr/use/projects.md) · [Araç kutusu](docs/tr/use/toolbox.md) · [Takım](docs/tr/use/team.md) · [Ortak bellek](docs/tr/use/memory.md) |
| **İş akışları** | [İş akışı çalıştırma](docs/tr/use/run-a-workflow.md) · [Sonuçlar](docs/tr/use/results.md) · [Kullanım sınırları](docs/tr/use/usage-limits.md) · [Yerel modeller](docs/tr/use/local-models.md) |
| **Oluşturma** | [İş akışı oluşturma](docs/tr/build/build-a-workflow.md) · [Adım türleri](docs/tr/build/step-types.md) · [İş akışı dosyası](docs/tr/build/workflow-file.md) |
| **Yardım** | [Sorun giderme](docs/tr/help/troubleshooting.md) · [Verileriniz](docs/tr/help/your-data.md) · [Güvenlik](docs/tr/help/security.md) · [Komut satırı](docs/tr/help/command-line.md) |
| **Başvuru** | Her ekran, ayar, API yolu ve sınır: [web arayüzü](docs/tr/reference/web-interface.md) ve [öteki başvuru sayfaları](docs/tr/README.md) |

## Geliştirme

<details>
<summary><b>Kod, testler ve sürümler</b></summary>

- Kod: `mehteran/`, yalnızca Python standart kütüphanesi ve `mehteran/_vendor/` içine konmuş PyYAML (araç kurucusu, belge okuma ve Word dışa aktarma gibi ortak kod `mehteran/common/` içindedir); arayüz derleme adımı olmayan düz JavaScript'tir.
- Testler: `python3 -m unittest discover tests`. Sahte bir yapay zekâ aracı kullanır, ağa bağlanmaz. CI onları Ubuntu (Python 3.11 ve 3.14), macOS ve Windows (Python 3.12) üzerinde çalıştırır.
- Değerlendirme seti (`evals/`, `mehter eval`) gerçek model çağrıları yapar. CI onu çalıştırmaz.
- npm paketi (`npx mehteran`) `npm/` klasöründedir. Başlatıcı paketteki kaynak kodu kurar ve Mehteran'ı açar.
- Sürüm yayımlamak için şu adımları izleyin.
  1. `npm/package.json` içindeki `version` ve `mehteran/__init__.py` içindeki `__version__` alanlarına aynı yeni sürüm numarasını yazın. Uygulama Python dosyasındaki numarayı gösterir. Bir önceki sürümü `website/older-versions.json` içindeki `here` listesine yazın, daha eskisini `github` listesine taşıyın (web sitesinin sürüm menüsü). Yenilikleri `website/src/components/DocsHome.js` dosyasına ve `docs/en/README.md` ile `docs/tr/README.md` dosyalarının başına yazın. Değişiklikleri commit edin ve `main` dalına birleştirin.
  2. Sürüm commit'ini `vX.Y.Z` ile etiketleyin ve etiketi GitHub'a gönderin. GitHub'da bu etiket için sürüm notlarıyla birlikte bir sürüm yayımlayın.
  3. Etiketli commit açıkken `npm/` klasöründe `npm pack` komutunu çalıştırın. Paket, `HEAD` commit'inin arşivini içerir. Paketi kontrol edin ve aynı dosyayı `npm publish ./mehteran-X.Y.Z.tgz` komutuyla yayımlayın.
  4. Paketin erişilebilir olduğunu `npm view mehteran@X.Y.Z version` komutuyla doğrulayın. npm'in yeni sürümü göstermesi birkaç dakika sürebilir.
- Belgeler `docs/en/` ve `docs/tr/` içindeki Markdown dosyalarıdır; sıraları `docs/sidebar.json` dosyasındadır. Web sitesi `website/` klasöründedir ([Docusaurus](https://docusaurus.io)); başka sunuculardan hiçbir şey yüklemez. [Geliştirme](docs/tr/reference/development.md#belgeler-ve-web-sitesi) sayfasına bakın.

</details>

## Yenilikler

- **2 Ocak 2027: 0.5.0 sürümü:** kullanım sınırında işi sonraki model devralır, iki sohbet ve bir takım aynı klasörde aynı anda çalışır; beceriler, eklentiler ve kancalar Mehteran'la birlikte gelir. [0.4.1'den beri değişenler](https://github.com/tolgabuyuktanir/Mehteran/releases/tag/v0.5.0)
- **1 Ocak 2027: 0.4.1 sürümü:** Antigravity CLI'nin komutları için bir güvenlik düzeltmesi, korumalı alan bir komutu durdurunca çıkan kart ve takımda her modelin neden seçildiği. [0.4.0'dan beri değişenler](https://github.com/tolgabuyuktanir/Mehteran/releases/tag/v0.4.1)
- **31 Aralık 2026: 0.4.0 sürümü:** sohbette onayınızla çalışan komutlar ve resim, kendi ajanlarınız ve ComfyUI modelleriniz, dosya gelince başlayan iş akışları. [0.3.0'dan beri değişenler](https://github.com/tolgabuyuktanir/Mehteran/releases/tag/v0.4.0)
- **31 Aralık 2026:** kod yazmadan kendi araçlarınız: [ACP konuşan her ajan](docs/tr/use/own-agents.md), resim ve video için [ComfyUI modelleri](docs/tr/use/own-models.md). Bir model [sohbette resim](docs/tr/reference/chat.md) de çizebilir: bu bilgisayarda, bir servis olmadan.
- **31 Aralık 2026:** sohbetler [komut çalıştırır](docs/tr/use/chat.md): her komut yanıtınızı bekler ya da "Otomatik", Claude Code'daki gibi karar verir. macOS'ta korumalı alan komutları klasörde ve ağdan uzak tutar.
- **31 Aralık 2026:** bir iş akışı [klasöre dosya gelince](docs/tr/reference/schedules.md) başlar ve [web adresinden](docs/tr/reference/templates.md) eklenir; anahtarlarınızı içermeyen bir [sorun raporu](docs/tr/help/troubleshooting.md).
- **30 Aralık 2026: 0.3.0 sürümü:** ortak bellekli Sohbet sekmesi, projeler ve model takımı, bağlantılar, beceriler ve kancalar, Python adımları; Excel, PowerPoint ve video olarak sonuçlar. [0.2.0'dan beri değişenler](https://github.com/tolgabuyuktanir/Mehteran/releases/tag/v0.3.0)
- **30 Aralık 2026:** model yanıt verirken yazmaya devam edin: mesajlarınız [sırada](docs/tr/use/chat.md) bekler; proje, [belleğinde](docs/tr/reference/projects.md) ne olduğunu söyler ve doldurmanıza yardım eder.
- **29 Aralık 2026:** [Mehteran'ın nasıl kullanıldığını](docs/tr/use/chat.md) sohbete sorun: model, kullanım kılavuzundan yanıtlar. Örnek belgeyle birlikte ilk çalıştırma, web sitesinde bir [ürün turu](https://tolgabuyuktanir.github.io/Mehteran/tr/#tour) ve [ortak belleği](docs/tr/use/memory.md) anlatan yeni bir sayfa.
- **29 Aralık 2026:** yeni belgeler: her konu için ayrı bir sayfa ve arama; [web sitesinde](https://tolgabuyuktanir.github.io/Mehteran/tr/docs/), GitHub'da ve Mehteran'ın içinde.
- **29 Aralık 2026:** [kancalar](docs/tr/reference/hooks.md): biçimlendirici ya da testler gibi bir komut, siz izin verdikten sonra sohbette kendiliğinden ve her modelle çalışır.
- **29 Aralık 2026:** korumalı alanda [Python kodu](docs/tr/reference/python-steps.md), iş akışı adımı olarak ve sohbette; yapay zekâ adımları [bağlantıları ve becerileri](docs/tr/reference/step-connections.md) kullanabilir.
- **29 Aralık 2026:** Kurulum artık bağlantılar, eklentiler, beceriler ve yerel araçlar için [tek bir aramayla](docs/tr/reference/adding.md) başlar; modeller bir projenin kod haritasını kullanabilir.
- **28 Aralık 2026:** [takım](docs/tr/reference/team.md) işe hemen başlar; birkaç model aynı anda yazar, her biri klasörün kendi kopyasında.
- **27 Aralık 2026:** geri alınabilen [projeler](docs/tr/reference/projects.md); Codex, Antigravity CLI ve yerel modeller de bir klasörde çalışır.
- **22 Aralık 2026:** video adımı resimlerden sesli ve altyazılı bir MP4 yapar; resim adımı resimleri OpenAI ya da Gemini ile, modelin kendi çizdiği bir diyagram olarak ya da bu bilgisayarda oluşturur.
- **21 Aralık 2026:** Excel ve PowerPoint olarak sonuçlar, girdi olarak PowerPoint dosyaları.
- **22 Aralık 2026:** mehter takımı: metni getiren sancaktardan onayınızı bekleyen Mehterbaşına kadar her adım türünün kendi çalanı var.
- **15 Aralık 2026:** bu bilgisayardaki bir model, JSON adımlarında ve takım planında JSON şemasını cevap biçimi olarak alıyor.
- **15 Aralık 2026:** önündeki yapay zekâ adımı okuduğu satırı yazmadığında bir koşul artık sessizce bir dal seçmiyor.
- **13 Aralık 2026:** takım kipi: biten görevlerin sonuçları ötekiler çalışırken görünür; "Şimdi yanıtla" yavaş bir görevi beklemeyi bırakır; durdurulan bir takım elindeki sonuçlardan yanıtını yine verebilir.
- **5 Aralık 2026:** Sohbet sekmesinde "Danış": Claude Code yanıtını yazarken diğer modellerinize soru sorabilir; bellek küçük yerel modellere sığar ve silinen bir bilgi hemen unutulur.
- **1 Aralık 2026:** Sohbet sekmesinde takım kipi: bir lider model diğer modelleriniz için görevler planlar ve siz planı başlatmadan hiçbir şey çalışmaz.
- **1 Aralık 2026:** bellek artık iş akışlarınızın yapay zekâ adımlarına da gider; "Bir klasörü düzenlesin" düzeyinde Claude Code yalnızca o klasördeki dosyaları değiştirir.
- **30 Kasım 2026:** Sohbet sekmesi: modellerinizin her birinin sürdürebildiği sohbetler, ortak bellek ve zamanlanarak gönderilen mesajlar.
- **26 Kasım 2026:** her iş akışında değişikliği anlatın, kaydetmeden önce yeni adımları görün; şablon kartından görsel düzenleyiciye tek tık.
- **25 Kasım 2026:** sonuçlarda Mehteran'ın çizdiği grafikler ve şekiller; grafikli, zor sınav alıştırma setleri; arayüz dilinde metin varsayılanları ([@Daytonrad](https://github.com/Daytonrad)'a teşekkürler, [#12](https://github.com/tolgabuyuktanir/Mehteran/pull/12)).
- **24 Kasım 2026:** 0.2.0 sürümü: tek soru ve tek oturum düğmesiyle kurulum, Çini renkleri, 18 arayüz dilinin tamamı, `mehter doctor` ve `mehter eval`.
- **23 Kasım 2026:** her yapay zekâ aracının kalan kullanımı, her sekmede.

<details>
<summary>15 Aralık 2026 ve öncesinin ayrıntılı güncellemeleri</summary>

15 Aralık sonrasındaki değişiklikler için 0.3.0 ve sonrasının [sürüm notlarına](https://github.com/tolgabuyuktanir/Mehteran/releases) bakın.

- **15 Aralık 2026: yerel modellerden JSON.** Bu bilgisayardaki bir model (Ollama) artık JSON şemasını cevap biçimi olarak alıyor (Ollama'nın `format` ayarı): cevap biçimi JSON olan bir yapay zekâ adımında ve takım planını yazan Mehterbaşı olduğunda. Böylece yalnızca bu biçimde JSON yazabiliyor. qwen2.5 (7B) ile takım planı denemesinde, bu ayar olmadan 7 cevaptan 1'i bozuk JSON'du; ayarla 7 cevabın 7'si geçerliydi. Mehteran her cevabı yine denetliyor.
- **15 Aralık 2026: sessiz dal seçimi yok.** Dört hazır şablon (cevap anahtarı denetimi, AP açık uçlu soru notlama, SAT matematik çözümü, talep önceliklendirme) dalı bir yapay zekâ adımının yazdığı bir satırdan seçer, örneğin `Disagreements: 2`. Model bu satırı yazmadığında ya da çevirdiğinde koşul "sorun yok" dalını seçiyor ve çalıştırma uyarı vermeden bitiyordu. Artık böyle bir adımda **Cevapta olması gereken** denetimi (`must_match`) var: satır yoksa model bir kez daha sorulur, sonra adım başarısız olur. "Cevap evet ise" koşulu, ne evet ne hayır olan bir cevabı hayır saymak yerine başarısız olur.
- **13 Aralık 2026: takım kipinde daha kısa bekleme.** Takım çalışırken biten her görev sonucunu gösterir. Bir görevin sonucu olunca **Şimdi yanıtla** hâlâ çalışan ya da bekleyen görevleri durdurur; Mehterbaşı o ana kadarki sonuçlardan yanıtlar. Bazı görevler bittikten sonra durdurulan ya da başarısız olan bir takım yanıtı **Bu sonuçlardan yanıtı yaz** seçeneğini sunar: yalnızca Mehterbaşının yanıtı yeniden çağrılır, hiçbir görev yeniden çalışmaz. Durdurulan ya da süresi dolan bir Antigravity çağrısı artık sakladığı konuşmayı bırakmaz (Windows'ta durdurulan bir çağrı hâlâ bırakır). Testler Windows'ta yeniden geçiyor ve yeni bir veri klasörünü aynı anda açan iki işlem artık hata vermiyor.
- **5 Aralık 2026: diğer modellere danışma.** Mesaj kutusunda **Danış** açıkken Claude Code, yanıtını yazarken diğer modellerinize en çok 4 soru sorabilir; örneğin ikinci bir görüş ya da bir gözden geçirme için. Sorular ve cevaplar yanıtın üstünde görünür. Sorulan model yalnızca soruyu görür: sohbeti, belleği ve dosyalarınızı görmez. Danış "Yalnızca sohbet" düzeyinde çalışır; takımla ve zamanlanmış mesajlarda çalışmaz. Her soru ayrı bir model çağrısıdır. Bellek de değişti: kendi oturumunu sürdüren bir araç (Claude Code, Antigravity), kendisine verilmiş bir bilgiyi silince, kapatınca ya da düzenleyince yeni bir oturum başlatır; böylece eski bilgiyi artık hatırlamaz. Bilgiler bir modelin bağlamının en çok dörtte birini kaplar; dolu bir bellek küçük bir yerel modelde sohbeti artık dışarıda bırakmaz. Yanıt, kaç bilginin dışarıda kaldığını söyler. [Sohbet](docs/tr/reference/chat.md)
- **30 Kasım 2026: Sohbet sekmesi.** Dördüncü bir sekmede modellerle yaptığınız sohbetler durur. Her sohbeti Mehteran kendisi saklar; bu yüzden modeli her mesajda değiştirebilirsiniz ve yeni model önceki mesajları da alır. **Bellek**, sohbet ettiğiniz her modele gönderilen, sizinle ilgili bilgileri tutar; bilgi ekleyebilir, düzenleyebilir, kapatabilir ve silebilirsiniz, izin verirseniz bir model de bilgi önerebilir; siz kaydedene kadar hiçbir model onu almaz. Mesaj kutusundaki saat, bir mesajı sohbete zamanlayarak gönderir: belirli günlerde bir saatte, birkaç saatte bir ya da bir kez. Zamanlanmış mesaj, zamanlanmış çalıştırmayla aynı kurala uyar: aboneliği yalnızca Kurulum sekmesinde izin verdiyseniz kullanır. Claude Code ve Antigravity CLI ile bir sohbet, seçtiğiniz tek bir klasörü okuyabilir ya da düzenleyebilir; Codex CLI, Gemini CLI ve yerel modeller bir klasöre erişmeden sohbet eder. Silinen sohbet hemen kaldırılır: Çöp kutusu, **Eski çalıştırmaları sil…** ve depolama sınırı sohbetleri kapsamaz. [Sohbet, bellek ve zamanlanmış mesajlar](docs/tr/use/chat.md)
- **26 Kasım 2026: değişikliği anlatın.** Bir iş akışının **Talimatlar** sekmesinde neyin değişmesi gerektiğini bir cümleyle yazın. Bir model, iş akışını dosyasından ve cümlenizden yeniden yazar. Önce yeni adımlar görünür: "Yeni" ve "Değişti" olarak işaretlenir, kaldırılan adımların adı yazılır. **Değişikliği kaydet** (kendi iş akışınız) ya da **Kopyam olarak kaydet** (hiç değişmeyen hazır bir şablon) seçilene kadar hiçbir şey kaydedilmez. Bir değişiklik, istemediğiniz şeyleri korur: her adım kendi modelini, talimatlar dillerini, tuval de düzenini tutar. Şablon kartlarında bir **Görsel düzenleyici** düğmesi var. Kullanım sınırını bekleyen bir adım artık nedeni önce log'una yazar.
- **25 Kasım 2026: sonuçlarda şekiller.** Bir model bir grafiği ya da geometrik şekli veri olarak tarif edebilir; Mehteran onu sayfada ve HTML çıktısında çizer, model çizim kodu yazmaz. Sınav alıştırma seti grafikli, zor sorular yazar; her soruyu cevap anahtarına bakmadan çözer ve ikisinin uyuşmadığı soruları düzeltir. Metin girdilerinin her dil için bir varsayılanı olabilir. [@Daytonrad](https://github.com/Daytonrad)'a teşekkürler.
- **24 Kasım 2026: 0.2.0 sürümü.** Kurulum sekmesi tek bir soruyla başlar: **Hangi yapay zekâ hesabınız var?** Ardından tek bir oturum düğmesi gelir. İznik çinilerinden esinlenen yeni renkler. 18 arayüz dilinin hepsi tamam (16'sı yapay zekâ araçlarıyla çevrildi; [kendi dilinizi gözden geçirin](ROADMAP.md)). `mehter doctor` kurulu yapay zekâ araçlarını model çağrısı yapmadan denetler; `mehter eval` bir değerlendirme setini çalıştırır. Testler Windows'ta da çalışır.
- **23 Kasım 2026: kalan kullanım.** Her yapay zekâ aracının kalan kullanımı, sıfırlanmaya kalan süreyle bir çubuk olarak, Kurulum sekmesinde ve her sekmenin üst çubuğunda görünür.
- **16 Kasım 2026: sonuçlar sayfada.** Bir çalıştırmanın ilk sonucu, sayfasında biçimli görünür; her dosya için bir indirme vardır.
- **15 Kasım 2026: zamanlamalar, arka plan ve tarayıcı adımları.** Zamanlanmış çalıştırmalar, arka plan hizmeti, sitelerde arama yapan ve yalnızca okuyan tarayıcı adımları ve `npx mehteran`.

</details>

## Katkı

Mehteran kod yazmayan insanlar için; onlara siz de kod yazmadan yardım edebilirsiniz. **[ROADMAP.md](ROADMAP.md) yapılacakları, seviyeleri ve gereken becerileriyle listeler.** Birçoğu küçük işlerdir:

| | Kim | Nasıl yardım edebilirsiniz |
|---|---|---|
| 🌍 | **İngilizce dışında bir dil konuşuyorsanız** | Arayüzü kendi dilinizde okuyun, kulağa yanlış geleni düzeltin. Düzeltilmiş tek bir kelime de iyi bir ilk pull request'tir. |
| 🧩 | **Tekrar ettiğiniz bir iş varsa** | Onu bir iş akışı olarak kurun ve herkesle paylaşın. |
| 🛠️ | **Python ya da JavaScript yazıyorsanız** | ZIP kopyaları için güncelleme ve iş akışını sesle anlatmak sizi bekliyor. |

Başlamak için maddenin issue'suna bir yorum yazın ([açık maddelerin hepsi](https://github.com/tolgabuyuktanir/Mehteran/issues?q=is%3Aopen+label%3A%22help+wanted%22)). Kendi fikriniz için "Yardım etmek istiyorum" ile bir issue açın. Sorularınızı her zaman sorabilirsiniz; [Discussions](https://github.com/tolgabuyuktanir/Mehteran/discussions) da açık. Mehteran'ı kaynak koddan çalıştırmayı ve kontrolleri [CONTRIBUTING.tr.md](CONTRIBUTING.tr.md) anlatıyor. Güvenlik sorunlarını [SECURITY.md](SECURITY.md) dosyasında anlatıldığı gibi özel olarak bildirin.

## Katkı verenler

<a href="https://github.com/tolgabuyuktanir" title="@tolgabuyuktanir"><img src="https://github.com/tolgabuyuktanir.png?size=80" width="40" height="40" alt="@tolgabuyuktanir"></a>
<a href="https://github.com/Daytonrad" title="@Daytonrad"><img src="https://github.com/Daytonrad.png?size=80" width="40" height="40" alt="@Daytonrad"></a>

Sıradaki fotoğraf sizinki olabilir. [Katkı ↑](#katkı)

## Atıf

Mehteran'ı araştırmanızda ya da derslerinizde kullanırsanız lütfen şöyle atıf yapın:

```bibtex
@software{buyuktanir_mehteran_2026,
  author  = {Büyüktanır, Tolga},
  title   = {{Mehteran}: AI Workflows on Your Own Computer},
  year    = {2026},
  url     = {https://github.com/tolgabuyuktanir/Mehteran},
  license = {MIT}
}
```

<br>

<div align="center">

**Mehteran size zaman kazandırıyorsa, başkaları da bulabilsin diye ⭐ yıldız verin.**

</div>

---

<div align="center">

<sub>[PyYAML](https://pyyaml.org) (kodun içinde) ve, siz kurduğunuzda, şu araçlarla çalışır: tarayıcı adımlarını yürüten [Playwright MCP](https://github.com/microsoft/playwright-mcp), PDF metnini okuyan [Poppler](https://poppler.freedesktop.org), bozuk bir PDF'i onaran [qpdf](https://qpdf.sourceforge.io), taranmış belgeleri okuyan [Tesseract](https://github.com/tesseract-ocr/tesseract), ses kayıtlarını yazıya döken [whisper.cpp](https://github.com/ggml-org/whisper.cpp), PDF üreten [Typst](https://typst.app), EPUB ve Word denklemleri üreten [Pandoc](https://pandoc.org), yerel modelleri çalıştıran [Ollama](https://ollama.com), bir projenin kodunun haritasını çıkaran [graphify](https://github.com/Graphify-Labs/graphify) ve bilgisayarda Python yoksa onu getiren [uv](https://github.com/astral-sh/uv). Yazarlarına teşekkürler.</sub>

[MIT](LICENSE) © 2026 Tolga Büyüktanır · [Web sitesi](https://tolgabuyuktanir.github.io/Mehteran/tr/) · [Belgeler](https://tolgabuyuktanir.github.io/Mehteran/tr/docs/) · [Yol haritası](ROADMAP.md) · [Katkı](CONTRIBUTING.tr.md) · [Güvenlik](SECURITY.md) · [Discussions](https://github.com/tolgabuyuktanir/Mehteran/discussions)

<sub>Mehteran bağımsız bir projedir. Anthropic, OpenAI ya da Google ile bağlantılı değildir; bu şirketler tarafından onaylanmamış ya da desteklenmemiştir. Claude ve Claude Code, Anthropic'in; Codex ve ChatGPT, OpenAI'ın; Gemini ve Antigravity, Google'ın ticari markalarıdır. Diğer adlar sahiplerinin ticari markalarıdır.</sub>

</div>
