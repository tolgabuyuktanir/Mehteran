# Dosya değişikliklerini geri alma

Dosya değiştirebilecek her mesajdan önce (bir projede ya da "Bir klasörü düzenlesin" ile) Mehteran klasörün o anki hâlini saklar. Yanıtın altında değişen dosyaları listeler; tıklayınca değişen satırlar görünür.
- "Geri al" dosyaları o mesajdan önceki hâline döndürür. Önce dosyaların adını gösterir; siz listeyi gördükten sonra klasör değiştiyse hiçbir şey yapmaz. O klasördeki sonraki mesajların değişiklikleri de geri alınır, başka sohbetlerinkiler de. Hiçbir mesajın değiştirmediği dosyalara dokunulmaz. Yanıttan sonra sizin değiştirdiğiniz dosyanın adı ayrıca gösterilir: o değişiklik de gider.
- "Yeniden uygula" değişiklikleri, sizinkiler de içinde olmak üzere geri getirir; bunun için klasörde sonradan başka bir mesaj ya da geri alma değişiklik yapmamış olmalıdır.
- Geri almadan sonra araçlar yeni bir oturum başlatır ve modele o yanıtın değişikliklerinin geri alındığı söylenir.
- Klasörün hâli saklanamıyorsa mesaj araca gönderilmez: klasörde 50.000'den fazla dosya ya da 2 GB'den fazla veri vardır ya da diskte 500 MB'den az boş yer kalmıştır.
- Saklanmayan, bu yüzden geri alınamayanlar: 50 MB'den büyük dosyalar (değişiklikleri adıyla gösterilir) ile `.git`, `node_modules`, `.venv`, `__pycache__`, `.remember`, benzeri araç klasörleri ve önbellek klasörleri (`CACHEDIR.TAG`). Claude Code ve Antigravity CLI dosya araçlarıyla oralara yazamaz. `.git/config`, bir git kancası ya da kurulu paketler (`node_modules`, `.venv`) değişirse ve yeni bir önbellek klasörü oluşursa adıyla gösterilir.
- Yanıt yazılırken klasörde değişen her şey o yanıtın değişikliği sayılır; o sırada bir düzenleyicide kaydettikleriniz de.
- Bir klasörü aynı anda yalnızca bir sohbet değiştirir. Bir klasörün son 50 değişikliği veri klasöründeki `checkpoints/` içinde, yalnızca sizin kullanıcı hesabınızın okuyabildiği sıkıştırılmış kopyalar olarak saklanır. `.env` gibi gizli bilgi içeren dosyalar da buna dahildir. Klasörü kullanan proje ve sohbet kalmayınca silinirler.
