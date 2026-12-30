// Shared by the app and the print page: location storage and template filling.
(function () {
  const KEY = 'ajpvc.locations.v1';
  const ACTIVE = 'ajpvc.activeLocation.v1';

  const LABELS = {
    LOCATION_NAME: '[LOCATION NAME]', STREET: '[STREET ADDRESS]', CITY: '[CITY]',
    CITY_STATE_ZIP: '[CITY, STATE ZIP]', FULL_ADDRESS: '[ADDRESS]', HOURS: '[HOURS]',
    OPEN_HOUSE_DATE: '[OPEN HOUSE DATE]', OPEN_HOUSE_TIME: '[TIME]',
    TALK_DATE: '[TALK DATE]', TALK_VENUE: '[VENUE]', MAP: '[LOCATION MAP]',
    PROVIDER_NAME: '[PROVIDER NAME]', PROVIDER_TITLE: '[PROVIDER TITLE]', PROVIDER_PHOTO: '[PROVIDER PHOTO]',
    EVENT_NAME: '[EVENT NAME]', EVENT_DATE: '[EVENT DATE]', EVENT_TIME: '[EVENT TIME]', EVENT_WHEN: '[EVENT DATE / TIME]', EVENT_PLACE: '[EVENT PLACE]', EVENT_ADDRESS: '[EVENT ADDRESS]', EVENT_NOTE: '[EVENT NOTE]',
    CARD_NAME: '[FULL NAME]', CARD_TITLE: '[TITLE]', CARD_DIRECT: '[DIRECT PHONE]', CARD_CELL: '[CELL PHONE]', CARD_EMAIL: '[EMAIL]', CARD_PHOTO: '[PHOTO]'
  };

  // shared contact details: same for every location, edited once (Settings in the app); "" removes the line
  const SETTINGS_KEY = 'ajpvc.settings.v1';
  const DEFAULTS = { fax: '661-324-4600', direct: '661-459-9010', liaison: '661-440-7873', eventsEmail: 'marketing@heartandleg.com', eventsPhone: '661-699-8829',
    linkConsult: 'heartandleg.com/first-consultation', linkFind: 'heartandleg.com/find-a-center', linkTameHand: 'heartandleg.com/tame-chronic-hand-pain', linkTameBack: 'heartandleg.com/tame-chronic-back-pain',
    amerixHide: '', piName: '[NAME]', piPhone: '[PHONE]', piEmail: '[EMAIL]', wcName: '[NAME]', wcPhone: '[PHONE]', wcEmail: '[EMAIL]', chName: '[NAME]', chPhone: '[PHONE]', chEmail: '[EMAIL]' };
  const SHARED_KEYS = { FAX: 'fax', DIRECT: 'direct', LIAISON: 'liaison', EVENTS_EMAIL: 'eventsEmail', EVENTS_PHONE: 'eventsPhone', LINK_CONSULT: 'linkConsult', LINK_FIND: 'linkFind', LINK_TAME_HAND: 'linkTameHand', LINK_TAME_BACK: 'linkTameBack',
    PI_NAME: 'piName', PI_PHONE: 'piPhone', PI_EMAIL: 'piEmail', WC_NAME: 'wcName', WC_PHONE: 'wcPhone', WC_EMAIL: 'wcEmail', CH_NAME: 'chName', CH_PHONE: 'chPhone', CH_EMAIL: 'chEmail' };
  // the designs sometimes write a number as (661) 324-4600: that style stays until the number is changed
  ['FAX', 'DIRECT', 'LIAISON'].forEach((K) => { SHARED_KEYS[K + '_P'] = SHARED_KEYS[K]; });
  const paren = (v, def) => (v === def ? def.replace(/^(\d{3})-/, '($1) ') : v);
  let settings = {};
  try { settings = JSON.parse(localStorage.getItem(SETTINGS_KEY)) || {}; } catch (e) {}
  function getSettings() { const s = {}; for (const k in DEFAULTS) s[k] = typeof settings[k] === 'string' ? settings[k] : DEFAULTS[k]; return s; }
  function setSettings(s) { settings = {}; for (const k in DEFAULTS) if (s && typeof s[k] === 'string') settings[k] = s[k]; try { localStorage.setItem(SETTINGS_KEY, JSON.stringify(settings)); } catch (e) {} }
  // pages read the shared copy when the site has one; this browser's copy otherwise
  const settingsReady = fetch('/api/settings', { cache: 'no-store' }).then((r) => (r.ok ? r.json() : Promise.reject())).then(setSettings).catch(() => {});

  // facility-specific pictures: the same design with a different photo for one facility
  const FAC_KEY = 'ajpvc.facility.v1';
  let facility = 'ajpvc';
  try { facility = new URLSearchParams(location.search).get('facility') || localStorage.getItem(FAC_KEY) || 'ajpvc'; } catch (e) {}
  function setFacility(f) { facility = f || 'ajpvc'; }
  const CONCEPT = { LIAISON: /liaison/i, FAX: /\bfax\b/i, DIRECT: /direct|coordinator/i, EVENTS_EMAIL: /event/i, EVENTS_PHONE: /event/i };
  const FAC_REMOVE = { amerix: ['LIAISON', 'LIAISON_P', 'FAX', 'FAX_P'] };
  const PHOTO_SWAPS = {
    amerix: [{ from: 'assets/photo-hiking.jpg', to: 'assets/photo-walk-amerix.jpg', pos: '64% 42%',
      alt: { en: 'Smiling couple walking together on a misty park path', es: 'Pareja sonriente caminando junta por un sendero de un parque' } }]
  };
  // a heading marked data-fit-chars stays on one line: longer text gets a proportionally smaller font
  function fitLines(html) {
    if (!html.includes('data-fit-chars') || typeof document === 'undefined') return html;
    const tpl = document.createElement('template'); tpl.innerHTML = html;
    tpl.content.querySelectorAll('[data-fit-chars]').forEach((el) => {
      const n = el.textContent.trim().length, max = +el.dataset.fitChars, fs = parseFloat(el.style.fontSize);
      if (n > max && fs) el.style.fontSize = (fs * max / n).toFixed(1) + 'px';
    });
    return tpl.innerHTML;
  }
  // wording that changes for a facility (Amerix has no fax line)
  const TEXT_SWAPS = { amerix: [['Fax the physician order form', 'Send the physician order form'], [' by fax or secure email.', ' by secure email.']] };
  function hideForFacility(html) {
    (TEXT_SWAPS[facility] || []).forEach(([a, b]) => { html = html.split(a).join(b); });
    if (!html.includes('data-hide-for') || typeof document === 'undefined') return html;
    const tpl = document.createElement('template'); tpl.innerHTML = html;
    tpl.content.querySelectorAll('[data-hide-for]').forEach((el) => { if (el.dataset.hideFor.split(/\s+/).includes(facility)) el.remove(); });
    return tpl.innerHTML;
  }
  function swapPhotos(html) {
    (PHOTO_SWAPS[facility] || []).forEach((s) => {
      html = html.replace(new RegExp('<img([^>]*?)src="' + s.from.replace(/[.]/g, '\\.') + '"([^>]*)>', 'g'), (m, a, b) => {
        let tag = '<img' + a + 'src="' + s.to + '"' + b + '>';
        tag = tag.replace(/alt="([^"]*)"/, (x, alt) => 'alt="' + esc(/^Pareja/.test(alt) ? s.alt.es : s.alt.en) + '"');
        return tag.replace(/object-position:\s*[^;"]+/, 'object-position: ' + s.pos);
      });
    });
    return html;
  }

  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const clean = (s) => (s || '').trim();

  function values(loc) {
    loc = loc || {};
    const city = clean(loc.city), st = clean(loc.state).toUpperCase(), zip = clean(loc.zip), street = clean(loc.street);
    const csz = city ? `${city}${st ? ', ' + st : ''}${zip ? ' ' + zip : ''}` : '';
    const s = getSettings(), shared = {};
    for (const K in SHARED_KEYS) shared[K] = /_P$/.test(K) ? paren(s[SHARED_KEYS[K]].trim(), DEFAULTS[SHARED_KEYS[K]]) : s[SHARED_KEYS[K]].trim();
    // some facilities leave a shared line off entirely (Amerix: no liaison or fax line)
    (FAC_REMOVE[facility] || []).forEach((K) => { shared[K] = ''; });
    return {
      ...shared,
      LOCATION_NAME: clean(loc.locationName),
      STREET: street,
      CITY: city,
      CITY_STATE_ZIP: csz,
      FULL_ADDRESS: [street, csz].filter(Boolean).join(', '),
      HOURS: clean(loc.hours),
      // contact details: blank uses the main office's
      PHONE: clean(loc.phone) || '661-324-4100',
      PHONE_P: paren(clean(loc.phone) || '661-324-4100', '661-324-4100'),
      EMAIL: clean(loc.email) || 'referrals@heartandleg.com',
      WEBSITE: clean(loc.website) || 'heartandleg.com',
      OPEN_HOUSE_DATE: clean(loc.openHouseDate),
      OPEN_HOUSE_TIME: clean(loc.openHouseTime),
      TALK_DATE: clean(loc.talkDate),
      TALK_VENUE: clean(loc.talkVenue),
      PROVIDER_NAME: clean(loc.providerName),
      PROVIDER_TITLE: clean(loc.providerTitle),
      // long names step down in size so they stay on one line
      PROVIDER_NAME_PX: String(clean(loc.providerName).length <= 18 ? 42 : clean(loc.providerName).length <= 24 ? 34 : clean(loc.providerName).length <= 30 ? 28 : 24)
    };
  }

  const PH = /\[[A-Z0-9][A-Za-z0-9 ,:&;/\-]*\]/g;

  // business card fields; optional lines (data-opt) are dropped when left blank
  function cardValues(card) {
    card = card || {};
    return { CARD_NAME: clean(card.name), CARD_TITLE: clean(card.title), CARD_DIRECT: clean(card.direct), CARD_CELL: clean(card.cell), CARD_EMAIL: clean(card.email), CARD_PHOTO: card.photo || '' };
  }

  // event flyer fields; optional lines (data-opt) are dropped when left blank
  function eventValues(ev) {
    ev = ev || {};
    return { EVENT_NAME: clean(ev.eventName), EVENT_DATE: clean(ev.date), EVENT_TIME: clean(ev.time), EVENT_PLACE: clean(ev.place), EVENT_ADDRESS: clean(ev.address), EVENT_NOTE: clean(ev.note), EVENT_WHEN: [clean(ev.date), clean(ev.time)].filter(Boolean).join(' · ') };
  }

  function fill(html, loc, extra) {
    const v = Object.assign(values(loc), extra || {});
    if (extra) {
      html = html.replace(/<p data-opt="([A-Z_]+)"[^>]*>[\s\S]*?<\/p>/g, (m, k) => (v[k] ? m : ''));
      // the photo circle is left off a card that has no photo
      if (!v.CARD_PHOTO) html = html.replace(/<div data-photo[^>]*>\{\{CARD_PHOTO\}\}<\/div>/g, '');
    }
    const hidden = new Set(loc && loc.hideHours ? ['HOURS'] : []);
    let out = html.replace(/\{\{([A-Z_]+)\}\}/g, (m, k) => {
      if (hidden.has(k)) return '';
      if (k === 'CARD_PHOTO' && v.CARD_PHOTO && /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/.test(v.CARD_PHOTO)) {
        return `<img src="${v.CARD_PHOTO}" alt="Photo of ${esc(v.CARD_NAME || 'the card holder')}" style="width:100%;height:100%;object-fit:cover;display:block">`;
      }
      if (k === 'PROVIDER_PHOTO') {
        return loc && /^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/.test(loc.providerPhoto || '')
          ? `<img src="${loc.providerPhoto}" alt="Photo of ${esc(v.PROVIDER_NAME || 'the provider')}" style="width:100%;height:100%;object-fit:cover;object-position:50% 15%;display:block">`
          : `<mark class="ph">${LABELS.PROVIDER_PHOTO}</mark>`;
      }
      if (k === 'MAP') {
        return loc && loc.map
          ? `<img src="${loc.map}" alt="Map showing the clinic location" class="map-img">`
          : `<mark class="ph">${LABELS.MAP}</mark>`;
      }
      if (k in SHARED_KEYS) return esc(v[k]);
      return v[k] ? esc(v[k]) : `<mark class="ph">${LABELS[k] || '[' + k + ']'}</mark>`;
    });
    out = dropRemoved(out, v, hidden);
    out = fitLines(swapPhotos(hideForFacility(out)));
    if (loc && loc.map) out = out.replace('class="map-slot"', 'class="map-slot has-map"');
    // highlight placeholders that are fixed in the design itself
    out = out.replace(/>([^<]*)</g, (m, t) => '>' + t.replace(PH, (s) => `<mark class="ph">${s}</mark>`) + '<');
    return out;
  }

  // a shared contact line left blank is taken out, with its label, and any separator it leaves behind
  function dropRemoved(html, v, hidden) {
    const gone = Object.keys(SHARED_KEYS).filter((K) => !v[K]).concat([...(hidden || [])]);
    if (!gone.length || !gone.some((K) => html.includes(`data-c="${K}"`)) || typeof document === 'undefined') return html;
    const tpl = document.createElement('template'); tpl.innerHTML = html;
    const touched = new Set();
    gone.forEach((K) => tpl.content.querySelectorAll(`[data-c="${K}"]`).forEach((span) => {
      let el = span;
      while (el.parentElement) {
        const p = el.parentElement;
        const rest = p.textContent.replace(el.textContent, '').trim();
        if (rest.length > 40 || /\d{3}|@|\.com/.test(rest) || p.querySelector('img, svg, [data-c]:not([data-c="' + K + '"])') || p.children.length > 4) break;
        el = p;
      }
      const parent = el.parentNode;
      // a bare number or link inside a sentence takes the sentence with it; in a list it goes with its separator
      if (parent && parent.nodeType === 1 && /^(SPAN|B|STRONG|A|EM)$/.test(el.tagName) && !/[A-Za-z]{3,}.*\s/.test(span.textContent.trim()) && !/^\s*[·•]/.test(span.textContent) &&
          parent.textContent.replace(el.textContent, '').trim().length > 40) {
        const mark = '\u0001'; el.replaceWith(document.createTextNode(mark));
        const h = parent.innerHTML, i = h.indexOf(mark), before = h.slice(0, i), after = h.slice(i + 1);
        if (/(:|·|•|&nbsp;)\s*$/.test(before) && /^\s*(·|•|&nbsp;|\.|,|$)/.test(after)) parent.innerHTML = before + after;
        else {
          const s = Math.max(before.lastIndexOf('. '), before.lastIndexOf('.\u00a0'), before.lastIndexOf('.&nbsp;'));
          const start = s < 0 ? 0 : s + 2, m = after.search(/\.(\s|&nbsp;|$)/), end = m < 0 ? after.length : m + 1;
          parent.innerHTML = before.slice(0, start) + after.slice(end).replace(/^(\s|&nbsp;)+/, '');
        }
        // a numbered step left with nothing to say goes too
        if (!parent.textContent.trim() && parent.parentElement && parent.parentElement.textContent.trim().length <= 3) parent.parentElement.remove();
        else touched.add(parent);
        return;
      }
      // a small card that is only about this contact ("Your liaison" + number + a line about it) goes as a whole
      const word = CONCEPT[K.replace(/_P$/, '')];
      if (word && parent && parent.nodeType === 1 && parent.parentElement) {
        const rest = parent.textContent.replace(el.textContent, '').trim();
        if (word.test(rest) && rest.length <= 120 && !/\d{3}|@|\.com/.test(rest) && !parent.querySelector('img, svg')) { el = parent; }
      }
      const parent2 = el.parentNode;
      // a lead-in line ending in a colon that points at this contact ("…call our liaison:") goes too
      const lead = el.previousElementSibling;
      if (word && lead && word.test(lead.textContent) && /:\s*$/.test(lead.textContent) && !lead.querySelector('img, svg')) lead.remove();
      if (el !== span && parent2 !== parent) { el.remove(); if (parent2) touched.add(parent2); return; }
      // in a label / value grid, the label beside it goes too
      const prev = el.previousElementSibling;
      if (parent && parent.nodeType === 1 && parent.style && parent.style.display === 'grid' && prev && !prev.querySelector('img, svg') &&
          prev.textContent.trim().length <= 30 && !/\d|@|\.com/.test(prev.textContent)) prev.remove();
      el.remove(); if (parent) touched.add(parent);
    }));
    touched.forEach((p) => {
      if (!p.isConnected && !tpl.content.contains(p)) return;
      p.normalize();
      const nodes = []; const w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT); while (w.nextNode()) nodes.push(w.currentNode);
      nodes.forEach((n) => { n.nodeValue = n.nodeValue.replace(/(\s*[·•]\s*){2,}/g, ' · ').replace(/:\s*[·•]\s*/g, ': ').replace(/:\s*$/, ':'); });
      nodes.forEach((n) => { const ps = n.previousSibling; if (ps && /:\s*$/.test(ps.textContent)) n.nodeValue = n.nodeValue.replace(/^\s*[·•]\s*/, ' '); });
      const txt = nodes.filter((n) => n.nodeValue.trim());
      if (txt[0]) txt[0].nodeValue = txt[0].nodeValue.replace(/^\s*[·•]\s*/, '');
      if (txt.length) { const l = txt[txt.length - 1]; l.nodeValue = l.nodeValue.replace(/\s*[·•]\s*$/, ''); }
    });
    return tpl.innerHTML;
  }

  function countPlaceholders(html) {
    return (html.match(/<mark class="ph">/g) || []).length;
  }

  function loadLocations() {
    try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; }
  }
  function saveLocations(list) {
    try { localStorage.setItem(KEY, JSON.stringify(list)); return true; } catch (e) { return false; }
  }
  function getActiveId() { try { return localStorage.getItem(ACTIVE); } catch (e) { return null; } }
  function setActiveId(id) { try { localStorage.setItem(ACTIVE, id); } catch (e) {} }

  window.AJPVC = { fill, setFacility, getSettings, setSettings, settingsReady, SETTINGS_DEFAULTS: DEFAULTS, values, cardValues, eventValues, countPlaceholders, loadLocations, saveLocations, getActiveId, setActiveId, esc };
})();
