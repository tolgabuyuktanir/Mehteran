# Sohbet komutları için korumalı alan

Tarih: 2026-12-31 · Durum: Kabul edildi, uygulandı (gerçek Claude Code ile denendi; Codex ve Antigravity ile denenmedi)

## Bağlam

[0001](0001-shell-access-in-chat.md) ile "Bir klasörde çalışsın" düzeyindeki bir sohbet komut çalıştırabiliyor. Onay kartı ve
`command_guard.py` komutun metnine bakar; bir betiğin içinde ne yapıldığını göremez. Onaylanan bir komut klasörün dışına yazabilir,
ağa çıkabilir ve Mehteran'ın veri klasörünü (anahtarlar orada) okuyabilir. 0001 bu yüzden listeyi bir güvenlik sınırı değil, bir hız
kesici sayıyor ve gerçek sınır için komutların bir korumalı alanda çalışmasını sonraki adım olarak bırakıyordu.

Kullanıcının kararı: macOS'ta komutlar ağa çıkamaz, yalnızca proje ya da sohbet klasörüne (ve aracın gerçekten gerek duyduğu geçici
klasöre) yazabilir, Mehteran'ın veri klasörünü (`chat["home"]`) okuyamaz.

## Karar

1. **Yeni ayar: `sandbox` (açık/kapalı).** Proje başına, proje dışında sohbet başına saklanır; `commands` alanı gibi. Alan yoksa
   (eski kayıt) açıktır. Bir proje sohbeti, projesi açıkken korumalı alanı kapatamaz; kendisi seçmediyse projeninkini izler;
   projesi kapalıyken onu açabilir (`projects.sandbox_limit`). Sayfa, kullanıcının değiştiremediği anahtarı göndermez.
2. **Yalnızca macOS.** `projects.SANDBOXED` yalnızca macOS'ta doğrudur. Başka sistemlerde anahtar kapalı ve devre dışıdır; altındaki
   cümle korumalı alanın şimdilik yalnızca macOS'ta olduğunu söyler.
3. **Onay değişmez.** Korumalı alan, izin verilen bir komutun neler yapabileceğini sınırlar; hangi komutun çalışacağına yine kart,
   "hep izin ver" kalıpları ve Claude Code'un otomatik kip denetimi karar verir.
4. **Kapatmak gerekebilir.** Ağ gereken komutlar (`npm install` gibi) için kullanıcı anahtarı kapatır. Arayüzdeki cümle bunu söyler.
   Korumalı alan bir komutu durdurduğunda yanıtın altındaki kart da bunu söyler ve kapatma düğmesini verir (`chat.js`,
   `chatSandboxCard`). İşaretler: Claude Code'un çıktıya eklediği `<sandbox_violations>` içindeki `deny network-outbound`; işaretsiz
   durumda (ssh) başarısız komutun "adres bulunamadı" hatası (`toolstream.off_network`); Codex'in ya da kullanıcının ajanının reddedilen
   isteği (`acp.turn`, `"blocked"`). Kart yalnızca anahtarı izleyen araçlarda çıkar (`Adapter.chat_sandbox`).
5. **Her araç kendi korumalı alanını kullanır.** Mehteran aracın sürecini `sandbox-exec` ile sarmaz: araç modelle konuşmak için ağa,
   bağlantılar için Mehteran'ın MCP sunucusu veri klasörüne gerek duyar; Codex ve Claude Code komutlarını zaten `sandbox-exec` ile
   çalıştırır ve iç içe bir korumalı alan denenmedi.

## Nasıl çalışır

- Ayar `chat.py` içinde çözülür (`in_project`); tur, komut çalıştıran bir sohbette aracın `chat` nesnesine
  `sandbox = ayar ve projects.SANDBOXED` değerini koyar.
- **Claude Code:** Mehteran'ın verdiği `--settings` (`guard_settings`) bir `sandbox` nesnesi alır (`claude.sandbox_settings`):
  - `enabled: true`, `failIfUnavailable: true`: korumalı alan başlamazsa komut korumasız çalışmaz.
  - `allowUnsandboxedCommands: false`: model komutu korumalı alanın dışında yeniden denemeyi isteyemez.
  - `network.allowedDomains: []`, `network.strictAllowlist: true`: listede olmayan bir sunucu sorulmaz, reddedilir.
  - `filesystem.denyRead`: veri klasörünün gerçek yolu (macOS `/private/var` gibi yolları çözer) ve verilen yolu.
  - Yazma: Claude Code'un varsayılanı, yani çalışma klasörü, `--add-dir` klasörleri ve kullanıcının geçici klasörü. Sohbet klasörü hem
    çalışma klasörü hem `--add-dir`.
  - `autoAllowBashIfSandboxed: false`: korumalı alan onayı atlatmaz; `command_guard.py` ve otomatik kip denetimi karar vermeye devam eder.
  Anahtarlar Claude Code'un ayar belgelerinden alındı (`strictAllowlist` 2.1.219 ve sonrası); kurulu `claude` ile karşılaştırılamadı.
