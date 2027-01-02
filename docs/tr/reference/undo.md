# Dosya değişikliklerini geri alma

Dosya değiştirebilecek her mesajdan önce Mehteran klasörün o anki hâlini saklar. Yanıtın altında değişen dosyaları görürsünüz; **Geri al** onları eski hâline döndürür. Bu, her model ve her araç için geçerlidir: Mehteran modelin söylediğine değil, klasörün kendisine bakar.

**Mimarideki yeri:** Sonuç ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/checkpoints.py`, `mehteran/chat.py`. **Kullanımı:** [Sohbet](../use/chat.md).

## Nasıl çalışır?

1. Bir projede ya da kendi seçtiğiniz bir klasörde, dosya değiştiren bir modda mesaj gönderirsiniz: **Manuel**, **Düzenlemeleri kabul et** ya da **Otomatik**.
2. Mehteran klasörün hâlini saklar. Saklayamazsa mesaj araca gitmez.
3. Model çalışır. Değişiklikleri klasöre yazılır.
4. Mehteran klasörü önceki hâliyle karşılaştırır ve değişen dosyaları yanıtın altında listeler. Bir dosyaya tıklayınca değişen satırlar görünür.
5. **Geri al** dosyaları o mesajdan önceki hâline döndürür. **Yeniden uygula** değişiklikleri geri getirir.

Yanıt yazılırken klasörde değişen her şey o yanıtın değişikliği sayılır. O sırada bir düzenleyicide kaydettikleriniz de buna girer. Her sohbetin ve [takımdaki](team.md) her görevin, aynı klasörde aynı anda çalışsalar da, kendi değişen dosya listesi vardır.

## Neler geri alınır?

![A1 mesajını geri almak, aynı sohbetin sonraki mesajını ve aynı dosyayı sonradan değiştiren başka sohbetin mesajını da geri alır](../../assets/figures/undo-rule-tr.svg)
*A1 mesajının altındaki “Geri al” seçilince neler geri alınır?*

| Değişiklik | **Geri al** seçilince |
|---|---|
| Bu mesajın değişiklikleri, takımındaki bütün görevlerinki de | Geri alınır |
| Aynı sohbetin sonraki mesajlarının değişiklikleri | Onlar da geri alınır |
| Başka bir sohbetin, aynı dosyalardan birini değiştiren sonraki mesajı | Bütün dosyalarıyla o da geri alınır |
| Başka sohbetlerin öteki mesajları | Yerinde kalır |
| Yanıttan sonra bu dosyalardan birinde sizin yaptığınız değişiklik | O da gider; dosyanın adı önce gösterilir |
| Hiçbir mesajın değiştirmediği dosyalar | Dokunulmaz |

Mehteran önce eski hâline dönecek dosyaların adlarını gösterir ve onlarla birlikte kaç sonraki mesajın geri alınacağını söyler. Siz bu listeyi gördükten sonra klasör değiştiyse hiçbir şey yapmaz ve listeye yeniden bakmanızı ister.

Geri almadan sonra araçlar yeni bir oturum başlatır ve modele o yanıtın değişikliklerinin geri alındığı söylenir. Yoksa model, artık olmayan dosyalara göre çalışmayı sürdürürdü.

## Ne zaman geri alamaz ya da yeniden uygulayamazsınız?

- Klasörde, onun içindeki bir klasörde ya da onu içeren bir klasörde bir sohbet çalışıyorsa **Geri al** reddedilir.
- **Yeniden uygula**, ancak o zamandan beri klasörü başka bir mesaj ya da başka bir geri alma değiştirmediyse çalışır. Geri almanın götürdüğü kendi değişikliklerinizi de geri getirir.
- Yalnızca bir klasörü değiştiren son 50 yanıt ve görev geri alınabilir.

## Neler saklanmaz?

Şu dosya ve klasörler saklanmaz, bu yüzden geri alınamaz:

| Ne | Değişirse |
|---|---|
| 50 MB'den büyük ya da Mehteran'ın okuyamadığı bir dosya | Dosyanın adı yanıtın altında gösterilir |
| `.git` | `.git/config` ya da bir git kancası değişirse adı gösterilir |
| Kurulu paketler: `node_modules`, `.venv`, `venv`, `.tox` | Klasörün adı gösterilir |
| Yeni bir önbellek klasörü (`CACHEDIR.TAG` içeren) | Klasörün adı gösterilir |
| `__pycache__`, `.remember` ve benzeri araç klasörleri | Hiçbir şey gösterilmez |

Claude Code ve Antigravity CLI dosya araçlarıyla bu klasörlere yazamaz. Bir komut onları yine de değiştirebilir.

## Mesaj ne zaman gönderilmez?

Saklanmış bir hâl olmadan geri alma da olmaz. Bu yüzden şu durumlarda mesaj araca gitmez ve yanıt nedenini söyler:

- klasörde 50.000'den fazla dosya varsa;
- dosyaları toplam 2 GB'den büyükse;
- diskte 500 MB'den az boş yer kaldıysa.

Daha küçük bir klasör seçin ya da yer açın, sonra mesajı yeniden gönderin.

## Ne saklanır?

Saklanan hâller [veri klasöründeki](data.md) `checkpoints/` içindedir; her klasörünüz için ayrı bir klasör vardır. Bu bilgisayardan çıkmazlar ve bunun için kendi `.git` klasörünüz kullanılmaz.

- İçerikler, yalnızca sizin kullanıcı hesabınızın okuyabildiği sıkıştırılmış kopyalardır. `.env` gibi gizli bilgi içeren dosyalar da bunların içindedir.
- Klasörü kullanan proje ve sohbet kalmayınca, onu değiştiren sohbetler de silinmişse silinirler.

Bir dosya metin değilse, 400.000 bayttan büyükse ya da 5.000 satırdan uzunsa değişen satırları gösterilmez. Geri alma böyle bir dosyada da çalışır.

## Ayrıca bakın

- [Paralel çalışmanın iç yapısı](parallel-work.md): geri almanın günlüğü, kilitler ve bir çökmeden sonra olanlar
- [Takım](team.md): birkaç modelin işi için tek geri alma
- [Projeler](projects.md): bir klasör ve sohbetleri
