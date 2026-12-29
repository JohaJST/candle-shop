import { $, $$, toast } from "./utils.js";

/** Поиск и фильтры без перезагрузки. Адрес страницы всегда соответствует выбору. */
export function initCatalog() {
  const form = $("[data-catalog-form]");
  if (!form) return;
  const results = $("[data-results]");
  const panel = $("[data-filters]");
  const opener = $("[data-filters-open]");
  const badge = $("[data-filters-count]");
  let request;
  let typing;

  const formUrl = () => {
    const url = new URL(form.action);
    url.hash = "";
    for (const [name, value] of new FormData(form)) {
      if (value && !(name === "sort" && value === "popular")) url.searchParams.append(name, value);
    }
    return url;
  };

  const updateBadge = () => {
    const count = $$("[name=option]:checked", form).length + $$("[type=number]", form).filter((input) => input.value).length;
    badge.textContent = count;
    badge.hidden = !count;
  };

  const load = async (url, { push = true } = {}) => {
    request?.abort();
    const current = (request = new AbortController());
    results.setAttribute("aria-busy", "true");
    updateBadge();
    try {
      const response = await fetch(url, { headers: { "X-Requested-With": "fetch" }, signal: current.signal });
      if (!response.ok) throw new Error(response.status);
      results.innerHTML = await response.text();
      if (push) history.pushState({ catalog: true }, "", url);
    } catch (error) {
      if (error.name !== "AbortError") toast();
    } finally {
      if (request === current) results.removeAttribute("aria-busy");
    }
  };

  const fillForm = (params) => {
    form.elements.q.value = params.get("q") || "";
    form.elements.sort.value = params.get("sort") || "popular";
    form.elements.min.value = params.get("min") || "";
    form.elements.max.value = params.get("max") || "";
    for (const radio of $$("[name=category]", form)) radio.checked = radio.value === (params.get("category") || "");
    const options = params.getAll("option");
    for (const box of $$("[name=option]", form)) box.checked = options.includes(box.value);
  };

  form.addEventListener("input", (event) => {
    clearTimeout(typing);
    const delay = event.target.matches("[type=search], [type=number]") ? 350 : 0;
    typing = setTimeout(() => load(formUrl()), delay);
  });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    clearTimeout(typing);
    load(formUrl());
    setOpen(false);
  });
  document.addEventListener("click", (event) => {
    if (event.target.closest("[data-reset]")) {
      event.preventDefault();
      fillForm(new URLSearchParams());
      load(formUrl());
    }
    const page = event.target.closest("[data-page]");
    if (page) {
      event.preventDefault();
      const url = new URL(page.href);
      url.hash = "";
      load(url).then(() => $("#catalog").scrollIntoView());
    }
  });
  addEventListener("popstate", () => {
    fillForm(new URLSearchParams(location.search));
    load(location.href.split("#")[0], { push: false });
  });

  // Панель фильтров на телефоне и планшете
  const setOpen = (open) => {
    if (open === panel.classList.contains("is-open")) return;
    panel.classList.toggle("is-open", open);
    opener.setAttribute("aria-expanded", open);
    document.body.style.overflow = open ? "hidden" : "";
    (open ? $("[data-filters-close]") : opener).focus();
  };
  opener.addEventListener("click", (event) => {
    event.stopPropagation();
    setOpen(true);
  });
  $("[data-filters-close]").addEventListener("click", () => setOpen(false));
  document.addEventListener("click", (event) => !panel.contains(event.target) && setOpen(false));
  document.addEventListener("keydown", (event) => event.key === "Escape" && setOpen(false));
  matchMedia("(min-width: 60.01rem)").addEventListener("change", () => setOpen(false));
}
