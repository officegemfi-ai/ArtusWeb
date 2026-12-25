/* Artus · homepage only: the hero that shrinks into a card as you scroll, its video, and the slow drift of the Earth photo. */
try {
/* Artus V74 · hero scroll story (desktop), smoothed.
   - the animation follows the scroll with a soft, frame-rate-independent glide (no steps from mouse wheels)
   - only compositor-friendly properties change per frame (opacity, transform, clip-path)
   - positions are measured once per resize, not every frame */
(() => {
  'use strict';
  const wrap = document.querySelector('[data-heroscroll]'); if (!wrap) return;
  const hero = wrap.querySelector('.x-hero'), vid = hero.querySelector('.x-hvid'), shade = hero.querySelector('.x-hvid__shade');
  const light = hero.querySelector('.x-hlight'), copy = hero.querySelector('.x-hero__in'), clocks = hero.querySelector('.x-clocks');
  const split = hero.querySelector('.x-hsplit'); if (!vid || !split || !light) return;
  const L = split.querySelector('.x-hsplit__l'), R = split.querySelector('.x-hsplit__r'), lead = split.querySelector('.x-hsplit__lead');
  const video = vid.querySelector('video');
  // two inner frames that show the same video zoomed out, like windows stacked into depth (collapsed state only)
  const stack = document.createElement('div'); stack.className = 'x-hvid__stack'; stack.setAttribute('aria-hidden', 'true');
  const layers = [0.075, 0.2].map(inset => {
    const el = document.createElement('div'); el.className = 'x-hvid__layer';
    const cv = document.createElement('canvas'); el.appendChild(cv); stack.appendChild(el);
    return { inset, el, cv, ctx: cv.getContext('2d'), w: 0, h: 0 };
  });
  vid.insertBefore(stack, shade);
  let poster = null;
  if (video && video.poster) { poster = new Image(); poster.src = video.poster; }
  let layerAlpha = 0, drawing = 0, lastFrameT = -1;
  function drawLayers() {
    drawing = 0;
    if (!on || layerAlpha <= 0.001) return;
    const src = video && video.readyState >= 2 ? video : (poster && poster.complete ? poster : null);
    if (src) {
      const sw = src.videoWidth || src.naturalWidth, sh = src.videoHeight || src.naturalHeight;
      const t = video ? video.currentTime : 0;
      if (sw && (t !== lastFrameT || src === poster)) {
        lastFrameT = t;
        for (const L of layers) {
          if (!L.w) continue;
          const s = Math.max(L.cv.width / sw, L.cv.height / sh), dw = sw * s, dh = sh * s;
          L.ctx.drawImage(src, (L.cv.width - dw) / 2, (L.cv.height - dh) * 0.4, dw, dh);
        }
      }
    }
    drawing = requestAnimationFrame(drawLayers);
  }
  const mq = matchMedia('(max-width: 900px)'), rm = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const ease = x => (x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  const easeOut = x => 1 - Math.pow(1 - x, 3);
  const lerp = (a, b, t) => a + (b - a) * t;
  let on = false, g = null, target = 0, cur = 0, raf = 0, last = 0;

  function reset() {
    [vid, shade, light, copy, clocks, L, R, lead, video].forEach(el => el && (el.style.cssText = ''));
    split.style.opacity = '';
    layers.forEach(L => (L.el.style.cssText = '')); layerAlpha = 0;
  }
  function measure() {
    const W = hero.clientWidth, H = innerHeight;
    const top = wrap.getBoundingClientRect().top + scrollY, total = Math.max(1, wrap.offsetHeight - H);
    const cw = Math.min(Math.max(320, W * .34), 640), ch = Math.min(H * .58, cw * 1.04), cy = H * .47, gap = Math.max(36, W * .025);
    g = { W, H, top, total, cw, ch, cy };
    // text positions are set once; per frame only opacity and transform change
    L.style.right = ((W + cw) / 2 + gap).toFixed(1) + 'px'; L.style.top = cy.toFixed(1) + 'px';
    R.style.left = ((W + cw) / 2 + gap).toFixed(1) + 'px'; R.style.top = cy.toFixed(1) + 'px';
    lead.style.top = (cy + ch / 2 + 34).toFixed(1) + 'px';
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    for (const L of layers) {
      const ins = L.inset * cw, w = cw - 2 * ins, h = ch - ins - ins * 0.9;
      L.w = w; L.h = h;
      L.el.style.left = ((W - w) / 2).toFixed(1) + 'px'; L.el.style.top = (cy - ch / 2 + ins).toFixed(1) + 'px';
      L.el.style.width = w.toFixed(1) + 'px'; L.el.style.height = h.toFixed(1) + 'px';
      L.el.style.transformOrigin = `50% ${(ch / 2 - ins).toFixed(1)}px`;
      L.cv.width = Math.round(w * dpr); L.cv.height = Math.round(h * dpr); lastFrameT = -1;
    }
  }
  function apply(p) {
    const { W, H, cw, ch, cy } = g;
    const c = ease(clamp(p / .72));
    const l = lerp(0, (W - cw) / 2, c), t = lerp(0, cy - ch / 2, c), b = lerp(0, H - (cy + ch / 2), c), rad = lerp(0, 30, c);
    vid.style.clipPath = `inset(${t.toFixed(2)}px ${l.toFixed(2)}px ${b.toFixed(2)}px ${l.toFixed(2)}px round ${rad.toFixed(2)}px)`;
    if (video) video.style.transform = `scale(${lerp(1, .88, c).toFixed(4)})`;
    shade.style.opacity = (1 - c * .9).toFixed(4);
    layerAlpha = ease(clamp((c - .78) / .22));
    const cardW = W - 2 * l, grow = cardW / cw;
    layers.forEach((L, i) => {
      L.el.style.opacity = layerAlpha.toFixed(4);
      L.el.style.transform = `scale(${(grow * lerp(1.06 + i * .04, 1, layerAlpha)).toFixed(4)})`;
    });
    if (layerAlpha > .001 && !drawing) drawing = requestAnimationFrame(drawLayers);
    light.style.opacity = ease(clamp((p - .03) / .32)).toFixed(4);            // the page turns light behind the card
    const a = 1 - easeOut(clamp(p / .28));
    copy.style.opacity = a.toFixed(4); copy.style.transform = `translate3d(0,${(-easeOut(clamp(p / .5)) * 70).toFixed(2)}px,0)`;
    copy.style.visibility = a < .01 ? 'hidden' : '';
    if (clocks) { clocks.style.opacity = a.toFixed(4); clocks.style.visibility = a < .01 ? 'hidden' : ''; }
    const s = ease(clamp((p - .34) / .38));
    split.style.opacity = '1';
    const exX = Math.max(0, (cardW - cw) / 2), cardH = H - t - b, exY = Math.max(0, (cardH - ch) / 2);   // keep text clear of the card while it is still shrinking
    L.style.opacity = s.toFixed(4); L.style.transform = `translate3d(${(-exX + (1 - s) * 70).toFixed(2)}px,-50%,0)`;
    R.style.opacity = s.toFixed(4); R.style.transform = `translate3d(${(exX - (1 - s) * 70).toFixed(2)}px,-50%,0)`;
    const ld = ease(clamp((p - .56) / .34));
    lead.style.opacity = ld.toFixed(4); lead.style.transform = `translate3d(-50%,${(exY + (1 - ld) * 18).toFixed(2)}px,0)`;
  }
  const readTarget = () => { target = clamp((scrollY - g.top) / g.total); };
  function tick(now) {
    raf = 0;
    const dt = last ? Math.min(.05, (now - last) / 1000) : .016; last = now;
    cur += (target - cur) * (1 - Math.exp(-dt / .11));                        // soft glide toward the scroll position
    if (Math.abs(target - cur) < .0004) cur = target;
    apply(cur);
    if (cur !== target) raf = requestAnimationFrame(tick); else last = 0;
  }
  const kick = () => { if (!on) return; readTarget(); if (!raf) raf = requestAnimationFrame(tick); };
  function layout() {
    on = !(mq.matches || rm.matches);
    wrap.classList.toggle('is-scrolly', on);
    if (!on) { reset(); return; }
    measure(); readTarget(); cur = target; apply(cur);
  }
  addEventListener('scroll', kick, { passive: true });
  addEventListener('resize', () => { if (on || !(mq.matches || rm.matches)) layout(); });
  if (mq.addEventListener) { mq.addEventListener('change', layout); rm.addEventListener('change', layout); }
  layout();
})();
} catch (e) { setTimeout(() => { throw e; }); }

try {
/* Artus V69 · hero background video, streamed from assets/video/artus-hero.mp4.
   Stays on the still frame for people who turn off motion or whose connection is set to save data. */
(() => {
  'use strict';
  const v = document.querySelector('[data-hero-video]'); if (!v) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;          // keep the poster frame
  const net = navigator.connection;
  if (net && (net.saveData || /(^|-)2g$/.test(net.effectiveType || ''))) return; // same on data saver or a very slow line
  // The still frame shows first and the video loads once the rest of the page has; phones held upright get a
  // lighter, upright cut of the same clip (on a phone only the middle of the wide video is on screen anyway).
  const start = () => { try {
    v.src = matchMedia('(max-width: 600px) and (orientation: portrait)').matches ? 'assets/video/artus-hero-m.mp4' : 'assets/video/artus-hero.mp4';
    v.muted = true;
    const play = () => { const p = v.play(); if (p && p.catch) p.catch(() => {}); };
    v.addEventListener('canplay', () => v.classList.add('is-ready'), { once: true });
    // pause while the hero is off screen, resume when it comes back
    if ('IntersectionObserver' in window) new IntersectionObserver(es => { es[0].isIntersecting ? play() : v.pause(); }, { threshold: 0.05 }).observe(v);
    else play();
  } catch (e) { /* the poster frame stays */ } };
  if (document.readyState === 'complete') start(); else addEventListener('load', start, { once: true });
})();
} catch (e) { setTimeout(() => { throw e; }); }

try {
/* Artus V43 · gentle scroll parallax for the Earth behind "Regulatory momentum". */
(() => {
  'use strict';
  const s = document.querySelector('.x-now'); if (!s || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let raf = 0, on = false;
  const update = () => { raf = 0; const r = s.getBoundingClientRect(), c = r.top + r.height / 2 - innerHeight / 2; s.style.setProperty('--x-par', (-c * 0.1).toFixed(1) + 'px'); };
  addEventListener('scroll', () => { if (on && !raf) raf = requestAnimationFrame(update); }, { passive: true });
  if ('IntersectionObserver' in window) new IntersectionObserver(e => { on = e[0].isIntersecting; if (on) update(); }, { rootMargin: '100px' }).observe(s);
})();
} catch (e) { setTimeout(() => { throw e; }); }
