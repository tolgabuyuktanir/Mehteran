// The start page of the documentation: the first steps, how Mehteran works in animated figures, tasks, and the reference.
import {useState} from "react";
import Link from "@docusaurus/Link";
import {useBaseUrlUtils} from "@docusaurus/useBaseUrl";
import useDocusaurusContext from "@docusaurus/useDocusaurusContext";
import {useDocsVersion} from "@docusaurus/plugin-content-docs/client";
import CodeBlock from "@theme/CodeBlock";
import Heading from "@theme/Heading";
import groups from "../../../docs/sidebar.json";
import {sidebars} from "../../scripts/sidebars.mjs";
import RequestPlayer from "./RequestPlayer";
import styles from "./DocsHome.module.css";

const RELEASES = "https://github.com/tolgabuyuktanir/Mehteran/releases";
const page = (id) => `/docs/${id}/`;

// [page, title, what it says]; a figure of docs/assets/figures comes first in FIGURES, with its description for a screen reader.
const TEXT = {
  en: {
    title: "Mehteran documentation",
    lede: "Chat with Claude Code, Codex, Antigravity CLI and local models in one place, run your projects in their own folders, and turn repeated work into workflows.",
    start: "Quick start", how: "See how it works", npm: "With Node.js 18 or later on the computer:",
    first: "First steps",
    steps: [
      ["start/quick-start", "Install Mehteran", "Download it, unpack it and double-click one file. On Windows and Mac you need nothing else first."],
      ["start/connect-ai", "Connect your AI tools", "Sign in with Claude, ChatGPT or Google, or use a free model on this computer."],
      ["use/chat", "Start a chat", "Change the model with any message. The next one knows what was said before."],
      ["use/run-a-workflow", "Run a workflow", "Choose one of 78 templates, add your files and get a Word, PDF or HTML file."],
    ],
    news: "New in 0.5.0",
    newsItems: [
      ["reference/handover", "Another model goes on at a usage limit", "With an automatic choice, the next model of your order takes over, in a chat and in a team."],
      ["reference/parallel-work", "Several chats in one folder", "Each one works at the same time, and their changes come together line by line."],
      ["use/toolbox", "A library that comes with Mehteran", "Skills, plugins and ready hooks, without a download."],
    ],
    changes: "All changes",
    inside: "How it works",
    insideLede: "Mehteran writes no answer itself. It leads your AI tools like a band and gives the sign: who may play, who begins, and who goes on. Every request takes the same way.",
    closer: "A closer look",
    closerLede: "Each figure shows one part from the inside. Its page explains the rules and names the code.",
    read: "Read the page:",
    figures: [
      ["processes", "reference/architecture", "Architecture", "Which programs run on your computer, and what they say to each other", "The page in the browser talks to the Mehteran server; a worker starts the tool for each call, and the tool talks to its model"],
      ["second-chat", "reference/parallel-work", "Parallel work", "Two chats change the same folder without losing a line", "Chat A works in the folder, chat B in a copy; when B ends, its changes are joined into the folder line by line"],
      ["handover", "reference/handover", "Handover", "Another model goes on when a usage limit is reached", "The first tool meets its usage limit; Mehteran asks four questions and passes the text, the steps and the changed files to the next tool"],
      ["run-graph", "reference/how-a-run-works", "A workflow run", "Steps run in parallel, wait for a person and go on after a stop", "A document is read, two models work on it at the same time, the results are merged, a person approves, and a file is saved"],
      ["memory-flow", "reference/memory", "Memory", "How a fact comes in, and which model receives it", "Facts that you write or approve go into the memory; models at a provider and local models receive different parts of it"],
      ["command", "reference/security", "Security", "What is checked before a model may run a command", "Questions that a command passes one after another until it is refused, runs, or waits for your answer"],
    ],
    tasks: "What do you want to do?",
    taskItems: [
      ["use/projects", "Work in a folder with its own rules"], ["use/team", "Let several models work on one message"],
      ["build/build-a-workflow", "Build your own workflow"], ["reference/schedules", "Run a workflow on a schedule"],
      ["use/toolbox", "Add a connection, skill, plugin or hook"], ["reference/undo", "Undo what a model changed"],
      ["use/local-models", "Use a model on this computer"], ["use/own-agents", "Add an agent of your own"],
      ["help/command-line", "Use Mehteran in the terminal"], ["help/your-data", "Find where my data is"],
      ["start/provider-terms", "Check what my subscription allows"], ["help/troubleshooting", "Solve a problem"],
    ],
    reference: "Reference",
    referenceLede: "Every setting, field, command and limit.",
  },
  tr: {
    title: "Mehteran belgeleri",
    lede: "Claude Code, Codex, Antigravity CLI ve yerel modellerle tek bir yerde sohbet edin, projelerinizi kendi klasörlerinde yürütün, tekrarladığınız işi iş akışına çevirin.",
    start: "Hızlı başlangıç", how: "Nasıl çalıştığını görün", npm: "Bilgisayarda Node.js 18 ya da sonrası varsa:",
    first: "İlk adımlar",
    steps: [
      ["start/quick-start", "Mehteran'ı kurun", "Zip dosyasını indirip açın ve tek bir dosyaya çift tıklayın. Windows ve Mac'te önceden başka bir şey gerekmez."],
      ["start/connect-ai", "Yapay zekâ araçlarınızı bağlayın", "Claude, ChatGPT ya da Google hesabınızla giriş yapın veya bu bilgisayarda ücretsiz bir model kullanın."],
      ["use/chat", "Sohbet başlatın", "Modeli her mesajda değiştirebilirsiniz. Sonraki model daha önce konuşulanları bilir."],
      ["use/run-a-workflow", "İş akışı çalıştırın", "78 şablondan birini seçin, dosyalarınızı ekleyin; Word, PDF ya da HTML dosyası alın."],
    ],
    news: "0.5.0 sürümünde yeni",
    newsItems: [
      ["reference/handover", "Kullanım sınırında işi başka model sürdürür", "Otomatik seçimde işi, sohbette ve takımda, sıranızdaki sonraki model devralır."],
      ["reference/parallel-work", "Aynı klasörde birkaç sohbet", "Hepsi aynı anda çalışır, değişiklikleri satır satır birleşir."],
      ["use/toolbox", "Mehteran'la gelen kitaplık", "Beceriler, eklentiler ve hazır kancalar; indirme gerekmez."],
    ],
    changes: "Bütün değişiklikler",
    inside: "Nasıl çalışır?",
    insideLede: "Mehteran kendisi yanıt yazmaz. Araçlarınızı bir mehter takımı gibi yönetir ve işareti verir: kim çalabilir, kim başlar, kim sürdürür. Her istek aynı yoldan geçer.",
    closer: "Daha yakından",
    closerLede: "Her çizim bir parçayı içeriden gösterir. Sayfası kuralları anlatır ve kodun yerini söyler.",
    read: "Sayfayı okuyun:",
    figures: [
      ["processes", "reference/architecture", "Mimari", "Bilgisayarınızda hangi programlar çalışır ve birbirlerine ne söyler", "Tarayıcıdaki sayfa Mehteran sunucusuyla konuşur; her çağrı için bir işçi aracı başlatır, araç da modeliyle konuşur"],
      ["second-chat", "reference/parallel-work", "Paralel çalışma", "İki sohbet aynı klasörü tek satır kaybetmeden değiştirir", "A sohbeti klasörde, B sohbeti bir kopyada çalışır; B bitince değişiklikleri klasöre satır satır birleştirilir"],
      ["handover", "reference/handover", "Devir", "Kullanım sınırına ulaşılınca işi başka bir model sürdürür", "İlk araç kullanım sınırına ulaşır; Mehteran dört soruya bakar ve metni, adımları ve değişen dosyaları sonraki araca verir"],
      ["run-graph", "reference/how-a-run-works", "İş akışı çalıştırması", "Adımlar paralel çalışır, bir kişinin onayını bekler ve durunca kaldığı yerden sürer", "Belge okunur, iki model aynı anda çalışır, sonuçlar birleşir, bir kişi onaylar ve dosya kaydedilir"],
      ["memory-flow", "reference/memory", "Bellek", "Bir bilgi nasıl girer ve hangi model onu alır", "Yazdığınız ya da onayladığınız bilgiler belleğe girer; sağlayıcıdaki modeller ve yerel modeller belleğin farklı kısımlarını alır"],
      ["command", "reference/security", "Güvenlik", "Bir model komut çalıştırmadan önce neler denetlenir", "Bir komutun reddedilene, çalışana ya da cevabınızı bekleyene kadar sırayla geçtiği sorular"],
    ],
    tasks: "Ne yapmak istiyorsunuz?",
    taskItems: [
      ["use/projects", "Kendi kuralları olan bir klasörde çalışmak"], ["use/team", "Tek mesajda birkaç modeli çalıştırmak"],
      ["build/build-a-workflow", "Kendi iş akışımı oluşturmak"], ["reference/schedules", "İş akışını zamanlamak"],
      ["use/toolbox", "Bağlantı, beceri, eklenti ya da kanca eklemek"], ["reference/undo", "Modelin değiştirdiğini geri almak"],
      ["use/local-models", "Bu bilgisayardaki bir modeli kullanmak"], ["use/own-agents", "Kendi ajanımı eklemek"],
      ["help/command-line", "Mehteran'ı terminalde kullanmak"], ["help/your-data", "Verilerimin yerini bulmak"],
      ["start/provider-terms", "Aboneliğimin neye izin verdiğine bakmak"], ["help/troubleshooting", "Bir sorunu çözmek"],
    ],
    reference: "Başvuru",
    referenceLede: "Bütün ayarlar, alanlar, komutlar ve sınırlar.",
  },
};

