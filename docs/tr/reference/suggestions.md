# Öneriler

Sohbetteki bir model, işi daha iyi yapacak bir şeyi Mehteran'da gösterebilir: hazır bir iş akışı, eksik bir araç ya da bağlayabileceğiniz bir servis. Yanıtın altındaki bir kart onu gösterir. Siz seçmeden hiçbir şey başlamaz.

**Mimarideki yeri:** Orkestrasyon ve Sonuç ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/offers.py`, `mehteran/ui/chat.js`. **Kullanımı:** [Sohbet](../use/chat.md).

## Bir kart ne önerebilir?

| Kart | Ne zaman? | Düğmesi |
|---|---|---|
| **Bu iş için bir iş akışı** | İstediğiniz iş için yapılmış bir iş akışı varsa | **İş akışını aç**, çalıştırma formunu açar |
| **Eksik bir araç var** | Henüz okunamayan türde bir dosyayla çalışmak istiyorsanız ya da iş kod çalıştırmayı gerektiriyorsa | **Kur** |
| **Bağlanabilecek bir servis** | Mesaj, [bağlantı listesindeki](connections.md#listedeki-servisler) bağlı olmayan bir servisi gerektiriyorsa | **Bağla** |

Aynı öneri bir sohbette bir kez gelir.

### İş akışı

Kart iş akışının adını, açıklamasını ve bir çalıştırmanın neler istediğini gösterir. **İş akışını aç**, çalıştırma formunu sohbetteki bilgilerle açar:

- **Dosyalar:** mesajınızınkiler; mesajda dosya yoksa, dosyası olan en yakın önceki mesajınkiler. Türlerini kabul eden dosya alanlarına, önce zorunlu olanlara konur. Hiçbir alanın kabul etmediği dosyanın adı orada gösterilir.
- **Mesajınız:** ilk zorunlu metin alanına yazılır. Başka bir metin alanı için "Mesajınızı şuraya koyun" altında alanı seçin.
- **Gizlilik:** sohbette "Yalnızca bu bilgisayardaki modeller" açıksa aynı seçim formda da açılır. Bu seçimle çalışamayan bir iş akışına hiçbir şey taşınmaz.

Bunun için model çağrılmaz ve siz **Çalıştırmayı başlat** düğmesini seçmeden hiçbir çalıştırma başlamaz.

### Eksik araç

Böyle dört araç vardır: metin tanıma, sesi yazıya dökme, Pandoc ve Python kodunu çalıştıran korumalı alan.

Eklenen bir dosya, ilk üçünden biri eksik olduğu için okunamazsa başarısız yanıt o aracı önerir; anahtar kapalıyken de böyledir. Bunun için modele sorulmaz.

**Kur**, **Kurulum** sekmesindeki gibi önce sürümü, kaynağı ve boyutu göstererek sorar.

## Anahtar

"İş akışı ve araç öner", mesaj alanının **+** menüsündedir. Tarayıcı her model türü için ayrı bir seçim saklar:

| Model | Başta |
|---|---|
| Claude Code, Codex ve öteki yapay zekâ araçları | Açık |
| Bu bilgisayardaki modeller | Kapalı. Küçük bir yerel modelin hiçbir iş akışının adını vermediği, onun yerine bu satırı metinde anlattığı ölçüldü |

Planlı takım ve zamanlanmış mesaj öneri almaz.

## Nasıl işler?

1. Model, mesajınızla birlikte veri etiketleri arasında bir liste alır: deneysel olanlar dışındaki hazır iş akışları ve sizinkiler. `privacy: local` olan bir iş akışının adı yalnızca bu bilgisayardaki bir modele verilir.
2. Uygun bir şey varsa model yanıtını, içinde bir kimlik olan tek bir satırla bitirir.
3. Mehteran bu satırı yanıttan çıkarır ve kimliği kendi listesiyle karşılaştırır.
4. Kartı Mehteran kendisi yazar. Bu yüzden modelin okuduğu bir dosya karta yazı koyamaz.

Sohbette istediğiniz beceri, eklenti, bağlantı ve kancalar da kart olarak gelir, ama başka bir yoldan: [Sohbetten ekleme](adding.md#sohbetten-ekleme).

## Sesle yazma

Mehteran'da mikrofon düğmesi yoktur. İşletim sisteminizin diktesini kullanın: her metin alanına olduğu gibi mesaj alanına da yazar.

| Sistem | Nasıl? |
|---|---|
| macOS | Sistem Ayarları, Klavye bölümünde Dikte'yi açın. Sonra mesaj alanını seçin ve mikrofon tuşuna ya da orada seçtiğiniz kısayola basın |
| Windows 11 | Mesaj alanını seçin ve Windows + H tuşlarına basın |

Metni işletim sistemi üretir. Bu yüzden sesin bilgisayardan çıkıp çıkmayacağını onun gizlilik ayarları belirler. Komut satırı araçları Mehteran'ın kullanabileceği bir sesle yazma sunmaz: Claude Code'un diktesi yalnızca kendi terminalinde çalışır.
