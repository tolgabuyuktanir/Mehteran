# Uygulamada iş akışı kurma

Bir iş akışını tuvalde kurabilir ya da anlatıp ilk taslağı bir modele yazdırabilirsiniz. İki yol da aynı [iş akışı dosyasını](workflow-file.md) üretir ve aynı denetimden geçer.

**Mimarideki yeri:** Orkestrasyon; taslak yazan ya da adım deneyen model bir İşçi içinde çalışır ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/drafting.py`, `mehteran/schema.py`, `mehteran/ui/editor.js`. **Kullanımı:** [Kendi iş akışınızı oluşturma](../build/build-a-workflow.md).

## Başlama yolları

| Başlangıç | Nerede | Adımları kim yazar |
|---|---|---|
| **Ne yapmak istiyorsunuz?** | **İş akışları** sekmesinin en üstündeki kutu | Uyan hazır bir iş akışı ya da bir model |
| **Yeni iş akışı** | **İş akışları** sekmesi | Siz; boş tuvalde üç başlangıç vardır |
| Bir şablonun kopyası | **Görsel düzenleyicide aç** | Şablon; siz kopyanızı değiştirirsiniz |
| Bir dosya | **İçe aktar** | Dosyanın yazarı; [Hazır şablonlar](templates.md) sayfasına bakın |

Hazır bir şablonu düzenlediğinizde düzenleyici, kimliği `<kimlik>-copy` olan ve `based_on` alanı taşıyan kendi kopyanızı açar. Kopya ilk **Kaydet** ile oluşur.

## Ne yapmak istiyorsunuz?

1. Ne yapmak istediğinizi yazın. Siz yazarken metnin altında uyan en çok üç hazır iş akışı görünür; kendi akışlarınız da bunlara girer. Sayfa, sözlerinizi Türkçe ve İngilizce ad ve açıklamalarla karşılaştırır, hiçbir modele sormaz. Birine tıklayınca çalıştırma formu açılır.
2. Hiçbiri uymuyorsa **İş akışını kur**'u seçin. Kutu modelin adını yazar: bu tarayıcıda **Anlat, oluşturayım** için en son seçtiğiniz model, yoksa kurulu araçlarınızın otomatik seçimi.
3. Model iş akışını, her yapay zekâ adımının talimatıyla birlikte yazar. Kutu **Yapay zekâ aracının dökümü**'nü canlı gösterir; **Durdur** işi bitirir.
4. Denetimden geçen taslak iş akışlarınıza kaydedilir ve sayfası **Çalıştır** bölümünde açılır. Siz başlatana kadar hiçbir şey çalışmaz. Denetimden geçmeyen taslak, sorunlarıyla birlikte düzenleyicide açılır.

Sayfada adımları ve talimatlarını gösteren **Şunu kurdum** kartı belirir:

| Karttaki düğme | Ne yapar |
|---|---|
| **Talimatı düzenle** | Bir talimatı yerinde değiştirir |
| **Değiştir** | Tek bir cümle alır, örneğin "daha kısa yazsın". Model iş akışını dosyasından ve bu cümleden yeniden yazar. Denetimden geçen sonuç eskisinin yerini alır; geçmezse iş akışı olduğu gibi kalır |
| **Tamam, böyle kalsın** | Kartı kapatır |
| **Sil** | İş akışını siler |

## Yeni bir iş akışı

**Yeni iş akışı** yalnızca adı sorar. Mehteran kimliği addan üretir: "Haftalık İş Raporu", `haftalik-is-raporu` olur. Kimlik doluysa sonuna bir sayı ekler; adda Latin harfi yoksa `workflow` kullanır. **Gelişmiş ayarlar** altında başka bir kimlik yazabilirsiniz. Kimlik, ilk kaydetmeden sonra değişmez.

Boş tuval üç başlangıç sunar:

- **Belge oku → Yapay zekâ → Kaydet**
- **Yazdığım metin → Yapay zekâ → Kaydet**
- **Anlat, oluşturayım**

İlk ikisi adımları, bağlantılarını ve çalıştırma formunun girdilerini ekler: dosya ya da metin, model ve cevabın dili. Tek bir **Geri al** boş tuvali geri getirir. Düzenleyici, ilk adımdan önce hiçbir şeyi sorun olarak göstermez.

## Tuval

### Adım ekleme

Palette bir adım türüne tıklayın. Mehteran aşağıdakilerin hepsini tek bir **Geri al** adımı olarak yapar:

- Yeni adımı seçili adımın sağına koyar ve ikisini bağlar. Seçili adım yoksa en son eklenen adımı alır. Önceki adımın bir metin vermesi gerekir.
- Bir koşuldan sonra, henüz hiçbir yere gitmeyen ilk dalı kullanır.
- Modele soran bir adım, çalıştırma formunun ilk model girdisini alır. Yoksa Mehteran bir tane oluşturur.
- Belge okuyan adıma bağlantı kurulmaz. Bu adım, çalıştırma formunun tek dosya girdisini, yoksa yeni bir dosya girdisini alır.
- Video adımı ayrıca her görsel adımının resmini alır.

Tuvale sürükleyip bıraktığınız adım yalnızca seçili adıma bağlanır. Dar bir pencerede palet, **+ Adım ekle** düğmesine katlanır: var olan bir iş akışında 1680, yeni bir iş akışında 1100 pikselin altında.

### Bir adımın modelini seçme

Model tek bir listedir: çalıştırma formunun model girdileri, otomatik seçimler ve araçlar. **Ayrıntılar** altında aracın modeli, düşünme seviyesi, listelerde olmayan bir ad için yazılı değer ve **Bu modeli dene** bulunur.

### Alanlar ve diller

Bir adımın paneli önce en önemli alanları gösterir. `GET /api/node-types` bunları `basic` ile işaretler; öteki alanlar **Gelişmiş ayarlar** altındadır.

Ad, açıklama ve etiketlerin arayüz dilinde tek bir alanı vardır. Öteki dilin metni (Türkçe ya da İngilizce) **Gelişmiş ayarlar** altındadır. Oraya bir şey yazana kadar iki dilde de aynı metin görünür.

## Sorunlar ve uyarılar

Düzenleyici adımı başlığıyla, alanı etiketiyle anar. Tıklayınca o alan açılır.

| | Sorun | Uyarı |
|---|---|---|
| Anlamı | İş akışı denetimden geçmiyor | Geçiyor, ama büyük olasılıkla istediğinizi yapmıyor |
| Çalıştırma | Engellenir | Yapılabilir; **Çalıştır** bölümü de uyarıyı gösterir |
| Kaydetme | Yalnızca **Taslak olarak kaydet** ile; taslak denetimden geçene kadar çalışmaz | Yapılabilir |

Dört uyarı vardır:

- Bir adıma hiçbir şey bağlı değildir ve talimatı çalıştırma formunun hiçbir alanını kullanmaz. Dosya okuyan, görsel ya da video üreten ve kod çalıştıran adımlar bunun dışındadır.
- Bir video adımının anlatımı da bağlı bir metni de yoktur.
- Bir adımın sonucunu kimse kullanmaz.
- İş akışında dosya kaydeden ya da video yapan bir adım yoktur ve hiçbir sonuç belirtilmemiştir.

Bir taslakta hiçbir zaman kimlik bilgisi (parola, anahtar) bulunmaz.

## Değişikliği anlatın

**Değişikliği anlatın** kutusu sözlerinizi alır ve iş akışını bir modele değiştirtir. İki yerde bulunur:

| | **Talimatlar** sekmesinde | Düzenleyicide |
|---|---|---|
| Yeri | Adımların altında | Hiçbir adım seçili değilken panelin **Genel** sekmesinde |
| Modele giden | Kayıtlı iş akışı | Kaydedilmemiş değişikliklerinizle birlikte iş akışı, en çok 60.000 karakter YAML |
| Denetimden geçen sonuç | Önce gösterilir; onu kaydedersiniz ya da bir şablonda kopyanız olarak kaydedersiniz | Tuvaldeki iş akışının yerine tek bir **Geri al** adımı olarak geçer |
| Ne zaman kaydedilir | Değişikliği kaydetmeyi seçtiğinizde | **Kaydet**'i seçtiğinizde |
| Model | **İş akışları** sekmesinin üstündeki kutuyla aynı | Aynı |
| `privacy: local` ile | Bu ayar modeli değiştirmez | İş akışı yalnızca yerel bir modele gider |

Düzenleyicide kimlik, yazar, `based_on`, gizlilik ayarı ve kalan adımların yerleri değişmez. Model çalışırken iş akışını düzenlerseniz düzenleyici cevabı uygulamaz.

Küçük bir model bir şeyi, örneğin adımın üzerinde çalıştığı metni düşürebilir. Çalıştırma formunun bir alanını artık hiçbir adım kullanmıyorsa bir uyarı o alanı adıyla söyler. Karttaki **Değiştir** düğmesi de aynı uyarıyı verir.

## Anlat, oluşturayım

Boş tuvalde, iş akışının ne yapacağını en çok 4.000 karakterle yazar ve modeli seçersiniz.

1. Model taslağı tek bir çağrıyla yazar.
2. Taslak denetimden geçmezse, sorun listesiyle yapılan bir çağrı daha onu onarır.
3. Taslak kaydedilmemiş olarak, her adımın talimatını kontrol etmenizi isteyen bir notla açılır. Hâlâ sorunu olan taslak YAML sekmesinde açılır.

Mehteran bu taslağı kendiliğinden kaydetmez ve çalıştırmaz. Sunucu aynı anda en çok iki taslak ya da adım denemesi yürütür.

Bir taslak şöyle olur:

- Modele soran her adım, çalıştırma formunun bir model girdisini kullanır: bütün iş akışı için bir tane, farklı modeller isterseniz her rol için bir tane. Hiçbir adımın kullanmadığı model girdisi forma konmaz.
- Son metni, isterseniz daha önceki bir sonucu da kaydeder; her birini adını verdiğiniz biçimlerde. Biçim söylemezseniz Markdown ve Word kaydeder.
- Bir `language` girdisi vardır ve adımları [yalnızca talimat](workflow-file.md) içerir.
- [Bağlantılarınızı ve becerilerinizi](step-connections.md), ayrıca Mehteran'ın kendi listesindeki bağlantıları kullanabilir.

Mehteran anlattıklarınızı, her adımın istemi gibi, seçtiğiniz modelin aracına gönderir.

## Bu adımı dene

**Bu adımı dene**, tek bir adımı kaydedilmemiş değişikliklerinizle çalıştırır. Bağlantısı ve becerisi olmayan bir yapay zekâ adımında talimatın, modele soran bir koşulda sorunun altındadır.

- Önceki adımların metinleri, o adımların bittiği son çalıştırmadan gelir; panel hangi çalıştırma olduğunu söyler. Bir örnek metin de yapıştırabilirsiniz.
- Panel modeli, aracının kullanımını ve cevabı gösterir.
- Tek bir model çağrısıdır. Cevabın biçimi onarılırsa bir çağrı daha eklenebilir. Çağrılar kullanım sayfasında sayılır.
- Mehteran hiçbir şey kaydetmez; kaynak çalıştırma değişmez.

## Sunucu bunu nasıl yapar?

Taslak ve deneme, sunucunun işleridir. Model çağrısı, bir çalıştırmanın adımı gibi kendi sürecinde yapılır; bu yüzden **Durdur** aracı da sonlandırır.

| Yol | Ne yapar |
|---|---|
| `GET /api/node-types` | Adım türlerini ve alanlarını verir (`nodes.REGISTRY`) |
| `POST /api/editor/draft` | Bir taslağı ya da değişikliği başlatır |
| `POST /api/editor/try` | Bir adımın denemesini başlatır |
| `POST /api/editor/try/source` | Denemenin metinlerini alabileceği çalıştırmayı bulur |
| `POST /api/editor/jobs/<id>` | Durumu ve canlı günlüğü verir |
| `POST /api/editor/jobs/<id>/cancel` | İşi durdurur |

Taslak isteminde adım türlerinin özeti, kurallar, iki örnek dosya ve veri etiketleri arasında anlattıklarınız bulunur. Bir işin dosyaları veri klasöründeki `jobs/editor/` içindedir. İş silinince ve sunucu başlarken kaldırılırlar.

Uyarıları `schema.warnings()` üretir. Hazır şablonların hiçbirinde uyarı yoktur (`tests/test_mehteran_drafting.py`).

## Ayrıca bakın

- [İş akışı dosyası başvurusu](workflow-file.md)
- [Yapay zekâ adımlarında bağlantılar ve beceriler](step-connections.md)
- [Hazır şablonlar](templates.md)
- [Bir çalıştırma nasıl işler](how-a-run-works.md)