- **Codex:** Kendi korumalı alanı zaten açık: `workspace-write`, `network_access: false`, `writable_roots: []`,
  `exclude_slash_tmp: true` (`$TMPDIR` açık kalır, kabuk ona gerek duyar). Codex yalnızca korumalı alanın dışına çıkmak için sorar.
  Korumalı alan açıkken bu "execute" soruları kart gösterilmeden reddedilir (`acp.turn`, `Adapter.acp`'nin `"sandboxed"` değeri);
  kapalıyken kart, eskisi gibi, karar verir.
- **Antigravity:** `agy acp --sandbox` zaten her zaman verilir. Belgelerine göre macOS'ta `sandbox-exec` kullanır: komutlar ağa
  çıkamaz, çalışma alanına, geçici klasörlere ve derleme önbelleklerine yazabilir. Komutları yine Mehteran'a sorulur (`known_safe()`
  ve kart). Korumalı alanda başarısız olan komutu araç `BypassSandbox: true` ile, yani dışarıda çalışmak üzere yeniden ister. Korumalı alan
  açıkken bu istek kart gösterilmeden reddedilir (`acp.turn`, `Adapter.acp`'nin `"bypass"` değeri); kapalıyken kart karar verir.

## Sonuçlar ve riskler

- 31 Aralık 2026'da gerçek Claude Code (2.1.316, macOS) ile denendi. Onaylı bir betik klasörün içine yazdı; ev klasöründeki başka bir klasöre
  yazması, `curl` ve veri klasörünü okuması engellendi. Korumalı alan kapalıyken ağ ve veri klasörü aynı betiğe açıktı. Codex denenmedi.
- Aynı gün gerçek Antigravity CLI (1.6.6, macOS) ile denendi ve bir açık bulundu: `BypassSandbox` isteği sıradan bir komut gibi soruluyordu. Kart
  dışarıda çalışacağını söylemiyordu; "hep izin ver" denen bir komut ise sorulmadan dışarıda çalışabilirdi. Düzeltildi ve gerçek araçla yeniden
  denendi. Korumalı alandaki komut ağa çıkamadı ve ev klasöründeki sohbet klasörünü okuyamadı; sistemin geçici klasörüne yazabildi.
  Sonuç: Antigravity'nin komutları ev klasöründeki projelerde yalnızca korumalı alan kapalıyken işe yarar.
- `git push` ve `npm install` ağ ister, bu yüzden korumalı alan açıkken çalışmaz.
- **Codex veri klasörünü okuyabilir.** Codex'in korumalı alanı okumayı sınırlamaz. Belgelerde bir yolu okunmaz yapan tek yol izin
  profilleridir (`[permissions.<ad>.filesystem]` içinde `"deny"`, Beta). Bunlar `sandbox_mode` / `sandbox_workspace_write` ile birlikte
  kullanılamaz ve codex-acp kipi ayarlar; denenmedi. Üç kuraldan biri Codex için eksik.
- **Antigravity veri klasöründe çalışır.** Çalışma alanı sohbetin veri klasöründeki kendi klasörüdür (`apart`); korumalı alanı onu
  ve geçici klasörleri yazılabilir bırakır. Veri klasörünü gizlemez.
- Claude Code'un kullanıcı ayarları (`--setting-sources user`) da yüklenir ve listeleri eklenir: kullanıcının izin verdiği bir sunucu
  ya da `excludedCommands` girdisi korumalı alanı genişletir.
- Claude Code belgelerine göre korumalı alan "bir güvenlik sınırı değildir"; yine de metin denetiminden çok güçlüdür.
- Kanca betikleri (`command_guard.py`, `folder_guard.py`) korumalı alanın dışında çalışır ve tur klasörüne yazar. Ayarlara göre
  korumalı alandaki bir komut tur klasörüne yazamaz; 0001'deki "onaylı bir komut soru dosyalarına yazarak sonraki komutları
  onaylatabilir" riski Claude Code için böylece kapanmalı (denenmedi).
- Linux (bubblewrap) ve Windows için bir şey yapılmadı.
