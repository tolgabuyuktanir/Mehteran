# Yapay zekâ adımlarında bağlantılar ve beceriler

Bir iş akışının yapay zekâ adımı bağlantılarınızdan okuyabilir, örneğin internette arama yapabilir; becerilerinizin anlattığı gibi de çalışabilir. Bir bağlantıyı ya da beceriyi bir kez eklersiniz; araç kullanabilen her model onu sohbette de adımda da kullanır.

**Mimarideki yeri:** İzninizi denetleyen Orkestrasyon ve araçları modele veren Uyarlayıcı ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/step_tools.py`. **Kullanımı:** [Araç kutusu](../use/toolbox.md).

## İş akışı dosyasında

Bu alanlar yalnızca `ai.cli` adım türünde vardır. Her biri, Mehteran'daki kimliklerden oluşan en çok 10 öğelik bir listedir.

| Alan | Neyi adlandırır | Modele ne verilir |
|---|---|---|
| `connections` | **Kurulum**'daki servisler | Servisten okuyan araçlar |
| `skills` | **Kurulum**'daki beceriler | Becerinin metni, talimattan önce |

```yaml
  - id: haber
    type: ai.cli
    config:
      provider: "{{inputs.model}}"
      connections: [exa]
      skills: [ev-uslubu]
      prompt: "{{inputs.konu}} hakkındaki en yeni bilgileri araştır. Her birinin kaynağını yaz."
```

Dosya bunların yalnızca adını taşır. Bir servisin adresi ya da anahtarı dosyada hiç bulunmaz.

## Bir çalıştırmada ne olur?

1. **Çalıştırmayı başlat**, burada olmayan bağlantıları ve becerileri arar. Bir pencere bunları adıyla söyler.
2. İlk başlatma, bu iş akışının bağlantılarından okuyup okuyamayacağını sorar.
3. Adım başlarken Mehteran bağlantılara, izninize ve modele yeniden bakar.
4. Model bu bağlantıların okuyan araçlarını alır ve gerektikçe çağırır.
5. Adımın günlüğü, modelin hangi araçları kullandığını ya da hiçbirini kullanmadığını yazar.
6. Mehteran, aracın bu çağrı için sakladığı konuşmayı siler.

## Eksik olanlar

**Bu iş akışının başka ihtiyaçları var** penceresi her eksik parçayı gösterir. Mehteran hiçbir şeyi kendiliğinden eklemez.

| Durum | Ne yapabilirsiniz |
|---|---|
| Ekli değil; Mehteran'ın kendi listesinde var ve anahtar istemiyor | **Bağla** onu ekler |
| Ekli değil; başka bir bağlantı | **Listede bul**, Kurulum → **Ekle** listesini başka bir sekmede açar |
| Kapalı | **Kurulum**'da açın |
| Okuyan bir aracı yok ya da yalnızca bir projenin klasöründe çalışıyor | Başka bir bağlantı seçin; bir adım bunu kullanamaz |
| Eksik ya da kapalı bir beceri | **Kurulum**'da ekleyin ya da açın |

Başladığında bağlantısı ya da becerisi artık bulunmayan bir adım başarısız olur.

## Model ne yapabilir?

Model yalnızca okur. Bağlantının sohbette değişiklik yapmasına izin vermiş olsanız bile bu böyledir, çünkü çalıştırmayı o sırada kimse izlemez.

Verdiğiniz izin önemlidir, çünkü okumak da bir şey gönderir: modelin sorduğu soru servise gider. İş akışının işlediği bir metin, modeli o metnin bir bölümünü oraya göndermeye yöneltebilir. Yalnızca güvendiğiniz bir iş akışına izin verin.

### Bir adımda birden çok bağlantı

Bir adımda birden çok bağlantı, yalnızca hepsi Mehteran'ın kendi listesindense ve hiçbirinin anahtarı yoksa olur. Başka her bağlantıda kendi verileriniz bulunabilir; bu yüzden adımında tek başına durur. Yoksa bir servisten gelen metin, modele bu verileri başka bir servise gönderttirebilir.

Bir adımın metni yine de sonraki adıma gider. İzin vermeden önce iş akışının tamamına bakın.

### Bellek

Bağlantısı olan bir adım, [belleğinizden](memory.md) yalnızca bu bilgisayarın dışındaki bir modele verilecek bilgileri alır.

## İzniniz

**Bu bağlantılara izin veriyor musunuz?** penceresi bir kez sorar. **İzin ver ve devam et**, cevabı bu bilgisayarda, veri klasöründeki `configurations/workflow-connections.json` dosyasında saklar.

- İzin, iş akışının kimliği ve adını verdiği bağlantılar içindir.
- İş akışı başka bir bağlantının adını verirse ve bu kimlikle bir dosya içe aktarırsanız Mehteran yeniden sorar.
- İş akışını ya da bağlantıyı sildiğinizde izni unutur.
- Zamanlanmış çalıştırma, toplu çalıştırma ve `./mehter run` soramaz. Önce iş akışını sayfasından bir kez başlatıp orada izin verin.

Beceriler izin istemez.

## Hangi modeller?

| Model | Bağlantısı olan adım |
|---|---|
| Claude Code, Antigravity CLI | Olur |
| Codex | Codex ACP ile olur |
| Araç çağırabilen yerel modeller | Olur |
| `auto` | Bunların ilkini seçer |
| Öteki modeller | Olmaz; çalıştırma başlamaz |

**Yalnızca bu bilgisayardaki modeller** seçiliyse Mehteran bağlantısı olan bir adımı reddeder, çünkü servisler bu bilgisayarda değildir. Yalnızca becerisi olan bir adım her modelle çalışır.

## Bir becerinin ne kadarı sığar?

Bir adımın becerileri, modelin bağlamının yaklaşık dörtte birini paylaşır. Her birine en az 1.000 karakter düşer. Sığmayan bölüm dışarıda kalır ve istemdeki bir not bunu söyler.

## Düzenleyicide

- Bağlantıları ve becerileri yapay zekâ adımında seçin ya da kendi sözlerinizle isteyin. Taslağı yazan model bağlantılarınızı, becerilerinizi ve Mehteran'ın kendi listesini bilir.
- **Bu adımı dene**, bağlantısı ya da becerisi olan bir adımda yoktur.

## Ayrıca bakın

- [Bağlantılar](connections.md)
- [Beceriler](skills.md)
- [Uygulamada iş akışı kurma](building-workflows.md)
- [İş akışı dosyası başvurusu](workflow-file.md)
- [Güvenlik tasarımı](security.md)
