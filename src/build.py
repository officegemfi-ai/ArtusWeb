"""Build the separate-pages version of artusgroup.net from the live homepage's own sections.
   python3 build.py <repo dir>"""
import sys, re, json, hashlib, pathlib, shutil, subprocess, html
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import shared
from shared import ARROW
HERE = pathlib.Path(__file__).parent; OUT = pathlib.Path(sys.argv[1]); WORK = HERE.parent
LIVE = WORK / 'live'                                         # untouched copy of the site as it is live today
read = lambda p: pathlib.Path(p).read_text(encoding='utf-8')
part = lambda n: read(HERE / 'parts' / f'{n}.html')
def sub1(s, a, b, n=1):
    assert s.count(a) >= 1, f'not found: {a[:90]}'
    if n: assert s.count(a) == n, f'{s.count(a)}x (wanted {n}): {a[:90]}'
    return s.replace(a, b)
ver = lambda b: hashlib.sha1(b).hexdigest()[:10]

# ---------------------------------------------------------------- the homepage's sections, moved to their pages
P = {}
h = part('hero')
h = sub1(h, 'in 45 countries — and records every handoff in artusNet.', 'in 45 countries, and records every handoff in artusNet.')
h = sub1(h, '45 countries — with every handoff recorded in artusNet.', '45 countries, with every handoff recorded in artusNet.')
h = sub1(h, 'href="#solutions"', 'href="solutions.html"')
h = re.sub(r'<button class="x-btn x-btn--ghost" type="button" data-open-story>(.*?)</button>', r'<a class="x-btn x-btn--ghost" href="artusnet.html#how">\1</a>', h, flags=re.S)
assert 'data-open-story' not in h; P['hero'] = '    ' + h
f = part('figures')
f = re.sub(r'\s*<div class="x-built rv">.*?</div>(?=\s*</div>\s*</section>)', '', f, flags=re.S); assert 'x-built' not in f
P['figures'] = '    ' + f
o = part('omni')
o = sub1(o, '<h2 class="x-omni__title rv d1" id="omni-title">', '<h1 class="x-omni__title rv d1" id="omni-title">')
o = re.sub(r'(<h1 class="x-omni__title.*?)</h2>', r'\1</h1>', o, flags=re.S)
o = sub1(o, 'behind every channel — and records every handoff.', 'behind every channel and records every handoff.')
o = sub1(o, 'href="#artusnet"', 'href="#how"')
o = sub1(o, 'data-img="hamburg"', 'data-img="hamburg" data-bg="assets/img/hamburg-1200.webp"'); o = sub1(o, 'data-img="takeback"', 'data-img="takeback" data-bg="assets/img/takeback-unit.webp"'); o = sub1(o, 'data-img="bales"', 'data-img="bales" data-bg="assets/img/bales.webp"')
P['omni'] = '    ' + o
P['cycle'] = '    ' + sub1(part('cycle'), 'id="artusnet"', 'id="how"')
P['impact'] = '    ' + part('impact')
P['why'] = '    ' + sub1(part('why'), 'Reuse, resale or recycling — recorded, not assumed', 'Reuse, resale or recycling: recorded, not assumed')
b = sub1(part('biz'), 'id="businesses"', 'id="overstock"')
b = re.sub(r'<button class="x-biz__cta" type="button" data-open-contact>(.*?)</button>', r'<a class="x-biz__cta" href="contact.html#overstock">\1</a>', b, flags=re.S); assert 'data-open-contact' not in b
P['biz'] = '    ' + b
w = sub1(part('warehouse'), 'id="warehouse"', 'id="headquarters"')
P['warehouse'] = '    ' + sub1(w, 'close to Hamburg — the home base of the Artus network.', 'close to Hamburg. The home base of the Artus network.')
j = part('join')
for i, k in enumerate(('careers', 'investors', 'partners')):
    a = ['<article class="x-card rv">', '<article class="x-card rv d1">', '<article class="x-card rv d2">'][i]; j = sub1(j, a, a.replace('<article ', f'<article id="{k}" '))
