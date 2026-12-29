/** Снег на заднем фоне. Рядом с горящим пламенем снежинки тают. */
import { litFlames } from "./flame.js";
import { $, motionOff, setCookie } from "./utils.js";

const MAX_FLAKES = 150;

export function initSnow() {
  const canvas = $("[data-snow]");
  const toggle = $("[data-snow-toggle]");
  if (!canvas) return;

  const context = canvas.getContext("2d");
  const ratio = Math.min(devicePixelRatio || 1, 1.5);
  let width, height, flakes, color, frame, last;
  let wind = 0;
  let targetWind = 0;
  let scrolled = scrollY;

  const makeFlake = (anywhere) => {
    const depth = Math.random() ** 1.6; // 0 — далеко, 1 — близко
    return {
      x: Math.random() * width,
      y: anywhere ? Math.random() * height : -12,
      depth,
      radius: 0.9 + depth * 2.7,
      speed: 16 + depth * 46,
      sway: Math.random() * 6.28,
      alpha: 0.4 + depth * 0.5,
      crystal: depth > 0.45 && Math.random() < 0.3,
      spin: Math.random() * 6.28,
      melt: 1,
    };
  };

  const resize = () => {
    width = innerWidth;
    height = innerHeight;
    canvas.width = width * ratio;
    canvas.height = height * ratio;
    const count = Math.min(MAX_FLAKES, Math.round((width * height) / 9500));
    flakes = Array.from({ length: count }, () => makeFlake(true));
  };
  const readColor = () => {
    canvas.style.color = "var(--flake)";
    color = getComputedStyle(canvas).color;
  };

  const drawCrystal = (flake, radius) => {
    const size = radius * 2.3;
    context.save();
    context.translate(flake.x, flake.y);
    context.rotate(flake.spin);
    context.lineWidth = Math.max(0.7, radius * 0.3);
    context.beginPath();
    for (let i = 0; i < 6; i++) {
      context.rotate(Math.PI / 3);
      context.moveTo(0, 0);
      context.lineTo(0, size);
      context.moveTo(-size * 0.25, size * 0.85);
      context.lineTo(0, size * 0.58);
      context.lineTo(size * 0.25, size * 0.85);
    }
    context.stroke();
    context.restore();
  };

  const step = (now) => {
    const delta = Math.min((now - last) / 1000, 0.05);
    last = now;
    wind += (targetWind - wind) * delta * 0.8;
    const shift = scrollY - scrolled;
    scrolled = scrollY;
    const heat = [...litFlames].filter((flame) => flame.visible).map((flame) => flame.point());

    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    context.clearRect(0, 0, width, height);
    context.fillStyle = context.strokeStyle = color;

    flakes.forEach((flake, index) => {
      flake.sway += delta;
      flake.spin += delta * 0.5;
      flake.y += flake.speed * delta - shift * flake.depth * 0.35;
      flake.x += (Math.sin(flake.sway) * 9 + wind * (0.4 + flake.depth)) * delta;
      if (flake.x < -12) flake.x = width + 10;
      if (flake.x > width + 12) flake.x = -10;
      if (flake.y < -60) flake.y = height + 8;

      const melting = heat.some(({ x, y, radius }) => Math.hypot(flake.x - x, flake.y - y) < radius);
      flake.melt = melting ? flake.melt - delta * 2.2 : Math.min(1, flake.melt + delta);
      if (flake.y > height + 12 || flake.melt <= 0) {
        flakes[index] = makeFlake(false);
        return;
      }
      const radius = flake.radius * flake.melt;
      context.globalAlpha = flake.alpha * flake.melt;
      if (flake.crystal) drawCrystal(flake, radius);
      else {
        context.beginPath();
        context.arc(flake.x, flake.y, radius, 0, 6.29);
        context.fill();
      }
    });
    frame = requestAnimationFrame(step);
  };

  const run = () => {
    const active = !("off" in canvas.dataset) && !document.hidden && !motionOff.matches;
    if (active && !frame) {
      last = performance.now();
      scrolled = scrollY;
      frame = requestAnimationFrame(step);
    } else if (!active && frame) {
      cancelAnimationFrame(frame);
      frame = 0;
    }
  };

  toggle?.addEventListener("click", () => {
    const on = canvas.toggleAttribute("data-off") === false;
    toggle.setAttribute("aria-pressed", on);
    setCookie("snow", on ? "on" : "off");
    run();
  });
  let resizeTimer;
  addEventListener("resize", () => {
    // На телефоне высота меняется при скрытии адресной строки: снег не перезапускаем.
    if (innerWidth === width && Math.abs(innerHeight - height) < 160) return;
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(resize, 150);
  });
  addEventListener("pointermove", (event) => (targetWind = (event.clientX / width - 0.5) * 60), { passive: true });
  document.addEventListener("visibilitychange", run);
  document.addEventListener("themechange", readColor);
  motionOff.addEventListener("change", run);

  resize();
  readColor();
  run();
}
