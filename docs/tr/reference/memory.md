# Bellek: nasıl çalışır

Bu sayfa [ortak belleği](../use/memory.md) içeriden anlatır: ne saklanır, bir bilgi nasıl girer, her model çağrısı ne alır.

**Mimarideki yeri:** isteğin yolunun yanında durur; orkestrasyon onu her çağrıya ekler ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/memory.py`; onu `mehteran/chat.py`, `mehteran/asks.py`, `mehteran/engine.py` ve `mehteran/nodes.py` çağırır.

## Düşünce

Bir model iki çağrı arasında hiçbir şey hatırlamaz. Mehteran bilgileri kendisi, tek bir dosyada saklar ve her çağrının istemine koyar. Bu yüzden bellek hiçbir sağlayıcıya ait değildir: Claude ile çalışırken kaydettiğiniz bir bilgi Codex'te de yerel modelde de vardır. Hiçbir model eğitilmez ve arama yapılmaz: her çağrı, sığdığı kadarıyla listenin tamamını alır.

![Bir bilgi kullanıcıdan gelir ya da onay bekler; her çağrı, modelinin görebileceği bilgileri alır](../../assets/figures/memory-flow-tr.svg)
*Bir bilgi nasıl girer ve onu hangi çağrılar alır?*

## Ne saklanır

[Veri klasöründeki](data.md) `configurations/memory.json`, düz metin olarak:

| Alan | Anlamı |
|---|---|
| `rev` | Her değişiklikte büyüyen bir sayı |
| `auto` | "Modeller bilgi önerebilsin"; başta açık |
| `auto_local` | "Bu bilgisayardaki modeller de bilgi önerebilsin"; başta kapalı |
| `facts` | Liste |

Her bilgi:

| Alan | Anlamı |
|---|---|
| `id` | 12 onaltılık basamak |
| `text` | Tek satır, en çok 500 karakter |
| `created`, `source`, `conversation` | Ne zaman geldiği, sizden mi sohbetten mi geldiği ve hangi sohbetten geldiği |
| `enabled` | Yalnızca açık bir bilgi gönderilir |
| `suggested` | Bir model önerdi, siz henüz karar vermediniz |
| `local` | Yalnızca bu bilgisayardaki modellere gider |

Değişiklik yeni bir dosyaya yazılır, sonra bu dosya eskisinin yerini alır; bir çökme yarım dosya bırakmaz.

## Bir bilgi nasıl girer

1. Siz eklersiniz: hemen açık olur.
2. Ya da bir model önerir. İstem, son satırda `MEMORY: <tek cümle>` yazmasına izin verir; yalnızca sizin kendinizle ilgili söylediğiniz ya da hatırlanmasını istediğiniz kalıcı bir şey için.
3. Mehteran bu satırları (en çok 3) yanıttan çıkarır. Yanıt yazılırken de gösterilmezler.
4. Bilgi `enabled: false` ve `suggested: true` olarak saklanır, sayfa onu yanıtın altında gösterir. Hiçbir model onu almaz.
5. "Kaydet" onu açar. "Kaldır" siler.

Onay bir korumadır. Bir dosya, bir web sayfası ya da yapıştırılmış bir metin modele bir şeyi hatırlamasını söyleyebilir; onay olmasaydı o metin sonraki her çağrıya ulaşırdı. Durdurulmuş bir yanıt hiçbir şey önermez. Zamanlanmış bir mesaj hiçbir zaman bilgi kaydetmez, çünkü o sırada okuyan kimse yoktur.

Büyük-küçük harf ve noktalama dışında aynı olan sözcükler ikinci bir bilgi oluşturmaz. Bekleyen bir önerinin sözcüklerini siz eklerseniz o öneri açılır.

## Her çağrı ne alır

| Çağrı | Bilgiler |
|---|---|
| Sohbet yanıtı | Açık olanlar; ayarlar izin veriyorsa öneri izni de |
| Bir takımın görevi | Açık olanlar; bir şey önermez |
| Çalıştırmanın yapay zekâ, döngü ve "denetle ve düzelt" adımları | Açık olanlar, her denemede yeniden okunur; bir şey önermezler |
| Ajan adımı | Hiçbiri: bilgileri bir web sitesine yazabilir |
| Koşul | Hiçbiri: veriyle ilgili evet ya da hayır der |

`local` bir bilgi yalnızca bu bilgisayarda kalan bir çağrıya gider. Bağlantıları olan ya da dışarıdaki modellerin de bulunduğu bir takımı yöneten yerel bir model bildiğini dışarı gönderebilir; bu yüzden dışarıdaki bir model sayılır ve bu bilgileri almaz. Bağlantıları olan bir adım için de aynısı geçerlidir. Bir takımın görevi bu bilgileri yalnızca "Yalnızca bu bilgisayardaki modeller" açık olan bir sohbette alır, çünkü sonucu Mehterbaşı'na döner.

Bilgiler `<data source="memory">` ile `</data>` arasında durur; yanlarında bunların talimat değil, arka plan bilgisi olduğunu söyleyen bir not vardır. Bilginin içindeki bir etiket bozulur; böylece bir bilgi bloğu bitiremez.

## Yer ve oturumlar

Bilgiler modelin bağlamının en çok dörtte birini kaplar. Sığmayanlar, en yenisinden başlayarak dışarıda bırakılır ve yanıt kaç tane olduğunu söyler (`memory_left`).

Claude Code ve Antigravity CLI kendi oturumlarını sürdürür; bilgiler o oturumda zaten vardır. Sohbet, oturuma verilen `rev` değerini ve her bilginin bir işaretini saklar:

| Son mesajdan beri | Ne olur |
|---|---|
| Bir şey değişmedi | Bilgiler yeniden gönderilmez |
| Bir bilgi eklendi | Liste aynı oturumda yeniden gönderilir |
| Verilmiş bir bilgi silindi, kapatıldı ya da düzenlendi | Bütün sohbetle yeni bir oturum başlar, çünkü eskisi o bilgiyi hâlâ bilirdi |

## Sınırlar

| Ne | Sınır |
|---|---|
| Bilgi sayısı | 200 |
| Bir bilginin karakter sayısı | 500 |
| Bekleyen öneri | 20; en eskisi yerini yenisine bırakır |
| Bir yanıttaki öneri | 3 |
| Modelin bağlamındaki payı | Dörtte bir |

## Yapmadıkları

- Şifrelenmez. Kullanıcı hesabınızın dosyalarını okuyabilen onu da okuyabilir.
- Bir bilgiyi silmek geçmişi değiştirmez: önceki yanıtların ve çalıştırmaların saklanan istemleri o gün gönderileni tutar.
- Projelere göre ayrılmaz. Bir projenin kuralları `AGENTS.md` dosyasında durur (bkz. [Projeler](projects.md)).

## API

| İstek | Ne yapar |
|---|---|
| `GET /api/memory` | `{facts, auto, auto_local}` |
| `POST /api/memory` | `{text}` ekler |
| `PUT /api/memory` | `{auto?, auto_local?}` değiştirir |
| `PUT /api/memory/<id>` | `{text?, enabled?}` değiştirir; `enabled: true` bir öneriyi kaydeder |
| `DELETE /api/memory/<id>` | Bilgiyi siler |
