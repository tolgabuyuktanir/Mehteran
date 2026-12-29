"""The examples of the README's and the website's pictures (screens.py), beside the bid of sample.py: three short studies on heat in
a city, a practice set for an exam, and the facts of the memory. The studies and their numbers are made up for the pictures."""

FIGURE = """```figure
{"type": "plot", "alt": "%s", "x": [-4, 8], "y": [-5, 10], "grid": 1, "items": [
  {"fn": "-0.5(x - 2)^2 + 8", "label": "y = f(x)", "domain": [-3, 7]}, {"points": [[-2, 0, "(-2, 0)"], [2, 8, "(2, 8)"], [6, 0, "(6, 0)"]]}]}
```"""

SCREENS = {
    "en": {
        "wish": "find the risky clauses in my rental contract",
        "papers": ["street-trees.md", "cooling-parks.md", "green-roofs.md"],
        "topic": "What cools a city best on a hot afternoon?",
        "paper": "# Street trees and summer air temperature\n\nFixed sensors in 24 streets, two summers.\n",
        "audience": "for the city council, focus on what can be done by next summer",
        "synthesis": """## Synthesis

### Paper summaries

**P1 · Street trees and summer air temperature**

- Question: how much cooler are streets with a dense canopy? [P1]
- Method and sample: fixed sensors in 24 streets, two summers. [P1]
- Finding: streets with more than 30 percent canopy were on average 1.9 °C cooler at 3 p.m. ("Abstract") [P1]
- Limitation: one city; the trees of the cooler streets were older than 25 years. [P1]

**P2 · How far does the cooling of a park reach?**

- Question: at what distance from a park can the cooling still be measured? [P2]
- Method and sample: bicycle transects around 11 parks on 18 cloudless days. [P2]
- Finding: the effect reached 180 m from parks larger than 5 hectares, and less than 60 m from smaller ones. ("Abstract") [P2]
- Limitation: night-time values were not recorded. [P2]

**P3 · Green roofs and indoor heat**

- Question: do green roofs cool the flats below them? [P3]
- Method and sample: 31 matched pairs of top-floor flats, one summer. [P3]
- Finding: the flats were 1.4 °C cooler in the afternoon; the air at street level did not change. ("Abstract") [P3]
- Limitation: only flats without air conditioning took part. [P3]

### Agreements

- Shade and planting lower the heat where people are, not in the whole city. [P1] [P2] [P3]

### Contradictions

- P1 finds a gain in every street with a dense canopy; P2 finds almost none near small parks. [P1] [P2]
""",
        "check": """## Attribution check

### Overall reliability

**Reliable with corrections.** The designs, the sample sizes and the main numbers match the papers. Two statements go further than their source, and one limitation is missing.

### Unsupported or misattributed statements

- **P1, every street.** The synthesis says "a gain in every street with a dense canopy". The paper says "in 19 of the 21 streets above 30 percent canopy". Write "in most streets". [P1, Results]
- **P2, small parks.** The synthesis says "almost none near small parks". The paper says "below 60 m, and not measurable for 3 of the 6 small parks". The effect was small, not absent. [P2, Table 2]

### Correct, but in need of a limit

- **P3, 1.4 °C.** The number is right. The paper adds "on days above 30 °C"; the synthesis leaves this out. [P3, Section 4]

### Left out by the synthesis

- P1 reports that young trees had no measurable effect in the first eight years. This matters for a plan for next summer. [P1, Discussion]
""",
        "exam": {"exam": "sat_math", "topic": "quadratic functions", "difficulty": "hard", "count": "10"},
        "example": "The graph of a parabola has its vertex at (3, -4) and passes through (5, 0). What is its equation?",
        "set": """# SAT Math: quadratic functions

## Question 1

The graph of the quadratic function y = f(x) is shown. The marked points on the graph are its two x-intercepts and its vertex.

""" + FIGURE % "A parabola that opens downward, with two x-intercepts and its vertex marked" + """

The line y = 2x + k, where k is a constant, intersects the graph of y = f(x) at exactly one point. What is the value of k?

A) 6

B) 8

C) 10

D) 12

## Answer key

1. A
""",
        "facts": ["I manage bids at a software company with 40 people", "Give me the decision first, then the details", "We sell only in the EU; amounts are in euros",
                  "I am in Istanbul (UTC+3); give times in my time zone", "Quote the clause number when you cite a tender"],
        "captions": ["Three short studies and one question: |what cools a city best?", "The papers are read |in parallel|; then Claude writes, with the source of each statement.",
                     "Then Codex checks the synthesis |against the full text of the papers.", "Saved as |Word, HTML and Markdown.| The files stay on your computer."],
    },
    "tr": {
        "wish": "kira sözleşmemdeki riskli maddeleri bul",
        "papers": ["cadde-agaclari.md", "park-serinligi.md", "yesil-catilar.md"],
        "topic": "Sıcak bir öğleden sonra bir kenti en iyi ne serinletir?",
        "paper": "# Cadde ağaçları ve yaz sıcaklığı\n\n24 caddede sabit algılayıcılar, iki yaz.\n",
        "audience": "belediye meclisi için; önümüzdeki yaza kadar yapılabileceklere odaklan",
        "synthesis": """## Sentez

### Makale özetleri

**P1 · Cadde ağaçları ve yaz sıcaklığı**

- Soru: ağaç örtüsü sık olan caddeler ne kadar daha serin? [P1]
- Yöntem ve örneklem: 24 caddede sabit algılayıcılar, iki yaz. [P1]
- Bulgu: örtüsü yüzde 30'u aşan caddeler saat 15.00'te ortalama 1,9 °C daha serindi. ("Özet") [P1]
- Sınırlılık: tek kent; serin caddelerin ağaçları 25 yaşın üzerindeydi. [P1]

**P2 · Bir parkın serinliği ne kadar uzağa ulaşır?**

- Soru: serinlik parktan hangi uzaklığa kadar ölçülebiliyor? [P2]
- Yöntem ve örneklem: 18 bulutsuz günde 11 park çevresinde bisikletli ölçüm hatları. [P2]
- Bulgu: etki 5 hektardan büyük parklarda 180 m'ye ulaştı, küçüklerde 60 m'nin altında kaldı. ("Özet") [P2]
- Sınırlılık: gece değerleri kaydedilmedi. [P2]

**P3 · Yeşil çatılar ve iç mekân sıcaklığı**

- Soru: yeşil çatılar altlarındaki daireleri serinletiyor mu? [P3]
- Yöntem ve örneklem: en üst katta eşleştirilmiş 31 daire çifti, tek yaz. [P3]
- Bulgu: daireler öğleden sonra 1,4 °C daha serindi; cadde düzeyinde hava değişmedi. ("Özet") [P3]
- Sınırlılık: yalnızca kliması olmayan daireler katıldı. [P3]

### Uyuşmalar

- Gölge ve bitki, sıcağı bütün kentte değil, insanların bulunduğu yerde azaltır. [P1] [P2] [P3]

### Çelişkiler

- P1, örtüsü sık olan her caddede kazanç buluyor; P2 küçük parkların yakınında neredeyse hiç bulmuyor. [P1] [P2]
""",
        "check": """## Atıf denetimi

### Genel güvenilirlik

**Düzeltmelerle güvenilir.** Tasarımlar, örneklem büyüklükleri ve ana sayılar makalelerle uyuşuyor. İki ifade kaynağının ötesine geçiyor, bir sınırlılık da eksik.

### Desteklenmeyen ya da yanlış atfedilen ifadeler

- **P1, her cadde.** Sentezde "örtüsü sık olan her caddede kazanç" deniyor. Makalede "yüzde 30'un üzerindeki 21 caddenin 19'unda" yazıyor. "Caddelerin çoğunda" yazın. [P1, Bulgular]
- **P2, küçük parklar.** Sentezde "neredeyse hiç" deniyor. Makalede "60 m'nin altında; 6 küçük parkın 3'ünde ölçülemedi" yazıyor. Etki yok değil, küçüktü. [P2, Tablo 2]

### Doğru, ama sınırı belirtilmeli

- **P3, 1,4 °C.** Sayı doğru. Makale "30 °C'nin üzerindeki günlerde" diye ekliyor; sentez bunu atlıyor. [P3, Bölüm 4]

### Sentezin atladıkları

- P1, genç ağaçların ilk sekiz yılda ölçülebilir bir etkisi olmadığını bildiriyor. Önümüzdeki yaz için yapılan bir planda bu önemlidir. [P1, Tartışma]
""",
        "exam": {"exam": "ayt", "subject": "Matematik", "topic": "ikinci dereceden fonksiyonlar", "difficulty": "hard", "count": "10"},
        "example": "Tepe noktası (3, -4) olan ve (5, 0) noktasından geçen parabolün denklemi nedir?",
        "set": """# AYT Matematik: ikinci dereceden fonksiyonlar

## Soru 1

Şekilde y = f(x) ikinci dereceden fonksiyonunun grafiği verilmiştir. Grafikte işaretli noktalar, fonksiyonun x eksenini kestiği noktalar ile tepe noktasıdır.

""" + FIGURE % "Aşağı açılan bir parabol; x eksenini kestiği iki nokta ve tepe noktası işaretli" + """

k bir sabit olmak üzere, y = 2x + k doğrusu y = f(x) grafiğini yalnızca bir noktada kesiyor. Buna göre k kaçtır?

A) 4

B) 6

C) 8

D) 10

E) 12

## Cevap anahtarı

1. B
""",
        "facts": ["40 kişilik bir yazılım şirketinde teklifleri yönetiyorum", "Önce kararı, sonra ayrıntıları yaz", "Yalnızca yurt içinde satış yapıyoruz; tutarlar TL",
                  "Raporlarımı Türkçe yazarım", "Şartnameden alıntı yaparken madde numarasını ver"],
        "captions": ["Üç kısa çalışma, bir soru: |bir kenti en iyi ne serinletir?", "Makaleler |paralel| okunur; sonra Claude her ifadeyi kaynağıyla yazar.",
                     "Ardından Codex sentezi |makalelerin tam metniyle| karşılaştırır.", "|Word, HTML ve Markdown| olarak kaydedilir. Dosyalar bilgisayarınızda kalır."],
    },
}
