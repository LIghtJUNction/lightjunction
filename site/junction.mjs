const tau = Math.PI * 2;
const { sin, cos } = Math;

// Each pair of points gives the centre of one rib and a nearby point on the spine.
function spine(u, side, weights, t) {
  const [link, route, film] = weights;

  // Two separate rings join end-to-end along a single trefoil.
  const f = u / 2 + (side > 0 ? Math.PI : 0);
  const v = u + side * 0.24;
  const loop = f * 2 + 0.28 * sin(t);
  const r = 0.53 + 0.17 * cos(3 * f + t * 0.45);
  return [
    link * (0.45 * cos(u) + side * 0.29) +
      route * (0.61 + side * 0.115) * cos(v) +
      film * r * cos(loop),
    link * 0.405 * sin(u) * 0.65 +
      route * (0.61 + side * 0.115) * sin(v) * cos(side * 0.52 - 0.46) +
      film * r * sin(loop),
    link * 0.405 * sin(u) * 0.76 * side +
      route * (0.61 + side * 0.115) * sin(v) * sin(side * 0.52 - 0.46) +
      film * 0.24 * sin(3 * f + t * 0.45),
  ];
}

function draw(ctx, width, height, weights, t, yaw, tilt) {
  const unit = Math.min(width * 0.47, height * 0.49);
  const a = yaw + 0.24 * sin(t * 0.5),
    b = tilt + 0.18 * cos(t * 0.7);
  const roll = -0.52 + 0.12 * sin(t * 0.32);
  function rotate([x, y, z]) {
    const X = x * cos(a) + z * sin(a),
      Z = z * cos(a) - x * sin(a);
    const Y = y * cos(b) - Z * sin(b);
    return [X * cos(roll) - Y * sin(roll), X * sin(roll) + Y * cos(roll), Z * cos(b) + y * sin(b)];
  }
  ctx.clearRect(0, 0, width, height);
  ctx.save();
  ctx.translate(width / 2, height / 2);
  const ribs = [];
  for (let i = 0; i < 320; i++) {
    const index = i < 160 ? -1 : 1;
    const u = ((i % 160) / 160) * tau;
    const [x, y, z] = rotate(spine(u, index, weights, t));
    const [x1, y1, z1] = rotate(spine(u + 0.001, index, weights, t));
    const dx = x1 - x,
      dy = y1 - y,
      dz = z1 - z;
    const angle = Math.atan2(dy, dx);
    const size = (unit * 3) / (3 - z);
    const radius = size * (0.115 + 0.034 * sin(3 * u + t) + weights[0] * 0.046);
    ribs.push({
      x: x * size,
      y: y * size,
      z,
      angle,
      radius,
      ratio: Math.abs(dz) / Math.hypot(dx, dy, dz),
      index,
      u,
    });
  }
  ribs.sort((a, b) => a.z - b.z);
  for (const { x, y, z, angle, radius, ratio, index, u } of ribs) {
    ctx.beginPath();
    ctx.ellipse(x, y, radius * ratio, radius, angle, 0, tau);
    ctx.fillStyle = '#0a0a0b';
    ctx.fill();
    const light = ctx.createLinearGradient(
      x - radius * 0.55,
      y - radius * 0.83,
      x + radius * 0.55,
      y + radius * 0.83,
    );
    const hot = index === 1;
    light.addColorStop(0, hot ? '#ffd8a8' : '#ffffff');
    light.addColorStop(0.19, hot ? '#ff5014' : '#c9cace');
    light.addColorStop(0.52, hot ? '#4c1303' : '#383639');
    light.addColorStop(0.78, hot ? '#e44309' : '#a2a6a8');
    light.addColorStop(1, hot ? '#ffac62' : '#fefefe');
    ctx.strokeStyle = light;
    ctx.globalAlpha = Math.min(1, 0.76 + z * 0.62 + 0.16 * cos(3 * u - 2 * t));
    const pulse = Math.pow((1 + cos(u - t * 1.7 + index * 1.3)) / 2, 50);
    ctx.lineWidth = 1.15 + pulse * 1.2;
    if (pulse > 0.76) ctx.strokeStyle = hot ? '#ffb36e' : '#fff';
    ctx.stroke();
    ctx.globalAlpha = 1;
  }
  ctx.restore();
}

export function mountJunction(stage, controls) {
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d');
  if (!ctx) {
    stage.hidden = true;
    return;
  }
  stage.prepend(canvas);
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const weights = [1, 0, 0];
  let width,
    height,
    frame,
    previous,
    time = 0;
  let active = 0,
    visible = false,
    paused = false;

  let yaw = 0,
    tilt = 0,
    drag;
  function paint() {
    draw(ctx, width, height, weights, time, yaw, tilt);
  }

  function tick(now) {
    frame = 0;
    if (previous && now - previous < 1000 / 60 - 1) return schedule();
    const dt = Math.min(0.05, (now - (previous ?? now)) / 1000);
    previous = now;
    time += dt;
    const ease = 1 - Math.exp(-dt * 7);
    weights.forEach((v, i) => (weights[i] += (Number(active === i) - v) * ease));
    paint();
    schedule();
  }

  function schedule() {
    if (frame) cancelAnimationFrame(frame);
    if (reduced.matches || paused) {
      weights.forEach((_, i) => (weights[i] = Number(active === i)));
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
  canvas.setAttribute('aria-hidden', 'true');
  const hint = stage.querySelector('.gesture');
  const reset = stage.querySelector('.reset');
  function updateView(x, y) {
    yaw = x;
    tilt = y;
    hint.hidden = !!(x || y);
    reset.hidden = !hint.hidden;
    if (paused || reduced.matches) paint();
  }
  reset.addEventListener('click', () => updateView(0, 0));
  canvas.addEventListener('pointerdown', (e) => {
    if (!e.isPrimary || e.button !== 0) return;
    canvas.setPointerCapture(e.pointerId);
    drag = { x: e.clientX, y: e.clientY, yaw, tilt };
  });
  canvas.addEventListener('pointermove', (e) => {
    if (!drag || !canvas.hasPointerCapture(e.pointerId)) return;
    updateView(
      drag.yaw + ((e.clientX - drag.x) * tau) / width,
      drag.tilt - ((e.clientY - drag.y) * Math.PI) / height,
    );
  });
  canvas.addEventListener('lostpointercapture', () => (drag = null));
  canvas.addEventListener('dblclick', () => updateView(0, 0));
  controls.forEach((button, i) =>
    button.addEventListener('click', () => {
      active = i;
      schedule();
    }),
  );
  const pause = stage.querySelector('.pause');
  pause.hidden = false;
  pause.addEventListener('click', () => {
    paused = !paused;
    pause.setAttribute('aria-pressed', String(paused));
    schedule();
  });
}
