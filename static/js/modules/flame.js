/**
 * Пламя на фитиле фотографии. Координаты фитиля — data-wick-x / data-wick-y в процентах.
 *
 * Всё дорогое (размытие, градиенты, контур) готовится один раз. В кадре остаются
 * только сдвиг и растяжение готовых заготовок, поэтому пламя почти не нагружает телефон.
 */
import { addTask, removeTask } from "./ticker.js";
import { motionOff } from "./utils.js";

export const litFlames = new Set();

const FRAME = 1 / 32; // пламени хватает 30 кадров в секунду
const MAX_RATIO = 1.5;
// Холст в высотах пламени: ширина, место сверху (для дыма) и снизу.
const WIDE = 2;
const ABOVE = 2.7;
const BELOW = 0.35;
const GLOW = 2.05; // радиус света вокруг пламени

const noise = (t, seed) =>
  Math.sin(t * 2.1 + seed) * 0.5 + Math.sin(t * 5.3 + seed * 1.7) * 0.3 + Math.sin(t * 11.7 + seed * 2.9) * 0.2;

/** Круглое пятно света на отдельном холсте. */
function spot(size, stops) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = size;
  const context = canvas.getContext("2d");
  const half = size / 2;
  const gradient = context.createRadialGradient(half, half, 0, half, half, half);
  for (const [at, color] of stops) gradient.addColorStop(at, color);
  context.fillStyle = gradient;
  context.fillRect(0, 0, size, size);
  return canvas;
}

let parts;
/** Заготовки, общие для всех свечей. Язычок описан в единицах: высота 1, полуширина 1. */
function getParts() {
  if (parts) return parts;
  const context = document.createElement("canvas").getContext("2d");
  const paint = (stops) => {
    const gradient = context.createLinearGradient(0, 0, 0, -1);
    for (const [at, color] of stops) gradient.addColorStop(at, color);
    return gradient;
  };
  parts = {
    halo: spot(128, [[0, "rgba(255,150,50,.75)"], [0.45, "rgba(255,140,45,.36)"], [1, "rgba(255,120,30,0)"]]),
    smoke: spot(64, [[0, "rgba(225,215,215,1)"], [1, "rgba(225,215,215,0)"]]),
    shape: new Path2D("M0 .03C-1.7-.08-1.05-.56 0-1 1.05-.56 1.7-.08 0 .03Z"),
    // высота, ширина, наклон, краска
    tongues: [
      [1, 0.2, 1, paint([[0, "rgba(70,110,255,.35)"], [0.16, "rgba(255,130,30,.75)"], [0.6, "rgba(255,170,60,.9)"], [1, "rgba(255,120,30,.25)"]])],
      [0.8, 0.135, 0.8, paint([[0, "rgba(255,190,90,.2)"], [0.25, "rgba(255,226,150,.95)"], [0.75, "rgba(255,240,190,1)"], [1, "rgba(255,200,100,.5)"]])],
      [0.5, 0.08, 0.4, paint([[0, "rgba(255,240,210,.3)"], [0.5, "rgba(255,255,244,1)"], [1, "rgba(255,250,220,.8)"]])],
    ],
  };
  return parts;
}

export class Flame {
  constructor(host, { size = 0.17, onFlicker } = {}) {
    this.host = host;
    this.image = host.querySelector("img");
    this.size = size;
    this.onFlicker = onFlicker;
    this.seed = Math.random() * 100;
    this.level = 0; // 0 — погасла, 1 — горит в полную силу
    this.lit = false;
    this.push = 0;
    this.smoke = [];
    this.visible = true;
    this.wait = 0;
    this.tick = (delta, time) => this.step(delta, time);
    this.canvas = document.createElement("canvas");
    this.canvas.setAttribute("aria-hidden", "true");
    // Свет вокруг пламени — отдельный слой: его прозрачность меняет видеокарта, а не холст.
    this.glow = document.createElement("span");
    this.glow.className = "flame-glow";
    this.glow.setAttribute("aria-hidden", "true");
    host.append(this.glow, this.canvas);
    this.context = this.canvas.getContext("2d");
    this.resizer = new ResizeObserver(() => this.layout());
    this.resizer.observe(host);
    this.watcher = new IntersectionObserver(([entry]) => {
      this.visible = entry.isIntersecting;
      if (this.visible) this.start();
    });
    this.watcher.observe(host);
    if (!this.image.complete) this.image.addEventListener("load", () => this.layout(), { once: true });
    this.layout();
  }

  static canBurn(host) {
    return Boolean(host?.dataset.wickX);
  }

