# Sohbette komut çalıştırma: onay kartı ve "Sormadan çalıştır"

Tarih: 2026-12-30 · Durum: Kabul edildi, uygulandı (gerçek araçlarla denenmedi)

> **Değişiklik, 2026-12-30:** "Sormadan çalıştır" daraltıldı. Güvenlik incelemesi, riskli komut listesinin aşılabildiğini gösterdi
> (`cat ~/Library/App*/Mehteran/…` ve `python3 -c …` sormadan çalışıyordu). Artık yalnızca zararsız olduğu bilinen basit komutlar
> sorusuz çalışır (`known_safe()`): klasör içinde okuma ve `git status`, `diff`, `log`, `show`, `add`, `commit -m`. Diğer her
> komut karta düşer. Aşağıda "yine sorulan komutlar" listesine dayanan cümleler bu kipin eski hâlini anlatır; liste artık yalnızca
> önek kalıplarını sınırlar. Claude Code ile commit ve push gerçek çağrıyla denendi.

> **İkinci değişiklik, 2026-12-30:** Daraltılmış kip fazla soruyordu; kullanıcı Claude Code nasıl çalışıyorsa öyle çalışmasını istedi.
> "Otomatik" kipte Claude Code artık kendi otomatik kipinde başlar (`--permission-mode auto`). `command_guard.py` kesin kuralları
> uygular (veri klasörü, "hep izin ver" kalıpları, gözetimsiz tur) ve kalan komutlarda karar vermez; kararı Claude Code'un güvenlik
> denetimi verir. Claude Code'un soracağı yer (`PermissionRequest`), otomatik kipin açılamadığı oturum ve veri klasörüne varabilecek
> bir yol (`reaches_home()`) karta düşer. Gerçek çağrıda görüldü: `Read` yasağı tek başına yetmiyor, `cat data*/…/k*.json` yasaklı
> dosyayı okudu; `reaches_home()` ve `autoMode.hard_deny` bunun için var. Codex kendi korumalı alanını kullanır; Antigravity'de böyle
> bir denetim olmadığı için orada `known_safe()` geçerli kalır. Sürekli duran uyarı kaldırıldı, bir kez gösterilir. Komut çalıştıran
> bir projede kipi listeden seçmek projenin iznini de açar; komutları kapalı ya da salt okunur projede ayarlar açılır.

## Bağlam

Kullanıcı, ChatGPT Desktop ve Claude Desktop'ta yaptığı her şeyi Mehteran'da da yapabilmek istiyor. Bunun en büyük eksiği komut
çalıştırmaktı. "Bir klasörü düzenlesin" düzeyi Claude Code'un kabuğunu tamamen kapatıyordu (`EDIT_DENIED`). Codex ve Antigravity'nin
izin sorularını Mehteran kendisi reddediyordu (`acp.allowed`).

## Karar

1. **Yeni düzey: "Bir klasörde çalışsın".** Düzenleme düzeyinin bütün kuralları geçerlidir: klasör sınırı, geri alma, aynı anda tek
   düzenleyen tur. Ek olarak model komut çalıştırabilir. Kayıtta ayrı bir erişim düzeyi değildir: `access: "edit"` ile birlikte
   `commands: "ask" | "auto"` alanıdır. Bir proje sohbeti, projenin izin verdiğinden fazlasını alamaz.
2. **Her komut için onay kartı.** Kartta komut ve klasör görünür. Üç düğme vardır:
   - **İzin ver**: yalnızca bu komut çalışır.
   - **Bu projede hep izin ver** (proje dışında **Bu sohbette hep izin ver**): komutun kalıbı saklanır. Örnek: `npm test`.
   - **Reddet**: model komutun reddedildiğini öğrenir ve başka bir yol dener.
   Yanıt 10 dakika içinde gelmezse veya tur durdurulursa komut reddedilir.
3. **"Sormadan çalıştır" (`commands: "auto"`).** Masaüstü uygulamalarındaki otomatik kipe karşılık gelir. Proje başına (proje dışında
   sohbet başına) açılır. Açıkken yazı kutusunun altında bir uyarı durur. Geri alınamayan veya dışarıya veri gönderen komutlar
   (`sudo`, `git push`, `rm -r`/`rm -f`, `curl … | sh`, `chmod -R`, `chown` …) bu kipte de sorulur.
4. **Değişmeyen kurallar:**
   - Zamanlanmış ve gözetimsiz turlarda yalnızca daha önce "hep izin ver" denmiş komutlar çalışır. (Gözetimsiz turlar bugün düzenleme
     düzeyini zaten almıyor; kural ikinci bir sınırdır.)
   - Mehteran'ın veri klasörünü adıyla anan her komut reddedilir. Bağlantı anahtarları oradadır.
5. **Görünürlük.** Çalışan her komut, süresi ve çıktısının son satırları araç adımları listesinde görünür.

## Kalıp kuralı