P['join'] = '    ' + j
m = part('markets')
m = sub1(m, '<p class="x-kicker rv">Partner network</p><h2 class="x-h2 x-markets__title rv d1" id="markets-title">45 countries.<em>Only sorted textiles with full commercial value.</em></h2>',
         '<h1 class="p-h1 x-markets__title rv" id="markets-title">Eight hubs.<em>Partners in 45 countries.</em></h1>')
m = sub1(m, 'class="x-lead rv d2"', 'class="x-lead rv d1"')
m = sub1(m, '<p class="x-mk__label rv">Partner countries by region</p>', '<h2 class="x-mk__label rv">Partner countries by region</h2>')
P['markets'] = '    <div class="p-net">\n    ' + m + '\n    </div>'
P['insights'] = '    ' + part('insights')

# ---------------------------------------------------------------- lists written once
OPS = [
 ('take-back', 'Take-back', 'takeback-unit.webp', 840, 968, '60% 40%', '0px', 'Branded collection units for stores, campuses and municipalities. Every return is tied to a station, bag or cage record.'),
 ('logistics', 'Logistics', 'logistics-truck-1400.webp', 1400, 966, '50% 60%', '150px', 'Pickup planning, consolidated routes and accountable handoffs between stations, hubs and buyers. Collection demand and available capacity stay connected.'),
 ('traceability', 'Traceability', 'qr-scanning.webp', 998, 1360, '50% 34%', '0px', 'One material record from the first station event to the recorded destination: identity, weights and custody. The evidence behind each handoff stays in one place.'),
 ('sorting', 'Sorting', 'sorting-floor.webp', 1536, 1024, '56% 50%', '0px', 'Consistent grading by condition and composition to recover the highest value from every kilogram.'),
 ('resale', 'Resale', 'resale-rails-1400.webp', 1400, 933, '50% 60%', '0px', 'Graded stock into reuse, wholesale, recommerce and authorized markets, with the next destination on record.'),
 ('reporting', 'Reporting', 'reporting.webp', 998, 1360, '50% 30%', '0px', 'Collection, processing and destination data structured for partners, producer responsibility organizations and audit.'),
]
ops = []
for i, (k, t, img, W, H, pos, shift, txt) in enumerate(OPS):
    on = i == 0
    ops.append(f'''        <article class="p-op{' is-open' if on else ''}" id="{k}">
          <img class="p-op__img" src="assets/img/{img}" alt="" width="{W}" height="{H}" style="object-position:{pos};--shift:{shift}"{' fetchpriority="high"' if on else ' loading="lazy"'} decoding="async" />
          <button class="p-op__tab" type="button" aria-expanded="{'true' if on else 'false'}" aria-controls="op-{k}"><span>{t}</span></button>
          <div class="p-op__text" id="op-{k}"><h2>{t}</h2><p>{txt}</p></div>
        </article>''')
