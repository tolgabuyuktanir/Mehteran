# Durum

Son güncelleme: 2026-12-30 · Dal: `reply-sound-still-video` (değişiklikler commit edilmedi)

## Bitti

- 0.3.0 yayımlandı: GitHub `v0.3.0` ve npm. #61–#66 `main` dalında.
- Sohbet kuyruğu (#61): yanıt sürerken gönderilen mesajlar sırayla birleşip tek mesaj olarak gidiyor.
- Belge düzeltmeleri (yerelde): README'lerde sürüm çıkarma adımları ve 0.3.0 sürüm notlarına bağlantı, ROADMAP'te #3 çıkarıldı, #13 ve #14 daraltıldı, `video.preview` ve `video.check` iki dilde belgelendi.
- Kılavuz düzeltmeleri (yerelde, iki dilde): gizli bilgi tutan dosyalar (`help/your-data.md`), sohbette çalışma yeri ve modele giden içerik (`help/security.md`), **Yeniden başlat** düğmesi (`start/install.md`).
- Araç adımları (yerelde): çalışan adım (ad, açıklama, süre) ve son 12 adımın listesi. Komuttaki gizli bilgiler gizleniyor.
- Animasyonlar ve ses (yerelde): kösçü imleci, iki bekleme düzeni (tek sıra yürüyüş ve hilal) rastgele seçiliyor, düşünürken beş animasyondan biri oynuyor. Bitiş sesi davul ve zil.
- Sohbette komut çalıştırma (yerelde): "Bir klasörde çalışsın" düzeyi, onay kartı (**İzin ver**, **Bu projede hep izin ver**, **Reddet**), "Sormadan çalıştır" kipi. Kurallar `command_guard.py` içinde, karar [0001](decisions/0001-shell-access-in-chat.md).
- Sohbet modları (yerelde): Manuel, Plan, düzenlemeleri kabul et ve otomatik. Manuel her zaman öncelikli. Manuel'i uygulayamayan araçlar (Codex, yerel modeller) açık bir hatayla reddediliyor.
- `/` komut menüsü ve `/compact` (yerelde).
- Proje sohbetleri (yerelde): projeler ve "Projeler" bölümü açılıp kapanıyor, her projede yeni sohbet düğmesi var.

## Sırada

- Yerel değişiklikleri doğrulamak: `node --check`, `python -m unittest discover tests`, `ruff check mehteran tests`, tarayıcıda görsel kontrol, bitiş sesini dinlemek. Son denemede 27 testin 26'sı geçti; geçici klasör isteyen testler bu ortamda çalışmadı.
- Komut onayını gerçek araçlarla uçtan uca denemek: Claude Code, Antigravity CLI, Codex (`codex-acp`). İlk deneme `git status` gibi zararsız bir komutla.
- Korumalı alan (macOS `sandbox-exec`): ağ kapalı, yazma yalnızca proje klasöründe, veri klasörü görünmez. Kullanıcı kararı bekliyor; seçenek "Sormadan çalıştır"ı korumalı alan açılana kadar kapatmak.
- Antigravity kalan kullanım göstergesi: `agy usage --json` çıktısının biçimi bekleniyor.
- Çalışan ajanların grafiği: arayüzde yalnızca bağlantı var, grafik görünümü bitmedi.
- Proje belleği iyileştirmeleri (öneri, uygulanmadı): durum dosyasının yaşını göstermek, oturum yeniden başlayınca kaybolan bilgileri düzeltmek, araç başına kuralların tekrarını önlemek.
- Çeviriler: Manuel hata metni yalnızca İngilizce ve Türkçe. Diğer 16 dildeki yeni metinler gözden geçirilmeli.
- Statik logo kontrolündeki `addEventListener` hatasının giderildiğini doğrulamak.
- Yerel değişiklikleri ayrı PR'lara bölmek: belgeler; sohbet özellikleri; komut çalıştırma ve modlar; proje listesi.
- Belge PR'ı denetimleri geçince `main` dalına birleştirmek, dalı silmek ve #3'ü kapatmak.
- Sohbet kılavuzuna (`docs/*/use/chat.md`) araç adımları listesini eklemek.

## Açık sorular

- "Bu yanıta ekle" canlı bir Claude hesabıyla doğrulanmadı.
- Yerel site derlemesi eksik `domutils` dosyası yüzünden tamamlanmadı. Neden eksik olduğu bilinmiyor.
- Ortak bellekte etkin kayıt var mı? Antigravity oturumuna hiç kayıt gelmedi; nedeni doğrulanmadı.
- Araç adımları ekran okuyucuya duyurulsun mu?
- Kuyruk, başka bir sohbete geçince duruyor. Arka planda ilerlemeli mi?
- Yerel model ve Gemini CLI komut çalıştırmıyor, yerel modelde araç adımlarının açıklaması yok. Gerekli mi?
