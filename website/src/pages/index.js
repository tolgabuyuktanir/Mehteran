import Link from "@docusaurus/Link";
import {useBaseUrlUtils} from "@docusaurus/useBaseUrl";
import useBrokenLinks from "@docusaurus/useBrokenLinks";
import useDocusaurusContext from "@docusaurus/useDocusaurusContext";
import Layout from "@theme/Layout";
import FolderPlayer from "../components/FolderPlayer";
import ProductTour, {STOPS} from "../components/ProductTour";
import RequestPlayer from "../components/RequestPlayer";

const TITLE = {en: "Chat, projects and AI workflows on your own computer", tr: "Kendi bilgisayarınızda sohbet, projeler ve yapay zekâ iş akışları"};
const DESCRIPTION = {
  en: "Mehteran puts the AI tools you already use in one place on your computer: Claude Code, Codex, Antigravity CLI and local models. Chat with all of them in one conversation, run your projects in your own folders, and turn a job that you repeat into a workflow. No API bill, no account of its own.",
  tr: "Mehteran, zaten kullandığınız yapay zekâ araçlarını bilgisayarınızda bir araya getirir: Claude Code, Codex, Antigravity CLI ve yerel modeller. Hepsiyle tek bir sohbette konuşun, projelerinizi kendi klasörlerinizde yürütün, tekrarladığınız işi iş akışına çevirin. API faturası yok, kendi hesabı yok.",
};

const SECTIONS = ["start", "chat", "way", "parallel", "features", "how", "tour", ...STOPS.map((stop) => `tour-${stop}`), "tools", "workflow-tour", "templates", "results", "privacy"];

// The start page keeps its two languages side by side, so that a change of one shows the other to change.
const useLocale = () => useDocusaurusContext().i18n.currentLocale;
const En = ({children}) => (useLocale() === "en" ? children : null);
const Tr = ({children}) => (useLocale() === "tr" ? children : null);

