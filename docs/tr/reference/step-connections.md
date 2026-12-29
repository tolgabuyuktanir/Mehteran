# Yapay zekâ adımlarında bağlantılar ve beceriler

Bir yapay zekâ adımı (`ai.cli`), Mehteran'daki bağlantıları ve becerileri kullanabilir:

```yaml
  - id: haber
    type: ai.cli
    config:
      provider: "{{inputs.model}}"
      connections: [exa]
      skills: [ev-uslubu]
      prompt: "{{inputs.konu}} hakkındaki en yeni bilgileri araştır. Her birinin kaynağını yaz."
```

- **Model ne yapabilir?** Bu servislerden yalnızca okur. Bir bağlantının sohbette değişiklik yapmasına izin vermiş olsanız bile bu geçerlidir, çünkü çalışmayı o sırada kimse izlemez. Bir projenin klasöründe çalışan bağlantı, adımlarda kullanılamaz.
- **Bir adımda birden çok bağlantı.** Hepsi Mehteran'ın kendi listesindense ve hiçbirinin anahtarı yoksa olur. Başka her bağlantıda kendi verileriniz olabilir; bu yüzden adımında tek başına durur. Yoksa başka bir servisten gelen metin, modele bu verileri dışarı gönderttirebilir. Bir adımın metni yine de sonraki adıma gider; izin vermeden önce iş akışının tamamına bakın.
- **Eksik olanlar.** "Çalıştırmayı başlat", burada olmayan bağlantıları ve becerileri söyler. "Bağla", Mehteran'ın kendi listesindeki anahtar istemeyen bir bağlantıyı ekler. Ötekiler için pencere, Kurulum → "Ekle" listesini başka bir sekmede açar. Hiçbir şey kendiliğinden eklenmez.
- **İzniniz.** İlk başlatma, bu iş akışının bağlantılarından okuyup okuyamayacağını sorar. İş akışının işlediği bir metin, modeli o metnin bir bölümünü bu servislerden birine göndermeye yöneltebilir; bu yüzden yalnızca güvendiğiniz bir iş akışına izin verin. İzin, iş akışının kimliği ve bu bağlantılar için bu bilgisayarda saklanır. Başka bir bağlantı eklenirse ya da dosya içe aktarılırsa yeniden sorulur. Her adım başlarken izne yeniden bakar. Zamanlanmış çalıştırma, toplu çalıştırma ve `./mehter run`, izin önceden verilmişse başlar.
- **Hangi modeller?** Claude Code, Codex (Codex ACP ile), Antigravity CLI ve araç çağırabilen yerel modeller. `auto` bunların ilkini seçer. "Yalnızca bu bilgisayardaki modeller" seçiliyse böyle bir adım reddedilir, çünkü servisler bu bilgisayarda değildir.
- **Ne kullanıldı?** Adımın günlüğü, modelin hangi araçları kullandığını yazar. "Bu adımı dene", bağlantısı ya da becerisi olan bir adımda yoktur.
- **Beceriler.** Becerinin metni, sığdığı kadarıyla talimattan önce eklenir.
- **Anlatarak oluşturma.** "Anlat, oluşturayım"; sizdeki bağlantıları ve becerileri, ayrıca Mehteran'ın kendi listesindeki bağlantıları bilir.

Kod `mehteran/step_tools.py` dosyasındadır.