AUD = [
 ('brands', 'Brands &amp; retailers', 'Global brands and international retailers', 'In-store take-back, returned inventory and audit-ready reporting in one program. Customer-facing collection stays connected with the operators behind each next step.',
  [('solutions.html#take-back', 'Take-back'), ('solutions.html#overstock', 'Overstock &amp; returns'), ('tcycled.html', 'Tcycled app'), ('solutions.html#reporting', 'Reporting')], 'takeback-unit.webp', 840, 968, '50% 38%', 'Artus textile take-back unit outside a store entrance'),
 ('producers', 'Producers &amp; importers', 'International producers and importers', 'EPR obligations met with documented collection volumes and outcomes. Partners, material records and evidence are connected in a shared workspace.',
  [('epr.html', 'EPR &amp; ESPR'), ('solutions.html#reporting', 'Reporting'), ('artusnet.html', 'ArtusNet')], 'insight-port-1000.webp', 1000, 639, '60% 50%', 'Aerial view of a busy container port'),
 ('municipalities', 'Municipalities &amp; governments', 'Cities and public authorities', 'Accessible return points and transparent material destinations for residents, with clear records of collection activity.',
  [('solutions.html#take-back', 'Take-back'), ('solutions.html#logistics', 'Logistics'), ('solutions.html#traceability', 'Traceability')], 'hamburg-city-hall-1000.webp', 1000, 563, '40% 50%', 'Hamburg city hall and the Alster canal at dusk'),
 ('operators', 'Operators &amp; collectors', 'Global logistics and collection partners', 'Routes, pickups and handoffs connected to one material record. Field activity stays tied to the same material history.',
  [('solutions.html#logistics', 'Logistics'), ('solutions.html#traceability', 'Traceability'), ('network.html#partner', 'Become a partner')], 'logistics-truck-1000.webp', 1000, 690, '50% 70%', 'Freight truck on the road at dusk'),
 ('recommerce', 'Recommerce &amp; resale', 'International resale and wholesale buyers', 'Graded lots with a traceable origin and a recorded next destination.',
  [('solutions.html#sorting', 'Sorting'), ('solutions.html#resale', 'Resale'), ('solutions.html#overstock', 'Overstock &amp; returns')], 'resale-rails-1000.webp', 1000, 667, '50% 60%', 'Graded garments on rails'),
 ('recyclers', 'Recyclers &amp; processors', 'Recyclers and processors worldwide', 'Verified feedstock identity from handoff to the next material use, with grading and processing outcomes on the same record.',
  [('solutions.html#sorting', 'Sorting'), ('solutions.html#traceability', 'Traceability'), ('sustainability.html', 'Sustainability')], 'bales.webp', 680, 816, '50% 40%', 'Sorted textiles pressed into labelled bales'),
]
aud = []
for k, t, who, txt, links, img, W, H, pos, alt in AUD:
    ls = ''.join(f'<li><a href="{u}">{x}</a></li>' for u, x in links)
    aud.append(f'''        <article class="p-aud" id="{k}">
          <div class="p-aud__name rv"><h2>{t}</h2><p>{who}</p></div>
          <div class="p-aud__copy rv d1"><p>{txt}</p><ul class="p-links" aria-label="Pages for {t}">{ls}</ul></div>
          <div class="p-aud__img rv d2"><img src="assets/img/{img}" alt="{alt}" width="{W}" height="{H}" loading="lazy" decoding="async" style="object-position:{pos}" /></div>
        </article>''')
HUBS = [('Europe/Berlin', 'Hamburg', 'Germany'), ('Europe/Rome', 'Italy', 'Europe'), ('Europe/London', 'United Kingdom', 'Europe'), ('America/New_York', 'United States', 'Americas'),
        ('Africa/Lome', 'Lomé', 'Togo'), ('America/Santiago', 'Iquique', 'Chile'), ('Asia/Kolkata', 'Kandla', 'India'), ('Asia/Dubai', 'Jebel Ali', 'United Arab Emirates')]
hubs = [f'          <li class="p-hub rv{"" if i % 4 == 0 else " d" + str(i % 4)}" data-tz="{z}" data-sky="day"><div><strong>{c}</strong><span>{n}</span></div><div class="p-hub__time"><span data-time>--:--</span><small data-off></small></div></li>' for i, (z, c, n) in enumerate(HUBS)]
sus = part('sus'); i0 = sus.index('<div class="x-forest"'); i1 = sus.index('<div class="x-shell x-sus__grid">'); art = sus[i0:i1].rstrip()
forest = f'''    <section class="x-sus--forest p-forest" aria-labelledby="page-title" data-forest>
      {art}
      <div class="x-shell p-forest__in">
        <h1 class="p-h1 rv" id="page-title">Reuse first. Recycle next.<em>Nothing unaccounted for.</em></h1>
      </div>
    </section>'''
modal = part('modal'); form = modal[modal.index('<form '):modal.index('</form>') + 7]; done = re.search(r'<p class="modal-success".*?</p>', modal, re.S).group(0)
form = sub1(form, '<span>Sorter or recycler</span></label>', '<span>Sorter or recycler</span></label>\n            <label class="x-chip"><input type="radio" name="type" value="Resale or wholesale buyer" /><span>Resale or wholesale buyer</span></label>')
form = sub1(form, '<span>Resale</span></label>', '<span>Resale</span></label>\n            <label class="x-chip"><input type="checkbox" name="interest" value="Overstock and returns" /><span>Overstock and returns</span></label>')
form = sub1(form, 'Send request <span aria-hidden="true">→</span>', 'Send request')
MACRO = {'arrow': ARROW, 'ops': '\n'.join(ops), 'audiences': '\n'.join(aud), 'hubs': '\n'.join(hubs), 'forest': forest, 'form': '          ' + form + '\n          ' + done}

