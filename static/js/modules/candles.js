import { Flame } from "./flame.js";
import { $, motionOff } from "./utils.js";

/** Большая свеча в приветствии: пламя отклоняется от движения курсора, по нажатию гаснет. */
export function initHero() {
  const hero = $("[data-hero]");
  if (!hero) return;
  const button = $("[data-hero-candle]", hero);
  const hint = $("[data-hint]", hero);
  const glow = $(".hero__glow", hero);
  const flame = new Flame($("[data-candle]", hero), {
    size: 0.2,
    // Меняем прозрачность одного слоя: браузеру не нужно пересчитывать стили страницы.
    onFlicker: (value, lit) => (glow.style.opacity = lit ? (0.72 + value * 0.28).toFixed(2) : ""),
  });

  const sync = () => {
    hero.classList.toggle("is-lit", flame.lit);
    button.setAttribute("aria-pressed", flame.lit);
    hint.textContent = flame.lit ? hint.dataset.lit : hint.dataset.out;
  };
  button.addEventListener("click", () => {
    clearTimeout(ignition);
    flame.toggle();
    sync();
  });
  hero.addEventListener("pointermove", (event) => {
    const { x, y } = flame.point();
    const near = Math.max(0, 1 - Math.hypot(event.clientX - x, event.clientY - y) / 320);
    flame.push = Math.max(-0.45, Math.min(0.45, flame.push + event.movementX * near * 0.006));
  });
  const ignition = setTimeout(() => {
    flame.light();
    sync();
  }, motionOff.matches ? 0 : 1100);
}

/** В карточках фитиль загорается при наведении или фокусе. */
export function initCards() {
  if (!matchMedia("(hover: hover)").matches) return;
  let current = null;
  const show = (event) => {
    const card = event.target.closest?.("[data-candle-card]");
    if (card === (current?.card ?? null)) return;
    current?.flame.destroy();
    current = null;
    const host = card && $("[data-candle]", card);
    if (!Flame.canBurn(host)) return;
    current = { card, flame: new Flame(host, { size: 0.19 }) };
    current.flame.light();
  };
  document.addEventListener("pointerover", show);
  document.addEventListener("focusin", show);

  // Фото карточки плавно переходит в фото на странице товара.
  document.addEventListener("click", (event) => {
    const link = event.target.closest(".card__link");
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const photo = $(".card__photo", link);
    const stage = $(".gallery__stage");
    if (stage) stage.style.viewTransitionName = "none";
    photo.style.viewTransitionName = "product-photo";
  });
  addEventListener("pageshow", (event) => {
    if (!event.persisted) return;
    for (const photo of document.querySelectorAll(".card__photo")) photo.style.viewTransitionName = "";
    $(".gallery__stage")?.style.removeProperty("view-transition-name");
  });
}
