// Rasterize local font outlines once. Animation uses no network, GPU API or video.
const { min, max, sin, cos, exp } = Math;
const clamp = (n) => min(1, max(0, n));
const smooth = (n) => n * n * (3 - 2 * n);

function glyph(text, w, h) {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const c = canvas.getContext('2d', { willReadFrequently: true });
  let size = w * 0.167;
  function setFont() {
    c.font = '545 ' + size + 'px Manrope';
    if ('letterSpacing' in c) c.letterSpacing = -size * 0.046 + 'px';
    return c.measureText(text);
  }
  // Make room for the adjacent hooks at the t/J joint.
  const parts = text === 'LightJunction' ? ['Light', 'Junction'] : [text];
  const gap = parts.length === 2 ? w * 0.01 : 0;
  const measure = setFont();
  size *= min(
    1,
    (w - 12 - gap) / max(measure.width, measure.actualBoundingBoxLeft + measure.actualBoundingBoxRight),
  );
  const m = setFont();
  c.fillStyle = 'white';
  let left = (w - m.actualBoundingBoxRight + m.actualBoundingBoxLeft - gap) / 2;
  for (const part of parts) {
    c.fillText(part, left, (h + m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2);
    left += c.measureText(part).width + gap;
  }
  const d = c.getImageData(0, 0, w, h).data;
  const profile = new Float32Array(w * h),
    temp = new Float32Array(w * h);
  for (let i = 0; i < profile.length; i++) profile[i] = d[4 * i + 3] / 255;
  const r = Math.round(w * 0.006);
  // Round the edges of the ink to make a height field for reflections.
  for (let pass = 0; pass < 3; pass++) {
    for (let y = 0; y < h; y++) {
      let sum = 0;
      for (let x = -r; x < w; x++) {
        if (x + r < w) sum += profile[y * w + x + r];
        if (x > r) sum -= profile[y * w + x - r - 1];
        if (x >= 0) temp[y * w + x] = sum / (2 * r + 1);
      }
    }
    for (let x = 0; x < w; x++) {
      let sum = 0;
      for (let y = -r; y < h; y++) {
        if (y + r < h) sum += temp[(y + r) * w + x];
        if (y > r) sum -= temp[(y - r - 1) * w + x];
        if (y >= 0) profile[y * w + x] = sum / (2 * r + 1);
      }
    }
  }
  const cells = [];
  const pixels = new Uint32Array(d.buffer);
  for (let x = 0; x < w; x++)
    for (let y = 1; y < h - 1; y++) {
      const k = y * w + x;
      if (!d[k * 4 + 3]) continue;
      const dx = (profile[k + 1] - profile[k - 1]) * w * 0.007;
      const dy = (profile[k + w] - profile[k - w]) * w * 0.007;
      const u = x / w,
        v = y / h;
      const env = v + 0.1 * sin(u * 9 + v * 2) + 0.13 * dy + 0.12 * dx;
      const horizon = exp(-(((env - 0.52) * 21) ** 2));
      const edge = (1 - profile[k]) ** 3;
      const f = 0.79 + 0.17 * cos(7 * env - 2.25) + 0.3 * horizon + edge * 0.58;
      d[k * 4] = 245 * f + 12 * dy;
      d[k * 4 + 1] = 248 * f + 6 * dy;
      d[k * 4 + 2] = 255 * f;
      if (d[k * 4 + 3] > 127) cells.push(k);
    }
  if (!cells.length) throw new Error('No ink in heading');
  return { pixels, cells: Uint32Array.from(cells) };
}

function renderer(canvas, w, pad) {
  const count = Math.round(w * w * 0.036);
  const ctx = canvas.getContext('2d');
  const h = Math.round(w * 0.22);
  const top = Math.round(w * 0.135);
  const W = (canvas.width = w + 2 * pad),
    H = (canvas.height = h + 2 * top);
  canvas.style.width = (W / w) * 100 + '%';
  const image = ctx.createImageData(W, H);
  const out = image.data;
  const words = new Map();
  function get(text) {
    if (!words.has(text)) words.set(text, glyph(text, w, h));
    return words.get(text);
  }
  // Stable per-particle seeds keep adjacent frames coherent and reversible.
  const random = new Float32Array(count * 4);
  let seed = 126;
  for (let i = 0; i < random.length; i++) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    random[i] = seed / 4294967296;
  }
  const reachById = new Float32Array(count);
  for (let i = 0; i < count; i++) {
    const a = random[i * 4 + 2],
      b = random[i * 4 + 3];
    reachById[i] = 0.01 + 0.13 * a * a + 0.09 * b ** 16;
  }
  const glow = document.createElement('canvas');
  glow.width = Math.floor(W / 9);
  glow.height = Math.floor(H / 9);
  const light = glow.getContext('2d');
  function illuminate(word, release, time, pointer = -1, force = 0) {
    const { pixels: surface, cells } = get(word);
    const pixels = new Uint32Array(out.buffer);
    pixels.fill(0);
    // The wave travels along the word. At full release the light field
    // has no dependency on either string and can settle into any new word.
    const spread = release * (1 - release) * 4;
    let bloom = 0;
    for (let x = 0; x < w; x++) {
      const u = x / w;
      const ds = (u - pointer) * 10;
      const heat = force * exp(-ds * ds);
      const dist = clamp(release + (u - 0.5) * spread * 0.85);
      const energy = max(heat, dist);
      const opacity = clamp(1 - energy * 2.45);
      bloom = max(bloom, energy);
      if (!opacity) continue;
      const shift = Math.round((cos(u * 13 - time * 1.3) * dist + sin(ds * 2) * heat) * w * 0.042);
      const spec = 1 + energy * 0.7;
      for (let y = 0; y < h; y++) {
        const sample = surface[y * w + x];
        if (!sample) continue;
        const k = (y + top + shift) * W + x + pad;
        pixels[k] = sample;
        if (energy > 0.001) {
          out[k * 4] *= opacity * spec;
          out[k * 4 + 1] *= opacity;
          out[k * 4 + 2] *= opacity;
        }
      }
    }
    if (bloom > 0.001)
      for (let i = 0; i < count; i++) {
        const r = random[i * 4],
          s = random[i * 4 + 1],
          a = random[i * 4 + 2],
          b = random[i * 4 + 3];
        const id = (i + r) / count;
        const pos = cells[Math.floor(id * cells.length)];
        const x = pos % w,
          y = (pos / w) | 0;
        const u = x / w;
        const d = clamp(release + (0.85 * (u - 0.5) + 0.55 * (s - 0.5)) * spread);
        const t = smooth(d);
        const ds = (u - pointer) * 8;
        const heat = force ? force * exp(-ds * ds) * (1 - release) : 0;
        const speed = max(d, heat);
        if (speed < 0.002) continue;
        const reach = reachById[i];
        // Two coherent families of rays with a much sparser outer spray.
        const flow = 8 * id - time * 2 + (s - 0.5) * 0.3 + (r < 0.5 ? 0 : Math.PI);
        const vx = reach * (cos(flow) * 0.9 + b - 0.5);
        const vy = (0.043 + reach * 0.48) * sin(flow) + (s - 0.5) * reach * 0.55;
        const orbit = 6 * a + ds * 2 - time * 1.8;
        const px =
          pad +
          x * (1 - t) +
          w * (t * (id + vx) + (heat ? heat * (0.052 * ds + reach * cos(orbit) * 0.84) : 0));
        const py =
          top +
          y * (1 - t) +
          h * 0.5 * t +
          w * (t * vy + (heat ? heat * reach * sin(orbit) * 0.76 : 0));
        const ix = px | 0,
          iy = py | 0;
        if (ix < 0 || ix >= W - 1 || iy < 0 || iy >= H - 1) continue;
        const k = (iy * W + ix) * 4;
        const fx = px - ix,
          fy = py - iy;
        // Taper the outer spray before it reaches the biography.
        const falloff = clamp((top + h + 0.018 * w - py) / (0.035 * w));
        const intensity = (falloff * (0.35 + 2.3 * b * b) * min(1, speed * 4) * w * w) / (count * 24);
        const warm = clamp(0.5 + 0.83 * sin(flow + a * 1.4));
        const red = 124 + warm * 131,
          green = 180,
          blue = 255 - warm * 154;
        for (let l = 0; l < 4; l++) {
          const at = k + (l & 1) * 4 + (l >> 1) * W * 4;
          const lum = intensity * (l & 1 ? fx : 1 - fx) * (l >> 1 ? fy : 1 - fy);
          out[at] += red * lum;
          out[at + 1] += green * lum;
          out[at + 2] += blue * lum;
          out[at + 3] = 255;
        }
      }
    ctx.putImageData(image, 0, 0);
    if (bloom > 0.005) {
      light.clearRect(0, 0, glow.width, glow.height);
      light.imageSmoothingQuality = 'medium';
      light.drawImage(canvas, 0, 0, glow.width, glow.height);
      ctx.save();
      ctx.globalCompositeOperation = 'lighter';
      ctx.globalAlpha = 0.36 * bloom;
      ctx.drawImage(glow, 0, 0, W, H);
      ctx.restore();
    }
  }
  return illuminate;
}

