// A request on its way through the architecture, played by the band: Mehteran gives the sign, and one tool plays. The order of the tools and
// the reasons of the policy are those of Mehteran's own code: tests/test_mehteran_website.py writes and checks src/data/requests.json.
import {useEffect, useRef, useState} from "react";
import Link from "@docusaurus/Link";
import {useBaseUrlUtils} from "@docusaurus/useBaseUrl";
import decided from "../data/requests.json";
import styles from "./RequestPlayer.module.css";

const TOOLS = [["claude", "davulcu", "Claude Code"], ["codex", "zurnaci", "Codex"], ["antigravity", "borucu", "Antigravity"], ["ollama", "koscu", {en: "Local model", tr: "Yerel model"}]];
const SECONDS = 3.4;
const first = (text) => text.split(". ")[0].replace(/\.?$/, ".");

// Each moment: the station, what it does, and the state of the tools: "order" and "asked" stand for all of them, {tool: state} for some.
const TEXT = {
  en: {
    stations: [["Request", "requests-and-policy", "Requests and policy"], ["Orchestration", "architecture", "Architecture"], ["Resolver", "choosing-a-model", "Choosing a model"],
      ["Policy", "requests-and-policy", "Requests and policy"], ["Adapter", "providers", "AI tools"], ["Worker", "architecture", "Architecture"], ["Result", "reading-results", "Reading results"]],
    play: "Play", again: "Play again", pause: "Pause", back: "Back", next: "Next", choose: "Choose a request", way: "The way of the request", more: "More:",
    states: {out: "refused", play: "works", limit: "usage limit", done: "done"}, place: (n) => `${["1st", "2nd", "3rd", "4th"][n - 1]} in the order`,
    note: "The order and the reasons come from Mehteran's own code, for a computer with these four tools. The times are only an example.",
    examples: [
      ["message", "A message in a project", [
        [0, "You send a message with the choice “Automatic”. The request may change files in this project, and may use nothing that costs extra."],
        [1, "The chat keeps the state of the folder, so that you can undo the changes later."],
        [2, "The resolver puts the tools in your order. It gives no points and asks no model.", "order"],
        [3, "The policy looks at privacy, cost and rights, for each tool. All four may do this work.", "order"],
        [4, "Claude Code is the first in the order. Its adapter knows how this tool is started and how its output is read.", {claude: "play"}],
        [5, "The worker starts the tool and passes the text on while it is written. The guards check each file and each command.", {claude: "play"}],
        [6, "The reply names the files that changed. “Undo” puts them back.", {claude: "done"}],
      ]],
      ["limit", "A usage limit half-way", [
        [0, "The same message. This time the first tool will not get to the end."],
        [3, "All four tools may do the work, in your order.", "order", "message"],
        [5, "Claude Code works: it has written some text and changed two files.", {claude: "play"}],
        [5, "Then it reports its usage limit. The work so far stays.", {claude: "limit"}],
        [2, "The resolver makes the order again. The tool at its limit is left out.", "order"],
        [3, "The policy is asked again. The next tool gets the same rights or fewer, never more.", "order"],
        [5, "Codex goes on. It gets the conversation, the text, the steps and the names of the changed files.", {claude: "limit", codex: "play"}],
        [6, "One reply, and a line that says who took over from whom. “Undo” takes back the changes of both.", {claude: "limit", codex: "done"}],
      ]],
      ["local", "Only this computer", [
        [0, "This chat is limited to models on this computer. The request carries that limit all the way down."],
        [1, "Nobody can widen it on the way: no task, no other model, no later step."],
        [2, "“Automatic” now looks only at models on this computer.", {ollama: "1"}],
        [3, "Were you to name another tool, the policy would refuse it, with a reason:", "reasons"],
        [5, "The local model works. Your text does not leave the computer.", {ollama: "play"}],
        [6, "The reply is there, and nothing was sent out.", {ollama: "done"}],
      ]],
      ["night", "A schedule at night", [
        [0, "It is 03:00 and a workflow starts by itself. The request says that nobody is watching."],
        [1, "The engine keeps a copy of the workflow and starts each step when the steps before it have ended."],
        [3, "The terms of the providers do not clearly allow automated use of a subscription. Unless you allowed it, the policy says no:", "reasons"],
        [4, "The model on this computer is left. Its adapter talks to the local server.", {ollama: "play"}],
        [5, "The steps run. If the computer is switched off now, the run can go on later from here.", {ollama: "play"}],
        [6, "In the morning the finished file is in the history, with its inputs and prompts.", {ollama: "done"}],
      ]],
    ],
  },
  tr: {
    stations: [["İstek", "requests-and-policy", "İstek ve politika"], ["Orkestrasyon", "architecture", "Mimari"], ["Çözümleyici", "choosing-a-model", "Model seçimi"],
      ["Politika", "requests-and-policy", "İstek ve politika"], ["Uyarlayıcı", "providers", "Yapay zekâ araçları"], ["İşçi", "architecture", "Mimari"], ["Sonuç", "reading-results", "Sonuçları okuma"]],
    play: "Oynat", again: "Yeniden oynat", pause: "Duraklat", back: "Geri", next: "İleri", choose: "Bir istek seçin", way: "İsteğin yolu", more: "Ayrıntısı:",
    states: {out: "reddedildi", play: "çalışıyor", limit: "sınıra ulaştı", done: "bitirdi"}, place: (n) => `${n}. sırada`,
    note: "Sıra ve nedenler, bu dört aracın bulunduğu bir bilgisayar için Mehteran'ın kendi kodundan gelir. Süreler yalnızca örnektir.",
    examples: [
      ["message", "Projede bir mesaj", [
        [0, "“Otomatik” seçimiyle bir mesaj gönderirsiniz. İstek bu projede dosya değiştirebilir, ek ücretli hiçbir şey kullanamaz."],
        [1, "Sohbet, değişiklikleri sonra geri alabilmeniz için klasörün durumunu saklar."],
        [2, "Çözümleyici araçları sizin sıranıza dizer. Puan vermez, hiçbir modele sormaz.", "order"],
        [3, "Politika her araç için gizliliğe, ücrete ve haklara bakar. Dördü de bu işi yapabilir.", "order"],
        [4, "Sıranın başında Claude Code var. Uyarlayıcısı bu aracın nasıl başlatılacağını ve çıktısının nasıl okunacağını bilir.", {claude: "play"}],
        [5, "İşçi aracı başlatır ve metni yazıldıkça iletir. Korumalar her dosyayı ve her komutu denetler.", {claude: "play"}],
        [6, "Yanıt, değişen dosyaları söyler. “Geri al” onları eski hâline döndürür.", {claude: "done"}],
      ]],
      ["limit", "Yarı yolda kullanım sınırı", [
        [0, "Aynı mesaj. Bu kez ilk araç işin sonuna varamayacak."],
        [3, "Dört araç da bu işi sizin sıranızla yapabilir.", "order", "message"],
        [5, "Claude Code çalışıyor: biraz metin yazdı ve iki dosya değiştirdi.", {claude: "play"}],
        [5, "Sonra kullanım sınırını bildirir. O ana kadarki iş kalır.", {claude: "limit"}],
        [2, "Çözümleyici sırayı yeniden kurar. Sınırına ulaşan araç sıranın dışında kalır.", "order"],
        [3, "Politikaya yeniden sorulur. Sonraki araç aynı hakları ya da daha azını alır, hiçbir zaman fazlasını almaz.", "order"],
        [5, "Codex sürdürür. Konuşmayı, metni, adımları ve değişen dosyaların adlarını alır.", {claude: "limit", codex: "play"}],
        [6, "Tek bir yanıt ve işi kimin kimden devraldığını söyleyen bir satır. “Geri al” ikisinin değişikliklerini de geri alır.", {claude: "limit", codex: "done"}],
      ]],
      ["local", "Yalnızca bu bilgisayar", [
        [0, "Bu sohbet yalnızca bu bilgisayardaki modellere açık. İstek bu sınırı yolun sonuna kadar taşır."],
        [1, "Sınırı yolda kimse genişletemez: ne bir görev, ne başka bir model, ne de sonraki bir adım."],
        [2, "“Otomatik” artık yalnızca bu bilgisayardaki modellere bakar.", {ollama: "1"}],
        [3, "Başka bir aracı adıyla seçseydiniz politika onu reddeder ve nedenini söylerdi:", "reasons"],
        [5, "Yerel model çalışır. Metniniz bilgisayardan çıkmaz.", {ollama: "play"}],
        [6, "Yanıt hazır ve dışarıya hiçbir şey gönderilmedi.", {ollama: "done"}],
      ]],
      ["night", "Gece bir zamanlama", [
        [0, "Saat 03.00 ve bir iş akışı kendiliğinden başlar. İstek, başında kimsenin olmadığını söyler."],
        [1, "Motor iş akışının bir kopyasını saklar ve her adımı, öncekiler bitince başlatır."],
        [3, "Sağlayıcıların koşulları aboneliğin otomatik kullanımına açıkça izin vermiyor. Siz izin vermediyseniz politika hayır der:", "reasons"],
        [4, "Geriye bu bilgisayardaki model kalır. Uyarlayıcısı yerel sunucuyla konuşur.", {ollama: "play"}],
        [5, "Adımlar çalışır. Bilgisayar şimdi kapansa çalıştırma sonra buradan sürdürülebilir.", {ollama: "play"}],
        [6, "Sabah, bitmiş dosya girdileri ve istemleriyle birlikte geçmiştedir.", {ollama: "done"}],
      ]],
    ],
  },
};

