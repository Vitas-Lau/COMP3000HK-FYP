/**
 * Minimal i18n layer for Traditional Chinese (zh-HK) and English.
 *
 * Design notes
 * ------------
 * - Only the selected language code is stored in localStorage; no personal
 *   data, URL or email is ever written to browser storage.
 * - Strings are applied with textContent, never innerHTML, so translated
 *   content cannot introduce markup.
 * - Every user-visible string on the page must have a key here in both
 *   languages. A missing key falls back to the key itself so it is obvious
 *   during development rather than silently blank.
 */

export const DEFAULT_LANG = "zh-HK";
export const SUPPORTED_LANGS = ["zh-HK", "en"];

const STORAGE_KEY = "psc.lang";

export const messages = {
  "zh-HK": {
    "meta.title": "釣魚自檢 · Phishing Self-Check HK",
    "a11y.skip": "跳至主要內容",
    "brand.name": "釣魚自檢",
    "hero.eyebrow": "香港 · 為年輕人而設",
    "hero.title": "收到可疑連結？先查清楚，再決定是否點擊。",
    "hero.lede":
      "釣魚自檢是一個私隱優先的雙語平台：檢查網址風險、查看電郵外洩紀錄，再透過互動遊戲練習拆解騙局。所有檢查即時完成，不儲存你輸入的內容。",
    "cards.label": "平台功能",
    "card.url.title": "網址風險檢查",
    "card.url.body":
      "貼上網址，取得清楚的風險等級與原因，而不是一個無從解釋的分數。",
    "card.breach.title": "電郵外洩檢查",
    "card.breach.body":
      "只輸入電郵地址，檢查是否出現在已知外洩事件中。永遠不會要求密碼。",
    "card.game.title": "互動情境遊戲",
    "card.game.body":
      "以香港常見騙局為藍本的分支情境，每個選擇都有即時後果與簡短解說。",
    "badge.sprint1": "Sprint 1",
    "badge.sprint2": "Sprint 2",
    "badge.sprint3": "Sprint 3",
    "privacy.title": "私隱優先，由第一天開始",
    "privacy.p1": "不設密碼欄位，亦不收集學校或學生身份資料。",
    "privacy.p2": "輸入的網址與電郵只作即時檢查，不會寫入資料庫或伺服器日誌。",
    "privacy.p3": "不使用第三方追蹤、廣告或外部字體；頁面不載入其他網站的資源。",
    "privacy.p4":
      "檢查結果是風險估計，不能代替官方警告；遇到可疑訊息，請向相關機構核實。",
    "status.checking": "正在檢查服務狀態…",
    "status.ok": "服務運作正常",
    "status.error": "未能連接服務，請稍後再試",
    "footer.note": "COMP3000HK Computing Project · Sprint 0 骨架",
    "footer.disclaimer": "本網站仍在開發中，只供教育用途。",
    "lang.switch": "切換語言",
  },
  en: {
    "meta.title": "Phishing Self-Check HK",
    "a11y.skip": "Skip to main content",
    "brand.name": "Phishing Self-Check",
    "hero.eyebrow": "Hong Kong · Built for young people",
    "hero.title": "Got a suspicious link? Check it before you click.",
    "hero.lede":
      "A privacy-first bilingual platform: check URL risk, see whether an email appears in known breaches, and rehearse realistic scams in an interactive game. Checks happen in the moment; what you type is not stored.",
    "cards.label": "Platform features",
    "card.url.title": "URL risk check",
    "card.url.body":
      "Paste a link and get a clear risk level with reasons, not an unexplained score.",
    "card.breach.title": "Email breach check",
    "card.breach.body":
      "Enter an email address only to see whether it appears in known breaches. No password is ever requested.",
    "card.game.title": "Interactive scenarios",
    "card.game.body":
      "Branching stories based on common Hong Kong scams, with immediate consequences and short debriefs.",
    "badge.sprint1": "Sprint 1",
    "badge.sprint2": "Sprint 2",
    "badge.sprint3": "Sprint 3",
    "privacy.title": "Privacy by design, from day one",
    "privacy.p1": "No password fields, and no school or student identity data.",
    "privacy.p2":
      "Submitted URLs and emails are processed in memory and never written to a database or server log.",
    "privacy.p3":
      "No third-party analytics, ads or web fonts; the page loads no resources from other sites.",
    "privacy.p4":
      "Results are risk estimates, not official warnings. When in doubt, verify with the organisation directly.",
    "status.checking": "Checking service status…",
    "status.ok": "Service is running",
    "status.error": "Cannot reach the service. Please try again later.",
    "footer.note": "COMP3000HK Computing Project · Sprint 0 skeleton",
    "footer.disclaimer": "This site is under development and for educational use only.",
    "lang.switch": "Switch language",
  },
};

export function isSupported(value) {
  return SUPPORTED_LANGS.includes(value);
}

export function t(key, lang = DEFAULT_LANG) {
  const table = messages[lang] ?? messages[DEFAULT_LANG];
  return table[key] ?? key;
}

export function getStoredLang() {
  try {
    const stored = window.localStorage.getItem(STORAGE_KEY);
    return isSupported(stored) ? stored : DEFAULT_LANG;
  } catch {
    // Storage can be blocked (private mode, hardened settings); default safely.
    return DEFAULT_LANG;
  }
}

export function storeLang(lang) {
  if (!isSupported(lang)) return;
  try {
    window.localStorage.setItem(STORAGE_KEY, lang);
  } catch {
    // Non-fatal: the choice simply will not persist across visits.
  }
}

export function applyTranslations(lang, root = document) {
  const active = isSupported(lang) ? lang : DEFAULT_LANG;

  root.querySelectorAll("[data-i18n]").forEach((element) => {
    const key = element.getAttribute("data-i18n");
    if (key) element.textContent = t(key, active);
  });

  document.documentElement.lang = active === "zh-HK" ? "zh-HK" : "en";
  document.title = t("meta.title", active);

  const toggle = document.querySelector("#lang-toggle");
  if (toggle) toggle.setAttribute("aria-label", t("lang.switch", active));
}
