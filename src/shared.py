"""Shared pieces of every Artus page: head, header with menus, end panel, footer."""
import json, pathlib, html
HERE = pathlib.Path(__file__).parent
ICONS = json.loads((HERE / 'icons.json').read_text(encoding='utf-8'))
SV = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
CHEV = f'<span class="x-ico" aria-hidden="true"><svg {SV}><path d="m6 9 6 6 6-6"/></svg></span>'
ARROW = f'<span class="x-ico x-ico--arrow" aria-hidden="true"><svg {SV}><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>'
def duo(body): return f'<svg class="x-sico" viewBox="0 0 32 32" aria-hidden="true" focusable="false">{body}</svg>'
NEW = {
 'Overstock': duo('<path class="f" d="M4.5 16.5h10.5V27H4.5zM17 16.5h10.5V27H17z"/><path class="s" d="M4.5 16.5h10.5V27H4.5zM17 16.5h10.5V27H17zM10.75 6h10.5v10.5h-10.5z"/><path class="a" d="M14.4 9.8h3.2M8.2 20.3h3.1M20.7 20.3h3.1"/>'),
 'Industries': duo('<path class="f" d="M5 14.5h9V27H5z"/><path class="s" d="M5 27V14.5h9M14 27V6h13v21M3.5 27h25M8 18.6h2.8M8 22.4h2.8"/><path class="a" d="M18 11h5M18 15.5h5M18 20h5"/>'),
 'Contact': duo('<path class="f" d="M4.5 8.5h23v15h-23z"/><path class="s" d="M6.5 8h19a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-19a2 2 0 0 1-2-2V10a2 2 0 0 1 2-2z"/><path class="a" d="M5.6 9.8L16 17.6l10.4-7.8"/>'),
}
def svg(k): return NEW.get(k) or ICONS[k]['svg']
def item(href, key, title, small):
    return (f'<a href="{href}"><span class="x-tile x-tile--duo">{svg(key)}</span>'
            f'<span><strong>{title}</strong><small>{small}</small></span></a>')

NAV = [('solutions.html', 'Solutions', 'solutionsMenu'), ('artusnet.html', 'ArtusNet', None), ('tcycled.html', 'Tcycled', None),
       ('epr.html', 'EPR &amp; ESPR', None), ('network.html', 'Global network', None), ('company.html', 'Company', 'companyMenu')]
GROUP = {'industries.html': 'solutions.html', 'sustainability.html': 'company.html', 'certificates.html': 'company.html', 'contact.html': 'company.html'}

OPS = [('take-back', 'Take-back', 'Collection units and programs'), ('logistics', 'Logistics', 'Pickups, routes and handoffs'),
       ('traceability', 'Traceability', 'One record from station to next use'), ('sorting', 'Sorting', 'Grading for highest-value routes'),
       ('resale', 'Resale', 'Reuse, wholesale and recommerce'), ('reporting', 'Reporting', 'Audit-ready EPR evidence')]