function Figures({t, lang}) {
  const [shown, show] = useState(0);
  const {withBaseUrl} = useBaseUrlUtils();
  const [file, id, title, , alt] = t.figures[shown];
  return (
    <div className={styles.figures}>
      <ul className={styles.choices}>
        {t.figures.map(([name, , label, text], i) => (
          <li key={name}>
            <button type="button" aria-pressed={i === shown} onClick={() => show(i)}><b>{label}</b><span>{text}</span></button>
          </li>
        ))}
      </ul>
      <div className={styles.figure}>
        <div className={styles.picture} tabIndex={0} role="group" aria-label={title}><img key={file} src={withBaseUrl(`/assets/figures/${file}-${lang}.svg`)} alt={alt} /></div>
        <p aria-live="polite">{t.read} <Link to={page(id)}>{title}</Link></p>
      </div>
    </div>
  );
}

export default function DocsHome() {
  const lang = useDocusaurusContext().i18n.currentLocale;
  const {docs} = useDocsVersion();
  const t = TEXT[lang];
  return (
    <article className={styles.home}>
      <header className={styles.top}>
        <div>
          <Heading as="h1">{t.title}</Heading>
          <p className={styles.lede}>{t.lede}</p>
          <div className={styles.actions}>
            <Link className={styles.primary} to={page("start/quick-start")}>{t.start}</Link>
            <a className={styles.secondary} href="#inside">{t.how}</a>
          </div>
          <div className={styles.npm}><span>{t.npm}</span><CodeBlock language="bash">npx mehteran</CodeBlock></div>
        </div>
        <span className={styles.player} aria-hidden="true" />
      </header>

      <Heading as="h2" id="first-steps">{t.first}</Heading>
      <ol className={styles.steps}>
        {t.steps.map(([id, title, text]) => <li key={id}><Link to={page(id)}>{title}</Link><p>{text}</p></li>)}
      </ol>

      <section className={styles.news}>
        <div><Heading as="h2" id="new">{t.news}</Heading><Link href={RELEASES}>{t.changes}</Link></div>
        <ul>{t.newsItems.map(([id, title, text]) => <li key={id}><Link to={page(id)}>{title}</Link><p>{text}</p></li>)}</ul>
      </section>

      <Heading as="h2" id="inside">{t.inside}</Heading>
      <p className={styles.under}>{t.insideLede}</p>
      <div className={styles.request}><RequestPlayer lang={lang} /></div>
      <Heading as="h3" id="closer" className={styles.closer}>{t.closer}</Heading>
      <p className={styles.under}>{t.closerLede}</p>
      <Figures t={t} lang={lang} />

      <Heading as="h2" id="tasks">{t.tasks}</Heading>
      <ul className={styles.tasks}>{t.taskItems.map(([id, text]) => <li key={id}><Link to={page(id)}>{text}</Link></li>)}</ul>

      <Heading as="h2" id="reference">{t.reference}</Heading>
      <p className={styles.under}>{t.referenceLede}</p>
      <div className={styles.reference}>
        {sidebars(groups, lang).reference.map(({label, items}) => (
          <section key={label}>
            <h3>{label}</h3>
            <ul>{items.map((id) => <li key={id}><Link to={page(id)}>{docs[id].title}</Link></li>)}</ul>
          </section>
        ))}
      </div>
    </article>
  );
}
