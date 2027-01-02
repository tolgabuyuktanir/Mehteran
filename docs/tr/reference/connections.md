# Bağlantılar

Bağlantı, modellerin [MCP](https://modelcontextprotocol.io) sunucusu üzerinden kullanabildiği bir servistir; örneğin GitHub ya da bir web araması. Onu bir kez eklersiniz, araç kullanabilen her model alır.

**Mimarideki yeri:** Uyarlayıcı ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/connections.py`, `mehteran/mcp_client.py`, `mehteran/mcp_signin.py`, `mehteran/tool_server.py`. **Kullanımı:** [Araç kutusu](../use/toolbox.md).

## Kim kullanabilir?

| Kim? | Bağlantılar |
|---|---|
| Claude Code, Antigravity CLI | Evet |
| Codex | Evet, Codex ACP ek parçasıyla |
| Araç çağırabilen yerel modeller | Evet |
| İş akışlarının yapay zekâ adımları | Okumak için ([Yapay zekâ adımlarında bağlantılar ve beceriler](step-connections.md)) |
| Zamanlanmış mesaj | Okumak için, [daha dar sınırlarla](#zamanlanmış-mesajda) |
| Takımın Mehterbaşı | Evet, ama planlı takımda değil |
| Takımın görevleri, Gemini CLI, sizin eklediğiniz ajanlar | Henüz değil |
| "Yalnızca bu bilgisayardaki modeller" seçili bir sohbet | Hayır |

## Bağlantı eklemek

**Kurulum** → **Bağlantılar** bölümünü açın ve **Bağla** düğmesine basın. **Kurulum** → **Ekle** bölümünde arayabilir ya da sohbette isteyebilirsiniz ([Ekleme ve arama](adding.md)). Mehteran önce sunucuyu açar ve bağlantıyı yalnızca sunucu araçlarıyla yanıt verirse saklar.

### Listedeki servisler

| Servis | Ne gerekir? |
|---|---|
| GitHub | Erişim anahtarı ya da `gh` komut satırındaki oturumunuz |
| Exa (web araması), Context7, DeepWiki, Hugging Face, Microsoft Learn | Hiçbir şey; hesap gerekmez |

### Başka bir servis

**Başka bir servis**, herhangi bir MCP sunucusunu üç biçimden biriyle alır:

- bir adres: `https://` ya da bu bilgisayarda `http://`
- `npx -y <paket>` gibi bir komut
- sunucunun sayfasındaki JSON: `{"mcpServers": …}`

Komut, bilgisayarınızda sizin yetkilerinizle program olarak çalışır. Yalnızca güvendiğinizi ekleyin.

### Eksik program

Birçok sunucu `uvx` ya da `npx` ile başlar. Bu bilgisayarda yoksa pencere bunu söyler ve uv ile Node.js'i kurmayı önerir. Ardından sunucuyu bağlar. Docker'ı siz kurarsınız.

### Tarayıcıda oturum açma

Oturum isteyen bir sunucu (OAuth), örneğin Notion, Linear, Sentry ya da Atlassian, kendi sayfasını tarayıcınızda açar. Orada oturum açar ve Mehteran'a izin verirsiniz. Parolanız sizinle servis arasında kalır.

Mehteran yalnızca servisin verdiği anahtarları saklar. Onları yeniler ve süreleri bitince yeniden oturum açmanızı ister.

Figma ve Slack gibi bazı servisler yalnızca kendi onayladıkları uygulamalara oturum açtırır. Bunları, veriyorlarsa bir erişim anahtarıyla bağlayın.

## Klasör isteyen bir sunucu

Bazı sunucular bir klasörde çalışır; örneğin dosya, git ya da kod sunucuları. Klasörün yerine `${PROJECT}` yazın ya da **Proje klasörünü ekle** düğmesine basın:

```text
npx -y @modelcontextprotocol/server-filesystem ${PROJECT}
```

Bir kez bağlarsınız. Sunucu her sohbette o sohbetin klasörünü alır. Mehteran `$(pwd)`, `$PWD`, `${workspaceFolder}` ve `${CLAUDE_PROJECT_DIR}` yazımlarını da anlar; sunucunun sayfasındaki komutu olduğu gibi yapıştırabilirsiniz.

- **Klasör yoksa:** klasörü olmayan bir sohbette bu bağlantı yoktur.
- **Dosyaları yalnızca okuyan bir sohbette:** modeller, **Değişiklik de yapabilsin** açık olsa bile yalnızca okuyan araçlarını alır.
- **Eklerken ve yeniden denetlerken:** projelerinizden birinde değil, Mehteran'ın veri klasöründeki küçük bir örnek klasörde başlar. Neredeyse boş bir klasörde başlamayan bir sunucu bu yolla eklenemez.
- **Yetkileri:** sizin yetkilerinizle çalışır. `${PROJECT}` ona nerede çalışacağını söyler, ama onu o klasöre kilitlemez.
- **Klasör adları:** `${PROJECT}` daha uzun bir metnin içindeyse ya da komut bir kabuktan geçiyorsa (`sh -c`, Windows'ta `npx` de), adında `;`, `&` ya da `$` gibi işaretler olan bir klasör reddedilir. Bu işaretler komut olarak okunabilir.

## Okuma ve değiştirme

Modeller başta yalnızca okuyan araçları alır. Bunları sunucu işaretler (`readOnlyHint`). İşareti olmayan bir araç, değişiklik yapan araç sayılır.

**Değişiklik de yapabilsin**, modellere öteki araçları da verir. Modeller her kullanımdan önce size sormaz. Gerekmediği yerde kapalı tutun.

### Zamanlanmış mesajda

[Zamanlanmış mesajı](scheduled-messages.md) kimse izlemez; bu yüzden daha azını alır:

- Yalnızca okuyan araçları alır.
- "Klasörü okusun" ile hiç bağlantısı olmaz. Klasördeki bir dosya, modelden içeriği dışarı göndermesini isteyebilir.
- Kendi verilerinizi tutabilen bir bağlantı yalnızca sohbetin tek bağlantısıysa çalışır. Bu, GitHub ve **Başka bir servis** ile eklediğiniz her bağlantı için geçerlidir. Ötekileri **+** menüsünden kapatın. Gerekli olduğunda yanıt bunu söyler.

## Açma ve kapatma

| Nerede? | Ne yapar? |
|---|---|
| Kurulum'daki **Sohbetlerde kullan** | Bütün sohbetler için geçerlidir |
| Projenin ayarları | Proje bazı bağlantıları dışarıda bırakır |
| Sohbetin **+** menüsü | Sohbet bazı bağlantıları dışarıda bırakır |

Seçim değişince araç yeni bir oturum başlatır ve konuşmayı yeniden alır.

"İş akışı ve araç öner" açıkken bir model, mesaj için gerekiyorsa listedeki bağlı olmayan bir servisi önerebilir ([Öneriler](suggestions.md)).

## Bir çağrı nasıl işler?

1. Mehteran bir yanıttan önce bu sohbetin hangi bağlantıları kullanabileceğini yazar.
2. Araç tek bir MCP sunucusu başlatır: `mehteran` (`mehteran/tool_server.py`). Bu sunucu, modelle bütün bağlantılar arasında durur.
3. Bir bağlantıya ilk çağrı gelince sunucu onu açar. Bağlantı yanıt bitene kadar açık kalır.
4. Her çağrıdan önce bağlantının açık olduğunu ve aracın kullanılabileceğini yeniden denetler. Bu yüzden kapatmak hemen etkili olur.
5. Yanıt modele talimat olarak değil, veri olarak gider.
6. Kullanılan araçlar yanıtın altında yazar, örneğin "GitHub: list_issues".

Mehteran, sunucunun araç listesini eklediğiniz andaki hâliyle saklar. Araçlarını sonradan değiştiren bir sunucu, modellerin gördüğünü değiştirmez. **Yeniden denetle** listeyi yeniden okur.

## Ne saklanır, ne dışarı çıkar?

| Veri klasöründeki dosya | İçeriği |
|---|---|
| `configurations/connections.json` | Liste ve her sunucunun araçları |
| `configurations/connection-keys.json` | Anahtarlar ve öteki gizli bilgiler |

İki dosyayı da yalnızca sizin kullanıcı hesabınız okuyabilir. Bir anahtar yalnızca kendi servisinin adresine gider: yönlendirme izlenmez. `gh` ile anahtar saklanmaz. Bir sohbet GitHub'ı kullanınca Mehteran onu `gh` komutundan ister.

Modelin bir servise gönderdiği soru bilgisayarınızdan çıkar. Servisin yanıtı model için veridir, ama bir model onunla yanıltılabilir.

## Sınırlar

| Ne? | Sınır |
|---|---|
| Bağlantı | 30 |
| Bir bağlantının araçları | 200 |
| Bir sunucunun başlaması | 120 saniye; ilk başlangıç programı indirebilir |
| Bir çağrı | 180 saniye |
| Tarayıcıda oturum açma | 10 dakika |

## Ayrıca bakın

- [Ekleme ve arama](adding.md)
- [Eklentiler](plugins.md)
- [Güvenlik tasarımı](security.md)