def header(page, solid):
    here = GROUP.get(page, page)
    links = []
    for href, label, menu in NAV:
        cur = ' aria-current="page"' if href == page else (' aria-current="true"' if href == here else '')
        if menu:
            links.append(f'<a class="x-nav__link" href="{href}" data-menu aria-controls="{menu}" aria-expanded="false"{cur}>{label} {CHEV}</a>')
        else:
            links.append(f'<a class="x-nav__link" href="{href}"{cur}>{label}</a>')
    ops = ''.join(item(f'solutions.html#{i}', t, t, s) for i, t, s in OPS)
    mob = [('solutions.html', 'Solutions'), ('artusnet.html', 'ArtusNet'), ('tcycled.html', 'Tcycled'), ('epr.html', 'EPR &amp; ESPR'),
           ('industries.html', 'Industries'), ('network.html', 'Global network'), ('sustainability.html', 'Sustainability'),
           ('company.html', 'Company'), ('certificates.html', 'Certificates')]
    mobile = ''.join(f'<a href="{h}"' + (' aria-current="page"' if h == page else '') + f'>{t} {ARROW}</a>' for h, t in mob)
    cls = 'x-header scrolled' if solid else 'x-header'
    return f'''  <header class="{cls}" id="siteHeader"{' data-solid' if solid else ''}>
    <div class="x-shell x-bar">
      <a class="x-logo" href="index.html" aria-label="Artus Group, home">
        <img class="x-logo__light" src="assets/img/artus-logo-white.webp" alt="Artus Group" width="600" height="163" />
        <img class="x-logo__dark" src="assets/img/artus-logo.webp" alt="" width="600" height="163" />
      </a>
      <nav class="x-nav desktop-nav" aria-label="Main">
        {(chr(10) + '        ').join(links)}
      </nav>
      <div class="x-bar__cta">
        <a class="x-btn x-btn--white x-btn--sm" href="contact.html"{' aria-current="page"' if page == 'contact.html' else ''}>Talk to our team</a>
        <button class="x-burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mobileNavigation" data-mobile-toggle><span></span><span></span></button>
      </div>
    </div>
    <div class="x-mega" id="solutionsMenu" data-menu-panel hidden>
      <div class="x-shell x-mega__grid">
        <div class="x-mega__cols">
          <div><p class="x-mega__title"><a href="solutions.html">What we do</a></p><div class="x-mega__links">{ops}</div></div>
          <div><p class="x-mega__title"><a href="industries.html">For your business</a></p><div class="x-mega__links x-mega__links--one">{item('industries.html', 'Industries', 'Industries', 'Brands, producers, municipalities and more')}{item('solutions.html#overstock', 'Overstock', 'Overstock &amp; returns', 'Surplus stock and customer returns')}</div></div>
        </div>
        <a class="x-feature" href="epr.html#espr"><span class="x-feature__art x-feature__art--dark"><img src="assets/img/loop-art.webp" alt="" width="990" height="504" loading="lazy" decoding="async" /></span><span class="x-feature__body"><small>Regulation</small><strong>The EU destruction ban is in force. Is your take-back program ready?</strong></span></a>
      </div>
    </div>
    <div class="x-mega" id="companyMenu" data-menu-panel hidden>
      <div class="x-shell x-mega__grid">
        <div><p class="x-mega__title"><a href="company.html">Company</a></p><div class="x-mega__links">{item('company.html', 'About Artus', 'About Artus', 'Who we are and our headquarters')}{item('sustainability.html', 'Sustainability', 'Sustainability', 'Reuse first, everything recorded')}{item('certificates.html', 'Certificates', 'Certificates', 'Evidence by legal entity')}{item('company.html#careers', 'Careers', 'Careers', 'Join 110 people across the network')}{item('company.html#investors', 'Investors', 'Investors', 'Information for investors and partners')}{item('contact.html', 'Contact', 'Contact', 'Talk to our team')}</div></div>
        <a class="x-feature" href="network.html"><span class="x-feature__art"><img src="assets/img/menu-feature.webp" alt="" width="1447" height="915" loading="lazy" decoding="async" /></span><span class="x-feature__body"><small>Global network</small><strong>Eight operating hubs, one connected operating view.</strong></span></a>
      </div>
    </div>
    <div class="x-mobile" id="mobileNavigation" data-mobile-menu hidden>
      {mobile}
      <a class="x-btn x-btn--primary" href="contact.html">Talk to our team</a>
    </div>
  </header>'''