/** {tool: its state at this moment}: a number is its place in the order. */
function tools(example, [, , shows, from]) {
  const {order, refused} = decided[from || example];
  if (shows === "order" || shows === "reasons") {
    return Object.fromEntries(TOOLS.map(([tool]) => [tool, refused[tool] ? "out" : order.includes(tool) ? String(order.indexOf(tool) + 1) : "limit"]));
  }
  return shows || {};
}

export default function RequestPlayer({lang}) {
  const t = TEXT[lang];
  const {withBaseUrl} = useBaseUrlUtils();
  const [chosen, choose] = useState(0);
  const [at, go] = useState(0);
  const [playing, play] = useState(false);
  const stage = useRef(null);
  const touched = useRef(false);  // the reader has used it: it does not begin by itself any more
  const [example, , moments] = t.examples[chosen];
  const moment = moments[at];
  const [station, text, shows] = moment;
  const now = tools(example, moment);
  const ended = at === moments.length - 1;

  useEffect(() => {  // it begins once, when the reader gets to it, and not for a reader who wants less motion
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) { return undefined; }
    const seen = new IntersectionObserver(([entry]) => { if (entry.isIntersecting) { seen.disconnect(); if (!touched.current) { play(true); } } }, {threshold: .5});
    seen.observe(stage.current);
    return () => seen.disconnect();
  }, []);
  useEffect(() => {
    if (!playing) { return undefined; }
    const timer = setTimeout(() => (ended ? play(false) : go(at + 1)), SECONDS * 1000);
    return () => clearTimeout(timer);
  }, [playing, at, chosen, ended]);

  const jump = (to) => { touched.current = true; play(false); go(Math.max(0, Math.min(to, moments.length - 1))); };
  const begin = (i) => { jump(0); choose(i); play(!window.matchMedia("(prefers-reduced-motion: reduce)").matches); };
  const toggle = () => { touched.current = true; if (ended && !playing) { go(0); } play(!playing); };
  const reason = shows === "reasons" && first(Object.values(decided[example].refused)[0][lang]);
  const [, page, title] = t.stations[station];
  return (
    <div className={styles.player} ref={stage}>
      <div className={styles.examples} role="group" aria-label={t.choose}>
        {t.examples.map(([name, label], i) => <button type="button" key={name} aria-pressed={i === chosen} onClick={() => begin(i)}>{label}</button>)}
      </div>
      <div className={styles.stage}>
        <ol className={styles.way} aria-label={t.way} style={{"--at": station}}>
          {t.stations.map(([name], i) => {
            const to = moments.findIndex(([there]) => there === i);
            return (
              <li key={name} className={i === station ? styles.here : i < station ? styles.passed : undefined}>
                <button type="button" disabled={to < 0} aria-current={i === station ? "step" : undefined} onClick={() => jump(to)}>{name}</button>
              </li>
            );
          })}
        </ol>
        <ul className={styles.band}>
          {TOOLS.map(([tool, figure, name]) => {
            const state = now[tool] || "";
            const place = Number(state);
            return (
              <li key={tool} data-state={place ? "ready" : state || "quiet"}>
                <span className={styles.figure}><i style={{"--player": `url("${withBaseUrl(`/assets/band/${figure}.svg`)}")`}} aria-hidden="true" /></span>
                <b>{name[lang] || name}</b>
                <span className={styles.state}>{place ? t.place(place) : t.states[state] || " "}</span>
              </li>
            );
          })}
        </ul>
        <div className={styles.says}>
          <div aria-live="polite" aria-busy={playing}>
            <h3>{t.stations[station][0]}</h3>
            <p>{text}</p>
            {reason && <blockquote>{reason}</blockquote>}
          </div>
          <div className={styles.under}>
            <div className={styles.buttons}>
              <button type="button" onClick={toggle}>{playing ? t.pause : ended ? t.again : t.play}</button>
              <button type="button" aria-disabled={at === 0} onClick={() => jump(at - 1)}>{t.back}</button>
              <button type="button" aria-disabled={ended} onClick={() => jump(at + 1)}>{t.next}</button>
            </div>
            <span>{t.more} <Link to={`/docs/reference/${page}/`}>{title}</Link></span>
          </div>
        </div>
      </div>
      <p className={styles.note}>{t.note}</p>
    </div>
  );
}
