# Eklentiler

Eklenti, birbirine ait becerileri ve bağlantıları içeren bir klasördür; örneğin bir servisin becerileri ve MCP sunucusu. Bir kez kurarsınız, her model kullanabilir.

**Mimarideki yeri:** giriş yollarından biri ve Uyarlayıcı ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/plugins.py`, `mehteran/foreign.py`. **Kullanımı:** [Araç kutusu](../use/toolbox.md).

Mehteran; Claude Code, Codex ve Antigravity eklentilerini ve Gemini CLI uzantılarını okur.

## Eklenti bulmak

**Kurulum** → **Eklentiler** bölümünü açın.

| Kart | Ne açar? |
|---|---|
| **Mehteran eklentileri** | Mehteran'la gelen eklentiler. Hiçbir şey indirilmez |
| **Eklenti dizini** | Claude Code eklentilerinin Anthropic'in tuttuğu herkese açık listesi, aramayla |
| **Codex eklenti dizini** | OpenAI'ın herkese açık listesi |
| **GitHub** | İçinde bir eklenti ya da eklenti listesi olan herkese açık bir depo |
| **Bir klasör** | Bu bilgisayardaki bir eklenti |

Antigravity'nin okunabilen herkese açık bir listesi yoktur. Eklentinin adresini verin.

## İlk bakıştan ilk kullanıma

1. **Okursunuz.** Hiçbir şey saklanmadan önce Mehteran becerileri bütün dosyalarıyla, her sunucunun adresini ya da komutunu, kancaları ve eklentinin kendi programının kullandığı dosyaları gösterir.
2. **Seçersiniz:** hangi becerileri ve sunucuları istediğinizi siz belirlersiniz.
3. **Mehteran kurar.** Beceriler kopyalanır.
4. **Her sunucu bağlanır.** Anahtar gibi bir değer istiyorsa sayfa bunu sorar. Değer, bir bağlantının anahtarı gibi saklanır.
5. **Kancalara izin verirsiniz;** her birine ayrı ayrı, **Kurulum** → **Kancalar** bölümünde.

Bir sunucu yanıt vermezse eklenti kurulu kalır. Kartı nedenini yazar ve **Bağla** düğmesini gösterir.

## Parçaları neye dönüşür?

Eklentinin sohbette kendine ait bir parçası yoktur. Parçaları bildiğiniz şeylere dönüşür ve onlar için aynı kurallar geçerlidir:

| Eklentide | Mehteran'da |
|---|---|
| Beceriler, komutlar, ajanlar, çıktı biçimleri, kurallar | [Beceriler](skills.md) |
| MCP sunucuları | [Bağlantılar](connections.md): bir şeyi değiştiren bir araç sizin izninizi ister |
| Kancalar | [Kancalar](hooks.md): her birine izin verene kadar kapalıdır |
| Dil sunucuları, uygulamalar, temalar ve öteki parçalar | Yalnızca kendi araçlarında çalıştıkları için alınmaz. Sayfa adlarını söyler |

Eklentinin bir becerisi, sizde olan bir becerinin yerine geçmez. Adının önüne eklentinin adı gelir.

## Bir eklenti neler yapabilir?

Bazı sunucular bu bilgisayarda bir program çalıştırır. Bu program, dosyalarınız dahil, sizin yapabildiğiniz her şeyi yapabilir. Yalnızca güvendiğinizi kurun.

`npx` ya da `uvx` yoksa Mehteran Node.js ve uv kurmayı önerir. Bun ya da Docker gibi başka yazılımları kurmaz.

## Kaldırma ve yeniden kurma

**Kaldır**; becerilerini, bağlantılarını, kancalarını ve verdiğiniz değerleri de kaldırır.

**Yeniden kur** yeni sürümü getirir. Eklenti aynı yerden geliyorsa ve programı değişmediyse sunucu bağlı kalır. Yoksa onu yeniden bağlarsınız. Eklentinin dosyaları değiştiyse kancaları yeniden izin ister.

## Ne saklanır?

| Veri klasöründeki yer | İçeriği |
|---|---|
| `configurations/plugins.json` | Eklentilerin ve parçalarının listesi, sizin değerleriniz olmadan |
| `plugins/<kimlik>/files` | Eklentinin dosyaları, yalnızca bir sunucu ya da kanca onlara ihtiyaç duyuyorsa |
| `plugins/<kimlik>/data` | Eklentinin kendi programlarının verilerini tuttuğu klasör |

## Sınırlar

| Ne? | Sınır |
|---|---|
| Eklenti | 50 |
| Eklentinin bir programı gerektiriyorsa dosyaları | 2.000 dosya, 50 MB |
| Bir eklentinin sunucuları | 20 |
| Bir eklentinin kancaları | 20 |

Listesinin npm'den aldığı bir eklenti okunamaz.

## Ayrıca bakın

- [Ekleme ve arama](adding.md)
- [Bağlantılar](connections.md)
- [Beceriler](skills.md)
- [Kancalar](hooks.md)
