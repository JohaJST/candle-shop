/** Пламя на фитиле фотографии. Координаты фитиля — data-wick-x / data-wick-y в процентах. */
import { motionOff } from "./utils.js";

export const litFlames = new Set();

const noise = (t, seed) =>
  Math.sin(t * 2.1 + seed) * 0.5 + Math.sin(t * 5.3 + seed * 1.7) * 0.3 + Math.sin(t * 11.7 + seed * 2.9) * 0.2;

export class Flame {
  constructor(host, { size = 0.17, onFlicker } = {}) {
    this.host = host;
    this.image = host.querySelector("img");
    this.size = size;
    this.onFlicker = onFlicker;
    this.seed = Math.random() * 100;
    this.level = 0; // 0 — погасла, 1 — горит в полную силу
    this.lit = false;
    this.lean = 0;
    this.push = 0;
    this.smoke = [];
    this.visible = true;
    this.canvas = document.createElement("canvas");
    this.canvas.setAttribute("aria-hidden", "true");
    host.append(this.canvas);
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

    const box = this.height * 5;
    const ratio = Math.min(devicePixelRatio || 1, 2);
    this.box = box;
    this.canvas.width = this.canvas.height = Math.round(box * ratio);
    this.canvas.style.width = this.canvas.style.height = `${box}px`;
    this.canvas.style.left = `${this.x - box / 2}px`;
    this.canvas.style.top = `${this.y - box * 0.62}px`;
    this.ratio = ratio;
    this.host.style.setProperty("--wx", `${(this.x / width) * 100}%`);
    this.host.style.setProperty("--wy", `${((this.y - this.height / 2) / height) * 100}%`);
    if (motionOff.matches) this.draw(0);
  }

  light() {
    this.lit = true;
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

  /** Точка пламени на экране: рядом с ней тает снег. */
  point() {
    const rect = this.host.getBoundingClientRect();
    return { x: rect.left + this.x, y: rect.top + this.y - this.height / 2, radius: this.height * 2.6 * this.level };
  }

  destroy() {
    this.resizer.disconnect();
    this.watcher.disconnect();
    cancelAnimationFrame(this.frame);
    this.host.classList.remove("is-lit");
    litFlames.delete(this);
    this.canvas.remove();
    this.gone = true;
  }

  start() {
    if (this.frame || this.gone) return;
    if (motionOff.matches) {
      this.level = this.lit ? 1 : 0;
      this.smoke = [];
      this.draw(0);
      return;
    }
    let last = performance.now();
    const step = (now) => {
      const delta = Math.min((now - last) / 1000, 0.05);
      last = now;
      this.level += ((this.lit ? 1 : 0) - this.level) * Math.min(1, delta * (this.lit ? 4 : 14));
      this.push *= 1 - Math.min(1, delta * 3);
      for (const puff of this.smoke) puff.age += delta;
      this.smoke = this.smoke.filter((puff) => puff.age < 2);
      this.draw(now / 1000);
      const busy = this.lit || this.smoke.length || this.level > 0.01;
      this.frame = this.visible && busy ? requestAnimationFrame(step) : 0;
    };
    this.frame = requestAnimationFrame(step);
  }

  draw(time) {
    if (!this.height) return;
    const { context: c, box, level } = this;
    c.setTransform(this.ratio, 0, 0, this.ratio, 0, 0);
    c.clearRect(0, 0, box, box);
    c.translate(box / 2, box * 0.62);

    const flicker = noise(time * 1.6, this.seed);
    this.onFlicker?.(flicker * level);
    if (level > 0.01) {
      const height = this.height * level * (1 + flicker * 0.07);
      const lean = height * (noise(time * 0.7, this.seed + 9) * 0.09 + this.push);
      this.glow(height, flicker);
      this.tongue(height, height * 0.2, lean, [[0, "rgba(70,110,255,.35)"], [0.16, "rgba(255,130,30,.75)"], [0.6, "rgba(255,170,60,.9)"], [1, "rgba(255,120,30,.25)"]], height * 0.22);
      this.tongue(height * 0.8, height * 0.135, lean * 0.8, [[0, "rgba(255,190,90,.2)"], [0.25, "rgba(255,226,150,.95)"], [0.75, "rgba(255,240,190,1)"], [1, "rgba(255,200,100,.5)"]], height * 0.1);
      this.tongue(height * 0.5, height * 0.08, lean * 0.4, [[0, "rgba(255,240,210,.3)"], [0.5, "rgba(255,255,244,1)"], [1, "rgba(255,250,220,.8)"]], 0);
    }
    for (const { age, seed } of this.smoke) {
      if (age < 0) continue;
      const rise = age * this.height * 1.1;
      const radius = this.height * (0.04 + age * 0.13);
      const x = Math.sin(age * 3 + seed * 0.2) * this.height * 0.2 * age;
      const gradient = c.createRadialGradient(x, -rise, 0, x, -rise, radius);
      gradient.addColorStop(0, `rgba(225,215,215,${0.24 * (1 - age / 2)})`);
      gradient.addColorStop(1, "rgba(225,215,215,0)");
      c.fillStyle = gradient;
      c.fillRect(x - radius, -rise - radius, radius * 2, radius * 2);
    }
  }

  glow(height, flicker) {
    const c = this.context;
    const radius = height * (2.05 + flicker * 0.12);
    const y = -height * 0.45;
    const gradient = c.createRadialGradient(0, y, 0, 0, y, radius);
    gradient.addColorStop(0, "rgba(255,205,120,.5)");
    gradient.addColorStop(0.3, "rgba(255,165,70,.2)");
    gradient.addColorStop(1, "rgba(255,140,50,0)");
    c.fillStyle = gradient;
    c.fillRect(-radius, y - radius, radius * 2, radius * 2);
  }

  tongue(height, width, lean, stops, blur) {
    const c = this.context;
    const gradient = c.createLinearGradient(0, 0, lean, -height);
    for (const [at, color] of stops) gradient.addColorStop(at, color);
    c.save();
    c.fillStyle = gradient;
    c.shadowColor = "rgba(255,150,50,.8)";
    c.shadowBlur = blur * this.ratio;
    c.beginPath();
    c.moveTo(0, height * 0.03);
    c.bezierCurveTo(-width * 1.7, -height * 0.08, -width * 1.05 + lean * 0.35, -height * 0.56, lean, -height);
    c.bezierCurveTo(width * 1.05 + lean * 0.35, -height * 0.56, width * 1.7, -height * 0.08, 0, height * 0.03);
    c.fill();
    c.restore();
  }
}
