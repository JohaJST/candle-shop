/** Один общий цикл кадров для снега и всех огоньков: браузер просыпается один раз за кадр. */
const tasks = new Set();
let frame = 0;
let last = 0;

function step(now) {
  const delta = Math.min((now - last) / 1000, 0.05);
  last = now;
  for (const task of tasks) task(delta, now / 1000);
  frame = tasks.size ? requestAnimationFrame(step) : 0;
}

export function addTask(task) {
  tasks.add(task);
  if (frame) return;
  last = performance.now();
  frame = requestAnimationFrame(step);
}

export const removeTask = (task) => tasks.delete(task);