def fill(t):
    t = re.sub(r'\{\{part:(\w+)\}\}', lambda m: P[m.group(1)].rstrip(), t)
    t = re.sub(r'\{\{(\w+)\}\}', lambda m: MACRO[m.group(1)], t); assert '{{' not in t; return t

# ---------------------------------------------------------------- stylesheet
css = read(HERE / 'css' / 'base.min.css') + read(HERE / 'css' / 'pages.css')
(OUT / 'assets/css').mkdir(parents=True, exist_ok=True); (OUT / 'assets/css/site.css').write_text(css, encoding='utf-8')
V = {'site.css': ver(css.encode())}
for p in (HERE / 'js').glob('*.js'):
    shutil.copy(p, OUT / 'assets/js' / p.name); V[p.name] = ver(p.read_bytes())
epr_js = read(LIVE / 'assets/js/epr.js')
epr_js = sub1(epr_js, "note = box('.ep-note', P), cta = box('.ep-cta');", "note = box('.ep-note', P), more = box('.x-insights'), cta = box('.ep-cta');")
epr_js = sub1(epr_js, 'endTop = Math.max(regs ? regs.b : 0, note ? note.b : 0);', 'endTop = Math.max(regs ? regs.b : 0, note ? note.b : 0, more ? more.b : 0);')
(OUT / 'assets/js/epr.js').write_text(epr_js, encoding='utf-8'); V['epr.js'] = ver(epr_js.encode())
for n in ('subpage.js', 'tcycled.js', 'scenes3d.js'): V[n] = ver((LIVE / 'assets/js' / n).read_bytes())
for p in (WORK / 'img').glob('*.webp'): shutil.copy(p, OUT / 'assets/img' / p.name)
js = lambda n: f'  <script defer src="assets/js/{n}?v={V[n]}"' + (' onerror="document.documentElement.classList.remove(\'js\')"' if n == 'site.js' else '') + '></script>'
CSSLINK = f'  <link rel="stylesheet" href="assets/css/site.css?v={V["site.css"]}" />'
JSCLASS = "  <script>document.documentElement.classList.add('js')</script>"

