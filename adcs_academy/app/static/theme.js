// Light or dark (Settings, "Theme"). A plain script in <head>, so the first paint has the right
// colours: it sets <html data-theme="light|dark">, and tokens.css has the colours of both.
// <html data-theme-choice="system|light|dark"> is the learner's choice; the start page of the
// desktop window has none and follows the window. desktop/ui/theme.js is a copy of this file.
"use strict";
(() => {
  const root = document.documentElement;
  const dark = window.matchMedia("(prefers-color-scheme: dark)");
  const apply = () => {
    const choice = root.dataset.themeChoice;
    root.dataset.theme = choice === "light" || choice === "dark" ? choice : dark.matches ? "dark" : "light";
    window.dispatchEvent(new Event("themechange"));
  };
  window.academyTheme = (choice) => { root.dataset.themeChoice = choice; apply(); };
  dark.addEventListener("change", apply);
  apply();
})();
