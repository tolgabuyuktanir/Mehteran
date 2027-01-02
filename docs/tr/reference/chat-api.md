# Sohbet yolları

Mehteran'ın sayfası sohbetler, projeler, bellek ve araç kutusu için bu HTTP yollarını kullanır. Geliştirme için burada listelenir. Herkese açık bir arayüz değildir: her sürümde değişebilir.

**Mimarideki yeri:** giriş yollarından biri ([parçalar](architecture.md#parçalar)). **Kod:** `mehteran/chat_routes.py`, `mehteran/web.py`; tarayıcıda `mehteran/ui/chat.js`, `projects.js`, `folders.js`.

## Her yol için geçerli olanlar

- Sunucu yalnızca `127.0.0.1` adresini dinler. İsteğin `Host` değeri, kapı numarasıyla birlikte bu adres ya da `localhost` olmalıdır.
- Her istek, oturum anahtarını `X-Token` başlığında taşır. Sayfa anahtarı yüklenirken alır; sunucu her başladığında yeni bir anahtar üretir.
- Gövde, en çok 2 MB'lık tek bir JSON nesnesidir. Yanıt da JSON'dur.
- `X-Lang` iletilerin dilini seçer.
- `<id>`, daha önceki bir yanıtın verdiği kimliktir. Bir alanın arkasındaki `?`, alanın verilmeyebileceğini gösterir.

Bir hata `{"error": "…", "problems": […]}` biçimindedir ve şu kodlardan birini taşır:

| Kod | Anlamı |
|---|---|
| 400 | İstek yanlış ya da reddedildi. Nedenini `error` söyler |
| 401 | Bir bağlantının sunucusu [oturum açılmasını](#bir-serviste-oturum-açma) istiyor |
| 403 | Oturum anahtarı ya da `Host` yanlış |
| 404 | Böyle bir yol, sohbet, proje ya da kayıt yok |
| 409 | Bir yanıt yazılıyor ya da sayfanın gördüğünden beri bir şey değişti |
| 413 | Gövde ya da dosya çok büyük |
| 423 | Klasördeki dosyaları başka bir sohbet değiştiriyor ve kopya çıkarılamıyor |
| 424 | Bir bağlantının sunucusunu başlatan program eksik; Mehteran onu kurabilir |

## Sohbetler

| Yol | Gövde | Ne yapar? |
|---|---|---|
| `GET /api/chat` | | Liste; her modelin neler yapabildiği ve açık olan bağlantılar ile beceriler |
| `POST /api/chat` | [alanlar](#sohbetin-alanları) | Sohbet oluşturur |
| `GET /api/chat/<id>` | | `{conversation, messages, running}` |
| `PUT /api/chat/<id>` | [alanlar](#sohbetin-alanları) | Değiştirir |
| `DELETE /api/chat/<id>` | | Dosyaları ve zamanlanmış mesajlarıyla birlikte siler |
| `POST /api/chat/search` | `{q}` | `{found: [{id, snippet}]}`: bütün sözcükleri içeren sohbetler |
| `POST /api/chat/<id>/open` | `{path?, line?, editor?}` | Klasörü ya da bir dosyayı VS Code'da, `editor: false` ile dosya yöneticisinde gösterir |

### Sohbetin alanları

| Alan | Değeri |
|---|---|
| `title` | Metin |
| `model`, `project` | Yalnızca oluşturulurken |
| `access` | `chat`, `read` ya da `edit` |
| `folder` | Tam yol. Projede, projenin klasörüdür |
| `privacy` | `""` ya da "Yalnızca bu bilgisayardaki modeller" için `local` |
| `commands` | `""`, `plan`, `manual`, `ask` ("Düzenlemeleri kabul et") ya da `auto` |
| `allowed_commands` | Her zaman izin verilen komut kalıpları |
| `sandbox` | `true` ya da `false` |
| `tools_off` | Dışarıda bıraktığı bağlantıların kimlikleri |

## Mesajlar ve yanıtlar

| Yol | Gövde | Ne yapar? |
|---|---|---|
| `PUT /api/uploads?file=<ad>` | Dosyanın baytları | `{upload, name, size}`. `upload`, `files` için kimliktir |
| `POST /api/chat/<id>/messages` | [bir mesaj](#bir-mesaj) | Gönderir. `{id}`. Yanıt yazılırken 409 |
| `POST /api/chat/<id>/state` | `{offset, after}` | [Yazılan yanıtın](#yazılan-yanıt) sonraki parçası |
| `POST /api/chat/<id>/cancel` | | Yanıtı durdurur |
| `POST /api/chat/<id>/steer` | `{token, text}` | Claude Code'un yazmakta olduğu yanıta düz metin ekler. `token` geçerliliğini yitirdiyse 409 |
| `POST /api/chat/<id>/approve` | `{id, choice}` | Bekleyen bir komuta ya da dosya değişikliğine yanıt verir. `choice`: `once`, `always` ya da `deny` |
| `POST /api/chat/<id>/retry` | `{model, text?, last?}` | Son mesajı yeniden yanıtlar |
| `POST /api/chat/<id>/team` | `{action}` | [Planlı takıma](#planlı-takım) ne yapacağını söyler |
| `GET /api/chat/<id>/files/<mesaj id>/<ad>` | | Bir mesajın ya da yanıtın dosyası |

Yeniden denemede `text`, kullanıcının son mesajının yerine geçer. `last`, sayfanın gösterdiği son mesajın kimliğidir. Şimdi son mesaj başkaysa istek reddedilir.

### Bir mesaj

```json
{
  "text": "Giriş testi neden başarısız?",
  "model": "claude/opus",
  "files": [],
  "skills": ["bug-fix"],
  "ask": false,
  "team": false,
  "suggest": true,
  "guide": false,
  "compact": false
}
```

Yalnızca `text` ya da `files` bulunmak zorundadır.

| Alan | Anlamı |
|---|---|
| `text` | En çok 200.000 karakter |
| `model` | Verilmezse sohbetin modeli |
| `files` | En çok 10 yükleme kimliği |
| `skills` | En çok 3 ad |
| `ask: true` | Model takımı yönetir ve öteki modellere görev verebilir |
| `team: true` | İlk yanıt bir plandır. `ask` ile birlikte kullanılamaz |
| `suggest: true` | Model [öneri](suggestions.md) yapabilir |
| `guide: true` | Mesaj Mehteran hakkında bir sorudur |
| `compact: true` | Yanıt bir özettir ve bundan sonra önceki mesajların yerine geçer |

### Yazılan yanıt

`POST /api/chat/<id>/state` iki değer alır: `offset`, yanıtın sayfada bulunan bayt sayısı; `after`, sayfada bulunan son mesajın kimliği.

| Yanıttaki alan | Anlamı |
|---|---|
| `running` | Yazılan bir yanıt yoksa `false` |
| `text`, `offset` | Sonraki parça ve sonraki sorunun `offset` değeri |
| `messages` | `after` mesajından sonrakiler. `running` `false` olduğu anda biten yanıt da buradadır |
| `model`, `started` | Kimin, ne zamandan beri yazdığı |
| `activity`, `steps` | Şimdiye kadar kullanılan araçlar ve son adımlar |
| `phase` | Klasörün durumu saklanırken `checkpoint`; planlı takımda `plan`, `tasks` ya da `answer`; yoksa boş |
| `team` | Plandaki görevler, durumları ve Mehterbaşı'nın modeli seçme nedeni (`reason`) |
| `asks` | Yöneten bir modelin verdiği görevler |
| `approvals` | Yanıt bekleyenler. Her birinde `id`, `kind`, `command`, `cwd`, `tool`, `pattern`, `preview` ve `created` vardır |
| `live_input` | `steer` için `token`. Yanıt başka mesaj alamıyorsa boştur |
| `hooks`, `handovers`, `apart` | [Biten yanıttaki](#yanıtın-alanları) gibi |

### Yanıtın alanları

| Alan | Anlamı |
|---|---|
| `status` | `ok`, `failed` ya da `stopped`; nedenini `error`, kullanım sınırının ne zaman biteceğini `until` söyler |
| `files` | Yanıtın ürettiği dosyalar |
| `tools`, `hooks` | Kullandığı araçlar ve çalışan [kancalar](hooks.md) |
| `offers` | Altındaki kartların önerdikleri |
| `asks`, `team` | Öteki modellerin görevleri ve sonuçları |
| `changes` | Değişen dosyalar ve geri alınıp alınamayacakları |
| `blocked` | Korumalı alan bir komutu durdurmuş olabilirse `true` |
| `live_unconfirmed` | Claude Code'un işlediğini doğrulamadığı `steer` mesajları |
| `apart` | Klasördeki dosyaları başka bir sohbet değiştirdiği için kopyada çalıştıysa `true` ([nedeni](parallel-work.md#aynı-klasörde-ikinci-sohbet)) |
| `left` | `[{path, diff}]`: klasöre eklenmeyen değişiklikler. Yanıtın bu dosyalardaki kendi sürümü `files` içindedir |
| `others` | Öteki sohbetler hakkında modele söylenen; yoksa `null` |
| `handovers` | Kullanım sınırında model değişiklikleri ([Devir](handover.md)) |
| `unsure` | Açık kaldığı için kimsenin devralamadığı adım |

`asks` öğelerinde ve `team` görevlerinde de `handovers` ve `unsure` bulunabilir.

`others` şu biçimdedir ([sohbetler birbirinden ne öğrenir?](parallel-work.md#sohbetler-birbirinden-ne-öğrenir)):

```json
{"files": [{"path": "src/app.py", "kind": "changed"}], "total": 1, "private": false}
```

`kind`; `added`, `changed` ya da `deleted` olur. `files` en çok 200 dosya içerir; `total`, adı verilmeyenleri de sayar. `private: true`, bu adların bilgisayarınızın dışındaki bir modele verilemeyeceği anlamına gelir.

### Planlı takım

| `action` | Ne yapar? |
|---|---|
| `start` | Bekleyen planı çalıştırır |
| `dismiss` | Planı bırakır |
| `now` | Süren görevleri bitirir. Mehterbaşı eldeki sonuçlarla yanıtlar |
| `answer` | Mehterbaşı, durdurulan ya da başarısız olan bir takımın sonuçlarıyla yeniden yanıtlar |

## Dosya değişiklikleri

| Yol | Gövde | Ne yapar? |
|---|---|---|
| `POST /api/chat/<id>/undo` | `{message, redo?}` | Geri almanın ne yapacağını söyler: `{files, messages, others, mark}` |
| Aynı yol | `{message, redo?, mark}` | Geri alır: `{failed}`. Klasör bu arada değiştiyse 409 |
| `POST /api/chat/<id>/diff` | `{message, path}` | `{lines}`: tek bir dosyanın değişikliği; gösterilemiyorsa `null` |

`message`, kullanıcının mesajının kimliğidir.

## Projeler ve klasörler

| Yol | Gövde | Ne yapar? |
|---|---|---|
| `GET /api/projects` | | `{root, vscode, projects}` |
| `POST /api/projects` | `{name, folder}` ya da `{name, root, directory}` ve `purpose?, docs?, access?, privacy?, model?` | Var olan ya da yeni bir klasörde proje oluşturur |
| `PUT /api/projects/<id>` | aşağıya bakın | Değiştirir |
| `DELETE /api/projects/<id>` | | Listeden çıkarır. Klasörü ve sohbetleri kalır |
| `POST /api/projects/<id>/open` | `{path?, line?, editor?}` | Sohbetteki gibi |
| `POST /api/folders` | `{path?}` | İçindeki klasörler, `parent` ve `places` ile. En yakın üst klasör verildiyse `missing` |
| `POST /api/folders/new` | `{path, name}` | Klasör oluşturur |

`PUT` şunları alır: `name`, `access`, `privacy`, `model`, `tools_off`, `commands`, `allowed_commands`, `sandbox`, `shared_chats`, `search_documents` ve `code_map`.

## Bellek

| Yol | Gövde | Ne yapar? |
|---|---|---|
| `GET /api/memory` | | `{facts, auto, auto_local}` |
| `POST /api/memory` | `{text}` | Bir bilgi kaydeder |
| `PUT /api/memory` | `{auto?, auto_local?}` | Modellerin bilgi kaydedip kaydedemeyeceğini belirler |
| `PUT /api/memory/<id>` | `{text?, enabled?}` | Bir bilgiyi değiştirir |
| `DELETE /api/memory/<id>` | | Bir bilgiyi siler |

## Zamanlanmış mesajlar ve devir

| Yol | Gövde | Ne yapar? |
|---|---|---|
| `GET /api/schedules` | | Mesajların ve iş akışlarının zamanlamaları |
| `POST /api/schedules` | `{kind: "prompt", prompt, model, rule, name?, conversation?}` | Bir mesajı zamanlar |
| `PUT /api/schedules/<id>` | `{enabled?, rule?, name?, prompt?, model?}` | Değiştirir |
| `DELETE /api/schedules/<id>` | | Siler |
| `POST /api/schedules/<id>/run` | | Şimdi gönderir |
| `GET /api/providers` | | Yapay zekâ araçları ve modellerin sırası. `handover`, [devir](handover.md) ayarıdır |
| `PUT /api/providers` | `{handover: true}` | Ayarı değiştirir; `configurations/providers.toml` dosyasında durur |

`conversation` yoksa yeni bir sohbet oluşturulur. Bu sohbet `access?`, `folder?`, `privacy?` ve `project?` alır. Bir `rule` şunlardan biridir:

```json
{"days": [0, 4], "time": "09:00"}
{"every_hours": 6}
{"at": "2027-03-01T09:00"}
```

0 numaralı gün pazartesidir. Saatler yereldir.

## Araç kutusu

### Ekleme

| Yol | Gövde | Ne yapar? |
|---|---|---|
| `POST /api/addon-list` | `{kind?, group?, words?, at?}` | [Listenin](adding.md) bir sayfası: `{items, number, pages, next, problem}` |
| `POST /api/addon-card` | `{id}`, `{source}` ya da `{what, id}` | Bir kartın metinleri; `what` ile, kullanıcıda olan bir şey |
| `POST /api/addon-look` | `{id}`, `{source}` ya da `{command}` | Kartın açtığı şey |

`next`, sonraki sayfanın `at` değeridir. Sayı bilinmiyorsa `pages` 0'dır.

### Bağlantılar

| Yol | Gövde | Ne yapar? |
|---|---|---|
| `GET /api/connections` | | `{connections, catalogue}` |
| `POST /api/connections` | `{catalogue, key?}`, `{catalogue, gh: true}` ya da `{server, name?, key?}` | Sunucuyu açar ve yanıt verirse saklar |
| `PUT /api/connections/<id>` | `{enabled?, writes?}` | Açar, kapatır ya da değişiklik yapmasına izin verir |
| `POST /api/connections/<id>/check` | | Araçlarını yeniden okur |
| `DELETE /api/connections/<id>` | | Anahtarıyla birlikte kaldırır |

### Bir serviste oturum açma

| Yol | Gövde | Ne yapar? |
|---|---|---|
| `POST /api/signin` | `{server, name?}`, `{connection}` ya da `{plugin, server, values}` | `{id, url}`: kullanıcının oturum açtığı sayfa |
| `GET /api/signin/<id>` | | `{state}`: `waiting`, `result` ile `done` ya da `error` ile `failed` |
| `DELETE /api/signin/<id>` | | Bitirir |

### Beceriler

| Yol | Gövde | Ne yapar? |
|---|---|---|
| `GET /api/skills` | | Beceriler ve eklenebilecek yerler |
| `POST /api/skills` | `{name, description, text}` | Bir beceri yazar |
| `GET /api/skills/<ad>` | | Talimatlarıyla tek bir beceri |
| `PUT /api/skills/<ad>` | `{enabled?, always?}` ya da `{description, text}` | Açar, kapatır ya da kullanıcının yazdığı bir beceriyi değiştirir |
| `DELETE /api/skills/<ad>` | | Kaldırır |
| `POST /api/skill-find` | `{source}` | Bir depoyu ya da klasörü okur: `{token, skills, …}`. Henüz hiçbir şey saklanmaz |
| `POST /api/skill-file` | `{skill, file, token?}` | Bir becerinin tek bir dosyası |
| `POST /api/skill-add` | `{token, names}` | Seçilen becerileri saklar |

### Eklentiler

| Yol | Gövde | Ne yapar? |
|---|---|---|
| `GET /api/plugins` | | Eklentiler ve dizinler |
| `POST /api/plugin-find` | `{source}` | Bir eklentiyi ya da eklenti dizinini okur |
| `POST /api/plugin-pick` | `{token, index}` | Dizindeki bir eklentiyi okur |
| `POST /api/plugin-file` | `{file, token, skill?}` ya da `{file, plugin}` | Bir eklentinin tek bir dosyası |
| `POST /api/plugin-add` | `{token, skills}` | Seçilen becerilerle kurar |
| `POST /api/plugins/<id>/connect` | `{server, values?, key?}` | Sunucularından birini bağlar |
| `DELETE /api/plugins/<id>` | | Kaldırır |

### Kancalar

| Yol | Gövde | Ne yapar? |
|---|---|---|
| `GET /api/hooks` | | Kancalar, projeler ve hazır kancalar |
| `POST /api/hooks` | `{name, when, command, files?, feedback?, project?}` | Kapalı bir kanca oluşturur. `when`: `start`, `changed` ya da `end` |
| `PUT /api/hooks/<id>` | `{allow: mark}` | `mark`, kancanın şimdiki hâlininkiyse kancayı açar |
| Aynı yol | `{allow: ""}` ya da yeni alanlar | Kapatır ya da değiştirir |
| `DELETE /api/hooks/<id>` | | Kullanıcının bir kancasını kaldırır |

## Ayrıca bakın

- [Sohbetler](chat.md)
- [Projeler](projects.md)
- [Güvenlik tasarımı](security.md)
