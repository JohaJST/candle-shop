import { $, motionOff, postForm, setCartCount, toast } from "./utils.js";

const MAX_URL_LENGTH = 4000;

/** Фото товара летит в корзину. */
function flyToCart(form) {
  const target = $("[data-cart-link]");
  const bump = () => {
    target.classList.remove("is-bumped");
    void target.offsetWidth;
    target.classList.add("is-bumped");
  };
  const scope = form.closest("[data-candle-card], [data-product]");
  const image = scope && $("[data-slide]:not([hidden]) img, .card__photo img", scope);
  if (!image || motionOff.matches) return bump();
  const from = image.getBoundingClientRect();
  const to = target.getBoundingClientRect();
  const ghost = new Image();
  ghost.src = image.currentSrc || image.src;
  ghost.className = "flying";
  ghost.alt = "";
  const width = Math.min(from.width, 200);
  const height = width * 1.25;
  Object.assign(ghost.style, { width: `${width}px`, height: `${height}px`, left: `${from.left + (from.width - width) / 2}px`, top: `${Math.max(80, from.top + (from.height - height) / 2)}px` });
  document.body.append(ghost);
  const start = ghost.getBoundingClientRect();
  const x = to.left + to.width / 2 - (start.left + width / 2);
  const y = to.top + to.height / 2 - (start.top + height / 2);
  ghost
    .animate(
      [
        { transform: "none", opacity: 1 },
        { transform: `translate(${x * 0.45}px, ${y * 0.75 - 40}px) scale(.55) rotate(-6deg)`, opacity: 0.95, offset: 0.55 },
        { transform: `translate(${x}px, ${y}px) scale(.08)`, opacity: 0.4 },
      ],
      { duration: 750, easing: "cubic-bezier(.45,.05,.35,1)" },
    )
    .finished.finally(() => {
      ghost.remove();
      bump();
    });
}

async function add(form, submitter) {
  if (form.dataset.busy) return;
  form.dataset.busy = "1";
  try {
    const { ok, data } = await postForm(form, submitter);
    if (!ok) return toast(data.message);
    flyToCart(form);
    setCartCount(data.count);
    toast(data.message, { link: true });
  } catch {
    toast();
  } finally {
    delete form.dataset.busy;
  }
}

async function update(form, submitter) {
  const box = $("[data-cart]");
  if (box.hasAttribute("aria-busy")) return;
  box.setAttribute("aria-busy", "true");
  const key = form.elements.key.value;
  try {
    const { ok, data } = await postForm(form, submitter);
    if (!ok) return toast(data.message);
    box.innerHTML = data.html;
    setCartCount(data.count);
    restoreNote();
    const same = [...box.querySelectorAll("[data-cart-form]")].find((item) => item.elements.key.value === key);
    (same?.querySelector(`[data-action="${submitter?.dataset.action}"]`) ?? box.querySelector("a, button"))?.focus();
  } catch {
    toast();
  } finally {
    box.removeAttribute("aria-busy");
  }
}

function fullText() {
  const preview = $("[data-order-text]");
  const text = (preview.dataset.base ??= preview.textContent);
  const note = $("[data-note]");
  return note.value.trim() ? `${text}\n${note.dataset.label}: ${note.value.trim()}` : text;
}

function syncOrderLink() {
  const link = $("[data-order]");
  if (!link) return;
  const text = fullText();
  $("[data-order-text]").textContent = text;
  const url = `${link.dataset.base}?text=${encodeURIComponent(text)}`;
  link.href = url.length <= MAX_URL_LENGTH ? url : link.dataset.base;
}

function restoreNote() {
  const note = $("[data-note]");
  if (note) note.value = sessionStorage.getItem("note") || "";
  syncOrderLink();
}

export function initCart() {
  document.addEventListener("submit", (event) => {
    const form = event.target;
    if (form.matches("[data-add-form]")) {
      event.preventDefault();
      add(form, event.submitter);
    } else if (form.matches("[data-cart-form]")) {
      event.preventDefault();
      update(form, event.submitter);
    }
  });

  if (!$("[data-cart]")) return;
  restoreNote();
  document.addEventListener("input", (event) => {
    if (!event.target.matches("[data-note]")) return;
    sessionStorage.setItem("note", event.target.value);
    syncOrderLink();
  });
  document.addEventListener("click", async (event) => {
    const copyButton = event.target.closest("[data-copy]");
    if (!copyButton) return;
    try {
      await navigator.clipboard.writeText(fullText());
      toast(copyButton.dataset.done);
    } catch {
      toast();
    }
  });
}
