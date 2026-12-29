# Kitap çevirisi

Kitap çevirisi uygulaması (`pipeline/`, `./translate`) bu deponun bir parçasıydı. Artık Mehteran'ın bir parçası değildir: Mehteran'ın hiçbir sekmesi, kartı, çalıştırma listesi, etkinlik kaydı ya da API yolu onu göstermez. Eski bir `#translation` adresi İş akışları sekmesini açar.

Onu kullanmış bir bilgisayar onu korur (`mehteran/update.py`, `keep_translation`):

- "Kullanmış" şu demektir: kod klasöründeki `books/` bir kitap (bir klasör) içerir ya da kod klasöründe onun `config.toml` dosyası vardır.
- Kodu eksikse (`pipeline/core.py`), Mehteran çeviri uygulamasının dosyalarını git geçmişinden aynı yere bir kez geri koyar: `pipeline/`, `translate`, `translate.cmd`, `scripts/start.sh`, `scripts/start.cmd`, `Open Interface.command`, `Open Interface.bat`, `config.default.toml`, `prompts/defaults/`, `docs/guide.md`, `docs/guide.tr.md`. `mehter update` bunu birleştirmeden sonra yapar; diğer her `mehter` komutu başlarken yapar.
- `./translate ui` (Windows'ta `translate ui`), kitaplar, ayarlar ve talimatlar eskisi gibi çalışır. Kullanıcının kendi dosyaları (`books/`, `config.toml`, `prompts/*.md`, `prompts/custom/`, `glossary/`) hiçbir zaman git'te değildi; hiçbir güncelleme onlara dokunmadı.
- Geri konan yollar `.gitignore` içindedir; sonraki güncellemeler onlara dokunmaz. Çeviri uygulaması artık güncelleme almaz.
- git geçmişi olmayan bir kopya (npm'den ya da zip dosyasından kurulan) değiştirilmez. Yeni bir kuruluma çeviri uygulaması gelmez.