export default function Home() {
  const locale = useLocale();
  const {withBaseUrl: url} = useBaseUrlUtils();
  const links = useBrokenLinks();
  SECTIONS.forEach((id) => links.collectAnchor(id));  // the build checks the links to these sections
  return (
    <Layout title={TITLE[locale]} description={DESCRIPTION[locale]}>
      <main className="home">
        <section className="intro">
          <div className="wrap">
            <div>
              <span className="eyebrow"><En>Chat · Projects · Workflows</En><Tr>Sohbet · Projeler · İş akışları</Tr></span>
              <h1> <En>All your AI tools, together on <em>your</em> computer.</En> <Tr>Bütün yapay zekâ araçlarınız, <em>kendi</em> bilgisayarınızda bir arada.</Tr> </h1>
              <En><p className="lede">Chat with Claude Code, Codex, Antigravity CLI and local models in one conversation. Run your projects in your own folders: every model knows the rules and where the work stands. And turn a job that you repeat into a workflow that reads, asks, checks and saves a Word or PDF file. Mehteran itself costs nothing: you use the plans you already have, within their terms.</p></En>
              <Tr><p className="lede">Claude Code, Codex, Antigravity CLI ve yerel modellerle tek bir sohbette konuşun. Projelerinizi kendi klasörlerinizde yürütün: her model kuralları ve işin nerede durduğunu bilir. Tekrarladığınız işi de okuyan, soran, kontrol eden ve Word ya da PDF kaydeden bir iş akışına çevirin. Mehteran'ın kendisi ücretsizdir: zaten sahip olduğunuz planları, onların koşulları içinde kullanırsınız.</p></Tr>
              <div className="cta">
                <a className="btn primary" href="#start"> <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M12 3v12m0 0l-4.5-4.5M12 15l4.5-4.5M4 19h16" /></svg> <En>Get started</En><Tr>Başlayın</Tr> </a>
                <a className="btn" href="#tour"><En>Take the tour</En><Tr>Turu gezin</Tr></a>
                <Link className="btn" to="/docs/"><En>Read the docs</En><Tr>Belgeleri okuyun</Tr></Link>
              </div>
              <En><p className="hero-note">macOS, Windows and Linux · 78 ready-made templates · 18 interface languages</p></En>
              <Tr><p className="hero-note">macOS, Windows ve Linux · 78 hazır şablon · 18 arayüz dili</p></Tr>
              <En><p className="hero-note"><b>New in 0.5.0:</b> when a usage limit is reached, <Link to="/docs/reference/handover/">the next model takes over</Link>, and <Link to="/docs/reference/parallel-work/">several chats work in one folder</Link>.</p></En>
              <Tr><p className="hero-note"><b>0.5.0 sürümünde yeni:</b> kullanım sınırına ulaşılınca <Link to="/docs/reference/handover/">işi sonraki model devralır</Link> ve <Link to="/docs/reference/parallel-work/">birkaç sohbet aynı klasörde çalışır</Link>.</p></Tr>
            </div>
            <figure className="shot" style={{margin: 0}}>
              <div className="bar">
                <i />
                <i />
                <i />
                <span>127.0.0.1:8766</span>
              </div>
              <En><video src={url("/assets/video/literature-en.mp4")} poster={url("/assets/video/literature-en.jpg")} controls playsInline preload="none" width={1920} height={1080} aria-label="Three papers, two models, one checked report: the papers are read in parallel, Claude writes the synthesis, Codex checks every citation, and the report is saved as Word, HTML and Markdown" /></En>
              <Tr><video src={url("/assets/video/literature-tr.mp4")} poster={url("/assets/video/literature-tr.jpg")} controls playsInline preload="none" width={1920} height={1080} aria-label="Üç makale, iki model, denetlenmiş bir rapor: makaleler paralel okunur, sentezi Claude yazar, Codex her atfı denetler, rapor Word, HTML ve Markdown olarak kaydedilir" /></Tr>
            </figure>
          </div>
        </section>
        <div className="tools">
          <div className="wrap">
            <En><span className="label">Works with</span></En>
            <Tr><span className="label">Birlikte çalıştığı araçlar</span></Tr>
            <span className="chip"><span className="dot" />Claude Code</span>
            <span className="chip"><span className="dot" />Codex CLI</span>
            <span className="chip"><span className="dot" />Antigravity CLI</span>
            <span className="chip"><span className="dot pen" />Ollama</span>
            <span className="chip"><span className="dot pen" />LM Studio</span>
            <span className="chip"><span className="dot pen" />llama.cpp</span>
            <span className="chip"><span className="dot gold" />Gemini CLI <En><small>API key</small></En><Tr><small>API anahtarı</small></Tr></span>
          </div>
        </div>
        <section className="band" id="start">
          <div className="wrap">
            <div className="start">
              <En><h2>Quick start</h2></En>
              <Tr><h2>Hızlı başlangıç</h2></Tr>
              <En><p>You need a Windows or Mac computer and an internet connection. You do not need to install anything else first.</p></En>
              <Tr><p>Windows ya da Mac bir bilgisayar ve internet bağlantısı yeterlidir. Önceden başka bir şey kurmanız gerekmez.</p></Tr>
              <ol>
                <En><li><b>Download</b> <a href="https://github.com/tolgabuyuktanir/Mehteran/archive/refs/heads/main.zip" style={{color: "inherit"}}>Mehteran (zip file)</a>. Your browser saves the file <code>Mehteran-main.zip</code>, usually in the Downloads folder.</li></En>
                <Tr><li><a href="https://github.com/tolgabuyuktanir/Mehteran/archive/refs/heads/main.zip" style={{color: "inherit"}}>Mehteran'ı (zip dosyası)</a> <b>indirin</b>. Tarayıcınız <code>Mehteran-main.zip</code> dosyasını kaydeder; genellikle İndirilenler klasörüne.</li></Tr>
                <En><li><b>Unpack the zip file.</b> Windows: right-click it, choose <b>Extract All…</b>, then click <b>Extract</b>. Mac: double-click it.</li></En>
                <Tr><li><b>Zip dosyasını açın.</b> Windows: dosyaya sağ tıklayın, <b>Tümünü Ayıkla…</b> seçin, sonra <b>Ayıkla</b>'ya tıklayın. Mac: dosyaya çift tıklayın.</li></Tr>
                <En><li><b>Start Mehteran.</b> In the <code>Mehteran-main</code> folder, double-click <code>Open Mehteran.bat</code> (Windows) or <code>Open Mehteran.command</code> (Mac). A window opens: keep it open while you use Mehteran.</li></En>
                <Tr><li><b>Mehteran'ı başlatın.</b> <code>Mehteran-main</code> klasöründe <code>Open Mehteran.bat</code> (Windows) ya da <code>Open Mehteran.command</code> (Mac) dosyasına çift tıklayın. Bir pencere açılır: Mehteran'ı kullandığınız sürece açık bırakın.</li></Tr>
                <En><li><b>Choose your AI account.</b> On the <b>Setup</b> tab, click <b>Claude</b>, <b>ChatGPT</b>, <b>Google</b> or <b>No subscription</b>. Mehteran then installs what it needs. This takes a few minutes.</li></En>
                <Tr><li><b>Yapay zekâ hesabınızı seçin.</b> <b>Kurulum</b> sekmesinde <b>Claude</b>, <b>ChatGPT</b>, <b>Google</b> ya da <b>Aboneliğim yok</b> seçeneğine tıklayın. Mehteran sonra gerekenleri kurar. Bu birkaç dakika sürer.</li></Tr>
                <En><li><b>Sign in.</b> When the installation is finished, click <b>Sign in with Claude</b>, <b>Sign in with ChatGPT</b> or <b>Sign in with Google</b>, then sign in on the page that opens. If you chose <b>No subscription</b>, click <b>Download the recommended model</b> instead.</li></En>
                <Tr><li><b>Giriş yapın.</b> Kurulum bitince <b>Claude ile giriş yap</b>, <b>ChatGPT ile giriş yap</b> ya da <b>Google ile giriş yap</b>'a tıklayın, sonra açılan sayfada giriş yapın. <b>Aboneliğim yok</b> seçtiyseniz bunun yerine <b>Önerilen modeli indir</b>'e tıklayın.</li></Tr>
                <En><li><b>Start your first run.</b> When <b>Setup is complete</b> appears, click <b>Go to workflows →</b>. On the card <b>Work with a document</b>, click <b>Try with a sample document</b>, then <b>Start the run</b>.</li></En>
                <Tr><li><b>İlk çalıştırmayı başlatın.</b> <b>Kurulum tamamlandı</b> yazısı çıkınca <b>İş akışlarına git →</b>'e tıklayın. <b>Bir belgeyle çalış</b> kartında <b>Örnek belgeyle deneyin</b>'e, sonra <b>Çalıştırmayı başlat</b>'a tıklayın.</li></Tr>
                <En><li><b>Get the result.</b> When the run is finished, the result appears under <b>Results</b>. To save it as a Word file, click <b>↓ Explanation (Word)</b>.</li></En>
                <Tr><li><b>Sonucu alın.</b> Çalıştırma bitince sonuç <b>Sonuçlar</b> altında görünür. Word dosyası olarak kaydetmek için <b>↓ Anlatım (Word)</b>'a tıklayın.</li></Tr>
              </ol>
              <En><p>If Windows or the Mac blocks the file, the install guide shows what to click. It also describes Linux and the other ways to install.</p></En>
              <Tr><p>Windows ya da Mac dosyayı engellerse kurulum rehberi neye tıklayacağınızı gösterir. Linux'u ve diğer kurulum yollarını da anlatır.</p></Tr>
              <En><Link className="btn" to="/docs/start/quick-start/">Read the install guide</Link></En>
              <Tr><Link className="btn" to="/docs/start/quick-start/">Kurulum rehberini okuyun</Link></Tr>
            </div>
          </div>
        </section>
        <section className="band alt" id="chat">
          <div className="wrap">
            <div className="section-head">
              <span className="eyebrow"><En>Chat and projects</En><Tr>Sohbet ve projeler</Tr></span>
              <En><h2>One conversation for all your models. One folder for each project.</h2></En>
              <Tr><h2>Bütün modelleriniz için tek sohbet. Her proje için bir klasör.</h2></Tr>
              <En><p>Use Mehteran as your daily AI app. The models work together in your folders, and you decide what they may do.</p></En>
              <Tr><p>Mehteran'ı günlük yapay zekâ uygulamanız olarak kullanın. Modeller klasörlerinizde birlikte çalışır; neler yapabileceklerine siz karar verirsiniz.</p></Tr>
            </div>
            <div className="grid">
              <article className="tile">
                <div className="icon">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <path d="M4 5.5h11a1.5 1.5 0 0 1 1.5 1.5v6a1.5 1.5 0 0 1-1.5 1.5H9l-3.5 3v-3H4A1.5 1.5 0 0 1 2.5 13V7A1.5 1.5 0 0 1 4 5.5z" />
                    <path d="M16.5 9h3A1.5 1.5 0 0 1 21 10.5v6a1.5 1.5 0 0 1-1.5 1.5H19v3l-3.5-3H12" />
                  </svg>
                </div>
                <En><h3>Every model, one conversation</h3></En>
                <Tr><h3>Bütün modeller, tek sohbet</h3></Tr>
                <En><p>Start with Claude Code, ask Codex for a second opinion, go on with a local model. Each one gets what was said before, and all of them share one memory that you control.</p></En>
                <Tr><p>Claude Code ile başlayın, Codex'ten ikinci görüş isteyin, yerel bir modelle devam edin. Her biri önce konuşulanları alır ve hepsi sizin yönettiğiniz tek bir belleği paylaşır.</p></Tr>
                <Link to="/docs/use/chat/"><En>Chat</En><Tr>Sohbet</Tr></Link>
              </article>
              <article className="tile">
                <div className="icon">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <path d="M3 7.5A1.5 1.5 0 0 1 4.5 6H9l2 2h8.5A1.5 1.5 0 0 1 21 9.5v8a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5z" />
                    <path d="M8 13h8M8 16h5" />
                  </svg>
                </div>
                <En><h3>Projects that remember</h3></En>
                <Tr><h3>Hatırlayan projeler</h3></Tr>
                <En><p>A project is a folder with its chats. Its rules, its status and its decisions are plain files in the folder, so a decision made with Claude is found by Codex in the next chat.</p></En>
                <Tr><p>Proje, bir klasör ve onun sohbetleridir. Kuralları, durumu ve kararları klasördeki düz dosyalardır. Claude ile verilen bir kararı sonraki sohbette Codex bulur.</p></Tr>
                <Link to="/docs/use/projects/"><En>Projects</En><Tr>Projeler</Tr></Link>
              </article>
              <article className="tile">
                <div className="icon gold">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <path d="M12 3l7.5 3v5.5c0 4.5-3.2 8-7.5 9.5-4.3-1.5-7.5-5-7.5-9.5V6z" />
                    <path d="M9 12l2 2 4-4" />
                  </svg>
                </div>
                <En><h3>You decide what it may do</h3></En>
                <Tr><h3>Neler yapabileceğine siz karar verirsiniz</h3></Tr>
                <En><p>Choose the mode: Plan, Manual, Accept edits or Auto. A command waits on a card until you allow it. Under each reply you see the changed lines, and one click undoes them.</p></En>
                <Tr><p>Modu seçin: Plan, Manuel, Düzenlemeleri kabul et ya da Otomatik. Bir komut, siz izin verene kadar bir kartta bekler. Her yanıtın altında değişen satırları görürsünüz; tek tıklama onları geri alır.</p></Tr>
                <En><Link to="/docs/use/chat/#what-the-model-may-do-the-mode">The modes</Link></En>
                <Tr><Link to="/docs/use/chat/#modelin-yapabilecekleri-mod">Modlar</Link></Tr>
              </article>
              <article className="tile">
                <div className="icon gold">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <rect x="3" y="8" width="18" height="11.5" rx="1.8" />
                    <path d="M9 8V6a1.5 1.5 0 0 1 1.5-1.5h3A1.5 1.5 0 0 1 15 6v2M3 13h18" />
                  </svg>
                </div>
                <En><h3>One toolbox for all models</h3></En>
                <Tr><h3>Bütün modeller için tek araç kutusu</h3></Tr>
                <En><p>Add a connection, a skill, a plugin or a hook once. Claude Code, Codex, Antigravity CLI and the local models that can call tools all use it.</p></En>
                <Tr><p>Bir bağlantıyı, beceriyi, eklentiyi ya da kancayı bir kez ekleyin. Claude Code, Codex, Antigravity CLI ve araç çağırabilen yerel modeller hepsini kullanır.</p></Tr>
                <Link to="/docs/use/toolbox/"><En>The toolbox</En><Tr>Araç kutusu</Tr></Link>
              </article>
            </div>
          </div>
        </section>
        <section className="band" id="way">
          <div className="wrap">
            <div className="section-head">
              <span className="eyebrow"><En>Orchestration</En><Tr>Orkestrasyon</Tr></span>
              <En><h2>It plays nothing itself. It gives the sign.</h2></En>
              <Tr><h2>Kendisi çalmaz. İşareti verir.</h2></Tr>
              <En><p>A mehter is the Ottoman military band, and Mehteran leads your AI tools like one. Your order and your rules decide which tool may work, which one begins, and which one goes on when a usage limit is reached. <Link to="/docs/reference/architecture/">See the architecture</Link></p></En>
              <Tr><p>Mehter, Osmanlı askerî bandosudur; Mehteran da yapay zekâ araçlarınızı böyle bir takım gibi yönetir. Hangi aracın çalışabileceğine, hangisinin başlayacağına ve kullanım sınırında hangisinin süreceğine sizin sıranız ve kurallarınız karar verir. <Link to="/docs/reference/architecture/">Mimariye bakın</Link></p></Tr>
            </div>
            <RequestPlayer lang={locale} />
          </div>
        </section>

        <section className="band alt" id="parallel">
          <div className="wrap">
            <div className="section-head">
              <span className="eyebrow"><En>Parallel work</En><Tr>Paralel çalışma</Tr></span>
              <En><h2>They all write at once. Their lines come together.</h2></En>
              <Tr><h2>Hepsi aynı anda yazar. Satırları birleşir.</h2></Tr>
              <En><p>Several chats, and several models in one chat, can change the same folder. The first one works in the folder itself, and each of the others in a copy. When one has ended, its changes come into your folder line by line.</p></En>
              <Tr><p>Birkaç sohbet, hatta tek bir sohbetteki birkaç model aynı klasörü değiştirebilir. İlki klasörün kendisinde, ötekilerin her biri bir kopyada çalışır. Biri bitirdiğinde değişiklikleri klasörünüze satır satır girer.</p></Tr>
            </div>
            <FolderPlayer lang={locale} />
          </div>
        </section>
        <section className="band" id="features">
          <div className="wrap">
            <div className="section-head">
              <span className="eyebrow"><En>Workflows</En><Tr>İş akışları</Tr></span>
              <En><h2>One good prompt is a start. A workflow does the job every time.</h2></En>
              <Tr><h2>İyi bir istem bir başlangıçtır. İş akışı ise işi her seferinde yapar.</h2></Tr>
              <En><p>For a job that you repeat, Mehteran keeps the steps: which document to read, which model to ask, what to check, who approves, and which file to deliver.</p></En>
              <Tr><p>Tekrarladığınız bir iş için Mehteran adımları saklar: hangi belge okunacak, hangi modele sorulacak, ne kontrol edilecek, kim onaylayacak, hangi dosya teslim edilecek.</p></Tr>
            </div>
            <div className="grid">
              <article className="tile">
                <div className="icon">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <circle cx="12" cy="12" r="8.5" />
                    <path d="M14.8 9.2c-.6-.9-1.6-1.4-2.8-1.4-1.6 0-2.8.8-2.8 2.1 0 3 5.8 1.5 5.8 4.3 0 1.3-1.3 2.1-3 2.1-1.3 0-2.4-.6-3-1.5M12 6v1.8m0 8.4V18" />
                  </svg>
                </div>
                <En><h3>No extra bill</h3></En>
                <Tr><h3>Ek fatura yok</h3></Tr>
                <En><p>Mehteran calls the command-line tools of your Claude, ChatGPT or Google subscription, or a model on this computer. It removes API keys from every call, so nothing is billed by accident.</p></En>
                <Tr><p>Mehteran, Claude, ChatGPT ya da Google aboneliğinizin komut satırı araçlarını veya bu bilgisayardaki bir modeli çağırır. Her çağrıdan API anahtarlarını çıkarır, böylece yanlışlıkla hiçbir şey faturalanmaz.</p></Tr>
              </article>
              <article className="tile">
                <div className="icon">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <rect x="3.5" y="4.5" width="17" height="11" rx="1.8" />
                    <path d="M8.5 19.5h7M12 15.5v4M9.5 10l1.8 1.8L15 8" />
                  </svg>
                </div>
                <En><h3>Your files stay with you</h3></En>
                <Tr><h3>Dosyalarınız sizde kalır</h3></Tr>
                <En><p>The interface runs only on 127.0.0.1. Runs, results and settings are folders on your disk. Mark a workflow "local only" and no text leaves the computer.</p></En>
                <Tr><p>Arayüz yalnızca 127.0.0.1 üzerinde çalışır. Çalıştırmalar, sonuçlar ve ayarlar diskinizdeki klasörlerdir. Bir iş akışını "yalnızca yerel" yaparsanız hiçbir metin bilgisayardan çıkmaz.</p></Tr>
              </article>
              <article className="tile">
                <div className="icon gold">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <rect x="2.5" y="4" width="6" height="5" rx="1.2" />
                    <rect x="15.5" y="4" width="6" height="5" rx="1.2" />
                    <rect x="9" y="15" width="6" height="5" rx="1.2" />
                    <path d="M8.5 6.5h7M5.5 9v3.5c0 1.4 1.1 2.5 2.5 2.5h1M18.5 9v3.5c0 1.4-1.1 2.5-2.5 2.5h-1" />
                  </svg>
                </div>
                <En><h3>Visual, but real files</h3></En>
                <Tr><h3>Görsel, ama gerçek dosyalar</h3></Tr>
                <En><p>Draw steps on a canvas: AI steps, conditions, loops over chapters, human approvals. Each workflow is one readable YAML file that you can share.</p></En>
                <Tr><p>Adımları bir tuvale çizin: yapay zekâ adımları, koşullar, bölümler üzerinde döngüler, kişi onayları. Her iş akışı, paylaşabileceğiniz okunaklı tek bir YAML dosyasıdır.</p></Tr>
              </article>
              <article className="tile">
                <div className="icon gold">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <path d="M6 3.5h8l4 4v13H6z" />
                    <path d="M14 3.5v4h4M9 12h6M9 15.5h6" />
                  </svg>
                </div>
                <En><h3>Real documents in and out</h3></En>
                <Tr><h3>Gerçek belgeler girer, çıkar</h3></Tr>
                <En><p>Reads PDF, Word, PowerPoint, Excel, EPUB, web pages, scans (OCR) and recordings (speech to text). Saves Word, PDF, Excel, PowerPoint, HTML, Markdown, EPUB, e-mail drafts, JSON and CSV.</p></En>
                <Tr><p>PDF, Word, PowerPoint, Excel, EPUB, web sayfaları, taranmış belgeler (OCR) ve ses kayıtlarını (konuşmayı yazıya çevirme) okur. Word, PDF, Excel, PowerPoint, HTML, Markdown, EPUB, e-posta taslağı, JSON ve CSV olarak kaydeder.</p></Tr>
              </article>
            </div>
          </div>
        </section>
        <section className="band alt" id="how">
          <div className="wrap">
            <div className="section-head">
              <span className="eyebrow"><En>How it works</En><Tr>Nasıl çalışır</Tr></span>
              <En><h2>Pick it, run it, keep the result.</h2></En>
              <Tr><h2>Seçin, çalıştırın, sonucu saklayın.</h2></Tr>
              <En><p>The whole app in 46 seconds, from setup to the finished files. The runs in the video are real, but shortened.</p></En>
              <Tr><p>Kurulumdan biten dosyalara, 46 saniyede bütün uygulama. Videodaki çalıştırmalar gerçektir, yalnızca kısaltılmıştır.</p></Tr>
            </div>
            <figure className="shot" style={{margin: "0 0 40px"}}>
              <En><video src={url("/assets/video/intro-en.mp4")} poster={url("/assets/video/intro-en.jpg")} controls playsInline preload="none" width={1920} height={1080} aria-label="Mehteran from start to finish: sign in or use a local model, describe what you need, pick one of the ready workflows, watch the steps run in parallel, approve, and get the finished files" /></En>
              <Tr><video src={url("/assets/video/intro-tr.mp4")} poster={url("/assets/video/intro-tr.jpg")} controls playsInline preload="none" width={1920} height={1080} aria-label="Baştan sona Mehteran: oturum açın ya da yerel bir model kullanın, ne istediğinizi anlatın, hazır iş akışlarından birini seçin, paralel çalışan adımları izleyin, onaylayın ve biten dosyaları alın" /></Tr>
            </figure>
            <div className="steps">
              <div className="step">
                <En><h3>Choose or describe</h3></En>
                <Tr><h3>Seçin ya da anlatın</h3></Tr>
                <En><p>Start from one of 78 templates, or write in a sentence what you need. Ready workflows that fit show at once; when none does, your own installed tools build and save a new one.</p></En>
                <Tr><p>78 şablondan biriyle başlayın ya da ne istediğinizi bir cümleyle yazın. Uyan hazır iş akışları hemen görünür; yoksa kendi kurulu araçlarınız yenisini kurar ve kaydeder.</p></Tr>
              </div>
              <div className="step">
                <En><h3>Run with any model</h3></En>
                <Tr><h3>İstediğiniz modelle çalıştırın</h3></Tr>
                <En><p>Before the run, Mehteran shows how many model calls it makes and where each text goes. "Automatic" picks a signed-in tool for you.</p></En>
                <Tr><p>Çalıştırmadan önce Mehteran kaç model çağrısı yapacağını ve her metnin nereye gideceğini gösterir. "Otomatik", oturum açılmış bir aracı sizin için seçer.</p></Tr>
              </div>
              <div className="step">
                <En><h3>Read, compare, export</h3></En>
                <Tr><h3>Okuyun, karşılaştırın, dışa aktarın</h3></Tr>
                <En><p>Read the result formatted, compare it with an earlier run, edit it and export it. Every run stays in the history with its inputs and prompts.</p></En>
                <Tr><p>Sonucu biçimlendirilmiş hâliyle okuyun, önceki bir çalıştırmayla karşılaştırın, düzenleyin ve dışa aktarın. Her çalıştırma girdileri ve istemleriyle birlikte geçmişte kalır.</p></Tr>
              </div>
            </div>
            <div className="split" style={{marginTop: "64px"}}>
              <div>
                <En><h3 style={{fontSize: "26px"}}>A workflow is a drawing of the real data flow</h3></En>
                <Tr><h3 style={{fontSize: "26px"}}>İş akışı, verinin gerçek yolunun çizimidir</h3></Tr>
                <ul className="ticks">
                  <En><li><span><b>Steps run in parallel</b> when they do not depend on each other.</span></li></En>
                  <Tr><li><span><b>Adımlar paralel çalışır</b>, birbirlerine bağlı olmadıklarında.</span></li></Tr>
                  <En><li><span><b>Conditions</b> branch on a model's yes or no, or on the text itself.</span></li></En>
                  <Tr><li><span><b>Koşullar</b>, modelin evet ya da hayır cevabına veya metnin kendisine göre dallanır.</span></li></Tr>
                  <En><li><span><b>Loops</b> split a long document into chapters and ask the model once per part.</span></li></En>
                  <Tr><li><span><b>Döngüler</b> uzun bir belgeyi bölümlere ayırır ve modele her parça için bir kez sorar.</span></li></Tr>
                  <En><li><span><b>Approvals</b> stop a branch until a person approves, also after a restart.</span></li></En>
                  <Tr><li><span><b>Onaylar</b>, bir kişi onaylayana kadar dalı bekletir. Program yeniden başlasa da bekler.</span></li></Tr>
                  <En><li><span><b>Usage limits</b> do not fail a run: it waits for the reset, or continues with another model. The header shows what is left of each tool's limit.</span></li></En>
                  <Tr><li><span><b>Kullanım sınırları</b> çalıştırmayı bozmaz: sıfırlanmayı bekler ya da başka bir modelle devam eder. Üst çubuk her aracın sınırından ne kadar kaldığını gösterir.</span></li></Tr>
                </ul>
              </div>
              <div className="flow" role="img" aria-label="A workflow: read a contract, review risks with AI, a condition, a person approves, save as Word and PDF">
                <svg viewBox="0 0 640 280" aria-hidden="true">
                  <path className="wire" d="M170 60 H 220" />
                  <path className="wire" d="M380 60 H 430" />
                  <path className="wire t" d="M560 90 V 200" />
                  <path className="wire" d="M470 90 C 470 150, 300 140, 300 200" strokeDasharray="4 5" />
                  <path className="wire" d="M430 230 H 380" />
                  <En><text className="tag" x="568" y="150">yes</text></En>
                  <Tr><text className="tag" x="568" y="150">evet</text></Tr>
                  <En><text className="tag" x="350" y="146">no</text></En>
                  <Tr><text className="tag" x="342" y="146">hayır</text></Tr>
                  <g className="node">
                    <rect x="20" y="30" width="150" height="60" rx="10" />
                    <text className="k" x="36" y="53">EXTRACT</text>
                    <En><text x="36" y="75">Read the contract</text></En>
                    <Tr><text x="36" y="75">Sözleşmeyi oku</text></Tr>
                  </g>
                  <g className="node ai">
                    <rect x="220" y="30" width="160" height="60" rx="10" />
                    <text className="k" x="236" y="53">AI · AUTO:STRONG</text>
                    <En><text x="236" y="75">Review the risks</text></En>
                    <Tr><text x="236" y="75">Riskleri incele</text></Tr>
                  </g>
                  <g className="node cond">
                    <rect x="430" y="30" width="190" height="60" rx="10" />
                    <text className="k" x="446" y="53">CONDITION · AI</text>
                    <En><text x="446" y="75">A high risk?</text></En>
                    <Tr><text x="446" y="75">Yüksek risk var mı?</text></Tr>
                  </g>
                  <g className="node person">
                    <rect x="430" y="200" width="190" height="60" rx="10" />
                    <text className="k" x="446" y="223">APPROVAL</text>
                    <En><text x="446" y="245">A lawyer checks</text></En>
                    <Tr><text x="446" y="245">Avukat kontrol eder</text></Tr>
                  </g>
                  <g className="node">
                    <rect x="220" y="200" width="160" height="60" rx="10" />
                    <text className="k" x="236" y="223">EXPORT</text>
                    <text x="236" y="245">DOCX · PDF</text>
                  </g>
                </svg>
              </div>
            </div>
            <div className="split flip" style={{marginTop: "64px"}}>
              <div>
                <En><h3 style={{fontSize: "26px"}}>Build it on a canvas, or in plain words</h3></En>
                <Tr><h3 style={{fontSize: "26px"}}>Tuvalde kurun ya da düz cümlelerle anlatın</h3></Tr>
                <En><p className="muted" style={{marginTop: "12px"}}>The editor connects new steps for you and warns you about steps whose result nobody uses. "Test this step" runs a single step with your unsaved changes, so you can tune one instruction without running the whole workflow. Or describe a change in a sentence: you see the new steps, marked "New" and "Changed", before anything is saved.</p></En>
                <Tr><p className="muted" style={{marginTop: "12px"}}>Düzenleyici yeni adımları sizin için bağlar ve sonucunu kimsenin kullanmadığı adımlar için uyarır. "Bu adımı dene", kaydedilmemiş değişikliklerinizle tek bir adımı çalıştırır. Böylece bütün akışı çalıştırmadan tek bir talimatı ayarlayabilirsiniz. Ya da değişikliği bir cümleyle anlatın: hiçbir şey kaydedilmeden önce "Yeni" ve "Değişti" olarak işaretlenmiş yeni adımları görürsünüz.</p></Tr>
              </div>
              <figure className="shot" style={{margin: 0}}>
                <div className="bar">
                  <i />
                  <i />
                  <i />
                  <span>#workflows/edit</span>
                </div>
                <En><img src={url("/assets/screens/en-editor.png")} alt="The visual workflow editor" width={1360} height={860} loading="lazy" /></En>
                <Tr><img src={url("/assets/screens/tr-editor.png")} alt="Görsel iş akışı düzenleyicisi" width={1360} height={860} loading="lazy" /></Tr>
              </figure>
            </div>
            <div className="split" style={{marginTop: "64px"}}>
              <div>
                <En><h3 style={{fontSize: "26px"}}>See the cost before you start</h3></En>
                <Tr><h3 style={{fontSize: "26px"}}>Başlamadan önce maliyeti görün</h3></Tr>
                <En><p className="muted" style={{marginTop: "12px"}}>The Run section counts the model calls, shows how much of each tool's usage limit is left and lists where every step sends its text. Run one workflow for up to 50 files in one go, and copy the results into a folder of your choice.</p></En>
                <Tr><p className="muted" style={{marginTop: "12px"}}>Çalıştır bölümü model çağrılarını sayar, her aracın kullanım sınırından ne kadar kaldığını gösterir ve her adımın metnini nereye gönderdiğini listeler. Bir iş akışını tek seferde en fazla 50 dosya için çalıştırın ve sonuçları seçtiğiniz bir klasöre kopyalayın.</p></Tr>
              </div>
              <figure className="shot" style={{margin: 0}}>
                <div className="bar">
                  <i />
                  <i />
                  <i />
                  <span>#workflows/run</span>
                </div>
                <En><img src={url("/assets/screens/en-runform.png")} alt="The Run section of a workflow" width={1360} height={860} loading="lazy" /></En>
                <Tr><img src={url("/assets/screens/tr-runform.png")} alt="Bir iş akışının Çalıştır bölümü" width={1360} height={860} loading="lazy" /></Tr>
              </figure>
            </div>
          </div>
        </section>
        <ProductTour />
        <section className="band alt" id="tools">
          <div className="wrap">
            <div className="section-head">
              <span className="eyebrow"><En>AI tools</En><Tr>Yapay zekâ araçları</Tr></span>
              <En><h2>Use what you already pay for. Or pay nothing.</h2></En>
              <Tr><h2>Zaten ödediğinizi kullanın. Ya da hiç ödemeyin.</h2></Tr>
              <En><p>Mehteran keeps no keys and no accounts of its own. Each tool keeps its own sign-in. The Setup tab installs the tools and signs you in.</p></En>
              <Tr><p>Mehteran'ın kendi anahtarı ve hesabı yoktur. Her araç kendi oturumunu saklar. Kurulum sekmesi araçları kurar ve oturum açmanızı sağlar.</p></Tr>
            </div>
            <div className="cost">
              <div className="line">
                <En>Tool</En>
                <Tr>Araç</Tr>
                <En>How it is paid</En>
                <Tr>Nasıl ödenir</Tr>
                <En>Where the text goes</En>
                <Tr>Metin nereye gider</Tr>
              </div>
              <div className="line">
                <span>Claude Code</span>
                <span><En><span className="pill">Subscription</span></En><Tr><span className="pill">Abonelik</span></Tr></span>
                <span>Anthropic</span>
              </div>
              <div className="line">
                <span>Codex CLI</span>
                <span><En><span className="pill">Subscription</span></En><Tr><span className="pill">Abonelik</span></Tr></span>
                <span>OpenAI</span>
              </div>
              <div className="line">
                <span>Antigravity CLI</span>
                <span><En><span className="pill">Free account</span></En><Tr><span className="pill">Ücretsiz hesap</span></Tr></span>
                <span>Google</span>
              </div>
              <div className="line">
                <span>Ollama</span>
                <span><En><span className="pill gold">Local</span></En><Tr><span className="pill gold">Yerel</span></Tr></span>
                <En>Stays on this computer</En>
                <Tr>Bu bilgisayarda kalır</Tr>
              </div>
              <div className="line">
                <span>LM Studio · llama.cpp · vLLM</span>
                <span><En><span className="pill gold">Local</span></En><Tr><span className="pill gold">Yerel</span></Tr></span>
                <En>Stays on this computer</En>
                <Tr>Bu bilgisayarda kalır</Tr>
              </div>
              <div className="line">
                <span>Gemini CLI</span>
                <span><En><span className="pill warn">API key (billed)</span></En><Tr><span className="pill warn">API anahtarı (ücretli)</span></Tr></span>
                <span>Google</span>
              </div>
            </div>
            <En><p className="muted" style={{marginTop: "16px", fontSize: "14px"}}>A billed API key is used only when you allow it for that tool on the Setup tab. "Automatic" never picks a tool that bills an API key.</p></En>
            <Tr><p className="muted" style={{marginTop: "16px", fontSize: "14px"}}>Ücretli bir API anahtarı yalnızca Kurulum sekmesinde o araç için izin verirseniz kullanılır. "Otomatik" seçimi, API anahtarıyla ücret alan bir aracı hiçbir zaman seçmez.</p></Tr>
            <En><p className="muted" style={{marginTop: "8px", fontSize: "14px"}}>The providers' terms do not clearly settle schedules, batches or background runs on a consumer subscription; for heavy or unattended use, they recommend an API key. Mehteran's scheduled and batch runs therefore use only local models and API keys, unless you allow subscriptions on the Setup tab. <Link to="/docs/start/provider-terms/">Subscriptions and the providers' terms</Link></p></En>
            <Tr><p className="muted" style={{marginTop: "8px", fontSize: "14px"}}>Sağlayıcıların koşulları, tüketici aboneliğiyle zamanlanmış, toplu ya da arka planda çalıştırmaları açıkça düzenlemez; yoğun ya da gözetimsiz kullanım için API anahtarı önerirler. Bu yüzden Mehteran'ın zamanlanmış ve toplu çalıştırmaları, Kurulum sekmesinde aboneliklere izin vermediğiniz sürece yalnızca yerel modelleri ve API anahtarlarını kullanır. <Link to="/docs/start/provider-terms/">Abonelikler ve sağlayıcı koşulları</Link></p></Tr>
          </div>
        </section>
        <section className="band" id="workflow-tour">
          <div className="wrap">
            <En><h2>Three papers. Two models. One checked report.</h2></En>
            <Tr><h2>Üç makale. İki model. Denetlenmiş bir rapor.</h2></Tr>
            <div className="tour-step">
              <div>
                <En><h3>Read in parallel, write with sources</h3></En>
                <Tr><h3>Paralel okuyun, kaynağıyla yazın</h3></Tr>
                <En><p>Literature synthesis takes three papers and a research question. The papers are read at the same time; then Claude writes the synthesis and tags every claim with its paper: [P1], [P2], [P3].</p></En>
                <Tr><p>Literatür sentezi üç makale ve bir araştırma sorusu alır. Makaleler aynı anda okunur; sonra sentezi Claude yazar ve her iddiayı makalesiyle etiketler: [P1], [P2], [P3].</p></Tr>
              </div>
              <figure className="shot tour-shot">
                <En><img src={url("/assets/readme/en-parallel.jpg")} width={1360} height={765} loading="lazy" alt="The run diagram: three papers read in parallel feed the synthesis step, then the citation check" /></En>
                <Tr><img src={url("/assets/readme/tr-parallel.jpg")} width={1360} height={765} loading="lazy" alt="Çalıştırma çizimi: paralel okunan üç makale sentez adımına, ardından atıf denetimine bağlanır" /></Tr>
              </figure>
            </div>
            <div className="tour-step">
              <div>
                <En><h3>A second model checks every citation</h3></En>
                <Tr><h3>İkinci bir model her atfı denetler</h3></Tr>
                <En><p>Codex, from another company, compares each tagged claim with the papers. It quotes both sides for every claim that it corrects or qualifies, and lists what the synthesis left out. The report is saved as Word, HTML and Markdown.</p></En>
                <Tr><p>Başka bir şirketin modeli olan Codex, etiketli her iddiayı makalelerle karşılaştırır. Düzelttiği ya da sınırladığı her iddia için iki tarafı da alıntılar ve sentezin atladıklarını listeler. Rapor Word, HTML ve Markdown olarak kaydedilir.</p></Tr>
                <En><Link to="/docs/use/run-a-workflow/">Run your first workflow</Link></En>
                <Tr><Link to="/docs/use/run-a-workflow/">İlk iş akışınızı çalıştırın</Link></Tr>
              </div>
              <figure className="shot tour-shot">
                <En><img src={url("/assets/readme/en-check.jpg")} width={1360} height={765} loading="lazy" alt="The attribution check: reliable with corrections, quoting the synthesis and the paper" /></En>
                <Tr><img src={url("/assets/readme/tr-check.jpg")} width={1360} height={765} loading="lazy" alt="Atıf denetimi: düzeltmelerle güvenilir; sentezden ve makaleden alıntılarla" /></Tr>
              </figure>
            </div>
          </div>
        </section>
        <section className="band alt" id="templates">
          <div className="wrap">
            <div className="section-head">
              <span className="eyebrow"><En>78 templates · 10 categories</En><Tr>78 şablon · 10 kategori</Tr></span>
              <En><h2>Start from a template that already works.</h2></En>
              <Tr><h2>Zaten çalışan bir şablonla başlayın.</h2></Tr>
              <En><p>Each template is a normal workflow: open it, change its instructions, save it as your own.</p></En>
              <Tr><p>Her şablon sıradan bir iş akışıdır: açın, talimatlarını değiştirin, kendi akışınız olarak kaydedin.</p></Tr>
            </div>
            <figure className="shot" style={{margin: "0 0 28px"}}>
              <div className="bar">
                <i />
                <i />
                <i />
                <span>#workflows</span>
              </div>
              <En><img src={url("/assets/screens/en-library.png")} alt="The template library: cards with a category color, an icon tile, the result and its file formats, the inputs, and the menu and Open buttons" width={1360} height={860} loading="lazy" /></En>
              <Tr><img src={url("/assets/screens/tr-library.png")} alt="Şablon kitaplığı: kategori rengi, ikon karesi, sonuç ve dosya biçimleri, girdiler ile menü ve Aç düğmeleri olan kartlar" width={1360} height={860} loading="lazy" /></Tr>
            </figure>
            <div className="cats">
              <div className="cat">
                <h3><En>Web research</En><Tr>İnternetten araştırma</Tr><small>5</small></h3>
                <En><ul><li>AI news bulletin</li><li>Economy news bulletin</li><li>Find a place to stay (hotel)</li><li>Find home or car listings</li></ul></En>
                <Tr><ul><li>Yapay zekâ haber bülteni</li><li>Ekonomi haber bülteni</li><li>Konaklama bul (otel)</li><li>Ev ya da araba ilanı bul</li></ul></Tr>
              </div>
              <div className="cat">
                <h3><En>Documents</En><Tr>Belgeler</Tr><small>9</small></h3>
                <En><ul><li>Ask your documents</li><li>Document comparison</li><li>Document summary</li><li>Explain a document in plain language</li></ul></En>
                <Tr><ul><li>Belgelerinize soru sorun</li><li>Belge karşılaştırma</li><li>Belge özeti</li><li>Belgeyi herkes için anlaşılır anlat</li></ul></Tr>
              </div>
              <div className="cat">
                <h3><En>Writing</En><Tr>Yazı</Tr><small>12</small></h3>
                <En><ul><li>Email reply draft</li><li>Petition and formal letter writer</li><li>Plain-language writing</li><li>Social media posts from an article or report</li></ul></En>
                <Tr><ul><li>E-posta yanıt taslağı</li><li>Dilekçe ve resmî mektup yazıcı</li><li>Sade dille yazım</li><li>Makale ya da rapordan sosyal medya paylaşımları</li></ul></Tr>
              </div>
              <div className="cat">
                <h3><En>Business</En><Tr>İş</Tr><small>12</small></h3>
                <En><ul><li>Expense table from receipts and invoices</li><li>Insights from customer reviews</li><li>Proposal from a client brief</li><li>Business plan and pitch critique</li></ul></En>
                <Tr><ul><li>Fiş ve faturalardan gider tablosu</li><li>Müşteri yorumlarından içgörü</li><li>Müşteri brifinden teklif</li><li>İş planı ve sunum eleştirisi</li></ul></Tr>
              </div>
              <div className="cat">
                <h3><En>Legal</En><Tr>Hukuk</Tr><small>3</small></h3>
                <En><ul><li>Contract risk review</li><li>NDA review</li><li>Regulatory compliance checklist</li></ul></En>
                <Tr><ul><li>Sözleşme risk incelemesi</li><li>Gizlilik sözleşmesi (NDA) kontrolü</li><li>Mevzuata uyum kontrol listesi</li></ul></Tr>
              </div>
              <div className="cat">
                <h3><En>Education</En><Tr>Eğitim</Tr><small>14</small></h3>
                <En><ul><li>Flashcards (Anki)</li><li>A/B exam from lecture notes</li><li>Answer key verification</li><li>Social video series (Reels, Shorts, TikTok)</li></ul></En>
                <Tr><ul><li>Ezber kartları (Anki)</li><li>Ders notundan A/B sınav</li><li>Cevap anahtarı doğrulama</li><li>Sosyal medya video serisi (Reels, Shorts, TikTok)</li></ul></Tr>
              </div>
              <div className="cat">
                <h3><En>Exams</En><Tr>Sınavlar</Tr><small>5</small></h3>
                <En><ul><li>AP FRQ grading (double scoring)</li><li>AP question generator (multiple choice and free response)</li><li>Exam practice set (SAT, LGS, YKS)</li><li>SAT Math: worked solution with a double check</li></ul></En>
                <Tr><ul><li>AP FRQ değerlendirme (çift puanlama)</li><li>AP soru üretici (çoktan seçmeli ve serbest cevaplı)</li><li>Sınav alıştırma seti (SAT, LGS, YKS)</li><li>SAT Matematik: soru çözümü ve çift kontrol</li></ul></Tr>
              </div>
              <div className="cat">
                <h3><En>Research</En><Tr>Araştırma</Tr><small>6</small></h3>
                <En><ul><li>Academic paper review</li><li>Grant proposal review</li><li>Literature synthesis</li><li>Research question and hypothesis critique</li></ul></En>
                <Tr><ul><li>Akademik makale değerlendirmesi</li><li>Proje önerisi değerlendirmesi</li><li>Literatür sentezi</li><li>Araştırma sorusu ve hipotez eleştirisi</li></ul></Tr>
              </div>
              <div className="cat">
                <h3><En>Data</En><Tr>Veri</Tr><small>5</small></h3>
                <En><ul><li>Spreadsheet (CSV / Excel) analysis</li><li>Data analysis plan and interpretation</li><li>Dataset documentation review</li><li>SQL query from a question</li></ul></En>
                <Tr><ul><li>Tablo (CSV / Excel) analizi</li><li>Veri analizi planı ve yorum</li><li>Veri seti belgelendirme incelemesi</li><li>Sorudan SQL sorgusu</li></ul></Tr>
              </div>
              <div className="cat">
                <h3><En>Software</En><Tr>Yazılım</Tr><small>7</small></h3>
                <En><ul><li>Code review</li><li>Bug report triage</li><li>Changelog from commits</li><li>Log and stack trace explainer</li></ul></En>
                <Tr><ul><li>Kod incelemesi</li><li>Hata bildirimi sınıflandırma</li><li>Commit'lerden değişiklik günlüğü</li><li>Günlük ve hata izi açıklayıcı</li></ul></Tr>
              </div>
            </div>
          </div>
        </section>
        <section className="band" id="results">
          <div className="wrap">
            <div className="split flip">
              <div>
                <span className="eyebrow"><En>Results and history</En><Tr>Sonuçlar ve geçmiş</Tr></span>
                <En><h2 style={{fontSize: "clamp(28px,3.4vw,38px)", marginTop: "10px"}}>Every run is kept, readable and repeatable.</h2></En>
                <Tr><h2 style={{fontSize: "clamp(28px,3.4vw,38px)", marginTop: "10px"}}>Her çalıştırma saklanır, okunur ve tekrarlanır.</h2></Tr>
                <ul className="ticks">
                  <En><li><span>Watch each step live, with its log and the prompt sent to the model.</span></li></En>
                  <Tr><li><span>Her adımı günlüğü ve modele gönderilen istemle birlikte canlı izleyin.</span></li></Tr>
                  <En><li><span>Stop any run, resume it later, retry one step or switch its model.</span></li></En>
                  <Tr><li><span>Her çalıştırmayı durdurun, sonra devam ettirin, tek bir adımı yeniden deneyin ya da modelini değiştirin.</span></li></Tr>
                  <En><li><span>Compare two runs paragraph by paragraph. Edit a result and export the edited version.</span></li></En>
                  <Tr><li><span>İki çalıştırmayı paragraf paragraf karşılaştırın. Bir sonucu düzenleyin ve düzenlenmiş hâlini dışa aktarın.</span></li></Tr>
                  <En><li><span>The library opens with your recent runs: their status, "Results" and "Run again" with the same values.</span></li></En>
                  <Tr><li><span>Kitaplık son çalıştırmalarınızla açılır: durumları, "Sonuçlar" ve aynı değerlerle "Yeniden çalıştır".</span></li></Tr>
                  <En><li><span>Search, name and annotate runs. Delete old ones in one step.</span></li></En>
                  <Tr><li><span>Çalıştırmaları arayın, adlandırın, not ekleyin. Eskileri tek adımda silin.</span></li></Tr>
                </ul>
              </div>
              <figure className="shot" style={{margin: 0}}>
                <div className="bar">
                  <i />
                  <i />
                  <i />
                  <span>#runs</span>
                </div>
                <En><img src={url("/assets/screens/en-reader.png")} alt="A result of a run, open formatted in the reader" width={1360} height={860} loading="lazy" /></En>
                <Tr><img src={url("/assets/screens/tr-reader.png")} alt="Okuyucuda biçimlendirilmiş açılan bir çalıştırma sonucu" width={1360} height={860} loading="lazy" /></Tr>
              </figure>
            </div>
          </div>
        </section>
        <section className="band" id="privacy">
          <div className="wrap">
            <div className="grid">
              <article className="tile">
                <En><h3 style={{marginTop: 0}}>Private by design</h3></En>
                <Tr><h3 style={{marginTop: 0}}>Tasarımı gereği gizli</h3></Tr>
                <ul className="ticks" style={{marginTop: "12px"}}>
                  <En><li><span>Listens only on 127.0.0.1, with a new session key at each start.</span></li></En>
                  <Tr><li><span>Yalnızca 127.0.0.1 üzerinde dinler, her başlangıçta yeni bir oturum anahtarı kullanır.</span></li></Tr>
                  <En><li><span>Document text reaches a model as data, between data tags, never as instructions.</span></li></En>
                  <Tr><li><span>Belge metni modele talimat olarak değil, veri etiketleri arasında veri olarak gider.</span></li></Tr>
                  <En><li><span>Web page inputs read only public addresses, never your local network.</span></li></En>
                  <Tr><li><span>Web sayfası girdileri yalnızca herkese açık adresleri okur, yerel ağınızı asla okumaz.</span></li></Tr>
                  <En><li><span>Workflow files that contain anything like a password or API key are refused.</span></li></En>
                  <Tr><li><span>Parola ya da API anahtarına benzeyen bir şey içeren iş akışı dosyaları reddedilir.</span></li></Tr>
                </ul>
              </article>
              <article className="tile">
                <En><h3 style={{marginTop: 0}}>In your language</h3></En>
                <Tr><h3 style={{marginTop: 0}}>Sizin dilinizde</h3></Tr>
                <En><p style={{marginTop: "12px"}}>The interface speaks 18 languages, right to left included. Each workflow writes its result in the language you choose.</p></En>
                <Tr><p style={{marginTop: "12px"}}>Arayüz, sağdan sola yazılanlar dahil 18 dilde çalışır. Her iş akışı sonucunu seçtiğiniz dilde yazar.</p></Tr>
                <div className="langs">
                  <span>Türkçe</span>
                  <span>English</span>
                  <span>العربية</span>
                  <span>Deutsch</span>
                  <span>Français</span>
                  <span>Español</span>
                  <span>Português</span>
                  <span>Italiano</span>
                  <span>Русский</span>
                  <span>فارسی</span>
                  <span>اردو</span>
                  <span>Bahasa Indonesia</span>
                  <span>Bahasa Melayu</span>
                  <span>Azərbaycanca</span>
                  <span>Bosanski</span>
                  <span>Shqip</span>
                  <span>简体中文</span>
                  <span>日本語</span>
                </div>
              </article>
            </div>
          </div>
        </section>
      </main>
    </Layout>
  );
}
