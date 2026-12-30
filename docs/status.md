# Durum

Son güncelleme: 2026-12-30 · Dal: `docs-chat-and-projects` (commit `4808502`, push edildi, PR açılmadı)

## Bitti

- 0.3.0 yayımlandı: GitHub `v0.3.0` ve npm.
- #67 `main` dalında: sohbette komut çalıştırma ve onay kartı, modlar (Plan, Manuel, Düzenlemeleri kabul et, Otomatik), `/` komutları ve `/compact`, araç adımları, açılıp kapanan proje sohbetleri, mehter animasyonları, davul ve zil bitiş sesi, kılavuz ve README düzeltmeleri, başlatıcı logosu. Karar: [0001](decisions/0001-shell-access-in-chat.md).
- #68 `main` dalında: "Otomatik" mod, Claude Code'un kendi otomatik modunu kullanıyor.
- #3 kapandı.
- Belge sitesi (`docs-chat-and-projects` dalında):
  - Sohbet ve projeler artık iş akışlarıyla eşit düzeyde öne çıkıyor.
  - Sohbet kılavuzu dört sayfaya bölündü: `use/chat`, `use/projects`, `use/toolbox`, `use/team`. Araç adımları `use/chat` sayfasında anlatılıyor.
  - Kenar çubuğunda yeni bir "Sohbet ve projeler" bölümü var.
  - Sitenin giriş sayfasında yeni bir bölüm ve menü bağlantısı var.
  - Kılavuz testleri geçti. `npm run build` iki dilde geçti. Sayfalara ekran görüntüsüyle bakıldı.

## Sırada

- `docs-chat-and-projects` için PR açmak, denetimler geçince `main` dalına birleştirmek, dalı silmek.
- README'ye bir proje sohbetini gösteren video eklemek. Metni (iki dil) belge sitesiyle aynı yönde güncellendi; afiş ve videolar hâlâ yalnızca iş akışlarını gösteriyor.
- Komut onayını gerçek araçlarla uçtan uca denemek: Claude Code, Antigravity CLI, Codex (`codex-acp`).
- Korumalı alan (macOS `sandbox-exec`): ağ kapalı, yazma yalnızca proje klasöründe, veri klasörü görünmez. Kullanıcı kararı bekliyor.
- Antigravity kalan kullanım göstergesi: `agy usage --json` çıktısının biçimi bekleniyor.
- Çalışan ajanların grafiği: son durumu bu sohbette doğrulanmadı.
- Proje belleği iyileştirmeleri (öneri): durum dosyasının yaşını göstermek, oturum yeniden başlayınca kaybolan bilgileri düzeltmek, araç başına kuralların tekrarını önlemek.
- Çeviriler: Manuel hata metni yalnızca İngilizce ve Türkçe. Diğer 16 dildeki yeni metinler gözden geçirilmeli.
- `npm audit` ve Dependabot uyarılarına bakmak.

## Açık sorular

- "Bu yanıta ekle" canlı bir Claude hesabıyla doğrulanmadı.
- Ortak bellekte etkin kayıt var mı? Antigravity oturumuna hiç kayıt gelmedi; nedeni doğrulanmadı.
- Araç adımları ekran okuyucuya duyurulsun mu?
- Kuyruk, başka bir sohbete geçince duruyor. Arka planda ilerlemeli mi?
- Yerel model ve Gemini CLI komut çalıştırmıyor, yerel modelde araç adımlarının açıklaması yok. Gerekli mi?
- Çalışma ağacında başka bir oturumun commit edilmemiş değişiklikleri var: `mehteran/providers/claude.py`, `tests/test_mehteran_command_guard.py`.