# ---------------------------------------------------------------- pages
live_index = read(LIVE / 'index.html')
ICON = re.search(r'  <link rel="icon" href="[^"]+"[^>]*>', live_index).group(0)
LDJSON = re.search(r'  <script type="application/ld\+json">.*?</script>', live_index, re.S).group(0)
FONTS = '\n'.join(f'  <link rel="preload" href="assets/fonts/{n}.woff2" as="font" type="font/woff2" crossorigin />' for n in ('inter-tight-600', 'instrument-serif-400-italic', 'inter-400'))
def head(page, title, desc, extra=''):
    url = 'https://artusgroup.net/' + ('' if page == 'index.html' else page); t, d = html.escape(html.unescape(title)), html.escape(html.unescape(desc))
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="theme-color" content="#061A4A" />
  <title>{t}</title>
  <meta name="description" content="{d}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Artus Group" />
  <meta property="og:title" content="{t}" />
  <meta property="og:description" content="{d}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="https://artusgroup.net/assets/img/share.jpg" />
  <meta property="og:image:type" content="image/jpeg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="Artus Group. Built for EPR. Operated at scale." />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{t}" />
  <meta name="twitter:description" content="{d}" />
  <meta name="twitter:image" content="https://artusgroup.net/assets/img/share.jpg" />
  <link rel="canonical" href="{url}" />
{ICON}
{FONTS}
{extra}{JSCLASS}
{CSSLINK}
</head>
'''
MOVED = {'solutions': 'solutions.html', 'why-artus': 'solutions.html#why-artus', 'businesses': 'solutions.html#overstock', 'company-intro': 'artusnet.html', 'artusnet': 'artusnet.html', 'impact': 'artusnet.html#impact',
         'industries': 'industries.html', 'about': 'company.html', 'warehouse': 'company.html#headquarters', 'markets': 'network.html', 'sustainability': 'sustainability.html', 'join': 'company.html#join',
         'insights': 'epr.html#insights', 'contact': 'contact.html'}
REDIRECT = '  <script>/* links to the old one-page site still arrive: each old section now has its own page */(function(){var p=' + json.dumps(MOVED, separators=(',', ':')) + '[location.hash.slice(1)];if(p)location.replace(p)})()</script>\n'
E = shared.end
PAGES = {
 'index.html': dict(title='Artus Group · Textile circularity infrastructure, operated at scale', desc='Artus Group builds the infrastructure for textile take-back, logistics, traceability, sorting, resale and reporting.', solid=False, js=['home.js'],
    extra=REDIRECT + LDJSON + '\n  <link rel="preload" href="assets/img/hero-poster.webp" as="image" type="image/webp" fetchpriority="high" />\n', end=''),
 'solutions.html': dict(title='Solutions · Take-back, logistics, sorting, resale and reporting · Artus Group', desc='Six operations with one material record: take-back, logistics, traceability, sorting, resale and reporting. Plus a separate route for overstock and customer returns.', solid=True, js=['solutions.js'],
    end=E('artusnet.html', 'ArtusNet', 'The recorded identity of every bag, cage and load.', 'artusnet-dashboard.webp', 1520, 1073, 'shot')),
 'artusnet.html': dict(title='ArtusNet · One network for every circular step · Artus Group', desc='artusNet records every handoff, from the first return to the next destination. See how it works and open the demo workspace.', solid=True, js=['artusnet.js'],
    end=E('epr.html', 'EPR &amp; ESPR', 'What the new textile rules ask of producers.', 'loop-art.webp', 990, 504, 'art')),
 'industries.html': dict(title='Industries · Brands, producers, municipalities and recyclers · Artus Group', desc='What Artus does for brands and retailers, producers and importers, municipalities, collectors, resellers and recyclers.', solid=False, js=[],
    end=E('solutions.html', 'Solutions', 'Six operations, one material record.', 'sorting-floor-1000.webp', 1000, 667)),
 'network.html': dict(title='Global network · Eight hubs and partners in 45 countries · Artus Group', desc='Artus runs eight operating hubs and sells sorted textiles with full commercial value through partners in 45 countries on five continents.', solid=True, js=['network.js'],
    end=E('company.html', 'Company', 'Who we are, and our headquarters in Bad Oldesloe.', 'office-dusk-1000.webp', 1000, 977, talk=dict(id=' id="partner"', cls=' p-talk--port', title='Become a<em>network partner.</em>', text='Collection, logistics, sorting and recycling partners connect to Artus through artusNet.', href='contact.html#partner'))),
 'sustainability.html': dict(title='Sustainability · Reuse first, everything recorded · Artus Group', desc='Artus follows the waste hierarchy, reuse first and recovery last, and records the route every lot takes.', solid=False, js=[], extra='  <link rel="preload" href="assets/img/forest.webp" as="image" type="image/webp" fetchpriority="high" />\n',
    end=E('epr.html', 'EPR &amp; ESPR', 'What the new textile rules ask of producers.', 'loop-art.webp', 990, 504, 'art')),
 'company.html': dict(title='Company · About Artus, headquarters and careers · Artus Group', desc='Artus Group handles post-consumer and unsold textiles through eight operating hubs and partners in 45 countries. Headquarters in Bad Oldesloe, near Hamburg.', solid=False, js=['company.js'],
    end=E('network.html', 'Global network', 'Eight operating hubs and partners in 45 countries.', 'network-globe.webp', 1100, 817, 'globe')),
 'contact.html': dict(title='Contact · Talk to our team · Artus Group', desc='Tell Artus about your products, regions and volumes. Contact form, email and address of ARTUS Trade House GmbH in Bad Oldesloe, Germany.', solid=True, js=['contact.js'], end=''),
}
def shell(page, main, c, body_cls=''):
    cls = 'artus-site x-site' + (' x-solid' if c['solid'] else '') + (' ' + body_cls if body_cls else '')
    scripts = '\n'.join(js(n) for n in ['site.js'] + c['js'])
    return (head(page, c['title'], c['desc'], c.get('extra', '')) + f'''<body class="{cls}">
{shared.SPRITE}
  <a class="skip-link" href="#main">Skip to content</a>
{shared.header(page, c['solid'])}

  <main id="main">
{main}
''' + (('\n' + c['end'] + '\n') if c['end'] else '') + f'''  </main>

{shared.FOOTER}

