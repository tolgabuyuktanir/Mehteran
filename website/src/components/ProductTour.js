// The product tour of the start page: six stops that the visitor clicks through, each a real screen with example data
// (website/tour/shots.py takes the pictures). A link to #tour-<stop>, such as the footer's, opens that stop.
import {useEffect, useRef, useState} from "react";
import Link from "@docusaurus/Link";
import {useLocation} from "@docusaurus/router";
import {useBaseUrlUtils} from "@docusaurus/useBaseUrl";
import useDocusaurusContext from "@docusaurus/useDocusaurusContext";
import styles from "./ProductTour.module.css";

export const STOPS = ["choose", "run", "approve", "result", "chat", "project"];

const TEXT = {
  en: {
    label: "Product tour", eyebrow: "Product tour", title: "Look around before you install.",
    lede: "One example in six screens: a team checks its proposal against a tender. The screens are the real app; the documents and answers are examples.",
    back: "Back", next: "Next", of: (n) => `Step ${n} of ${STOPS.length}`,
    stops: {
      choose: {tab: "Choose", title: "Say what you need", text: "Write it in your own words. Workflows that fit show at once. When none fits, your own AI tool builds one.",
        alt: "The library: a sentence is written, and two workflows that fit are shown below it", to: "/docs/build/build-a-workflow/", link: "How to describe a workflow"},
      run: {tab: "Run", title: "Give the files and start", text: "Before you start, you see how many model calls the run makes and which tool answers them.",
        alt: "The Run section of the RFP compliance matrix with two files chosen, next to the start button: 3 calls, Claude Code", to: "/docs/use/run-a-workflow/", link: "Run a workflow"},
      approve: {tab: "Approve", title: "You have the last word", text: "The workflow stops where a person must decide. Your comment goes into the next step.",
        alt: "The workflow diagram waits at the approval step; the comment says that requirement R1 is met", to: "/docs/build/step-types/", link: "All step types"},
      result: {tab: "Get the result", title: "A finished file, not a chat answer", text: "Read it, compare it with an earlier run, or save it as Word. Every step and every prompt stays in the history.",
        alt: "The finished report with its risks and fixes; beside it the eight steps and the inputs", to: "/docs/use/results/", link: "Results and history"},
      chat: {tab: "Chat", title: "One conversation, all your models", text: "Start with Claude and ask Codex for a second opinion in the same conversation. Both know what was said, and share one memory that you control.",
        alt: "Claude Code answers with a table and suggests a fact for the memory; Codex CLI names two points that are missing", to: "/docs/use/chat/", link: "Chat and the shared memory"},
      project: {tab: "Projects", title: "Works in your folder, and can be undone", text: "A project is a folder on your disk with its chats. Under each reply you see the files that changed, line by line. One click takes the changes back.",
        alt: "Claude Code changed two files of the proposal; the changed line is shown, with the Undo button above it", to: "/docs/reference/projects/", link: "How projects work"},
    },
  },
  tr: {
    label: "Ürün turu", eyebrow: "Ürün turu", title: "Kurmadan önce içini gezin.",
    lede: "Altı ekranda tek bir örnek: bir ekip, teklifini ihale şartnamesiyle karşılaştırıyor. Ekranlar gerçek uygulamadan; belgeler ve yanıtlar örnektir.",
    back: "Geri", next: "İleri", of: (n) => `${STOPS.length} adımdan ${n}.`,
    stops: {
      choose: {tab: "Seçin", title: "Ne istediğinizi söyleyin", text: "Kendi sözlerinizle yazın. Uyan iş akışları hemen görünür. Uyan yoksa kendi yapay zekâ aracınız yenisini kurar.",
        alt: "Kitaplık: bir cümle yazılmış, altında uyan iş akışları görünüyor", to: "/docs/build/build-a-workflow/", link: "İş akışını anlatarak oluşturma"},
      run: {tab: "Çalıştırın", title: "Dosyaları verin, başlatın", text: "Başlatmadan önce kaç model çağrısı yapılacağını ve onları hangi aracın yanıtlayacağını görürsünüz.",
        alt: "İhale şartnamesi uyum matrisinin Çalıştır bölümü: iki dosya seçilmiş, başlatma düğmesinin yanında 3 çağrı ve Claude Code yazıyor", to: "/docs/use/run-a-workflow/", link: "İş akışı çalıştırma"},
      approve: {tab: "Onaylayın", title: "Son söz sizin", text: "İş akışı, bir kişinin karar vermesi gereken yerde durur. Yorumunuz sonraki adıma gider.",
        alt: "İş akışı çizimi onay adımında bekliyor; yorumda R1 şartının karşılandığı yazıyor", to: "/docs/build/step-types/", link: "Bütün adım türleri"},
      result: {tab: "Sonucu alın", title: "Sohbet yanıtı değil, bitmiş dosya", text: "Okuyun, önceki bir çalıştırmayla karşılaştırın ya da Word olarak kaydedin. Her adım ve her istem geçmişte kalır.",
        alt: "Riskleri ve düzeltmeleriyle bitmiş rapor; yanında sekiz adım ve girdiler", to: "/docs/use/results/", link: "Sonuçlar ve geçmiş"},
      chat: {tab: "Sohbet", title: "Bir sohbet, bütün modelleriniz", text: "Claude ile başlayın, aynı sohbette Codex'ten ikinci görüş isteyin. İkisi de konuşulanı bilir ve sizin yönettiğiniz tek bir belleği paylaşır.",
        alt: "Claude Code bir tabloyla yanıtlıyor ve bellek için bir bilgi öneriyor; Codex CLI eksik iki noktayı söylüyor", to: "/docs/use/chat/", link: "Sohbet ve ortak bellek"},
      project: {tab: "Projeler", title: "Kendi klasörünüzde çalışır, geri alınabilir", text: "Proje, diskinizdeki bir klasör ve onun sohbetleridir. Her yanıtın altında değişen dosyaları satır satır görürsünüz. Tek tıklama değişiklikleri geri alır.",
        alt: "Claude Code teklifin iki dosyasını değiştirmiş; değişen satır görünüyor, üstünde Geri al düğmesi var", to: "/docs/reference/projects/", link: "Projeler nasıl çalışır"},
    },
  },
};

