/**
 * Frontend entry point (Sprint 0).
 *
 * Responsibilities:
 *   1. Apply the stored language preference (default zh-HK).
 *   2. Ping /api/health and show a small, honest status indicator.
 *
 * Deliberately absent: analytics, third-party scripts, cookies, fingerprinting
 * and any storage of user input. The only persisted value is the language code.
 */

import {
  DEFAULT_LANG,
  applyTranslations,
  getStoredLang,
  storeLang,
  t,
} from "./i18n.js";

const statusRoot = document.querySelector("#health-status");
const statusText = document.querySelector("#health-text");
const langToggle = document.querySelector("#lang-toggle");

const state = {
  lang: getStoredLang() ?? DEFAULT_LANG,
  health: "checking", // "checking" | "ok" | "error"
  version: "",
};

function renderHealth() {
  if (!statusRoot || !statusText) return;

  statusRoot.dataset.state = state.health;

  if (state.health === "ok") {
    statusText.textContent = state.version
      ? `${t("status.ok", state.lang)} · v${state.version}`
      : t("status.ok", state.lang);
    return;
  }

  statusText.textContent =
    state.health === "error" ? t("status.error", state.lang) : t("status.checking", state.lang);
}

function render() {
  applyTranslations(state.lang);
  if (langToggle) {
    langToggle.textContent = state.lang === "zh-HK" ? "EN" : "繁中";
  }
  renderHealth();
}

async function checkHealth() {
  try {
    const response = await fetch("/api/health", {
      method: "GET",
      headers: { Accept: "application/json" },
      cache: "no-store",
      credentials: "omit",
      referrerPolicy: "no-referrer",
    });

    if (!response.ok) throw new Error(`Unexpected status ${response.status}`);

    const payload = await response.json();
    state.health = payload?.status === "ok" ? "ok" : "error";
    state.version = typeof payload?.version === "string" ? payload.version : "";
  } catch {
    // No error details are surfaced or logged: the cause is not useful to the
    // user and could leak infrastructure information.
    state.health = "error";
  }

  renderHealth();
}

langToggle?.addEventListener("click", () => {
  state.lang = state.lang === "zh-HK" ? "en" : "zh-HK";
  storeLang(state.lang);
  render();
});

render();
checkHealth();
