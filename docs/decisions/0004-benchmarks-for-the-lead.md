# Mehterbaşı görevleri dağıtırken benchmark sonuçlarını görür

Tarih: 2026-12-31 · Durum: Kabul edildi (2027-01-01); 1. aşama yapılıyor

## Bağlam

Ekip açıkken görevi hangi modelin alacağına Mehterbaşı karar verir. Elindeki liste (`team.roster`) her model için yalnızca adını, aracını ve üç nottan
birini verir: "the strongest", "the fastest", "on this computer". İlk ikisi yalnızca Claude Code'un iki modelinde var. Codex ve
Antigravity modelleri için hiçbir bilgi yok. Mehterbaşı kendi eğitiminden bildiğiyle seçer; yeni çıkan modelleri tanımaz.

İstek: görevler benchmark sonuçlarına bakılarak dağıtılsın.

## Yapılabilir mi?

Evet. 31 Aralık 2026'da veriye bakıldı:

| Kaynak | Lisans | Uygunluk |
|---|---|---|
| [Arena](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset), `agent_task_outcome` | CC BY 4.0 | Ajan görevlerinin sonucu; `code`, `work`, `chat` ayrı ayrı, güven aralığıyla. 84 model, 336 satır. O gün güncellenmişti. |
| [Epoch AI](https://epoch.ai/benchmarks/use-this-data) | CC BY; dış kaynaklı satırlar kendi lisansında | 94 CSV dosyası. Çok ayrıntılı, ama her benchmark'ta başka modeller var. |
| [Artificial Analysis](https://artificialanalysis.ai/data-api) | Ücretsiz katmanda yeniden dağıtım yok (arama sonucuna göre; koşulların kendisi okunmadı) | Mehteran ile dağıtılamaz. |

Bu bilgisayarda bilinen 24 modelin 18'i Arena verisinde bulundu. Bulunmayanlar: iki yerel model, iki eski Gemini, `gpt-5.6-luna` ve
`gemini-pro-orchestrator`. Birkaç satır (parantezde ölçüldüğü çaba düzeyi):

| Model | Kod | İş | Sohbet |
|---|---|---|---|
| `claude/fable` → Claude Fable 5.2 (Max) | 1573 | 1530 | 1501 |
| `claude/opus` → Claude Opus 5.6 (High) | 1539 | 1434 | 1405 |
| `codex/gpt-6.3-astra` (Max) | 1521 | 1491 | 1433 |
| `antigravity/gemini-4-neon` (xHigh) | 1405 | 1407 | 1441 |
| `antigravity/gemini-helium` (xHigh) | 1269 | 1322 | 1460 |
| `claude/haiku` → Claude Haiku 5.5 (High) | 1132 | 1104 | 1032 |

Sıralama işe göre değişiyor: Gemini Helium kodda Opus'un çok gerisinde, sohbette ise önünde. Dağıtım için yararlı bilgi budur.

## Öneri

1. **Karar Mehterbaşı'nda kalır.** Puanlar listedeki nota eklenir. Mehteran görevi kendisi bir modele atamaz; `resolver.py` puan bilmez.
2. **Kaynak tek:** Arena'nın `agent_task_outcome` tablosu. Mehteran'la birlikte küçük bir JSON dosyası olarak gelir, tarihi ve atfı yanındadır.
   Mehteran kendiliğinden ağa çıkmaz; Kurulum'daki **Yenile** düğmesi güncel tabloyu indirir.
3. **Sayı değil, düzey.** Güven aralıkları çoğu zaman üst üste biner (Fable 1510–1635, Astra 1452–1589). Listeye her iş türü için kaba bir düzey
   yazılır. Aralıkları örtüşen modeller aynı düzeyde olabilmelidir; sınırlar uygulamada belirlenir.
4. **Ad eşleme dar tutulur.** Tam ad eşleşir. Claude Code'un `opus` gibi kısa adları ailenin en yeni sürümü sayılır; bu bir varsayımdır ve öyle
   gösterilir. Modeli bilinmeyen "aracın varsayılanı", yerel modeller ve kullanıcının ajanları puansız kalır: "ölçüm yok" yazılır, kötü sayılmaz.
5. **Güçlü olan her işi almaz.** Yönerge şunu söyler: işe yeten düzeylerden en hızlısını ya da kotası en rahat olanı seç; en üst düzeyi zor işe ayır;
   bir sonucu başka bir aracın modeline denetlet.
6. **Kullanıcı görür.** Görevin yanında Mehterbaşı'nın tek cümlelik nedeni durur. Kullanıcı bir modeli adıyla isterse puana bakılmaz.

Gizlilik, ücret, erişim ve kota kuralları değişmez: listeye yalnızca bugün de girebilen modeller girer.

## Aşamalar

**1. Bilgi.** Tablo, ad eşleme, listedeki not, yönerge ve görevin nedeni.
- [ ] Bilinen adlar doğru satıra eşleşir; bilinmeyen ad hiçbir satıra eşleşmez (test).
- [ ] Tablo yokken ya da bozukken ekip bugünkü gibi çalışır (test).
- [ ] Aynı 10 istek puanlı ve puansız çalıştırılır; sonuçlar hangisi olduğu bilinmeden karşılaştırılır. **Belirgin bir kazanç yoksa özellik açılmaz.**

**2. Sizin sonuçlarınız.** Her modelin görevleri iş türüne göre sayılır: bitti, başarısız, düzeltme istendi, süre. Yalnızca bu bilgisayarda kalır ve
yeterli görev birikince nota eklenir. Bugün kayıtlı görev sayısı 7'dir; bir sonuç çıkarmak için az.

**3. Yerel modeller.** Genel tablolarda yoklar. `mehter eval` bugün iş akışlarını denetler; modelleri karşılaştırmak için kısa bir görev kümesi gerekir.

## Riskler

- **Ölçüm başka bir ortamda yapıldı.** Arena modelleri kendi düzeneğinde dener; Claude Code ya da Codex içindeki sonuç farklı olabilir. Çaba düzeyi de
  sonucu değiştirir: `gpt-6.3-astra` kodda Max ile 1521, Medium ile 1410.
- **Kazanç kesin değil.** Bir karşılaştırma çalışması ([LLMRouterBench](https://arxiv.org/abs/2601.07206)) yönlendiricilerin çoğunun basit bir temel
  çözümü güvenilir biçimde geçemediğini bildiriyor. Bu yüzden 1. aşama ölçümle biter.
- **Pahalı modele yığılma.** Yalnızca puana bakan bir Mehterbaşı her işi en güçlü modele verir ve kotayı bitirir. 5. madde bunun için var.
- **Eskime.** Tablo sürümler arasında eskir; tarihi bu yüzden görünür olmalıdır.

## Değerlendirilen seçenekler

- **Mehteran modeli puana göre kendisi atasın:** Önerilmiyor. İşin türünü anlamak yine bir model ister ve seçimin nedeni görünmez olur.
- **Epoch AI verisi:** Şimdilik önerilmiyor. Tek bir kod ya da yazı puanı yok; benchmark'ları birleştirmek kendi puanlamamızı yapmak olur.
- **Yalnızca kendi ölçümümüz:** En doğrusu, ama kullanıcının kotasını harcar ve başlangıçta hiç veri yoktur. 2. aşama bunu bedelsiz toplar.
