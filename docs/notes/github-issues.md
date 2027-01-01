# Mehteran Development

[Product roadmap / Ürün yol haritası](master-roadmap.md) · [Open issues / Açık işler](https://github.com/tolgabuyuktanir/Mehteran/issues)

**Drafts only.** The numbers below identify local drafts. Check for duplicates before publishing.
Keep items 01 and 02 out of the public queue. Follow the [security policy](../../SECURITY.md) for security findings.

**Yerel taslaklar.** Aşağıdaki numaralar taslaklara aittir. Yayımlamadan önce aynı iş için açık bir kayıt olup olmadığını kontrol edin.
01 ve 02’yi herkese açık listeye eklemeyin. Güvenlik bulgularında [güvenlik politikasını](../../SECURITY.md) izleyin.

## Milestones / Kilometre taşları

| Milestone | Priority / Öncelik | Drafts / Taslaklar |
| --- | --- | --- |
| Phase 0 — Privacy & Permissions | P0 | 01–08 |
| Phase 1 — Reliable Orchestration | P0 | 09–16 |
| Phase 2 — Chat to Workflow | P0 | 17–21 |
| Phase 3 — Control Center & Analytics | P1 | — |
| Phase 4 — Local RAG & Memory | P1 | — |

## Project views / Pano görünümleri

- **Kanban** · Backlog → Ready → In Progress → Review → Testing → Done
- **Roadmap** · Milestones and dependencies / Kilometre taşları ve bağımlılıklar
- **Table** · Priority, assignee, labels, status / Öncelik, sorumlu, etiketler, durum

## Labels / Etiketler

| Group / Grup | Labels / Etiketler |
| --- | --- |
| Priority / Öncelik | `P0`, `P1`, `P2`, `P3` |
| Type / Tür | `bug`, `enhancement`, `research`, `testing`, `documentation` |
| Architecture / Mimari | `orchestration`, `harness`, `agents`, `workflows` |
| Data / Veri | `memory`, `rag`, `benchmarks`, `analytics` |
| Interface / Arayüz | `dashboard`, `ui`, `ux` |
| Contributions / Katkı | `good first issue`, `help wanted` |

## Private review / Özel inceleme

### 01 · Review memory scope boundaries / Bellek kapsamlarını gözden geçir

**Private / Özel** · **Dependencies / Bağımlılıklar** —

Check the scope of personal and project memory before assembling context.

- [ ] Each request receives only the information its scope permits.
- **Test** — Use two synthetic projects and repeat with personal memory disabled.

Bağlamı hazırlamadan önce kişisel bellek ve proje belleği kapsamlarını denetle.

- [ ] Her istek yalnızca kapsamının izin verdiği bilgileri alır.
- **Test** — İki yapay projeyle dene ve kişisel belleği kapatarak tekrarla.

### 02 · Review privacy across workflow steps / Adımlar arasında çıktı gizliliğini gözden geçir

**Private / Özel** · **Dependencies / Bağımlılıklar** —

Check how privacy follows a generated file into the next step.

- [ ] Local-only outputs retain their restrictions across handoffs.
- **Test** — Use synthetic output and mock destinations to check permitted and refused transfers.

Üretilen dosyanın gizlilik kuralının sonraki adıma nasıl taşındığını incele.

- [ ] Yalnızca yerel çıktılar görev devrinde aynı sınırlara tabi kalır.
- **Test** — Yapay bir çıktı ve sahte hedeflerle izin verilen ve reddedilen aktarımları sına.

## Phase 0 — Privacy & Permissions

### 03 · Match input types to model capabilities / Girdi türlerini model yetenekleriyle eşleştir

`P0` · `enhancement` `harness` · **Dependencies / Bağımlılıklar** —

Check the model card’s `reads` field when assigning a file.

- [ ] Unsupported models are excluded before a call. A named model gets a clear explanation if it cannot read the input.
- **Test** — Try the same image with a text-only model and an image reader, including a fallback.

Dosya içeren bir görev atarken model kartındaki `reads` alanını denetle.

- [ ] Desteklemeyen modeller çağrıdan önce elenir. Adıyla seçilen model girdiyi okuyamıyorsa kullanıcı nedenini görür.
- **Test** — Aynı görseli yalnızca metin okuyan ve görsel okuyabilen modellerle dene. Yedek seçimini de sına.

### 04 · Test command approval and sandboxing with Codex / Codex ile komut onayını ve korumalı alanı dene

`P0` · `testing` `harness` · **Dependencies / Bağımlılıklar** —

Run a real Codex session on macOS in a disposable project.

- [ ] Approval and sandbox outcomes are recorded separately with the OS and CLI versions.
- **Test** — Compare an allowed local command, a denied request and a sandbox restriction. Report security findings privately.

macOS’ta geçici bir projede gerçek bir Codex oturumu çalıştır.

- [ ] Onay ve korumalı alan sonuçları işletim sistemi ve CLI sürümleriyle ayrı kaydedilir.
- **Test** — İzinli yerel komutu, reddedilen isteği ve korumalı alan kısıtını karşılaştır. Güvenlik bulgularını özel olarak bildir.

### 05 · Test image generation with local ComfyUI / Yerel ComfyUI ile görsel üretimini dene

`P0` · `testing` `harness` · **Dependencies / Bağımlılıklar** —

Use one installed ComfyUI model from chat and a workflow.

- [ ] Both paths produce an image. An unavailable server gives an actionable message.
- **Test** — Run the same sample twice, then stop the server and check that ordinary chat still works.

Kurulu bir ComfyUI modelini hem sohbetten hem iş akışından kullan.

- [ ] İki yolda da görsel oluşur. Sunucuya ulaşılamazsa kullanıcı ne yapabileceğini görür.
- **Test** — Aynı örneği iki yolda çalıştır. Sunucuyu durdurup normal sohbetin sürdüğünü doğrula.

### 06 · Test a third-party ACP agent / Harici bir ACP ajanını dene

`P0` · `testing` `agents` · **Dependencies / Bağımlılıklar** —

Register a real ACP agent that Mehteran does not ship with.

- [ ] The agent answers in chat and offers only the access levels demonstrated in setup.
- **Test** — Record the agent version, supported modes and results of a read-only task and a cancelled task.

Mehteran ile birlikte gelmeyen gerçek bir ACP ajanı ekle.

- [ ] Ajan sohbette yanıt verir ve yalnızca kurulumda doğrulanan erişim düzeylerini sunar.
- **Test** — Ajan sürümünü, desteklenen kipleri, salt okunur görevin ve iptal edilen görevin sonuçlarını kaydet.

### 07 · Check the edit queue across two chats / İki sohbetin düzenleme sırasını doğrula

`P0` · `testing` `orchestration` · **Dependencies / Bağımlılıklar** —

Open two chats that edit the same project folder.

- [ ] The second edit waits. Completion or cancellation releases the folder exactly once.
- **Test** — Use two real chats and repeat after cancelling the first edit. Check both files and the queue.

Aynı proje klasörünü düzenleyen iki sohbet aç.

- [ ] İkinci düzenleme bekler. İlk iş bittiğinde veya iptal edildiğinde sıra yalnızca bir kez ilerler.
- **Test** — İki gerçek sohbet kullan. İlk düzenlemeyi iptal ederek tekrarla. Dosyaları ve sırayı kontrol et.

### 08 · Explain denied Antigravity commands in team tasks / Takım görevinde reddedilen Antigravity komutunu açıkla

`P0` · `bug` `agents` · **Dependencies / Bağımlılıklar** —

Handle a denied command in a team task without a working folder.

- [ ] The lead receives a reason or a usable answer. The command stays blocked.
- **Test** — Reproduce the silent outcome with a simulated denial. Check that the task ends visibly without hanging.

Çalışma klasörü olmayan bir takım görevinde komut reddini işle.

- [ ] Mehterbaşı bir gerekçe veya kullanılabilir yanıt alır. Komut engellenmeye devam eder.
- **Test** — Komut reddini taklit ederek yanıtsız biten durumu yeniden üret. Görevin takılmadan görünür bir sonuçla bittiğini doğrula.

## Phase 1 — Reliable Orchestration

### 09 · Define task acceptance criteria / Görev kabul ölçütlerini tanımla

`P0` · `enhancement` `orchestration` · **Dependencies / Bağımlılıklar** Phase 0 / Faz 0

Let users review measurable criteria before a chat or team task starts.

- [ ] The agreed criteria stay attached to the task across attempts.
- **Test** — Edit two criteria, start a task and confirm that a second attempt receives the edited version.

Sohbet veya takım görevi başlamadan önce kullanıcıya ölçülebilir koşulları göster.

- [ ] Üzerinde anlaşılan ölçütler her denemede aynı göreve bağlı kalır.
- **Test** — İki ölçütü düzenle, görevi başlat ve ikinci denemede düzenlenen sürümün kullanıldığını doğrula.

### 10 · Verify results against each criterion / Sonucu her ölçüte göre doğrula

`P0` · `enhancement` `orchestration` · **Dependencies / Bağımlılıklar** Phase 0 / Faz 0, 09

Use a tool or an independent reviewer to check the output.

- [ ] Each criterion shows verified, failed or unverifiable with evidence, even after a successful run.
- **Test** — Run one passing check, one failing check and one requiring an unavailable tool.

Çıktıyı araçla veya bağımsız bir denetçiyle kontrol et.

- [ ] Çalıştırma tamamlansa bile her ölçütün dayanağı ve doğrulandı, başarısız veya doğrulanamadı durumu görünür.
- **Test** — Geçen, başarısız olan ve kurulu olmayan bir araç gerektiren üç denetim çalıştır.

### 11 · Prevent duplicate actions on retry / Yeniden denemede işlemlerin yinelenmesini önle

`P0` · `enhancement` `orchestration` · **Dependencies / Bağımlılıklar** Phase 0 / Faz 0, 13

Recheck policy and remaining budget before retrying a safe operation.

- [ ] Writes, commands, external changes and billable operations never repeat automatically. Unknown outcomes are visible.
- **Test** — Simulate a timeout after a write and a temporary read failure. Count actual calls.

Güvenli bir işlemi yeniden denemeden önce izinleri ve kalan bütçeyi denetle.

- [ ] Yazma, komut, dış sistem değişikliği ve ücretli işlemler otomatik tekrarlanmaz. Belirsiz sonuçlar görünür.
- **Test** — Yazma sonrası zaman aşımını ve geçici okuma hatasını taklit et. Gerçek çağrıları say.

### 12 · Hand off eligible tasks after a model failure / Model hatasında uygun görevleri devret

`P0` · `enhancement` `orchestration` · **Dependencies / Bağımlılıklar** Phase 0 / Faz 0, 03, 11, 14

Extend quota fallback to recoverable failures when selection is automatic.

- [ ] The replacement meets current restrictions and the user sees why it took over. Explicit choices stay fixed.
- **Test** — Simulate an unavailable model in automatic and named modes and check the attempt history.

Otomatik seçimde kota dışında giderilebilir hatalarda da uygun yedeğe geç.

- [ ] Yedek güncel kısıtları karşılar ve devir gerekçesi görünür. Açık model seçimi korunur.
- **Test** — Otomatik ve adıyla seçimde modelin kullanılamamasını taklit et. Deneme geçmişini kontrol et.

### 13 · Share task budgets across attempts / Görev bütçesini denemeler arasında koru

`P0` · `enhancement` `orchestration` · **Dependencies / Bağımlılıklar** Phase 0 / Faz 0

Track time, calls and cost across retries and handoffs.

- [ ] No new call starts after a limit is reached. Unreported costs remain unknown.
- **Test** — Exhaust each limit separately and test a provider that omits cost.

Tekrar ve devirlerde süreyi, çağrıları ve maliyeti birlikte izle.

- [ ] Sınıra ulaşılınca yeni çağrı başlamaz. Bildirilmeyen maliyet bilinmiyor olarak kalır.
- **Test** — Her sınırı ayrı ayrı tüket ve maliyet bildirmeyen bir sağlayıcıyla dene.

### 14 · Record model and harness performance per attempt / Model ve ajan ortamı performansını her denemede kaydet

`P0` · `enhancement` `analytics` `harness` · **Dependencies / Bağımlılıklar** Phase 0 / Faz 0

Link the first assignment, all attempts and the final result locally without copying prompts or documents.

- [ ] Each attempt records model and harness versions, effort, tools, duration, reported usage and handoff reason when available.
- **Test** — Simulate a quota handoff. Expect one task, two attempts and completion credited to the second model.

İstem veya belge kopyalamadan ilk atamayı, denemeleri ve son sonucu yerelde ilişkilendir.

- [ ] Her denemede bilinen model ve ajan ortamı sürümleri, çaba düzeyi, araçlar, süre, kullanım ve devir nedeni kaydedilir.
- **Test** — Kota nedeniyle devri taklit et. Bir görev ve iki deneme görünmeli. Tamamlanma ikinci modele yazılmalı.

### 15 · Track user acceptance separately / Kullanıcı kabulünü ayrı izle

`P0` · `enhancement` `analytics` `ui` · **Dependencies / Bağımlılıklar** Phase 0 / Faz 0, 10, 14

Keep user feedback separate from execution and verification.

- [ ] Acceptance, rejection, correction requests, undo and no feedback remain distinguishable.
- **Test** — Verify a result and leave it unrated. Then request a change and confirm that neither event counts as acceptance.

Kullanıcı geri bildirimini çalıştırma ve doğrulamadan ayrı kaydet.

- [ ] Kabul, ret, düzeltme isteği, geri alma ve geri bildirim yokluğu ayırt edilebilir.
- **Test** — Sonucu doğrula ve puanlama yapma. Ardından düzeltme iste. İki olayın da kabul sayılmadığını doğrula.

### 16 · Continue offline with an eligible local model / Çevrimdışıyken uygun yerel modelle devam et

`P0` · `enhancement` `orchestration` · **Dependencies / Bağımlılıklar** Phase 0 / Faz 0, 12

Handle connection loss using the existing model selection policy.

- [ ] Only an allowed local alternative can take over. If none qualifies, stop with a reason.
- **Test** — Simulate disconnection with and without a local candidate. Confirm zero cloud calls in local-only mode.

Bağlantı kaybını mevcut model seçim kurallarıyla işle.

- [ ] Yalnızca izinli yerel bir seçenek devralabilir. Uygun model yoksa görevi gerekçesiyle durdur.
- **Test** — Yerel aday varken ve yokken bağlantı kaybını taklit et. Yalnızca yerel kipte bulut çağrısı yapılmadığını doğrula.

## Phase 2 — Chat to Workflow

### 17 · Draft a workflow from a completed chat / Tamamlanan sohbetten iş akışı taslağı oluştur

`P0` · `enhancement` `workflows` · **Dependencies / Bağımlılıklar** 09, 10, 14

Turn successful steps from a chosen chat into an editable workflow.

- [ ] The draft preserves order, model choices, checks and output format without replaying actions or carrying over approvals.
- **Test** — Draft a paper review and verify that no original step runs during conversion.

Seçilen sohbetin başarılı adımlarını düzenlenebilir iş akışına dönüştür.

- [ ] Taslak adım sırasını, model seçimlerini, kontrolleri ve çıktı biçimini korur. İşlemleri tekrarlamaz ve onayları taşımaz.
- **Test** — Makale incelemesini taslağa dönüştür. Dönüşüm sırasında eski adımların çalışmadığını doğrula.

### 18 · Turn chat inputs into workflow parameters / Sohbet girdilerini iş akışı parametrelerine dönüştür

`P0` · `enhancement` `workflows` · **Dependencies / Bağımlılıklar** 17

Identify which values change when a workflow is reused.

- [ ] The draft asks for fresh inputs without embedding the first document or personal details.
- **Test** — Use two synthetic papers. Check that the second run and exported draft contain no unique text from the first.

İş akışı tekrarlandığında hangi değerlerin değiştiğini belirle.

- [ ] Taslak ilk belgeyi veya kişisel bilgileri saklamadan yeni girdileri ister.
- **Test** — İki yapay makale kullan. İkinci çalıştırmada ve dışa aktarılan taslakta ilkine özgü metin bulunmadığını doğrula.

### 19 · Carry user corrections into workflow drafts / Kullanıcı düzeltmelerini iş akışı taslağına aktar

`P0` · `enhancement` `workflows` · **Dependencies / Bağımlılıklar** 17

Let the user select reusable corrections from the chat.

- [ ] The selected rule appears in the relevant step. Superseded instructions and one-off details stay out.
- **Test** — Change the requested output format twice. Confirm that only the final chosen format persists.

Kullanıcının sohbetten tekrar kullanılacak düzeltmeleri seçmesini sağla.

- [ ] Seçilen kural ilgili adıma eklenir. Geçersiz talimatlar ve tek seferlik ayrıntılar dışarıda kalır.
- **Test** — Çıktı biçimini iki kez değiştir. Yalnızca son seçilen biçimin kaldığını doğrula.

### 20 · Preview and edit a workflow before saving / İş akışını kaydetmeden önce incele ve düzenle

`P0` · `enhancement` `workflows` `ui` · **Dependencies / Bağımlılıklar** 18, 19

Open the generated draft in the existing editor.

- [ ] Users can change inputs, steps and checks, save the result or discard the draft without running it.
- **Test** — Test cancellation, then edit, save and reopen. Confirm no side effects on cancellation.

Oluşan taslağı mevcut düzenleyicide aç.

- [ ] Kullanıcı girdileri, adımları ve denetimleri değiştirip akışı kaydedebilir veya çalıştırmadan vazgeçebilir.
- **Test** — Önce iptali dene. Sonra düzenle, kaydet ve yeniden aç. İptalde hiçbir işlem yapılmadığını doğrula.

### 21 · Suggest workflows for recurring tasks / Tekrarlanan işler için iş akışı öner

`P0` · `enhancement` `workflows` `ux` · **Dependencies / Bağımlılıklar** 20

Recognize repeated work within the permitted chat context.

- [ ] A suggestion can be dismissed. No workflow is saved or started without user action.
- **Test** — Compare repeated reviews with unrelated chats. Dismiss the suggestion and verify that nothing was saved.

İzin verilen sohbet bağlamında tekrar eden işleri belirle.

- [ ] Öneri kapatılabilir. Kullanıcı işlem yapmadan akış kaydedilmez veya başlatılmaz.
- **Test** — Tekrarlanan incelemelerle ilgisiz sohbetleri karşılaştır. Öneriyi kapat ve akış kaydedilmediğini doğrula.
