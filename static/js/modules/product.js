import { Flame } from "./flame.js";
import { $, $$ } from "./utils.js";

export function initProduct() {
  const product = $("[data-product]");
  if (!product) return;
  const form = $("[data-product-form]", product);
  const slides = $$("[data-slide]", product);
  const thumbs = $$("[data-thumb]", product);
  const lightButton = $("[data-light]", product);
  const scent = $("[data-scent]", product);
  let flame = null;
  let current = -1;
  let request = 0;

  const syncLight = () => {
    const lit = Boolean(flame?.lit);
    lightButton.setAttribute("aria-pressed", lit);
    $("span", lightButton).textContent = lit ? lightButton.dataset.on : lightButton.dataset.off;
  };
  /** Загружает фото слайда. Если прошлая попытка сорвалась, пробует ещё раз. */
  const loadPhoto = async (slide) => {
    const image = $("img", slide);
    image.loading = "eager";
    if (image.complete && !image.naturalWidth) image.src = image.src;
    return image.decode().then(() => true, () => false);
  };
  /** Меняет фото без вспышки: ждёт загрузки нового и плавно проявляет его поверх старого. */
  const showSlide = async (index) => {
    if (index === current || !slides[index]) return;
    const ticket = ++request;
    if (current >= 0) {
      const loaded = await loadPhoto(slides[index]);
      if (ticket !== request) return; // покупатель уже выбрал другое
      if (!loaded) return; // связь пропала: прежнее фото лучше пустого места
    }
    const lit = Boolean(flame?.lit);
    const previous = slides[current];
    flame?.destroy();
    flame = null;
    current = index;
    slides.forEach((slide, i) => {
      slide.hidden = i !== index && slide !== previous;
      slide.classList.toggle("is-leaving", slide === previous);
    });
    if (previous) setTimeout(() => {
      if (slides[current] !== previous) previous.hidden = true;
      previous.classList.remove("is-leaving");
    }, 500);
    thumbs.forEach((thumb, i) => (i === index ? thumb.setAttribute("aria-current", "true") : thumb.removeAttribute("aria-current")));
    const host = slides[index] && $("[data-candle]", slides[index]);
    lightButton.hidden = !Flame.canBurn(host);
    if (!lightButton.hidden) {
      flame = new Flame(host, { size: 0.19 });
      if (lit) flame.light({ instant: true });
    }
    syncLight();
  };

  lightButton.addEventListener("click", () => {
    flame?.toggle();
    syncLight();
  });

  // Цена на экране для удобства. В корзине её всегда считает сервер.
  const output = $("[data-price]", form);
  const suffix = output.dataset.zero;
  const updatePrice = () => {
    const extra = $$("input:checked", form).reduce((sum, input) => sum + Number(input.dataset.extra), 0);
    const amount = String(Number(form.dataset.basePrice) + extra).replace(/\B(?=(\d{3})+$)/g, "\u00a0");
    output.textContent = suffix.replace("0", amount);
  };
  const slideOf = (value) => slides.findIndex((slide) => slide.dataset.option === value);
  /** Фото для выбора: сначала то, что покупатель только что нажал, иначе — любое подходящее. */
  const matchSlide = (changed) => {
    const checked = $$("input:checked", form).map((input) => input.value);
    const direct = changed ? slideOf(changed.value) : -1;
    if (direct >= 0) return direct;
    if (current >= 0 && (!slides[current].dataset.option || checked.includes(slides[current].dataset.option))) return current;
    return Math.max(0, slides.findIndex((slide) => checked.includes(slide.dataset.option)));
  };
  const updateScent = () => {
    const input = $$("input:checked", form).find((item) => item.dataset.scene || item.dataset.photo);
    const scene = input?.dataset.scene ?? "";
    if (scene === scent.dataset.scent && $("span", scent).textContent === (input?.dataset.name ?? "")) return;
    const photo = $("img", scent);
    const drawing = $("svg", scent);
    const url = input?.dataset.photo ?? "";
    scent.hidden = !input;
    photo.hidden = !url;
    if (url) photo.src = url;
    drawing.toggleAttribute("hidden", Boolean(url) || !scene);
    scent.dataset.scent = scene;
    $("use", scent).setAttribute("href", `#scent-${scene}`);
    $("span", scent).textContent = input?.dataset.name ?? "";
    for (const animation of scent.getAnimations({ subtree: true })) {
      animation.cancel();
      animation.play();
    }
  };
  form.addEventListener("change", (event) => {
    if (event.target.type !== "radio") return;
    updatePrice();
    updateScent();
    showSlide(matchSlide(event.target));
  });
  // Остальные фото загружаем сразу после страницы, чтобы выбор менял картинку мгновенно.
  const preload = () => slides.forEach(loadPhoto);
  if (document.readyState === "complete") preload();
  else window.addEventListener("load", preload, { once: true });
  // Нажатие на миниатюру выбирает и сам вариант.
  thumbs.forEach((thumb, index) =>
    thumb.addEventListener("click", () => {
      const value = slides[index].dataset.option;
      const input = value && $$("input[type=radio]", form).find((item) => item.value === value);
      if (input && !input.checked) {
        input.checked = true;
        input.dispatchEvent(new Event("change", { bubbles: true }));
      } else showSlide(index);
    }),
  );

  const stepper = $("[data-stepper]", form);
  stepper?.addEventListener("click", (event) => {
    const button = event.target.closest("[data-step]");
    if (!button) return;
    const input = $("input", stepper);
    input.value = Math.max(Number(input.min), Math.min(Number(input.max), (Number(input.value) || 1) + Number(button.dataset.step)));
  });

  // Браузер мог восстановить выбор после «Назад».
  updatePrice();
  updateScent();
  showSlide(matchSlide());
}