"Hep izin ver", programın arkasında alt komut sözcükleri varsa ve komutta bayrak yoksa bir önek kalıbı saklar: `npm test` →
`npm test *`, `git status src` → `git status *`. Önek kalıbı aynı komuta ve fazladan sade sözcükler alan biçimine izin verir
(`npm test tests/unit`). Fazladan bir bayrağa (`-x`, `--x`; git'in `--outp` gibi kısalttığı biçimler dahil) ve kabuğun değiştirdiği
bir şeye (tırnak, ters bölü, `$`, `*`, `?`, `{}`, `[]`, `~`) izin vermez; bayraklı bir komut (`git status --short`) olduğu gibi saklanır.
Önek kalıbı ayrıca ikinci bir komut eklenmiş satıra (`;`, `&&`, `|`, `` ` ``, `$(`,
`>`, `<`, satır sonu) izin vermez. "Yine sorulan" bir komuta ve başka bir programı çalıştıran, dosya silen ya da başka yere
yazan bayraklara (`-c`, `-e`, `-exec`, `-delete`, `--output`, `-o`, `--upload-pack` …) de izin vermez. Gözetimsiz turda önek kalıbı
yalnızca öneğin kendisine izin verir. Başka her komut olduğu gibi saklanır ve yalnızca kendisine izin verir: yalnızca program ve
argümanlardan oluşan bir komut (`rm -rf build`) ve birden çok komut içeren bir satır. Kart, komutu çalışacağı gibi gösterir;
4.000 karakterden uzun bir komut reddedilir (kullanıcı onu kartta bütün olarak okuyamaz).

## Nasıl çalışır

- Karar tek yerde verilir: `mehteran/providers/command_guard.py` (yalnızca standart kütüphane).
- **Claude Code:** Kabuk araçları (`Bash`, `PowerShell`) reddedilmez ama izin kurallarına da girmez. `command_guard.py` bu araçlar
  için bir PreToolUse hook'u olarak çalışır. Komutu yalnızca hook'un "allow" kararı çalıştırır; hook çalışmazsa ya da karar
  vermezse soru doğar ve `--permission-prompts none` onu reddeder. Böylece her yol kapalı kalır. Ayrıca `onFailure: "block"`.
  `--permission-prompt-tool` seçilmedi: yalnızca bir soru doğacağı zaman çalışır, kullanıcının `Bash(git *)` gibi bir izin
  kuralı onu tümüyle atlatır; PreToolUse ise her izin kipinde ve alt ajanların çağrılarında da çalışır (Fable'a danışıldı,
  belgelere dayanarak).
- **Codex ve Antigravity (ACP):** "execute" türündeki izin soruları aynı kurallarla yanıtlanır; karar verilemeyen komut kullanıcıya
  sorulur. Codex komutları kendi sanal alanında soru sormadan çalıştırmaya devam eder; yalnızca sanal alanın dışına çıkan istekler karta gelir.
- **Soru ve yanıt:** Tur klasöründe `commands/<id>.ask` ve `commands/<id>.answer` dosyaları. Sayfa soruları `state` yanıtındaki
  `approvals` alanından alır, yanıtı `POST /api/chat/<id>/approve` ile gönderir.
- Yerel modeller (Ollama, OpenAI uyumlu sunucular) henüz komut çalıştırmaz.

## Sonuçlar ve riskler

- Onaylanan bir komut klasörün dışına yazabilir veya ağa çıkabilir. Masaüstü uygulamalarında da böyledir. Sorumluluk onay veren kullanıcıdadır.
- "Sormadan çalıştır" açıkken bu risk sorusuz geçerlidir. Bu yüzden kip proje başına açılır ve ekranda uyarı durur.
- Veri klasörü kuralı komut metnine bakar. Bir betiğin içinden veri klasörüne erişimi durduramaz.
- Soru, yanıt ve kural dosyaları tur klasöründedir; komutlar da kullanıcının yetkisiyle çalışır. İzin verilmiş bir komut bu dosyalara
  yazarak sonraki komutları onaylatabilir. Bu, onaylı bir komutun zaten yapabildiğinden fazlası değildir; ama "Sormadan çalıştır"
  kipindeki "yine sorulan komutlar" listesi bir güvenlik sınırı değil, bir hız kesicidir. Gerçek sınır için komutların bir sanal
  alanda çalışması gerekir (sonraki adım).
- Korumalı alan [0002](0002-command-sandbox.md) ile eklendi (macOS, varsayılan olarak açık); kalan boşluklar orada yazılı.
- Codex, kendi sanal alanının izin verdiği komutları kart göstermeden çalıştırır (ağ kapalı, yazma yalnızca klasörde).
- Claude Code belgelerine göre becerilerdeki kabuk satırları (`!` komutları) PreToolUse'dan geçmez; `PreSkillShellCommand` olayı
  (2.1.332 ve sonrası) geçer. Bu yol henüz denetlenmiyor: olayın girdi biçimi doğrulanmadı ve 2.1.316 bu olayı tanımayabilir.
- Sayfa, API anahtarını `index.html` içinde verir; bu bilgisayarda çalışan bir komut onu okuyup onay uç noktasını çağırabilir.
  Dosya kanalını korumak bu yüzden tek başına bir sınır olmaz.

## Sonraki adım: korumalı alan (öneri, onay bekliyor)

Fable'ın önerisi: Claude Code'un kendi korumalı alanını aynı `--settings` ile açmak (`sandbox.enabled`, `allowUnsandboxedCommands:
false`, `failIfUnavailable: true`, ağ için boş alan adı listesi, veri klasörü için `filesystem.denyRead`). macOS'ta ek kurulum
gerekmez; Linux'ta bubblewrap ve socat gerekir; Windows yerelde desteklenmez (WSL2). "Sormadan çalıştır" yalnızca korumalı alan
açıkken sunulur. Önce tek bir gerçek `claude -p` çağrısıyla denenmeli: klasör içine yazma çalışmalı; klasör dışına yazma, `curl` ve
veri klasörünü okuma başarısız olmalı. Belgelere göre bu korumalı alan da "bir güvenlik sınırı değildir"; ama metin denetiminden çok güçlüdür.
- Claude Code hook komutu POSIX kabuğu için tırnaklanır; Windows'ta denenmedi.
- Gerçek Claude Code, Codex ve Antigravity çağrılarıyla henüz denenmedi. İlk deneme: hook'un "allow" kararıyla komutun çalıştığını,
  "deny" ile çalışmadığını ve hook hata verince komutun durduğunu görmek.
