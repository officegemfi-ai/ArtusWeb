/* Artus · Contact. The form writes the request as an email in the visitor's own mail app, addressed to Artus.
   Nothing is sent from or stored by the website; the visitor sends the email themselves. */
(() => {
  'use strict';
  const form = document.querySelector('[data-contact-form]'), done = document.querySelector('[data-modal-success]'); if (!form) return;
  // links from other pages can answer the first questions: contact.html#brand, #careers, #partner …
  const TYPE = { brand: 'Brand or retailer', producer: 'Producer or importer', municipality: 'Municipality', collector: 'Collector or logistics', recycler: 'Sorter or recycler', reseller: 'Resale or wholesale buyer', investor: 'Investor' };
  const INTEREST = { careers: 'Careers', investor: 'Investment', partner: 'Partnership', reseller: 'Resale', overstock: 'Overstock and returns' };
  const preset = () => {
    const k = location.hash.slice(1), pick = (n, v) => { const el = v && form.querySelector(`[name="${n}"][value="${v}"]`); if (el) el.checked = true; };
    pick('type', TYPE[k]); pick('interest', INTEREST[k]);
  };
  addEventListener('hashchange', preset); preset();
  form.addEventListener('submit', e => {
    e.preventDefault(); if (!form.reportValidity()) return;
    const data = new FormData(form), val = k => String(data.get(k) || '').trim();
    const rows = [['Name', val('name')], ['Email', val('email')], ['Organization', val('organization')], ['Role', val('role')], ['Country', val('country')],
      ['Phone', val('phone')], ['I am a', val('type')], ['Interested in', data.getAll('interest').join(', ')], ['Expected volume', val('volume')], ['Timeline', val('timeline')]]
      .filter(r => r[1]).map(r => r[0] + ': ' + r[1]).join('\r\n');
    const subject = 'Enquiry from ' + val('name') + (val('organization') ? ', ' + val('organization') : '');
    const link = msg => 'mailto:info@artus-tradehouse.com?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent((msg.length ? msg.join('') + '\r\n\r\n' : '') + rows);
    // Some systems ignore mail links over about 2,000 characters, so a very long message is shortened to fit.
    const msg = [...val('message')]; let url = link(msg);
    if (url.length > 1900) {
      let lo = 0, hi = msg.length;
      while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (link([...msg.slice(0, mid), ' […]']).length <= 1900) lo = mid; else hi = mid - 1; }
      url = link([...msg.slice(0, lo), ' […]']);
    }
    location.href = url;
    done.hidden = false; done.scrollIntoView({ block: 'nearest' });
  });
})();