  /** Находит фитиль с учётом object-fit: cover. */
  layout() {
    const { clientWidth: width, clientHeight: height } = this.host;
    const naturalWidth = this.image.naturalWidth || Number(this.image.getAttribute("width"));
    const naturalHeight = this.image.naturalHeight || Number(this.image.getAttribute("height"));
    if (!width || !height || !naturalWidth) return;
    const scale = Math.max(width / naturalWidth, height / naturalHeight);
    const shownWidth = naturalWidth * scale;
    const shownHeight = naturalHeight * scale;
    this.x = (width - shownWidth) / 2 + (shownWidth * this.host.dataset.wickX) / 100;
    this.y = (height - shownHeight) / 2 + (shownHeight * this.host.dataset.wickY) / 100;
    this.height = shownWidth * this.size;
    this.ratio = Math.min(devicePixelRatio || 1, MAX_RATIO);
    this.rect = null;

    const canvasWidth = this.height * WIDE;
    const canvasHeight = this.height * (ABOVE + BELOW);
    const pixels = [Math.round(canvasWidth * this.ratio), Math.round(canvasHeight * this.ratio)];
    if (this.canvas.width !== pixels[0] || this.canvas.height !== pixels[1]) [this.canvas.width, this.canvas.height] = pixels;
    Object.assign(this.canvas.style, {
      width: `${canvasWidth}px`,
      height: `${canvasHeight}px`,
      left: `${this.x - canvasWidth / 2}px`,
      top: `${this.y - this.height * ABOVE}px`,
    });
    const glowSize = this.height * GLOW * 2;
    Object.assign(this.glow.style, {
      width: `${glowSize}px`,
      height: `${glowSize}px`,
      left: `${this.x - glowSize / 2}px`,
      top: `${this.y - this.height * 0.45 - glowSize / 2}px`,
    });
    this.host.style.setProperty("--wx", `${(this.x / width) * 100}%`);
    this.host.style.setProperty("--wy", `${((this.y - this.height / 2) / height) * 100}%`);
    if (motionOff.matches) this.draw(0);
  }

  light({ instant = false } = {}) {
    this.lit = true;
    if (instant) this.level = 1;
    this.smoke = [];
    this.host.classList.add("is-lit");
    litFlames.add(this);
    this.start();
  }

  blow() {
    if (!this.lit) return;
    this.lit = false;
    this.host.classList.remove("is-lit");
    litFlames.delete(this);
    this.smoke = Array.from({ length: 16 }, (_, i) => ({ age: -i * 0.07, seed: Math.random() * 10 }));
    this.start();
  }

  toggle() {
    this.lit ? this.blow() : this.light();
    return this.lit;
  }

  /** Точка пламени на экране: рядом с ней тает снег. Место на странице измеряем не чаще 4 раз в секунду. */
  point() {
    const now = performance.now();
    if (!this.rect || scrollY !== this.rectScroll || now - this.rectTime > 250) {
      this.rect = this.host.getBoundingClientRect();
      this.rectScroll = scrollY;
      this.rectTime = now;
    }
    return { x: this.rect.left + this.x, y: this.rect.top + this.y - this.height / 2, radius: this.height * 2.6 * this.level };
  }

  destroy() {
    this.gone = true;
    this.stop();
    this.resizer.disconnect();
    this.watcher.disconnect();
    this.host.classList.remove("is-lit");
    litFlames.delete(this);
    this.canvas.remove();
    this.glow.remove();
  }

  start() {
    if (this.gone) return;
    if (motionOff.matches) {
      this.level = this.lit ? 1 : 0;
      this.smoke = [];
      this.draw(0);
      return;
    }
    addTask(this.tick);
  }

  stop() {
    removeTask(this.tick);
  }

  step(passed, time) {
    this.wait += passed;
    if (this.wait < FRAME - 0.004) return;
    const delta = this.wait;
    this.wait = 0;
    this.level += ((this.lit ? 1 : 0) - this.level) * Math.min(1, delta * (this.lit ? 4 : 14));
    this.push *= 1 - Math.min(1, delta * 3);
    if (this.smoke.length) {
      for (const puff of this.smoke) puff.age += delta;
      this.smoke = this.smoke.filter((puff) => puff.age < 2);
    }
    this.draw(time);
    if (!this.visible || !(this.lit || this.smoke.length || this.level > 0.01)) this.stop();
  }

  draw(time) {
    if (!this.height) return;
    const { context: c, level, ratio } = this;
    const { halo, smoke, shape, tongues } = getParts();
    const originX = (this.height * WIDE * ratio) / 2;
    const originY = this.height * ABOVE * ratio;
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.clearRect(0, 0, this.canvas.width, this.canvas.height);

    const flicker = noise(time * 1.6, this.seed);
    this.onFlicker?.(flicker * level, this.lit);
    this.glow.style.opacity = (level * (0.88 + flicker * 0.12)).toFixed(2);

    if (level > 0.01) {
      const height = this.height * level * (1 + flicker * 0.07) * ratio;
      const lean = noise(time * 0.7, this.seed + 9) * 0.09 + this.push;
      c.setTransform(height, 0, -lean, height, originX, originY);
      c.drawImage(halo, -0.42, -1.3, 0.84, 1.55);
      for (const [tall, wide, tilt, paint] of tongues) {
        c.setTransform(height * wide, 0, -height * tall * lean * tilt, height * tall, originX, originY);
        c.fillStyle = paint;
        c.fill(shape);
      }
    }
    if (this.smoke.length) {
      c.setTransform(ratio, 0, 0, ratio, originX, originY);
      for (const { age, seed } of this.smoke) {
        if (age < 0) continue;
        const radius = this.height * (0.04 + age * 0.13);
        const x = Math.sin(age * 3 + seed * 0.2) * this.height * 0.2 * age;
        c.globalAlpha = 0.24 * (1 - age / 2);
        c.drawImage(smoke, x - radius, -age * this.height * 1.1 - radius, radius * 2, radius * 2);
      }
      c.globalAlpha = 1;
    }
  }
}
