import { PurgeCSS } from 'purgecss'; import fs from 'node:fs';
const [site, src, out] = process.argv.slice(2);
const files = fs.readdirSync(site).filter(f => f.endsWith('.html')).map(f => site + '/' + f).concat(['site', 'home', 'artusnet', 'network', 'company', 'solutions', 'contact', 'subpage', 'tcycled'].map(n => `${site}/assets/js/${n}.js`));
const r = await new PurgeCSS().purge({
  content: files, css: [{ raw: fs.readFileSync(src, 'utf8') }],
  defaultExtractor: c => c.match(/[A-Za-z0-9_-]+/g) || [],
  safelist: { standard: ['js', 'is-in', 'is-near', 'is-drawn', 'is-scrolly', 'is-ready', 'is-active', 'is-open', 'is-swap', 'is-focus', 'is-expanded', 'scrolled', 'menu-open'], greedy: [/data-/, /aria-/, /open/] },
  keyframes: true, fontFace: false, variables: false });
let css = r[0].css.replace(/\/\*[\s\S]*?\*\//g, m => /ARTUS · V\d+|ARTUS · separate/.test(m) ? m : '').replace(/^[ \t]*\n/gm, '\n').replace(/\n{3,}/g, '\n\n');
fs.writeFileSync(out, css); console.log('css', fs.statSync(src).size, '->', Buffer.byteLength(css));
