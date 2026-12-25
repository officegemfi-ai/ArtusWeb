/* Artus · Solutions: the six operations. One is open at a time; the menu links (solutions.html#sorting) open theirs. */
(() => {
  'use strict';
  const row = document.querySelector('[data-ops]'); if (!row) return;
  const ops = [...row.querySelectorAll('.p-op')], tabs = ops.map(o => o.querySelector('.p-op__tab'));
  const wide = matchMedia('(min-width:1001px)');
  const open = i => ops.forEach((o, k) => { o.classList.toggle('is-open', k === i); tabs[k].setAttribute('aria-expanded', String(k === i)); });
  // on a wide screen all six are in one row: show the headline and the row together instead of jumping to one strip
  const settle = () => {
    if (!wide.matches) return;
    const r = row.getBoundingClientRect(), top = r.top + scrollY;
    scrollTo({ top: top + r.height <= innerHeight + 40 ? 0 : Math.max(0, top - 96), behavior: 'instant' });
  };
  let quietUntil = 0, timer = 0;                           // the closing menu can leave the pointer on another strip
  const fromHash = () => {
    const i = ops.findIndex(o => '#' + o.id === location.hash); if (i < 0) return;
    clearTimeout(timer); quietUntil = performance.now() + 900; open(i); requestAnimationFrame(settle);
    if (document.readyState !== 'complete') addEventListener('load', () => requestAnimationFrame(settle), { once: true });
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => { open(i); history.replaceState(null, '', '#' + ops[i].id); });
    t.addEventListener('keydown', e => {
      const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return;
      e.preventDefault(); const n = (i + d + ops.length) % ops.length; open(n); tabs[n].focus();
    });
  });
  // with a mouse, resting on a strip opens it
  if (matchMedia('(hover:hover) and (pointer:fine)').matches) {
    ops.forEach((o, i) => {
      o.addEventListener('pointerenter', () => { clearTimeout(timer); if (performance.now() > quietUntil) timer = setTimeout(() => open(i), 140); });
      o.addEventListener('pointerleave', () => clearTimeout(timer));
    });
  }
  addEventListener('hashchange', fromHash); fromHash();
  // choosing the same operation in the menu again changes no address, so open it by hand
  document.addEventListener('click', e => { const a = e.target.closest?.('a[href*="solutions.html#"]'); if (a && a.hash === location.hash) setTimeout(fromHash); });
})();
