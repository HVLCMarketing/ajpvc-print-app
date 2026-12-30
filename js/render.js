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

  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const clean = (s) => (s || '').trim();

  function values(loc) {
    loc = loc || {};
    const city = clean(loc.city), st = clean(loc.state).toUpperCase(), zip = clean(loc.zip), street = clean(loc.street);
    const csz = city ? `${city}${st ? ', ' + st : ''}${zip ? ' ' + zip : ''}` : '';
    return {
      LOCATION_NAME: clean(loc.locationName),
      STREET: street,
      CITY: city,
      CITY_STATE_ZIP: csz,
      FULL_ADDRESS: [street, csz].filter(Boolean).join(', '),
      HOURS: clean(loc.hours),
      // contact details: blank uses the main office's
      PHONE: clean(loc.phone) || '661-324-4100',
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
    let out = html.replace(/\{\{([A-Z_]+)\}\}/g, (m, k) => {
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
      return v[k] ? esc(v[k]) : `<mark class="ph">${LABELS[k] || '[' + k + ']'}</mark>`;
    });
    if (loc && loc.map) out = out.replace('class="map-slot"', 'class="map-slot has-map"');
    // highlight placeholders that are fixed in the design itself
    out = out.replace(/>([^<]*)</g, (m, t) => '>' + t.replace(PH, (s) => `<mark class="ph">${s}</mark>`) + '<');
    return out;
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

  window.AJPVC = { fill, values, cardValues, eventValues, countPlaceholders, loadLocations, saveLocations, getActiveId, setActiveId, esc };
})();