// Split at the shared light field. Rapid changes can reverse at any point
// without splicing fragments of names together or queuing old selections.
export function advance(state, target, dt) {
  const leaving = state.word !== target;
  state.release = clamp(state.release + (leaving ? dt / 0.32 : -dt / 0.54));
  if (state.release === 1) state.word = target;
}

export async function mountLight() {
  const reduced = matchMedia('(prefers-reduced-motion: reduce), (forced-colors: active)');
  if (
    reduced.matches ||
    !window.ResizeObserver ||
    !window.IntersectionObserver ||
    !CSS.supports('width', '1cqi')
  )
    return;
  const heading = document.querySelector('h1');
  const header = heading.parentElement;
  const name = heading.textContent;
  const projects = document.querySelectorAll('#work a, #project-z summary');
  const font = await document.fonts.load('545 120px Manrope', name);
  if (!font.length) return;
  const canvas = document.createElement('canvas');
  canvas.setAttribute('aria-hidden', 'true');
  const state = { word: name, release: 1 };
  let target = name,
    opening = true,
    visible = false,
    frame,
    previous,
    clock = 0;
  let pointer = 0.5,
    spot = 0.5,
    force = 0,
    lastTouch = -Infinity;
  let replay = false;
  let render;
  const abort = new AbortController();
  const options = { signal: abort.signal };
  const resize = new ResizeObserver(() => {
    render = undefined;
    start();
  });
  const view = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    start();
  });
  function start() {
    if (reduced.matches || document.hidden || !visible) {
      cancelAnimationFrame(frame);
      frame = previous = undefined;
      if (reduced.matches) {
        header.classList.remove('lit');
        canvas.remove();
        opening = replay = false;
        state.release = force = 0;
        state.word = target = name;
      }
      return;
    }
    if (frame === undefined) frame = requestAnimationFrame(tick);
  }
  function tick(now) {
    frame = undefined;
    const dt = min(0.05, (now - (previous ?? now)) / 1000);
    if (previous && dt < 0.014) {
      start();
      return;
    }
    previous = now;
    clock += dt;
    if (opening) {
      state.release = clamp(1 - clock / 1.28);
      opening = state.release > 0;
    } else if (replay) {
      state.release = clamp(state.release + dt / 0.39);
      if (state.release === 1) replay = false;
    } else advance(state, target, dt);
    const peak = now - lastTouch < 90 ? 0.95 : 0;
    force += (peak - force) * (1 - exp(-dt * (peak ? 26 : 8)));
    if (force < 0.003 && !peak) force = 0;
    spot += (pointer - spot) * (1 - exp(-dt * 19));
    try {
      if (!render) {
        const cssWidth = header.clientWidth;
        const width = Math.round(min(1152, max(540, cssWidth * min(2, devicePixelRatio * 1.55))));
        // Only allocate side bleed that the viewport can actually display.
        const side = max(0, (document.documentElement.clientWidth - cssWidth) / 2 - 2);
        const pad = Math.floor(width * min(0.22, side / cssWidth));
        render = renderer(canvas, width, pad);
      }
      render(state.word, state.release, clock, spot, force);
      if (!canvas.isConnected) {
        header.append(canvas);
        header.classList.add('lit');
      }
    } catch {
      // Keep the real heading on devices that block canvas readback.
      canvas.remove();
      header.classList.remove('lit');
      abort.abort();
      resize.disconnect();
      view.disconnect();
      return;
    }
    if (replay || state.release || target !== state.word || force || peak) start();
    else previous = undefined;
  }
  function select(text) {
    if (reduced.matches || target === text) return;
    opening = replay = false;
    target = text;
    start();
  }
  function brush(event) {
    if (reduced.matches || !event.isPrimary) return;
    const box = heading.getBoundingClientRect();
    pointer = clamp((event.clientX - box.left) / box.width);
    if (!force) spot = pointer;
    lastTouch = performance.now();
    select(name);
    start();
  }
  header.addEventListener('pointermove', brush, options);
  header.addEventListener('pointerdown', brush, options);
  // A tap replays the full effect on touch screens without hijacking links or scrolling.
  header.addEventListener(
    'click',
    () => {
      if (reduced.matches || window.getSelection()?.type === 'Range') return;
      opening = false;
      replay = true;
      start();
    },
    options,
  );
  for (const item of projects) {
    const title = item.querySelector('strong').textContent;
    item.addEventListener(
      'pointerenter',
      (event) => {
        if (event.pointerType !== 'touch') select(title);
      },
      options,
    );
    item.addEventListener('pointerleave', () => select(name), options);
    item.addEventListener(
      'focus',
      () => {
        if (item.matches(':focus-visible')) select(title);
      },
      options,
    );
    item.addEventListener('blur', () => select(name), options);
  }
  document.addEventListener('visibilitychange', start, options);
  reduced.addEventListener('change', start, options);
  resize.observe(header);
  window.addEventListener(
    'resize',
    () => {
      render = undefined;
      start();
    },
    options,
  );
  view.observe(header);
}