FOOTER = '''  <footer class="x-footer">
    <div class="x-shell">
      <div class="x-footer__top">
        <div class="x-footer__brand"><img src="assets/img/artus-logo-white.webp" alt="Artus Group" width="600" height="163" loading="lazy" decoding="async" /><p>The infrastructure for textile take-back, reuse, resale and recycling, operated at scale and recorded in artusNet.</p><address class="x-footer__addr">ARTUS Trade House GmbH<br />Elly-Heuss-Knapp-Straße 7<br />23843 Bad Oldesloe, Germany<br /><a href="mailto:info@artus-tradehouse.com">info@artus-tradehouse.com</a></address></div>
        <div><h3>Solutions</h3><ul><li><a href="solutions.html#take-back">Take-back</a></li><li><a href="solutions.html#logistics">Logistics</a></li><li><a href="solutions.html#traceability">Traceability</a></li><li><a href="solutions.html#sorting">Sorting</a></li><li><a href="solutions.html#resale">Resale</a></li><li><a href="solutions.html#reporting">Reporting</a></li><li><a href="solutions.html#overstock">Overstock &amp; returns</a></li></ul></div>
        <div><h3>Industries</h3><ul><li><a href="industries.html#brands">Brands &amp; retailers</a></li><li><a href="industries.html#producers">Producers &amp; importers</a></li><li><a href="industries.html#municipalities">Municipalities</a></li><li><a href="industries.html#operators">Operators &amp; collectors</a></li><li><a href="industries.html#recommerce">Recommerce</a></li><li><a href="industries.html#recyclers">Recyclers</a></li></ul></div>
        <div><h3>Platform &amp; rules</h3><ul><li><a href="artusnet.html">ArtusNet</a></li><li><a href="artusnet.html#impact">Platform demo</a></li><li><a href="tcycled.html">Tcycled app</a></li><li><a href="epr.html">EPR &amp; ESPR</a></li><li><a href="epr.html#insights">Insights</a></li></ul></div>
        <div><h3>Company</h3><ul><li><a href="company.html">About Artus</a></li><li><a href="network.html">Global network</a></li><li><a href="sustainability.html">Sustainability</a></li><li><a href="certificates.html">Certificates</a></li><li><a href="company.html#careers">Careers</a></li><li><a href="company.html#investors">Investors</a></li><li><a href="contact.html">Contact</a></li></ul></div>
      </div>
      <div class="x-footer__hubs"><span><b>Hamburg</b>Germany</span><span><b>Italy</b></span><span><b>United Kingdom</b></span><span><b>United States</b></span><span><b>Lomé</b>Togo</span><span><b>Iquique</b>Chile</span><span><b>Kandla</b>India</span><span><b>Jebel Ali</b>United Arab Emirates</span></div>
      <div class="x-footer__bottom">
        <span>© 2026 ARTUS Trade House GmbH. All rights reserved.</span>
        <nav class="x-footer__legal footer-grid" aria-label="Legal"><a href="imprint.html">Imprint</a><a href="privacy.html">Privacy policy</a></nav>
        <div class="x-social"><a href="https://www.linkedin.com/company/18275985/" target="_blank" rel="noopener" aria-label="Artus on LinkedIn"><span class="x-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/></svg></span></a></div>
      </div>
      <p class="x-credit">Some photography via Unsplash. Hub illustration and fibre artwork are original Artus renders. Dashboard figures are illustrative.</p>
    </div>
  </footer>'''

SPRITE = '  <svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs><linearGradient id="xIcoFill" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22CFA0" stop-opacity=".30"/><stop offset="1" stop-color="#01AEE2" stop-opacity=".22"/></linearGradient></defs></svg>'

def end(next_href, next_title, next_text, next_img, w, h, kind='photo', talk=None):
    """The closing band of a page: talk to the team, or go on to the next page. kind: photo, art or shot."""
    t = dict(title='Build your take-back program<em>with Artus.</em>', text='Tell us about your products, regions and volumes. We will bring the right people from operations and artusNet.', href='contact.html', cls='')
    t.update(talk or {})
    return f'''    <section class="p-end" aria-label="Next steps">
      <div class="x-shell p-end__grid">
        <div class="p-talk{t['cls']} rv"{t.get('id', '')}>
          <h2>{t['title']}</h2>
          <p>{t['text']}</p>
          <a class="x-btn x-btn--white" href="{t['href']}">Talk to our team {ARROW}</a>
        </div>
        <a class="p-next p-next--{kind} rv d1" href="{next_href}">
          <span class="p-next__img"><img src="assets/img/{next_img}" alt="" width="{w}" height="{h}" loading="lazy" decoding="async" /></span>
          <span class="p-next__body"><small>Next</small><strong>{next_title}</strong><span>{next_text}</span></span>
        </a>
      </div>
    </section>'''
