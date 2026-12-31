# Mimari

Mehteran bir isteği nasıl yürütür ve hangi kural nerededir. Arkasındaki karar: [0003](https://github.com/tolgabuyuktanir/Mehteran/blob/main/docs/decisions/0003-orchestrator-architecture.md).

```text
Sohbet · Proje · İş akışı · Zamanlama
                 │
İstek            kim başlattı, kimin için, hangi sınırlarla      request.py
                 │
Orkestrasyon     sohbet turu · çalıştırma · ekip                 chat.py, engine.py, asks.py
                 │
Çözümleyici      bu işi hangi model ve yetenek yapabilir?        resolver.py
                 │
Politika         bu istek bunu şu anda kullanabilir mi?          policy.py
                 │
Yuvalar          araçlar, yerel modeller, ComfyUI, MCP           providers/, sockets.py, connections.py
                 │
Sonuç            metin ve kaynağı belli dosyalar                 toolstream.py, artifacts.py
```

## Parçalar

- **İstek** (`request.py`). Sınırları değişmez: gizlilik, klasör erişimi, ücretli parçalar, süre. Başkasına verilen iş, örneğin bir ekip görevi, isteğini `narrow()` ile alır; bu yalnızca hak azaltabilir.
- **Kartlar** (`cards.py`, `agents.py`). Bir ajan, model ya da yetenek tek bir kartla anlatılır: nerede çalışır, ücreti nedir, denendi mi. Bilinmeyen değer en dar biçimde yorumlanır.
- **Çözümleyici** (`resolver.py`). Kullanılabilecek parçaları kullanıcının sırasıyla, ötekileri nedenleriyle verir. Puanlama yapmaz ve model çağırmaz.
- **Politika** (`policy.py`). Gizlilik, ücret, güven ve erişime tek işlev, `check()`, karar verir. İş kabul edilirken ve yürütmeden hemen önce olmak üzere iki kez sorulur.
- **Uyarlayıcılar** (`providers/`). Her komut satırı aracının bir uyarlayıcısı vardır: nasıl başlatılır, çıktısı nasıl okunur, ne yapabilir. `providers/acp.py` Agent Client Protocol konuşur.
- **Korumalar**. `providers/folder_guard.py` dosya araçlarını klasörün içinde tutar. `providers/command_guard.py` komutlara karar verir ya da kullanıcıya sorar. Aracın kendi korumalı alanı, izin verilen bir komutun yapabileceklerini sınırlar.
- **İşçi** (`worker.py`). Her model çağrısı ayrı bir süreçtir; böylece durdurulabilir. Çıktısı, sayfanın çalışma sırasında okuduğu dosyalara yazılır.

## İki çalışma biçimi

- **Sohbet turu** (`chat.py`): bir model araçlarıyla yanıt verir. **Takım** açıkken öteki modellere `give_tasks` ile görev verir (`asks.py`); dosya değiştiren görevler kopyalarda çalışır (`copies.py`).
- **Çalıştırma** (`engine.py`, `nodes.py`): bir iş akışının adımları. Veritabanında saklanır; böylece yeniden başlatmadan sonra sürer.

## Değişiklik kuralları

- Beş ortak modülde (`request.py`, `policy.py`, `cards.py`, `resolver.py`, `artifacts.py`) ürün adı geçmez. Bir araca özgü olan, onun uyarlayıcısına yazılır.
- Gizlilik ya da ücret kuralı yalnızca `policy.py` içine yazılır.
- Yalnızca Python standart kütüphanesi kullanılır; sunucu yalnızca `127.0.0.1` dinler.
- Kullanıcının onayı tek yerde sorulur: yeni parçanın Kurulum'daki denemesinde ya da sohbetteki komut kartında.

## Bitmemiş olanlar

- İsteğin `memory_scopes` alanı saklanıyor ama henüz kullanılmıyor: daraltmak bir şeyi engellemez.
- Üretilen dosyanın gizliliği saklanıyor, ama sonraki bir mesaj bulut modeline giderken denetlenmiyor.
- Mehterbaşı görev verirken modelin neyi okuyabildiği (`reads`) denetlenmiyor.