{scripts}
</body>
</html>
''')
for page, c in PAGES.items():
    out = shell(page, fill(read(HERE / 'pages' / page)).rstrip(), c); (OUT / page).write_text(out, encoding='utf-8')

# ---------------------------------------------------------------- the pages that already existed: same content, new header, footer, links and shared stylesheet
OLD = {'index.html#contact': 'contact.html', 'index.html#solutions': 'solutions.html', 'index.html#artusnet': 'artusnet.html', 'index.html#industries': 'industries.html', 'index.html#markets': 'network.html',
       'index.html#sustainability': 'sustainability.html', 'index.html#about': 'company.html', 'index.html#join': 'company.html#join', 'index.html#impact': 'artusnet.html#impact', 'index.html#insights': 'epr.html#insights', 'index.html#why-now': 'epr.html'}
for page in ('epr.html', 'certificates.html', 'tcycled.html', 'imprint.html', 'privacy.html', 'datenschutz.html'):
    s = read(LIVE / page)
    a, b = s.index('<style>'), s.index('</style>') + 8; s = s[:a].rstrip() + '\n' + JSCLASS + '\n' + CSSLINK + '\n' + s[b:].lstrip('\n')
    s = re.sub(r'<html class="js"', '<html', s, count=1)
    s = s.replace(', viewport-fit=cover', '')  # nothing on the site pads for a phone's camera notch, so let the phone do it
    # the German page marks its English header and footer with lang="en"
    en = ' lang="en"' if '<html lang="de"' in s else ''
    s, n1 = re.subn(r'  <header class="ep-header"[^>]*>.*?</header>', lambda m: shared.header(page, True).replace('<header ', f'<header{en} ', 1), s, count=1, flags=re.S)
    s, n2 = re.subn(r'  <footer class="x-footer"[^>]*>.*?</footer>', lambda m: shared.FOOTER.replace('<footer ', f'<footer{en} ', 1), s, count=1, flags=re.S)
    assert n1 == n2 == 1 and 'class="ep-header"' not in s, page
    s = re.sub(r'<body class="([^"]*)"', r'<body class="\1 x-solid"', s, count=1)
    for k, v in OLD.items(): s = s.replace(f'"{k}"', f'"{v}"')
    assert 'index.html#' not in s, re.findall(r'index\.html#[\w-]+', s)
    i = s.index('<script defer src='); s = s[:i].rstrip(' ') + js('site.js') + '\n' + s[i:]
    s = re.sub(r'assets/js/epr\.js\?v=\w+', f'assets/js/epr.js?v={V["epr.js"]}', s)
    if page == 'epr.html':
        s = sub1(s, 'France has run a textile EPR scheme since 2008, operated by the producer organisation Refashion.', 'France has run a textile EPR scheme since 2008. Producers fund collection, sorting and recycling through the producer organisation Refashion, with eco-modulated fees. The AGEC anti-waste law expanded it.')
        s = sub1(s, 'Directive (EU) 2025/1892 makes textile and footwear EPR mandatory in every Member State.', 'Directive (EU) 2025/1892 makes textile and footwear EPR mandatory in every Member State, with harmonized reporting. National schemes are phasing in.')
        s = sub1(s, 'The Responsible Textile Recovery Act, the first textile EPR law in the United States.', 'The Responsible Textile Recovery Act, the first US textile EPR law. Producers join a responsibility organization and fund collection, repair, reuse and recycling. Implementation is under way.')
        s = sub1(s, '    <section class="ep-cta">', P['insights'].rstrip() + '\n    <section class="ep-cta">')
    (OUT / page).write_text(s, encoding='utf-8')

# ---------------------------------------------------------------- sitemap
order = ['', 'solutions.html', 'artusnet.html', 'tcycled.html', 'epr.html', 'industries.html', 'network.html', 'sustainability.html', 'company.html', 'certificates.html', 'contact.html', 'imprint.html', 'privacy.html', 'datenschutz.html']
(OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>https://artusgroup.net/{p}</loc><lastmod>2026-12-24</lastmod></url>\n' for p in order) + '</urlset>\n', encoding='utf-8')
old = OUT / 'assets/js/index.js'
if old.exists(): old.unlink()
print('built', len(PAGES), 'pages; css', len(css.encode()), V)
