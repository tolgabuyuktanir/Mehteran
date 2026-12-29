"""The example of the tour's pictures (shots.py). The numbers fit together: eight requirements, four met, two partly, one not, one not addressed."""

SAMPLE = {
    "en": {
        "root": "Projects", "folder": "library-bid", "project": "Library bid",
        "wish": "Does our proposal meet every requirement of the RFP?",
        "files": {
            "tender-city-library.md": "# Tender: digital lending system of the City Library\n\n## 1. Security\nThe bidder must hold a valid ISO 27001 certificate.\n",
            "our-proposal.md": "# Proposal: digital lending system\n\n## 3. Hosting\nAll data is hosted in Frankfurt.\n"},
        "steps": {
            "requirements": """## Requirements of the RFP

### Mandatory requirements

- R1. A valid ISO 27001 certificate (§1): "must hold a valid ISO 27001 certificate"
- R2. All data stays in the EU (§1): "shall be stored within the EU"
- R3. 99.9% availability per month (§2): "at least 99.9% per calendar month"
- R4. Two references from public libraries (§3): "two references of public libraries"
- R6. Move 214,000 records within 30 days (§4): "within 30 days of signature"
- R7. An exit plan with a data export (§6): "shall include an exit plan"

### Desirable requirements

- R5. WCAG 2.1 AA (§5, 10 points): "should conform to WCAG 2.1 AA"

### Submission format

- R8. One signed PDF, at most 40 pages (§7)

### Unclear points

None found.
""",
            "matrix": """## Compliance matrix

### Overview

- 8 requirements: 4 compliant, 2 partly compliant, 1 non-compliant, 1 not addressed

### Requirements

- R1 [partly compliant] ISO 27001 certificate: "renewal applied for in March" (§2.1); a valid certificate is not shown.
- R2 [compliant] Data in the EU: "hosted in Frankfurt" (§3.1).
- R3 [non-compliant] 99.9% availability: "we guarantee 99.5%" (§5.2); the tender asks for 99.9%.
- R4 [compliant] Two library references: "Lyon, Ghent" (Annex 2).
- R5 [partly compliant] WCAG 2.1 AA: "we aim to conform" (§4.4); an intention is no commitment.
- R6 [compliant] Move of 214,000 records in 30 days: "completed in 21 days" (§6.1).
- R7 [not addressed] Exit plan with a data export: Not found in the document.
- R8 [compliant] Signed PDF, at most 40 pages: 36 pages, signed.
""",
            "summary": """# RFP compliance report

## In brief

The proposal is not ready to submit yet. Of 8 requirements, 5 are met after the bid manager's correction of R1. Two mandatory requirements are open: the availability (R3) and the exit plan (R7). Both can be fixed with text; the availability also needs a decision about the hosting.

## Risks of disqualification

- **R3**: the proposal guarantees 99.5%, the tender asks for at least 99.9%.
- **R7**: the proposal contains no exit plan.

## Fixes before submission

- **R3**: raise the guarantee in §5.2 to 99.9% per calendar month, or do not submit.
- **R7**: add a section with the export formats, the hand-over and the deletion of the data.
- **R5**: replace "we aim to conform" in §4.4 with a commitment and a date.

## Corrections from the bid manager

- R1 is met: the renewed certificate is in Annex 4.
"""},
        "comment": "R1 is met: the renewed certificate is in Annex 4.",
        "others": ["Kick-off agenda for Ghent", "Price table, second round", "Morning summary: open bids"],
        "title": "Exit plan (R7)", "task": "Close the gaps R3 and R7",
        "talk": [("The tender asks for an exit plan (R7). What should we promise? A short table, please.", "claude/opus"),
                 ("A second opinion: is something missing in this table?", "codex")],
        "replies": [
            ("What should we promise", """Promise three things, each with a deadline that the library can check:

| Topic | What we promise | Deadline |
|---|---|---|
| Data export | MARC 21 and CSV, with a field list | 10 working days after the end |
| Hand-over | 40 hours of support for the next supplier | Within 30 days |
| Deletion | All data deleted, confirmed in writing | After 60 days |

MEMORY: The user writes bids for public libraries"""),
            ("is something missing", """I agree with Claude's table, but two points are missing:

1. **Backups.** Deleted live data is still in the backups. Say when these expire, for example 30 days later.
2. **The order.** Delete only after the library has confirmed in writing that the export opens."""),
            ("Write the exit plan", """Both gaps are closed:

- **R3**: §5.2 now guarantees 99.9% per calendar month.
- **R7**: the new section 8 is the exit plan, with the backups and the order of the deletion.

Please check the 99.9% with your hosting team before you submit.""")],
        "order": "Write the exit plan from our chat into the proposal, and correct the availability (R3).",
        "before": {"05-service-level.md": "# 5. Service level\n\n## 5.1 Support\n\nMonday to Friday, 08:00 to 18:00.\n\n## 5.2 Availability\n\nWe guarantee 99.5% availability.\n"},
        "changed": {
            "05-service-level.md": "# 5. Service level\n\n## 5.1 Support\n\nMonday to Friday, 08:00 to 18:00.\n\n## 5.2 Availability\n\nWe guarantee at least 99.9% availability per calendar month.\n",
            "08-exit-plan.md": "# 8. Exit plan\n\n- Export in MARC 21 and CSV within 10 working days.\n- 40 hours of support for the next supplier within 30 days.\n- Deletion after 60 days, only when the library has confirmed the export in writing.\n- Backups expire 30 days after the deletion.\n"},
    },
    "tr": {
        "root": "Projeler", "folder": "kutuphane-teklifi", "project": "Kütüphane teklifi",
        "wish": "Teklifimizi ihale şartnamesiyle karşılaştır, düzeltmemiz gerekenleri listele",
        "files": {
            "sartname-kent-kutuphanesi.md": "# Şartname: Kent Kütüphanesi dijital ödünç sistemi\n\n## 1. Güvenlik\nİsteklinin geçerli bir ISO 27001 belgesi olmalıdır.\n",
            "teklifimiz.md": "# Teklif: dijital ödünç sistemi\n\n## 3. Barındırma\nBütün veriler Ankara'da barındırılır.\n"},
        "steps": {
            "requirements": """## Şartnamenin şartları

### Zorunlu şartlar

- R1. Geçerli ISO 27001 belgesi (m. 1): "geçerli bir ISO 27001 belgesi olmalıdır"
- R2. Bütün veriler Türkiye'de kalır (m. 1): "yurt içinde saklanır"
- R3. Ayda %99,9 erişilebilirlik (m. 2): "takvim ayı başına en az %99,9"
- R4. Halk kütüphanelerinden iki referans (m. 3): "iki halk kütüphanesi referansı"
- R6. 214.000 kaydın 30 günde taşınması (m. 4): "imzadan sonra 30 gün içinde"
- R7. Veri aktarımını içeren çıkış planı (m. 6): "çıkış planı içerir"

### Tercih edilen şartlar

- R5. WCAG 2.1 AA (m. 5, 10 puan): "WCAG 2.1 AA düzeyine uyması beklenir"

### Teslim biçimi

- R8. İmzalı tek PDF, en çok 40 sayfa (m. 7)

### Belirsiz noktalar

Bulunmadı.
""",
            "matrix": """## Uyum matrisi

### Genel bakış

- 8 şart: 4 karşılanıyor, 2 kısmen karşılanıyor, 1 karşılanmıyor, 1 değinilmemiş

### Şartlar

- R1 [kısmen karşılanıyor] ISO 27001 belgesi: "yenileme başvurusu martta yapıldı" (2.1); geçerli bir belge gösterilmiyor.
- R2 [karşılanıyor] Veriler Türkiye'de: "Ankara'da barındırılır" (3.1).
- R3 [karşılanmıyor] %99,9 erişilebilirlik: "%99,5 garanti ederiz" (5.2); şartname %99,9 istiyor.
- R4 [karşılanıyor] İki kütüphane referansı: "Eskişehir, Bursa" (Ek 2).
- R5 [kısmen karşılanıyor] WCAG 2.1 AA: "uymayı hedefliyoruz" (4.4); hedef bir taahhüt değildir.
- R6 [karşılanıyor] 214.000 kaydın 30 günde taşınması: "21 günde tamamlanır" (6.1).
- R7 [değinilmemiş] Veri aktarımını içeren çıkış planı: Belgede bulunamadı.
- R8 [karşılanıyor] İmzalı PDF, en çok 40 sayfa: 36 sayfa, imzalı.
""",
            "summary": """# İhale uyum raporu

## Kısaca

Teklif henüz teslime hazır değil. Teklif yöneticisinin R1 düzeltmesiyle 8 şarttan 5'i karşılanıyor. İki zorunlu şart açık: erişilebilirlik (R3) ve çıkış planı (R7). İkisi de metinle düzeltilebilir; erişilebilirlik için barındırma konusunda bir karar da gerekir.

## Elenme riskleri

- **R3**: teklif %99,5 garanti ediyor, şartname en az %99,9 istiyor.
- **R7**: teklifte çıkış planı yok.

## Teslimden önce yapılacak düzeltmeler

- **R3**: 5.2'deki garantiyi takvim ayı başına %99,9'a yükseltin ya da teklif vermeyin.
- **R7**: aktarım biçimlerini, devri ve verilerin silinmesini anlatan bir bölüm ekleyin.
- **R5**: 4.4'teki "uymayı hedefliyoruz" yerine tarihli bir taahhüt yazın.

## Teklif yöneticisinin düzeltmeleri

- R1 karşılanıyor: yenilenen belge Ek 4'te.
"""},
        "comment": "R1 karşılanıyor: yenilenen belge Ek 4'te.",
        "others": ["Bursa açılış toplantısı gündemi", "Fiyat tablosu, ikinci tur", "Sabah özeti: açık ihaleler"],
        "title": "Çıkış planı (R7)", "task": "R3 ve R7 eksiklerini kapat",
        "talk": [("Şartname bir çıkış planı istiyor (R7). Ne taahhüt etmeliyiz? Kısa bir tablo yap.", "claude/opus"),
                 ("Bir de ikinci görüş alalım: bu tabloda eksik var mı?", "codex")],
        "replies": [
            ("Ne taahhüt etmeliyiz", """Üç şey taahhüt edin; her birinin kütüphanenin denetleyebileceği bir süresi olsun:

| Konu | Taahhüdümüz | Süre |
|---|---|---|
| Veri aktarımı | MARC 21 ve CSV, alan listesiyle | Bitişten sonra 10 iş günü |
| Devir | Yeni yükleniciye 40 saat destek | 30 gün içinde |
| Silme | Bütün veriler silinir, yazıyla bildirilir | 60 gün sonra |

MEMORY: Kullanıcı halk kütüphaneleri için teklif yazıyor"""),
            ("eksik var mı", """Claude'un tablosuna katılıyorum, ama iki nokta eksik:

1. **Yedekler.** Silinen veriler yedeklerde durmaya devam eder. Yedeklerin ne zaman silineceğini yazın, örneğin 30 gün sonra.
2. **Sıra.** Veriler ancak kütüphane aktarımın açıldığını yazıyla onayladıktan sonra silinsin."""),
            ("çıkış planını teklife yaz", """İki eksik de kapandı:

- **R3**: 5.2 artık takvim ayı başına en az %99,9 garanti ediyor.
- **R7**: yeni 8. bölüm çıkış planıdır; yedekler ve silme sırası da içinde.

Teslimden önce %99,9'u barındırma ekibinizle doğrulayın.""")],
        "order": "Sohbette konuştuğumuz çıkış planını teklife yaz ve erişilebilirliği (R3) düzelt.",
        "before": {"05-hizmet-duzeyi.md": "# 5. Hizmet düzeyi\n\n## 5.1 Destek\n\nHafta içi 08.00-18.00.\n\n## 5.2 Erişilebilirlik\n\n%99,5 erişilebilirlik garanti ederiz.\n"},
        "changed": {
            "05-hizmet-duzeyi.md": "# 5. Hizmet düzeyi\n\n## 5.1 Destek\n\nHafta içi 08.00-18.00.\n\n## 5.2 Erişilebilirlik\n\nTakvim ayı başına en az %99,9 erişilebilirlik garanti ederiz.\n",
            "08-cikis-plani.md": "# 8. Çıkış planı\n\n- 10 iş günü içinde MARC 21 ve CSV olarak aktarım.\n- 30 gün içinde yeni yükleniciye 40 saat destek.\n- Silme 60 gün sonra, ancak kütüphane aktarımı yazıyla onaylayınca.\n- Yedekler silmeden 30 gün sonra yok edilir.\n"},
    },
}
