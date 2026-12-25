/* Artus · Company page only: the headquarters turning from day to night. */
try {
/* Artus V95 · the new warehouse: pinned until it is fully night.
   When the photo reaches the top of the screen it stays in place; scrolling now turns day into dusk and then night
   (the sky first, then the windows, the sign and the street lamps). Only once it is fully dark does the page move on. */
(() => {
  'use strict';
  const sec = document.querySelector('[data-daynight]'); if (!sec) return;
  const dusk = sec.querySelector('.x-wh__img--dusk'), night = sec.querySelector('.x-wh__img--night'), frame = sec.querySelector('.x-wh__frame');
  if (!dusk || !night || !frame) return;
  const rm = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = v => Math.min(1, Math.max(0, v)), ss = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
  let raf = 0, cur = 0, target = 0, last = 0;
  const progress = () => { const r = sec.getBoundingClientRect(); return clamp(-r.top / Math.max(1, sec.offsetHeight - innerHeight)); };
  function apply(p) {
    dusk.style.opacity = ss(.04, .5, p).toFixed(4);
    night.style.opacity = ss(.42, .86, p).toFixed(4);          // fully night at 86%, then a short hold before it moves on
    frame.style.transform = `scale(${(1 + .06 * ss(0, .9, p)).toFixed(4)})`;
  }
  function tick(now) {
    raf = 0; const dt = last ? Math.min(.05, (now - last) / 1000) : .016; last = now;
    cur += (target - cur) * (1 - Math.exp(-dt / .1)); if (Math.abs(target - cur) < .0005) cur = target;
    apply(cur); if (cur !== target) raf = requestAnimationFrame(tick); else last = 0;
  }
  const onScroll = () => { if (rm.matches) return; target = progress(); if (!raf) raf = requestAnimationFrame(tick); };
  addEventListener('scroll', onScroll, { passive: true }); addEventListener('resize', onScroll);
  if (!rm.matches) { target = cur = progress(); apply(cur); }
})();
} catch (e) { setTimeout(() => { throw e; }); }
