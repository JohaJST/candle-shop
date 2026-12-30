// «Выбрать все» на странице экспорта: библиотека вешает обработчик в HTML, а CSP это запрещает.
document.addEventListener("change", (event) => {
  if (event.target.id === "select-all-toggle") window.onSelectToggleChange?.(event);
});

/* Языки: три блока полей превращаются в три вкладки */
function initLanguageTabs() {
  const blocks = [...document.querySelectorAll("fieldset.ke-lang")];
  if (blocks.length < 2) return;
  const bar = document.createElement("div");
  bar.className = "ke-tabs";
  bar.setAttribute("role", "tablist");
  const open = (index) => {
    blocks.forEach((block, i) => (block.hidden = i !== index));
    [...bar.children].forEach((tab, i) => tab.setAttribute("aria-selected", i === index));
  };
  blocks.forEach((block, index) => {
    const title = block.querySelector("h2, .fieldset-heading");
    const tab = document.createElement("button");
    tab.type = "button";
    tab.setAttribute("role", "tab");
    tab.textContent = title?.textContent.trim() ?? index + 1;
    if (title) title.hidden = true;
    const mark = () => {
      const fields = [...block.querySelectorAll("input[type=text], textarea")];
      tab.classList.toggle("is-empty", fields.some((field) => !field.value.trim()));
      tab.classList.toggle("has-error", Boolean(block.querySelector(".errorlist")));
    };
    mark();
    block.addEventListener("input", mark);
    tab.addEventListener("click", () => open(index));
    bar.append(tab);
  });
  blocks[0].before(bar);
  open(Math.max(0, blocks.findIndex((block) => block.querySelector(".errorlist"))));
}

/* Фитиль: нажатие на фото записывает проценты в поля и показывает точку пламени */
function wickParts(box) {
  const row = box.closest(".inline-related");
  const find = (name) => row.querySelector(`[name$="-${name}"]`);
  return { photo: box.querySelector(".ke-wick__photo"), dot: box.querySelector("i"), x: find("wick_x"), y: find("wick_y"), file: find("image") };
}
const toNumber = (field) => parseFloat(field.value.replace(",", "."));
function placeDot(box) {
  const { dot, x, y, photo } = wickParts(box);
  if (!x) return;
  const ready = Boolean(photo.querySelector("img")) && !Number.isNaN(toNumber(x)) && !Number.isNaN(toNumber(y));
  dot.hidden = !ready;
  if (!ready) return;
  dot.style.left = `${toNumber(x)}%`;
  dot.style.top = `${toNumber(y)}%`;
}
document.addEventListener("click", (event) => {
  const box = event.target.closest("[data-wick]");
  if (!box) return;
  const { x, y, photo } = wickParts(box);
  if (event.target.closest("[data-wick-clear]")) x.value = y.value = "";
  else if (event.target.tagName === "IMG") {
    const rect = photo.getBoundingClientRect();
    x.value = (((event.clientX - rect.left) / rect.width) * 100).toFixed(1);
    y.value = (((event.clientY - rect.top) / rect.height) * 100).toFixed(1);
  } else return;
  placeDot(box);
});
document.addEventListener("input", (event) => {
  if (!/-wick_[xy]$/.test(event.target.name ?? "")) return;
  placeDot(event.target.closest(".inline-related").querySelector("[data-wick]"));
});
document.addEventListener("change", (event) => {
  const input = event.target;
  const box = input.type === "file" && input.closest(".inline-related")?.querySelector("[data-wick]");
  if (!box || !input.files[0]) return;
  const reader = new FileReader();
  reader.onload = () => {
    const { photo } = wickParts(box);
    const image = photo.querySelector("img") ?? new Image();
    image.alt = "";
    image.src = reader.result;
    photo.prepend(image);
    placeDot(box);
  };
  reader.readAsDataURL(input.files[0]);
});

initLanguageTabs();
document.querySelectorAll("[data-wick]").forEach(placeDot);
