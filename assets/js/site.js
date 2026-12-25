/* Artus · runs on every page: menus, header, reveal on scroll, count-ups, hub clocks, photos loaded near the screen.
   Nothing here stores anything on the visitor's device or sends anything anywhere. */
(() => {
  'use strict';
  const $ = (s, p = document) => p.querySelector(s), $$ = (s, p = document) => [...p.querySelectorAll(s)];
  const root = document.documentElement, reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const header = $('#siteHeader'), hasIO = 'IntersectionObserver' in window;

  /* ---- menus: Solutions and Company open a panel; without JavaScript they are plain links ---- */
  const menus = $$('[data-menu]').map(t => ({ t, p: document.getElementById(t.getAttribute('aria-controls')) })).filter(m => m.p);
  const burger = $('[data-mobile-toggle]'), mobile = $('[data-mobile-menu]');
  const sync = () => header?.classList.toggle('menu-open', menus.some(m => !m.p.hidden) || !!(mobile && !mobile.hidden));
  const setMenu = (m, open) => { m.p.hidden = !open; m.t.setAttribute('aria-expanded', String(open)); };
  const closeMenus = () => { menus.forEach(m => setMenu(m, false)); sync(); };
  const setMobile = open => {
    if (!mobile) return;
    mobile.hidden = !open; burger.setAttribute('aria-expanded', String(open)); burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    document.body.style.overflow = open ? 'hidden' : ''; sync();
  };
  menus.forEach(m => {
    m.t.addEventListener('click', e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;        // open in a new tab still works
      e.preventDefault(); const open = m.p.hidden; closeMenus(); setMenu(m, open); sync();
    });
    m.t.addEventListener('keydown', e => {
      if (e.key !== 'ArrowDown' && e.key !== ' ') return;
      e.preventDefault(); closeMenus(); setMenu(m, true); sync(); $('a', m.p)?.focus();
    });
    m.p.addEventListener('keydown', e => {
      if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
      const links = $$('a', m.p), i = links.indexOf(document.activeElement);
      e.preventDefault(); links[(i + (e.key === 'ArrowDown' ? 1 : -1) + links.length) % links.length]?.focus();
    });
    $$('a', m.p).forEach(a => a.addEventListener('click', closeMenus));
  });
  burger?.addEventListener('click', () => { const open = mobile.hidden; closeMenus(); setMobile(open); pad(); });
  $$('a', mobile || document.createElement('i')).forEach(a => a.addEventListener('click', () => setMobile(false)));
  document.addEventListener('click', e => { if (!menus.some(m => m.t.contains(e.target) || m.p.contains(e.target))) closeMenus(); });
  document.addEventListener('focusin', e => { if (header && !header.contains(e.target)) closeMenus(); });
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    const m = menus.find(x => !x.p.hidden); closeMenus(); m?.t.focus();
    if (mobile && !mobile.hidden) { setMobile(false); burger.focus(); }
  });
  matchMedia('(min-width:1001px)').addEventListener('change', e => { if (e.matches) setMobile(false); });
  addEventListener('pageshow', e => { if (e.persisted) { closeMenus(); setMobile(false); } });

  /* ---- header: see-through at the top of a photo page, white once you scroll ---- */
  const solid = !!header?.hasAttribute('data-solid');
  let queued = false;
  const onScroll = () => { queued = false; header?.classList.toggle('scrolled', solid || scrollY > 12); };
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();
  const pad = () => {
    root.style.setProperty('--x-head-solid', (header?.querySelector('.x-bar')?.offsetHeight || 76) + 'px');
    root.style.setProperty('--x-head-h', (header?.offsetHeight || 76) + 'px');
  };
  pad(); addEventListener('resize', pad, { passive: true });

  /* ---- reveal on scroll ---- */
  const rv = $$('.rv');
  if (!reduce && hasIO) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -6% 0px' });
    rv.forEach(el => io.observe(el));
  } else rv.forEach(el => el.classList.add('is-in'));

  /* ---- background photos load when their section is within one and a half screens ---- */
  const lazy = $$('[data-lazy-bg]'), near = el => el.classList.add('is-near');
  if (hasIO) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { near(e.target); io.unobserve(e.target); } }), { rootMargin: '150% 0px' });
    lazy.forEach(el => io.observe(el)); addEventListener('beforeprint', () => lazy.forEach(near));
  } else lazy.forEach(near);

  /* ---- the ribbon draws itself along the forest road ---- */
  $$('[data-forest]').forEach(el => {
    if (!hasIO || reduce) { el.classList.add('is-drawn'); return; }
    const io = new IntersectionObserver(es => { if (es[0].isIntersecting) { el.classList.add('is-drawn'); io.disconnect(); } }, { threshold: .2 });
    io.observe(el);
  });

  /* ---- count-ups ---- */
  if (!reduce && hasIO) {
    const run = el => {
      const to = +el.dataset.count, t0 = performance.now(), dur = 1400;
      const tick = now => { const k = Math.min(1, (now - t0) / dur); el.textContent = Math.round(to * (1 - Math.pow(1 - k, 3))).toLocaleString('en-US'); if (k < 1) requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
    };
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { run(e.target); io.unobserve(e.target); } }), { threshold: .6 });
    $$('[data-count]').forEach(el => io.observe(el));
  }

  /* ---- local time at every hub; the hub tiles also show whether it is day or night there ---- */
  const clocks = $$('[data-tz]'), part = (tz, o) => new Intl.DateTimeFormat('en-GB', { hour12: false, timeZone: tz, ...o });
  const offset = tz => { try { const v = new Intl.DateTimeFormat('en-US', { timeZone: tz, timeZoneName: 'shortOffset' }).formatToParts(new Date()).find(x => x.type === 'timeZoneName')?.value; return v ? v.replace('GMT', 'UTC').replace(/^UTC$/, 'UTC±0') : ''; } catch (_) { return ''; } };
  const tickClocks = () => clocks.forEach(el => {
    try {
      const tz = el.dataset.tz, now = new Date(), t = $('[data-time]', el), o = $('[data-off]', el), h = +part(tz, { hour: '2-digit' }).format(now) % 24;
      if (t) t.textContent = part(tz, { hour: '2-digit', minute: '2-digit' }).format(now).replace(/^24/, '00');
      if (o) o.textContent = offset(tz);
      if (el.hasAttribute('data-sky')) el.dataset.sky = h >= 21 || h < 5 ? 'night' : h < 8 ? 'dawn' : h < 18 ? 'day' : 'dusk';
    } catch (_) { /* a browser without this time zone keeps the dashes */ }
  });
  if (clocks.length) { tickClocks(); setInterval(tickClocks, 15000); }
})();
