import { $, setCookie } from "./utils.js";

const root = document.documentElement;
const systemDark = matchMedia("(prefers-color-scheme: dark)");

export const isDark = () => (root.dataset.theme ? root.dataset.theme === "dark" : systemDark.matches);

export function initTheme() {
  $("[data-theme-toggle]").addEventListener("click", () => {
    const next = isDark() ? "light" : "dark";
    const apply = () => {
      root.dataset.theme = next;
      document.dispatchEvent(new Event("themechange"));
    };
    setCookie("theme", next);
    document.startViewTransition ? document.startViewTransition(apply) : apply();
  });
  systemDark.addEventListener("change", () => document.dispatchEvent(new Event("themechange")));
}
