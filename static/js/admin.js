// «Выбрать все» на странице экспорта: библиотека вешает обработчик в HTML, а CSP это запрещает.
document.addEventListener("change", (event) => {
  if (event.target.id === "select-all-toggle") window.onSelectToggleChange?.(event);
});
