import { Flame } from "./flame.js";
import { $, $$ } from "./utils.js";

export function initProduct() {
  const product = $("[data-product]");
  if (!product) return;
  const form = $("[data-product-form]", product);
  const slides = $$("[data-slide]", product);
  const thumbs = $$("[data-thumb]", product);
  const lightButton = $("[data-light]", product);
  let flame = null;

  const syncLight = () => {
    const lit = Boolean(flame?.lit);
    lightButton.setAttribute("aria-pressed", lit);
    $("span", lightButton).textContent = lit ? lightButton.dataset.on : lightButton.dataset.off;
  };
  const showSlide = (index) => {
    flame?.destroy();
    flame = null;
    slides.forEach((slide, i) => (slide.hidden = i !== index));
    thumbs.forEach((thumb, i) => (i === index ? thumb.setAttribute("aria-current", "true") : thumb.removeAttribute("aria-current")));
    const host = slides[index] && $("[data-candle]", slides[index]);
    lightButton.hidden = !Flame.canBurn(host);
    if (!lightButton.hidden) flame = new Flame(host, { size: 0.19 });
    syncLight();
  };

  lightButton.addEventListener("click", () => {
    flame?.toggle();
    syncLight();
  });
  thumbs.forEach((thumb, index) => thumb.addEventListener("click", () => showSlide(index)));

  // Цена на экране для удобства. В корзине её всегда считает сервер.
  const output = $("[data-price]", form);
  const suffix = output.dataset.zero;
  const updatePrice = () => {
    const extra = $$("input:checked", form).reduce((sum, input) => sum + Number(input.dataset.extra), 0);
    const amount = String(Number(form.dataset.basePrice) + extra).replace(/\B(?=(\d{3})+$)/g, "\u00a0");
    output.textContent = suffix.replace("0", amount);
  };
  form.addEventListener("change", (event) => {
    if (event.target.type !== "radio") return;
    updatePrice();
    const index = slides.findIndex((slide) => slide.dataset.option === event.target.value);
    if (index >= 0) showSlide(index);
  });

  const stepper = $("[data-stepper]", form);
  stepper?.addEventListener("click", (event) => {
    const button = event.target.closest("[data-step]");
    if (!button) return;
    const input = $("input", stepper);
    input.value = Math.max(Number(input.min), Math.min(Number(input.max), (Number(input.value) || 1) + Number(button.dataset.step)));
  });

  updatePrice(); // браузер мог восстановить выбор после «Назад»
  showSlide(0);
}
