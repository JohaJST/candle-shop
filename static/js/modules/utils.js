export const $ = (selector, root = document) => root.querySelector(selector);
export const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

export const motionOff = matchMedia("(prefers-reduced-motion: reduce)");

export function setCookie(name, value) {
  const secure = location.protocol === "https:" ? "; Secure" : "";
  document.cookie = `${name}=${value}; Path=/; Max-Age=31536000; SameSite=Lax${secure}`;
}

/** POST формы. submitter — нажатая кнопка, её name/value тоже отправляются. */
export async function postForm(form, submitter) {
  const response = await fetch(form.action, {
    method: "POST",
    body: new FormData(form, submitter),
    headers: { "X-Requested-With": "fetch" },
    credentials: "same-origin",
  });
  const data = (response.headers.get("Content-Type") || "").includes("json") ? await response.json() : {};
  return { ok: response.ok, data };
}

let toastTimer;
export function toast(text, { link = false } = {}) {
  const box = $("[data-toast]");
  $("[data-toast-text]", box).textContent = text || box.dataset.error;
  $("[data-toast-link]", box).hidden = !link;
  box.classList.add("is-visible");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => box.classList.remove("is-visible"), 4000);
}

export function setCartCount(count) {
  const badge = $("[data-cart-count]");
  badge.textContent = count;
  badge.hidden = !count;
}
