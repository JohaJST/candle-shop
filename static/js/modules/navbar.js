import { $ } from "./utils.js";

export function initNavbar() {
  const bar = $("[data-navbar]");
  const menu = $("[data-menu]");
  const toggle = $("[data-menu-toggle]");

  const onScroll = () => bar.classList.toggle("is-stuck", scrollY > 8);
  addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  const setOpen = (open) => {
    menu.classList.toggle("is-open", open);
    toggle.setAttribute("aria-expanded", open);
  };
  toggle.addEventListener("click", () => setOpen(!menu.classList.contains("is-open")));
  menu.addEventListener("click", (event) => event.target.closest("a") && setOpen(false));
  document.addEventListener("click", (event) => !bar.contains(event.target) && setOpen(false));
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && menu.classList.contains("is-open")) {
      setOpen(false);
      toggle.focus();
    }
  });
}
