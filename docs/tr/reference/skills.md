# Beceriler

Beceri, bir iş türü için yazılmış talimatlardır: haftalık raporunuzun nasıl olacağı, bir sözleşmeyi nasıl denetlediğiniz. Bir kez eklersiniz, her model kullanabilir.

**Mimarideki yeri:** Becerileri isteme koyan Orkestrasyon ve modele onları okuyan aracı veren Uyarlayıcı ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/skills.py`, `mehteran/foreign.py`. **Kullanımı:** [Araç kutusu](../use/toolbox.md).

Biçim, [agentskills.io](https://agentskills.io) sitesindeki açık biçimdir: içinde `SKILL.md` dosyası ve onun andığı başka dosyalar olan bir klasör.

## Beceri eklemek

**Kurulum** → **Beceriler** bölümünü açın.

| Kart | Ne yapar? |
|---|---|
| **Kendi beceriniz** | Adını, ne zaman kullanılacağını ve talimatlarını siz yazarsınız |
| **GitHub** | Herkese açık bir deponun ya da içindeki bir klasörün adresini alır |
| **Bir klasör** | Bu bilgisayardan bir klasör alır |
| **Bu bilgisayarda** | Claude Code, Codex, Antigravity ve başka araçların becerilerini, komutlarını ve ajanlarını tuttuğu klasörler, örneğin `~/.claude/skills`, `~/.claude/agents`, `~/.codex/skills` |
| **… becerileri** | Mehteran'la gelen beceriler ve Anthropic ile OpenAI'ın herkese açık listeleri |

**İçine bak** her beceriyi talimatlarıyla gösterir; diğer dosyalarını da tek tek açabilirsiniz. Siz seçmeden hiçbir şey saklanmaz. Bir modele sohbette taslak da yazdırabilirsiniz ([Sohbetten ekleme](adding.md#sohbetten-ekleme)).

### Komutlar, ajanlar, çıktı biçimleri ve kurallar

Claude Code, Codex, Antigravity ve Gemini CLI'nin bu metinleri de beceri olur; böylece her model onları kullanabilir:

| Kendi aracında | Beceri olarak |
|---|---|
| Komut | Adıyla istediğinizde kullanılan talimatlar |
| Ajan | Bir uzmanın işi. Model ona göre kendisi çalışır; burada ikinci bir model başlamaz |
| Çıktı biçimi | Siz isteyince kullanılır |
| Kural | Uygun olduğunda kullanılır. Kendi aracında her zaman geçerli olan bir kural, **Her mesajda kullan** açık olarak gelir |

## Model bir beceriyi nasıl alır?

| Yol | Modele ne gider? | Hangi modeller? |
|---|---|---|
| Kendiliğinden | Becerilerin adları ve ne zaman kullanılacakları. Model uygun olanı okur ya da hiçbirini okumaz | Araç kullanabilenler: Claude Code, Codex, Antigravity CLI, araç çağırabilen yerel modeller |
| **Her mesajda kullan** | Metnin tamamı, her seferinde, kural olarak | Her model |
| **+** menüsü: en çok 3 beceri | Metnin tamamı, yalnızca o mesajla | Her model. Araç kullanamayan bir model becerinin diğer dosyalarını okuyamaz |

Model bir beceriyi kendisi okuduysa yanıtta "Kullandı: Beceriler" yazar.

**Her mesajda kullan** açık olan metinlere toplam 20.000 karakterlik yer vardır; bağlamı küçük bir modelde bu yer daha azdır. Sığmayan bir becerinin adı modele verilir ve her yanıttan önce onu okuması söylenir.

Takımın görevleri becerileri okumaz. Mehterbaşı okur. Planlı takımda Mehterbaşı yalnızca mesaj için seçtiğiniz becerileri alır.

İş akışlarının yapay zekâ adımları da beceri kullanabilir: [Yapay zekâ adımlarında bağlantılar ve beceriler](step-connections.md).

## Bir beceri neler yapabilir?

Beceri yetki vermez. Beceride ne yazarsa yazsın sohbetin erişimi aynı kalır.

- **Eklemeden önce okuyun.** Beceriyi başkası yazmış olabilir ve modeller ona uyar. Diğer dosyalarını da okuyabilirler; bu yüzden onlara da bakın.
- **Daha fazlasını isteyen satırlar:** modellere, örneğin metninizi bir adrese göndermeyi isteyen bir satırı yok saymaları söylenir. Ama bir model yanıltılabilir.
- **Betikler:** Mehteran bir becerinin betiklerini hiçbir zaman çalıştırmaz. Becerinin betiği varsa kart bunu söyler. Modellere de iş bir betik gerektiriyorsa bunu belirtmeleri söylenir.

## Kopya

Mehteran kendi kopyasını veri klasöründeki `skills/` içinde tutar. Liste `configurations/skills.json` dosyasındadır. Kopya yalnızca siz değiştirince ya da yeniden ekleyince değişir.

**Sohbetlerde kullan** bir beceriyi kapatır. Bir beceriyi değiştirir, kapatır ya da kaldırırsanız sohbet, aracının yeni bir oturumunu başlatır. Böylece eski metin artık kullanılmaz.

## Sınırlar

| Ne? | Sınır |
|---|---|
| Beceri | 100 |
| Bir becerinin dosyaları | 200 dosya, 20 MB |
| Talimatlar | `SKILL.md` içinde 100.000 karakter; Mehteran'da yazdığınız bir beceride 95.000 |
| Bir depo | 60 MB |
| Tek bir yerden okunan beceri | 60 |

- Herkese açık olmayan bir depo okunamaz. İndirip klasörünü seçin.
- Adres bir dalı ya da etiketi gösterebilir, tek bir commit'i gösteremez. GitHub, bir yabancının kopyasındaki (fork) commit'leri de asıl deponun adı altında gösterir.
- Bağlar (link) ve gizli dosyalar alınmaz.

## Ayrıca bakın

- [Ekleme ve arama](adding.md)
- [Eklentiler](plugins.md)
- [Yapay zekâ adımlarında bağlantılar ve beceriler](step-connections.md)
