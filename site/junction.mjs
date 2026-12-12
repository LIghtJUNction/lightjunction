// One family of strands. Each project changes the path of the same strand.
export function mountJunction(stage, controls) {
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d');
  if (!ctx) { stage.hidden = true; return; }
  stage.prepend(canvas);
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const weights = [1, 0, 0];
  let width, height, palette, frame, previous, time = 0;
  let active = 0, visible = false, paused = false, aim = 0, bend = 0;

  function paint() {
    ctx.clearRect(0, 0, width, height);
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = palette;
    const count = width < 650 ? 96 : 168;
    const steps = Math.min(320, Math.ceil(width / 6));
    const [direct, split, orbit] = weights;
    for (let i = 0; i < count; i++) {
      const u = i / count;
      const a = u * 2 - 1;
      const phase = time * .52 + u * 4;
      const lane = Math.floor(u * 3) - 1;
      const spark = (u * 83.17 + time * (.19 + u * .08)) % 1;
      ctx.beginPath();
      for (let j = 0; j <= steps; j++) {
        const t = j / steps;
        const x = t * 2 - 1;
        const k = Math.PI * x;
        const ribbon = .23 * Math.sin(k * 1.12 + phase * .34 - .7)
          + a * .17 * Math.sin(k * 1.58 - time * .29)
          + .09 * Math.cos(k * 2 + phase);
        const fork = lane * .255 / (1 + Math.exp(-8 * x))
          + .1 * Math.sin(k * 1.6 + phase) + a * .05;
        const loop = k * 1.55 + a * .8 + .65 * Math.sin(time * .72);
        const px = width * (t - orbit * .255 * Math.sin(loop) * (1 - x * x));
        const py = height * (.5 + direct * .86 * ribbon + split * fork
          + orbit * (.34 * Math.cos(loop) + .08 * a)
          + bend * .055 * (1 - x * x));
        ctx.lineTo(px, py);
        if (Math.abs(t - spark) < .5 / steps) {
          ctx.globalAlpha = .8;
          ctx.fillStyle = '#ffe2ca';
          ctx.fillRect(px, py, 1.8, 1.25);
        }
      }
      ctx.lineWidth = i % 19 ? .78 : 1.45;
      ctx.globalAlpha = i % 19 ? .35 : .68;
      ctx.stroke();
    }
  }

  function tick(now) {
    frame = 0;
    const dt = Math.min(.05, (now - (previous ?? now)) / 1000);
    previous = now;
    time += dt;
    const ease = 1 - Math.exp(-dt * 7);
    bend += (aim - bend) * ease;
    weights.forEach((v, i) => weights[i] += (Number(active === i) - v) * ease);
    paint();
    schedule();
  }

  function schedule() {
    if (frame) cancelAnimationFrame(frame);
    if (reduced.matches || paused) {
      weights.forEach((_, i) => weights[i] = Number(active === i));
      bend = 0;
      paint();
    } else if (visible && !document.hidden) {
      frame = requestAnimationFrame(tick);
    }
  }

  function resize() {
    width = stage.clientWidth;
    height = stage.clientHeight;
    const scale = Math.min(devicePixelRatio, 2, 2048 / width);
    canvas.width = width * scale;
    canvas.height = height * scale;
    ctx.setTransform(scale, 0, 0, scale, 0, 0);
    palette = ctx.createLinearGradient(0, 0, width, 0);
    ['#8444fb', '#c288ff', '#ff6389', '#ff7838', '#ffcf8d'].forEach((color, i) =>
      palette.addColorStop(i / 4, color));
    schedule();
  }

  resize();
  new ResizeObserver(resize).observe(stage);
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    schedule();
  }).observe(stage);
  document.addEventListener('visibilitychange', schedule);
  reduced.addEventListener('change', schedule);
  stage.addEventListener('pointermove', e => {
    aim = (e.clientY - stage.getBoundingClientRect().top) / height * 2 - 1;
  });
  stage.addEventListener('pointerleave', () => aim = 0);
  controls.forEach((button, i) => button.addEventListener('click', () => {
    active = i;
    schedule();
  }));
  const pause = stage.querySelector('button');
  pause.hidden = false;
  pause.addEventListener('click', () => {
    paused = !paused;
    pause.setAttribute('aria-pressed', String(paused));
    schedule();
  });
}