export default function ProductTour() {
  const lang = useDocusaurusContext().i18n.currentLocale;
  const {withBaseUrl: url} = useBaseUrlUtils();
  const {hash} = useLocation();
  const [now, setNow] = useState("choose");
  const tabs = useRef({});
  const t = TEXT[lang], at = STOPS.indexOf(now);

  useEffect(() => {
    const stop = hash.replace("#tour-", "");
    if (hash.startsWith("#tour-") && STOPS.includes(stop)) {
      setNow(stop);
      document.getElementById("tour")?.scrollIntoView();  // the stop was hidden: the browser could not go to it
    }
  }, [hash]);

  const choose = (stop, focus) => {
    setNow(stop);
    const tab = tabs.current[stop];
    if (focus) tab.focus({preventScroll: true});
    tab.parentElement.scrollTo({left: tab.offsetLeft - tab.parentElement.offsetLeft - 16});  // on a phone the row is wider than the page
  };
  const keys = (e) => {
    const to = {ArrowRight: STOPS[(at + 1) % STOPS.length], ArrowLeft: STOPS[(at + STOPS.length - 1) % STOPS.length], Home: STOPS[0], End: STOPS.at(-1)}[e.key];
    if (!to) return;
    e.preventDefault();
    choose(to, true);
  };
  return (
    <section className="band" id="tour" aria-label={t.label}>
      <div className="wrap">
        <div className="section-head">
          <span className="eyebrow">{t.eyebrow}</span>
          <h2>{t.title}</h2>
          <p>{t.lede}</p>
        </div>
        <div className={styles.tabs} role="tablist" aria-label={t.label} onKeyDown={keys}>
          {STOPS.map((stop, n) => (
            <button key={stop} ref={(el) => { tabs.current[stop] = el; }} type="button" role="tab" id={`tour-tab-${stop}`} aria-controls={`tour-${stop}`}
              aria-selected={stop === now} tabIndex={stop === now ? 0 : -1} onClick={() => choose(stop)}><span aria-hidden="true">{n + 1}</span>{t.stops[stop].tab}</button>
          ))}
        </div>
        {STOPS.map((stop, n) => (
          <div key={stop} className={styles.stop} role="tabpanel" id={`tour-${stop}`} aria-labelledby={`tour-tab-${stop}`} hidden={stop !== now}>
            <div className={styles.words}>
              <h3>{t.stops[stop].title}</h3>
              <p>{t.stops[stop].text}</p>
              <Link to={t.stops[stop].to}>{t.stops[stop].link}</Link>
              <div className={styles.steps}>
                <button type="button" className="btn" disabled={n === 0} onClick={() => choose(STOPS[n - 1])}>{t.back}</button>
                {n < STOPS.length - 1
                  ? <button type="button" className="btn primary" onClick={() => choose(STOPS[n + 1])}>{t.next}</button>
                  : <Link className="btn primary" to="/docs/start/quick-start/">{lang === "tr" ? "Kuruluma geçin" : "Install Mehteran"}</Link>}
                <span className={styles.count}>{t.of(n + 1)}</span>
              </div>
            </div>
            <figure className="shot">
              <img src={url(`/assets/tour/${lang}-${stop}.jpg`)} alt={t.stops[stop].alt} width={1600} height={1000} loading="lazy" />
            </figure>
          </div>
        ))}
      </div>
    </section>
  );
}
