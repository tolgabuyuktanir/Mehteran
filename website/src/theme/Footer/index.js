// The footer of every page: what a visitor may want next in four columns, one line with the license and the languages, and
// the name set as wide as the page with the band marching over it.
import Link from "@docusaurus/Link";
import useDocusaurusContext from "@docusaurus/useDocusaurusContext";
import {useAlternatePageUtils} from "@docusaurus/theme-common/internal";
import {useBaseUrlUtils} from "@docusaurus/useBaseUrl";
import styles from "./styles.module.css";

const REPO = "https://github.com/tolgabuyuktanir/Mehteran";
const PLAYERS = ["sancaktar", "tugcu", "mehterbasi", "zurnaci", "borucu", "nakkareci", "davulcu", "zilci", "cevgenci", "koscu"];

const TEXT = {
  en: {
    claim: "Your AI workflows, on your computer.",
    start: "Quick start", star: "View on GitHub",
    columns: [
      ["Product", [["Features", "/#features"], ["Product tour", "/#tour"], ["Chat", "/#tour-chat"], ["Projects", "/#tour-project"], ["Templates", "/#templates"], ["AI tools and cost", "/#tools"], ["What's new", `${REPO}#whats-new`]]],
      ["Documentation", [["All pages", "/docs/"], ["Install", "/docs/start/install/"], ["Build a workflow", "/docs/build/build-a-workflow/"], ["Workflow file reference", "/docs/reference/workflow-file/"], ["Troubleshooting", "/docs/help/troubleshooting/"]]],
      ["Community", [["Discussions", `${REPO}/discussions`], ["Report a problem", `${REPO}/issues/new/choose`], ["Contributing", `${REPO}/blob/main/CONTRIBUTING.md`], ["Roadmap", `${REPO}/blob/main/ROADMAP.md`]]],
      ["Project", [["Source code", REPO], ["npm package", "https://www.npmjs.com/package/mehteran"], ["Security", `${REPO}/blob/main/SECURITY.md`], ["Code of conduct", `${REPO}/blob/main/CODE_OF_CONDUCT.md`], ["MIT license", `${REPO}/blob/main/LICENSE`]]],
    ],
    facts: "Free and open source. No account, no tracking.", language: "Language",
    note: "An independent project, not affiliated with or endorsed by Anthropic, OpenAI or Google. Claude, Codex, Gemini and Antigravity are trademarks of their owners.",
  },
  tr: {
    claim: "Yapay zekâ iş akışlarınız, kendi bilgisayarınızda.",
    start: "Hızlı başlangıç", star: "GitHub'da görün",
    columns: [
      ["Ürün", [["Özellikler", "/#features"], ["Ürün turu", "/#tour"], ["Sohbet", "/#tour-chat"], ["Projeler", "/#tour-project"], ["Şablonlar", "/#templates"], ["Araçlar ve maliyet", "/#tools"], ["Yenilikler", `${REPO}/blob/main/README.tr.md#yenilikler`]]],
      ["Belgeler", [["Bütün sayfalar", "/docs/"], ["Kurulum", "/docs/start/install/"], ["İş akışı oluşturma", "/docs/build/build-a-workflow/"], ["İş akışı dosyası başvurusu", "/docs/reference/workflow-file/"], ["Sorun giderme", "/docs/help/troubleshooting/"]]],
      ["Topluluk", [["Tartışmalar", `${REPO}/discussions`], ["Sorun bildirin", `${REPO}/issues/new/choose`], ["Katkı rehberi", `${REPO}/blob/main/CONTRIBUTING.tr.md`], ["Yol haritası", `${REPO}/blob/main/ROADMAP.md#yol-haritası-yapılacaklar`]]],
      ["Proje", [["Kaynak kod", REPO], ["npm paketi", "https://www.npmjs.com/package/mehteran"], ["Güvenlik", `${REPO}/blob/main/SECURITY.md`], ["Davranış kuralları", `${REPO}/blob/main/CODE_OF_CONDUCT.md`], ["MIT lisansı", `${REPO}/blob/main/LICENSE`]]],
    ],
    facts: "Ücretsiz ve açık kaynak. Hesap yok, izleme yok.", language: "Dil",
    note: "Bağımsız bir projedir; Anthropic, OpenAI ya da Google ile bağlantılı değildir ve onlar tarafından onaylanmamıştır. Claude, Codex, Gemini ve Antigravity, sahiplerinin ticari markalarıdır.",
  },
};

export default function Footer() {
  const {i18n: {currentLocale, locales, localeConfigs}} = useDocusaurusContext();
  const {withBaseUrl} = useBaseUrlUtils();
  const alternate = useAlternatePageUtils();
  const t = TEXT[currentLocale];
  return (
    <footer className={styles.footer}>
      <div className={styles.top}>
        <div className={styles.lead}>
          <p>{t.claim}</p>
          <div className={styles.actions}>
            <Link className={styles.primary} to="/docs/start/quick-start/">{t.start}</Link>
            <Link className={styles.secondary} href={REPO}>{t.star}</Link>
          </div>
        </div>
        {t.columns.map(([title, links]) => (
          <nav key={title} aria-label={title}>
            <h2>{title}</h2>
            <ul>{links.map(([label, to]) => <li key={label}><Link to={to}>{label}</Link></li>)}</ul>
          </nav>
        ))}
      </div>
      <div className={styles.line}>
        <span>{t.facts}</span>
        <div role="group" aria-label={t.language}>
          {locales.map((locale) => (
            <a key={locale} href={alternate.createUrl({locale, fullyQualified: false})} lang={locale} hrefLang={locale}
              aria-current={locale === currentLocale ? "true" : undefined}>{localeConfigs[locale].label}</a>
          ))}
        </div>
      </div>
      <div className={styles.name} aria-hidden="true">
        <div className={styles.band}>
          {PLAYERS.map((player) => <i key={player} style={{"--player": `url("${withBaseUrl(`/assets/band/${player}.svg`)}")`}} />)}
        </div>
        <svg viewBox="0 0 1000 188"><text x="0" y="184" textLength="1000" lengthAdjust="spacingAndGlyphs">Mehteran</text></svg>
      </div>
      <div className={styles.legal}>
        <p>{t.note}</p>
        <p>© 2026 Tolga Büyüktanır</p>
      </div>
    </footer>
  );
}
