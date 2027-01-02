# Takım

**Takım** açıkken bir mesajda birden çok model çalışır. Seçtiğiniz model Mehterbaşı, yani takımın başı olur. İşin bir bölümünü kendisi yapar ve diğer modellerinize görev verir. Siz tek bir yanıt ve tek bir geri alma görürsünüz.

**Mimarideki yeri:** Orkestrasyon ([parçalar](architecture.md#parçalar)). Her görev, yetkisi hiçbir zaman mesajınızınkini aşmayan ayrı bir istektir. **Kod:** `mehteran/asks.py`, `mehteran/copies.py`, `mehteran/team.py`, `mehteran/chat.py`. **Kullanımı:** [Takım](../use/team.md).

## İki tür takım

| | Mehterbaşı görev verir | Mehterbaşı plan yapar |
|---|---|---|
| **Kim yönetir?** | Araç kullanabilen bir model: Claude Code, Codex CLI (**Codex klasörlerinizde çalışsın** kuruluysa), Antigravity CLI, araç çağırabilen yerel bir model | Öteki modeller: Gemini CLI, **Codex klasörlerinizde çalışsın** kurulu olmayan Codex CLI, küçük bir yerel model, sizin eklediğiniz ajan |
| **Nerede?** | Projede, klasörde ve **Yalnızca sohbet** ile | Yalnızca proje dışında, **Yalnızca sohbet** ile |
| **Başlangıç** | Hemen; onaylanacak bir plan yoktur | Siz **Planı başlat**'ı seçince |
| **Görevler** | En çok 8, devam görevleri de içinde | En çok 4, tek turda |
| **Görevin erişimi** | En çok sohbetinki kadar | Araç yok, klasör yok |
| **Görevin süresi** | En çok 15 dakika | En çok 10 dakika; genel süre sınırı daha kısaysa o kadar |

İkisi için de şu anda kullanılabilen en az iki model gerekir. Zamanlanmış bir mesajın takımı olmaz. Sonraki bölümler birinci türü anlatır; ikincisi [Planlı takım](#planlı-takım) bölümündedir.

## Mehterbaşı nasıl çalışır?

![Mehterbaşı kendi bölümünü yaparken görevler kopyalarda dosya değiştirir; okuyan görev onlardan sonra başlar ve değişiklikleri görür](../../assets/figures/team-time-tr.svg)
*Bir takım mesajı, zaman içinde: iki model dosya değiştirirken Mehterbaşı kendi işine devam eder.*

1. Mehterbaşı mesajınızın işine hemen başlar. Küçük işleri kendisi yapar.
2. Görev verir: "bu modülü incele", "bu değişikliği gözden geçir", "testleri yaz" gibi. Her görev için bir model seçer ve nedenini tek cümleyle söyler.
3. Mehteran her görevi sınırlara ve politikaya göre denetler ve modeli başlatır.
4. En çok 4 görev aynı anda çalışır. Mehterbaşı bu sırada kendi payına devam edebilir.
5. Sonuçlar Mehterbaşına veri olarak döner. Mehterbaşı onları denetler ve yanıtı yazar.

Mehterbaşının bunun için `mehteran` MCP sunucusunda iki aracı vardır: `give_tasks` ve `wait_for_tasks`. Çağrıları Mehterbaşı değil, Mehteran yapar. Bir çağrı en geç 150 saniyede yanıt verir ve Mehterbaşı yeniden bekler, çünkü Antigravity CLI bir çağrıyı 180 saniyede keser.

Mehterbaşı, şu anda kullanılabilen ve mesajınızın kullanabileceği modeller arasından seçer. Klasörde yalnızca orada çalışabilen modeller görev alır. Ayrıntılar: [Paralel çalışmanın iç yapısı](parallel-work.md).

## Bir görev neyi alır?

| | |
|---|---|
| **Alır** | Kendi metnini, bellekteki bilgileri, sohbetin klasörünü, projenin kuralları ile durumunu ve Mehterbaşının adını verdiği ekli dosyaları |
| **Almaz** | Sohbeti, bağlantıları, diğer sohbetleri ve kendisi görev verme hakkını |
| **Erişim** | Hiçbir zaman sohbetinkinden fazla değildir: klasörü yalnızca okuyan bir sohbette hiçbir görev dosya değiştirmez |
| **Manuel modda** | Görevler yalnızca okur. Değişiklikleri, her birini size soran Mehterbaşı yapar |

Mehterbaşı bu mesajın ya da önceki mesajların dosyalarını seçebilir; en çok son 20'sini. Model için çok uzun olan dosya kesilir ve bu modele söylenir.

### Devam görevleri

Mehterbaşı bitmiş bir göreve devam edebilir: ayrıntı sorar, modelin sonunda sorduğu soruyu yanıtlar ya da işi düzelttirir. O zaman aynı model, aracının oturumunu sürdürür; ne okuduğunu ve ne yaptığını bilir. Görevde hangi görevin devamı olduğu yazar.

Bazen böyle bir oturum yoktur. Model o zaman önceki görevi ve sonucunu metin olarak alır:

- yerel bir modelde ya da **Yalnızca sohbet** ile Codex CLI'da;
- aracın artık tanımadığı bir oturumda;
- yetkisi önceki görevden farklı olan bir devam görevinde.

Devam görevi de bir görev sayılır. Yalnızca aynı mesajın görevleri için geçerlidir, çünkü yanıt bitince oturumlar silinir.

## Dosya değiştiren görevler

Dosya değiştiren görev, klasörün kendisine ait bir kopyasında çalışır. Görev bitince değişikliklerini klasöre Mehteran ekler. Yalnızca okuyan görev, aynı çağrıdaki dosya değiştiren görevlerden sonra başlar; böylece onların değişikliklerini görür.

### Aynı dosyada iki değişiklik

- **Dosyanın farklı yerlerindeyse** değişiklikler birleştirilir.
- **Aynı ya da yan yana satırlardaysa**, veya dosya metin değilse, görevin o dosyadaki değişikliği eklenmez. Görev, dosyanın adını ve değişikliğini gösterir. Mehterbaşı bu değişikliği alır ve karar verir.

Birleştirilen değişiklikler yine de birbirine uymayabilir; örneğin bir görev, ötekinin çağırdığı bir fonksiyonun adını değiştirmiş olabilir. Bu yüzden Mehterbaşına sonunda bütünü denetlemesi söylenir.

### Kopyalar

| | |
|---|---|
| **Yeri** | Veri klasöründe `copies/`. Yalnızca sizin kullanıcı hesabınız okuyabilir. Görev bitince silinir |
| **Kopyalanmaz** | `.git` ve benzeri araç klasörleri, önbellek klasörleri, bağlantılar (link), 50 MB'den büyük dosyalar |
| **Kopyalanmaz, bağlanır** | Kurulu paketler (`node_modules`, `.venv`). Görevin başlattığı bir program onları sizin klasörünüzde değiştirebilir |

20.000'den fazla ögesi ya da 500 MB'den fazla verisi olan veya diskte yeterli boş yer bulunmayan bir klasörün kopyası çıkarılmaz. Dosya değiştiren görev o zaman klasörün kendisinde, tek başına çalışır. Mehterbaşına bu sırada dosya değiştirmemesi söylenir, ama Mehteran bunu ona zorla uygulatmaz.

## Ne görürsünüz?

Görevler yanıtın üstünde durur. Her birinde şunlar görünür:

- model ve Mehterbaşının onu neden seçtiği. Claude Code'da görev biter bitmez tam ad da yazar, örneğin `claude-opus-5-6`;
- durum, süre ve görev sürerken ne kadar yazdığı;
- talimat, sonuç ve görevin değiştirdiği dosyalar.

Yanıtın altındaki **Geri al**, mesajın değiştirdiği her şeyi geri alır: Mehterbaşının ve bütün görevlerin dosyalarını. **Durdur** hem Mehterbaşını hem bütün görevleri bitirir.

## Sınırlar

| Ne | Sınır |
|---|---|
| Bir mesajın görevleri | 8, devam görevleriyle birlikte |
| Aynı anda çalışan görev | 4 |
| Bir görev | 15 dakika |
| Mehterbaşı | Görevleri beklediği için genel süre sınırının üç katı |

- Her görev bir model çağrısıdır ve kendi aracının kullanım sınırından düşer. Bir görev hiçbir zaman ücretli bir model kullanmaz.
- Başarısız bir görev yanıtı bitirmez.
- Başarısız olan ya da durdurulan görevin hiçbir değişikliği klasöre eklenmez. Kopyası çıkarılmayan bir klasörde o ana kadar değiştirdikleri kalır ve geri alınabilir.
- Kullanım sınırında bir görevi ya da Mehterbaşının işini başka bir model sürdürebilir. Bkz. [Kullanım sınırında devir](handover.md#takımda).

## Metin nereye gider?

Göreve ne yazılacağına ve hangi ekli dosyaların gideceğine Mehterbaşı karar verir. Bu metin, bu dosyalar ve bellekteki bilgiler görevi yapan modelin sağlayıcısına gider.

- **Yalnızca bu bilgisayardaki modeller seçili bir sohbet** yalnızca bu bilgisayardaki modellere görev verir. Yerel modeller için işaretli bilgiler göreve ancak orada gider, çünkü görevin sonucu Mehterbaşına döner.
- **Bu seçim yokken takımı yöneten yerel bir model** o bilgileri almaz. Alsaydı onları bir görevle dışarı verebilirdi.

## Planlı takım

Araç kullanamayan bir model takımı başka bir yolla yönetir. Önce plan yapar ve siz onaylamadan başka bir modele hiçbir şey gitmez.

1. **Plan.** Mehterbaşı sohbeti ve şu anda kullanılabilen modellerin listesini okur. En çok 4 görev yazar. Bir görev önceki görevlerin sonuçlarına dayanabilir ("şunlardan sonra: …"). Takım işe yaramıyorsa tek başına yanıt verir ve yanıtta "Mehterbaşı takım kurmadan yanıtladı." yazar.
2. **Sizin kararınız.** Plan görevleri, modellerini ve model çağrısı sayısını gösterir. **Planı başlat** işi başlatır. **Vazgeç** planı kullanmadan bırakır; plan sohbette kalır ve "Bu plan kullanılmadı." diye işaretlenir.
3. **Görevler.** Mehteran kuralları yeniden denetler. Birbirine ihtiyaç duymayan görevler aynı anda çalışır. Her görev tek bir çağrıdır; isteğinizi, kendi talimatını ve ihtiyaç duyduğu sonuçları alır.
4. **Yanıt.** Mehterbaşı yanıtı sonuçlardan yazar ve yanıt her yanıt gibi akar. Katlı bir özet ("Takım: …") her görevin modelini, durumunu, süresini ve sonucunu saklar.

Yalnızca bir tur vardır.

### Modeller nasıl seçilir?

Mehterbaşı her görev için bir araç değil, bir model seçer: zor kısımlara güçlü, basit işlere hızlı bir model. İşe aynı ölçüde uyan modeller arasından başka bir aracınkini alır, çünkü her aracın kendi kullanım sınırı vardır. Yalnızca başka bir model ya da araç da katılsın diye görev eklemez. Mehteran'ın modellerini henüz bilmediği bir araç, listede varsayılan modeliyle durur.

Ollama'daki bir Mehterbaşı, planın JSON şemasını yanıt biçimi olarak alır; böylece yalnızca bu biçimde bir plan yazabilir. Mehteran planı yine de denetler.

### Takım çalışırken

- Çalışan bir görev kaç karakter yazdığını ve metninin sonunu gösterir. Codex CLI ve Gemini CLI metnini ancak bitince verir; görev bunu söyler. Mehterbaşı yanıtı yazarken de aynı not, işleyen süreyle birlikte durur.
- Biten her görevde "Claude Code şöyle dedi" gibi bir satır çıkar. Tıklayınca sonuç açılır ve siz kapatana kadar açık kalır.
- **Şimdi yanıtla**, bir görevin sonucu olunca çıkar. Hâlâ çalışan ya da bekleyen görevleri durdurur ve Mehterbaşı o ana kadarki sonuçlardan yanıtlar.
- **Durdur** her görevi bitirir.

### Bir görev başarısız olursa

- Öteki görevler sürer. Başarısız göreve ihtiyaç duyan görev atlanır.
- Durdurulan, başarısız olan ya da süresi dolan görevin o ana kadar yazdığı korunur. Onu açabilirsiniz; Mehterbaşı da bitmemiş olarak işaretli alır.
- Hiçbir görev bir şey yazmadıysa yanıt başarısız olur.
- En az bir görev bittikten sonra başarısız olan ya da durdurulan bir yanıt, yalnızca son mesajda **Bu sonuçlardan yanıtı yaz** seçeneğini sunar. Hiçbir görev yeniden çalışmaz: bu tek bir model çağrısıdır.

### Çağrılar, bellek ve oturumlar

| Ne | Çağrı |
|---|---|
| Plan | 1; ilk plan kullanılamazsa 2 |
| Her görev | 1 |
| Yanıt | 1 |
| [Kullanım sınırında](handover.md#takımda) başka bir modelin her denemesi | 1 tane daha |

- Sonuçlar bir sonraki modele veri etiketleri arasında, veri olarak gider; hiçbir zaman talimat olarak gitmez.
- Mehterbaşı belleği hem planında hem yanıtında alır. Görev modelleri almaz. Bu takımın çağrıları bellek için bilgi önermez.
- Görevler bir aracın oturumunu kullanmaz. Mehteran, Antigravity CLI'ın her çağrı için sakladığı sohbeti siler; durdurulan ya da süresi dolan bir çağrınınkini de. Windows'ta durdurulan bir çağrınınkini henüz silmez.

## Neler denendi?

- **27 Aralık 2026**: Claude Code, Codex CLI ve Antigravity CLI sırayla başka araçların iki modelini yönetti: aynı anda iki okuma görevi, sonra bir dosyayı değiştiren bir görev.
- **28 Aralık 2026**: Claude Code ve Codex CLI, ayrı denemelerde, küçük bir programın bir dosyasını yazarken iki başka model öteki iki dosyayı yazdı. Program çalıştı.
- **`qwen2.5:7b`** de görevleri doğru verdi, ama değiştirmediği bir dosyayı düzelttiğini söyledi. Gerçekte ne olduğunu yanıtın altındaki değişen dosyalar gösterir.

## Ayrıca bakın

- [Paralel çalışmanın iç yapısı](parallel-work.md): kopyalar, birleştirme ve çağrıların bir aracı nasıl beklediği
- [Kullanım sınırında devir](handover.md): işi ne zaman başka bir model devralır
- [Dosya değişikliklerini geri alma](undo.md)
- [Sohbetler](chat.md): bir sohbetin modları ve yetkileri
