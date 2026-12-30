(function () {
  const A = window.AJPVC;
  const T = window.AJPVC_TEMPLATES;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const API = '/api/locations';
  const PASS_KEY = 'ajpvc.passcode.v1';

  let locations = [];
  let activeId = A.getActiveId();
  let shared = false;          // true when the site's shared location list is reachable
  let canEdit = false;
  let passcode = '';
  try { passcode = localStorage.getItem(PASS_KEY) || ''; } catch (e) {}
  const pending = new Map();   // id -> timer for debounced saves
  let localOnly = [];          // locations found in this browser that aren't in the shared list

  const uid = () => 'loc-' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  const blank = () => ({ id: uid(), locationName: 'New location', street: '', city: '', state: 'CA', zip: '', hours: '', hideHours: '', phone: '', email: '', website: '', map: '', providerName: '', providerTitle: '', providerPhoto: '', openHouseDate: '', openHouseTime: '', talkDate: '', talkVenue: '' });
  const active = () => locations.find((l) => l.id === activeId);
  const status = (msg, warn) => { const s = $('#saveState'); s.textContent = msg; s.classList.toggle('warn', !!warn); };

  /* ---------- tabs ---------- */
  $$('.tab[data-tab]').forEach((b) => b.addEventListener('click', () => {
    $$('.tab[data-tab]').forEach((x) => x.classList.toggle('is-active', x === b));
    $$('.tab-panel').forEach((p) => { p.hidden = p.id !== 'tab-' + b.dataset.tab; });
    if (b.dataset.tab === 'order') fillOrderLocations();
    else if (b.dataset.tab === 'landing') renderLanding();
    else if (b.dataset.tab === 'cards') renderCard();
    else if (b.dataset.tab === 'events') renderEvents();
    else if (b.dataset.tab === 'education') renderEducation();
    else layoutAll();
  }));

  /* ---------- shared storage ---------- */
  async function api(method, body, query = '') {
    const res = await fetch(API + query, {
      method,
      headers: { 'Content-Type': 'application/json', 'x-edit-passcode': passcode },
      body: body ? JSON.stringify(body) : undefined
    });
    if (res.status === 204) return null;
    const data = await res.json().catch(() => ({}));
    if (!res.ok) { const e = new Error(data.error || 'Request failed (' + res.status + ')'); e.status = res.status; throw e; }
    return data;
  }

  function cacheLocally() { A.saveLocations(locations); }

  function queueSave(loc) {
    if (!shared) { cacheLocally(); status('Saved in this browser only.'); return; }
    clearTimeout(pending.get(loc.id));
    status('Saving…');
    pending.set(loc.id, setTimeout(async () => {
      pending.delete(loc.id);
      try { await api('PUT', loc); cacheLocally(); if (!pending.size) status('Saved to the shared list. Everyone sees this.'); }
      catch (err) { handleEditError(err); }
    }, 700));
  }

  function handleEditError(err) {
    if (err.status === 401) { lock(); status('Wrong or expired passcode. Unlock editing again.', true); }
    else status('Not saved: ' + err.message, true);
  }

  async function loadShared() {
    try {
      const list = await api('GET');
      shared = true;
      return list.map((l) => ({ ...blank(), ...l }));
    } catch (e) { shared = false; return null; }
  }

  /* ---------- shared contact details (same for every location) ---------- */
  const SHARED_FIELDS = [['fax', 'Referral fax'], ['direct', 'Provider direct / coordinator line'], ['liaison', 'Liaison line'],
    ['eventsEmail', 'Events email'], ['eventsPhone', 'Events phone'], ['linkConsult', '"Prepare for your visit" page'],
    ['linkFind', '"Find a center" page'], ['linkTameHand', 'Hand TAME page'], ['linkTameBack', 'Back TAME page'],
    ['-', 'Personal injury slick sheet: coordinator'], ['piName', 'Name'], ['piPhone', 'Direct line'], ['piEmail', 'Email'],
    ['-', "Workers' comp slick sheet: coordinator"], ['wcName', 'Name'], ['wcPhone', 'Direct line'], ['wcEmail', 'Email'],
    ['-', 'Correctional health slick sheet: coordinator'], ['chName', 'Name'], ['chPhone', 'Direct line'], ['chEmail', 'Email']];
  $('#sharedFields').innerHTML = SHARED_FIELDS.map(([k, label]) => k === '-'
    ? `<p class="shared-head"><b>${A.esc(label)}</b></p>`
    : `<label>${A.esc(label)} <input name="s_${k}" data-shared="${k}" placeholder="Removed (blank)"></label>`).join('');
  function loadSharedForm() {
    const s = A.getSettings();
    SHARED_FIELDS.filter(([k]) => k !== '-').forEach(([k]) => { $('#sharedFields').querySelector(`[data-shared="${k}"]`).value = s[k]; });
  }
  let sharedTimer = null;
  function saveShared(s) {
    A.setSettings(s); renderAll();
    const st = $('#sharedState');
    if (!shared) { st.textContent = 'Saved in this browser only.'; return; }
    st.textContent = 'Saving…'; clearTimeout(sharedTimer);
    sharedTimer = setTimeout(async () => {
      try {
        const res = await fetch('/api/settings', { method: 'PUT', headers: { 'Content-Type': 'application/json', 'x-edit-passcode': passcode }, body: JSON.stringify(A.getSettings()) });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) { const e = new Error(data.error || 'Request failed (' + res.status + ')'); e.status = res.status; throw e; }
        st.textContent = 'Saved for everyone.';
      } catch (err) { if (err.status === 401) { lock(); st.textContent = 'Wrong or expired passcode. Unlock editing again.'; } else st.textContent = 'Not saved: ' + err.message; }
    }, 700);
  }
  $('#sharedFields').addEventListener('input', (e) => {
    const k = e.target.dataset.shared; if (!k || !canEdit) return;
    e.stopPropagation();
    const s = A.getSettings(); s[k] = e.target.value; saveShared(s);
  });
  $('#sharedReset').addEventListener('click', () => {
    if (!canEdit || !confirm('Put back the original numbers, links and placeholders on every piece?')) return;
    saveShared({ ...A.SETTINGS_DEFAULTS, amerixHide: A.getSettings().amerixHide }); loadSharedForm();
  });
  A.settingsReady.then(() => { loadSharedForm(); renderAll(); });
  loadSharedForm();

  /* ---------- edit lock ---------- */
  function setEditable(on) {
    canEdit = on;
    $('#editFields').disabled = !on;
    $('#newLoc').disabled = !on;
    renderLockBar();
    if (typeof facility !== 'undefined' && $('#facPickList')) try { renderFacPick(); } catch (e) {}
    if (on && !locations.length && !localOnly.length) addLocation();
  }
  function lock() { passcode = ''; try { localStorage.removeItem(PASS_KEY); } catch (e) {} setEditable(!shared); }

  function renderLockBar() {
    const bar = $('#lockBar');
    if (!shared) {
      bar.innerHTML = '<p class="hint warn">Shared list unavailable here, so changes are saved in this browser only.</p>';
      return;
    }
    const upload = canEdit && localOnly.length
      ? `<button type="button" class="btn ghost" id="uploadLocal">Add ${localOnly.length} location${localOnly.length > 1 ? 's' : ''} from this browser to the shared list</button>` : '';
    bar.innerHTML = canEdit
      ? `<p class="lock-state unlocked">Editing the shared list</p><button type="button" class="btn ghost" id="lockBtn">Lock</button>${upload}`
      : `<p class="lock-state">View only. Anyone can print and order.</p><button type="button" class="btn primary" id="unlockBtn">Unlock editing</button>`;
    const u = $('#unlockBtn'); if (u) u.addEventListener('click', unlock);
    const l = $('#lockBtn'); if (l) l.addEventListener('click', () => { lock(); status('Editing locked.'); });
    const up = $('#uploadLocal'); if (up) up.addEventListener('click', uploadLocal);
  }

  async function unlock() {
    const code = prompt('Team passcode to edit locations:');
    if (!code) return;
    passcode = code.trim();
    try {
      await api('POST', null, '?check=1');
      try { localStorage.setItem(PASS_KEY, passcode); } catch (e) {}
      setEditable(true); status('Editing unlocked on this device.');
    } catch (err) { passcode = ''; status(err.status === 401 ? 'That passcode is not right.' : err.message, true); }
  }

  async function uploadLocal() {
    status('Adding locations…');
    try {
      for (const loc of localOnly) { await api('PUT', loc); locations.push(loc); }
      localOnly = [];
      cacheLocally(); refreshPicker(); renderLockBar(); renderAll();
      status('Added to the shared list.');
    } catch (err) { handleEditError(err); }
  }

  /* ---------- location form ---------- */
  function refreshPicker() {
    const sel = $('#locSelect');
    sel.innerHTML = locations.length
      ? locations.map((l) => `<option value="${l.id}">${A.esc(l.locationName || 'Untitled')}</option>`).join('')
      : '<option value="">No locations yet</option>';
    sel.value = activeId || '';
  }

  function loadForm() {
    const loc = active() || {};
    const f = $('#locForm');
    ['locationName', 'street', 'city', 'state', 'zip', 'hours', 'phone', 'email', 'website', 'providerName', 'providerTitle', 'openHouseDate', 'openHouseTime', 'talkDate', 'talkVenue']
      .forEach((k) => { f.elements[k].value = loc[k] || ''; });
    f.elements.hideHours.checked = !!loc.hideHours; f.elements.hours.disabled = !!loc.hideHours;
    showMap();
  }

  function showMap() {
    const loc = active() || {};
    $('#providerPreview').innerHTML = loc.providerPhoto ? `<img src="${loc.providerPhoto}" alt="Uploaded provider photo">` : '<span>No photo yet</span>';
  }

  $('#locForm').addEventListener('input', (e) => {
    const loc = active();
    if (!loc || !canEdit || !e.target.name || !(e.target.name in loc || ['phone', 'email', 'website', 'hideHours'].includes(e.target.name))) return;
    loc[e.target.name] = e.target.type === 'checkbox' ? (e.target.checked ? '1' : '') : e.target.value;
    if (e.target.name === 'hideHours') e.target.form.elements.hours.disabled = e.target.checked;
    queueSave(loc);
    if (e.target.name === 'locationName') refreshPicker();
    renderAll();
  });

  $('#locSelect').addEventListener('change', (e) => {
    activeId = e.target.value; A.setActiveId(activeId); loadForm(); renderAll();
  });

  function addLocation() {
    const loc = blank(); locations.push(loc); activeId = loc.id; A.setActiveId(activeId);
    queueSave(loc); refreshPicker(); loadForm(); renderAll();
    $('#locForm').elements.locationName.select();
  }
  $('#newLoc').addEventListener('click', () => { if (canEdit) addLocation(); });

  $('#deleteLoc').addEventListener('click', async () => {
    const loc = active();
    if (!loc || !canEdit || !confirm(`Delete "${loc.locationName}"${shared ? ' for everyone' : ''}?`)) return;
    try {
      if (shared) { clearTimeout(pending.get(loc.id)); pending.delete(loc.id); await api('DELETE', null, '?id=' + encodeURIComponent(loc.id)); }
      locations = locations.filter((l) => l.id !== loc.id);
      activeId = locations[0] ? locations[0].id : ''; A.setActiveId(activeId);
      cacheLocally(); refreshPicker(); loadForm(); renderAll();
      status('Location deleted.');
    } catch (err) { handleEditError(err); }
  });

  // provider photo: keep the whole picture, just scaled down
  $('#providerFile').addEventListener('change', (e) => {
    const file = e.target.files[0]; if (!file || !active() || !canEdit) return;
    const img = new Image();
    img.onload = () => {
      const max = 1000, s = Math.min(1, max / Math.max(img.width, img.height));
      const c = document.createElement('canvas');
      c.width = Math.round(img.width * s); c.height = Math.round(img.height * s);
      c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      active().providerPhoto = c.toDataURL('image/jpeg', 0.88);
      URL.revokeObjectURL(img.src);
      queueSave(active()); showMap(); renderAll();
    };
    img.onerror = () => { URL.revokeObjectURL(img.src); alert('That image could not be read. Try a JPEG or PNG file.'); };
    img.src = URL.createObjectURL(file);
    e.target.value = '';
  });
  $('#clearProvider').addEventListener('click', () => { if (!active() || !canEdit) return; active().providerPhoto = ''; queueSave(active()); showMap(); renderAll(); });

  $('#exportLocs').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify(locations, null, 2)], { type: 'application/json' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'ajpvc-locations.json'; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  });
  $('#importLocs').addEventListener('change', async (e) => {
    const file = e.target.files[0]; if (!file || !canEdit) return;
    try {
      const data = JSON.parse(await file.text());
      if (!Array.isArray(data)) throw new Error('not a list');
      for (const d of data) {
        if (!d || typeof d !== 'object') continue;
        const loc = { ...blank(), ...d, id: d.id || uid() };
        const i = locations.findIndex((l) => l.id === loc.id);
        if (i >= 0) locations[i] = loc; else locations.push(loc);
        if (shared) await api('PUT', loc);
      }
      if (!active() && locations[0]) activeId = locations[0].id;
      cacheLocally(); refreshPicker(); loadForm(); renderAll();
      status(shared ? 'Imported into the shared list.' : 'Imported in this browser.');
    } catch (err) { err.status ? handleEditError(err) : alert('That file is not a locations export.'); }
    e.target.value = '';
  });

  // pick up other people's changes when you come back to the tab
  window.addEventListener('focus', async () => {
    if (!shared || pending.size) return;
    const list = await loadShared();
    if (!list) return;
    locations = list;
    if (!active()) activeId = locations[0] ? locations[0].id : '';
    cacheLocally(); refreshPicker(); loadForm(); renderAll();
  });

  /* ---------- gallery ---------- */
  // piece picker: view one piece at a time or all of them (remembered per browser, or ?piece=id in the URL)
  // facility switcher: AJPVC and HVLC each get their own set of pieces (?facility=hvlc in the URL, or remembered per browser)
  const FACILITIES = {
    ajpvc: { name: 'Advanced Joint Pain & Vascular Center', short: 'AJPVC', logo: 'assets/logo-long-transparent.png' },
    hvlc: { name: 'Heart Vascular & Leg Center', short: 'HVLC', logo: 'assets/logo-hvlc.png' },
    // Amerix gets the AJPVC set, co-branded with its own logo
    amerix: { name: 'Amerix Super Specialty Hospital', short: 'Amerix', logo: 'assets/logo-long-transparent.png', pieces: 'ajpvc', cobrand: true }
  };
  const GROUP_ORDER = ['Marketing materials', 'Folders', 'Patient guides', 'Newsletters', 'Posters', 'Waiting room art', 'Referral materials'];
  const gIdx = (g) => { const i = GROUP_ORDER.indexOf(g); return i < 0 ? 99 : i; };
  const byGroup = (a, b) => gIdx(a.group) - gIdx(b.group);
  // bundles: named sets of pieces that go out together (pick one in the piece list to see and print them as a set)
  const BUNDLES = [
    { id: 'bundle:personal-injury', facility: 'ajpvc', title: 'Personal injury bundle',
      note: 'For personal injury attorneys and case managers. The folder carries the two inserts: the referral form goes in one pocket and the slick sheet in the other.',
      items: [
        { id: 'general-folder', role: 'Folder (outside and inside)' },
        { id: 'pi-referral-form', role: 'Pocket insert: referral form (front and back)' },
        { id: 'slick-personal-injury', role: 'Pocket insert: referral slick sheet' }
      ] }
  ];
  const bundleOf = (id) => BUNDLES.find((x) => x.id === id);
  const FAC_KEY = 'ajpvc.facility.v1';
  const FILTER_KEY = 'ajpvc.pieceFilter.v1';
  const params = new URLSearchParams(location.search);
  const read = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const write = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  const facOf = (id) => (T.find((p) => p.id === id) || {}).facility;

  let pieceFilter = params.get('piece') || read(FILTER_KEY);
  let facility = params.get('facility') || read(FAC_KEY) || facOf(params.get('piece'));
  if (!FACILITIES[facility]) facility = 'ajpvc';
  const facSel = $('#facility'), filterSel = $('#pieceFilter');
  const baseFac = () => FACILITIES[facility].pieces || facility;   // whose set of pieces this facility uses
  // a facility that borrows another's set (Amerix) can switch pieces off; the list is shared (Settings, same passcode)
  const hiddenSet = () => new Set(FACILITIES[facility].pieces ? (A.getSettings()[facility + 'Hide'] || '').split(',').filter(Boolean) : []);
  const offFor = (p) => hiddenSet().has(p.id);

  function syncUrl() {
    const u = new URL(location.href);
    u.searchParams.set('facility', facility);
    if (pieceFilter === 'all') u.searchParams.delete('piece'); else u.searchParams.set('piece', pieceFilter);
    history.replaceState(null, '', u);
  }

  function applyFacility() {
    const f = FACILITIES[facility];
    facSel.value = facility;
    $('#facilityLogo').src = f.logo; $('#facilityLogo').alt = f.name;
    document.title = f.short + ' Print Materials';
    document.body.dataset.facility = facility;
    A.setFacility(facility); write(FAC_KEY, facility);   // pictures that differ by facility, and the print page follows the same pick
    const forFac = (p) => (p.facility === baseFac() || p.facility === 'both') && !offFor(p);
    const mine = T.filter((p) => forFac(p) && p.kind !== 'card' && p.kind !== 'web' && p.group !== 'Events' && p.group !== 'Patient education').sort(byGroup);
    const groups = [...new Set(mine.map((p) => p.group))];
    filterSel.innerHTML = '<option value="all">All pieces</option>' + groups.map((g) => `<optgroup label="${A.esc(g)}">` +
      mine.filter((p) => p.group === g).map((p) => `<option value="${p.id}">${A.esc(p.title)}</option>`).join('') + '</optgroup>').join('') +
      groups.map((g) => `<option value="group:${A.esc(g)}">All ${A.esc(g.toLowerCase())}</option>`).join('') +
      (BUNDLES.filter((x) => x.facility === baseFac()).length ? '<optgroup label="Bundles">' + BUNDLES.filter((x) => x.facility === baseFac()).map((x) => `<option value="${x.id}">${A.esc(x.title)}</option>`).join('') + '</optgroup>' : '');
    if (!mine.some((p) => p.id === pieceFilter || 'group:' + p.group === pieceFilter) && !(bundleOf(pieceFilter) && bundleOf(pieceFilter).facility === baseFac())) pieceFilter = 'all';
    filterSel.value = pieceFilter;
    // order form: only this facility's items; clear the others so they aren't ordered by mistake
    $$('#qtyGrid [data-facility]').forEach((l) => {
      const on = (l.dataset.facility === baseFac() || l.dataset.facility === 'both') && !hiddenSet().has(l.dataset.piece);
      l.hidden = !on;
      if (!on) l.querySelector('input').value = 0;
    });
    if ($('#qtyGrid').dataset.built) { syncOrderGroups(); renderOrderThumbs(); }
    $$('.tab[data-only]').forEach((t) => {
      t.hidden = t.dataset.only !== baseFac();
      if (t.hidden && t.classList.contains('is-active')) $('.tab[data-tab="materials"]').click();
    });
    $('#orderFacility').value = f.name;
    renderFacPick();
    syncUrl();
  }

  // "Choose materials" list for a co-branded facility: tick what it shows (gallery, events, patient education, order form)
  function renderFacPick() {
    const f = FACILITIES[facility], box = $('#facPick');
    box.hidden = !f.pieces; if (!f.pieces) return;
    $('#facPickTitle').textContent = 'Choose ' + f.short + ' materials';
    const off = hiddenSet();
    const all = T.filter((p) => (p.facility === f.pieces || p.facility === 'both') && p.kind !== 'web' && !(p.group === 'Patient education' && p.lang === 'es')).sort(byGroup);
    const groups = [...new Set(all.map((p) => p.kind === 'card' ? 'Business cards' : p.group))];
    const open = new Set($$('#facPickList details[open] [data-group]').map((i) => i.dataset.group));
    $('#facPickList').innerHTML = groups.map((g) => {
      const items = all.filter((p) => (p.kind === 'card' ? 'Business cards' : p.group) === g);
      const on = items.filter((p) => !off.has(p.id)).length;
      return `<details class="fac-group"><summary><label class="fac-check"><input type="checkbox" data-group="${A.esc(g)}" ${on === items.length ? 'checked' : ''}> ${A.esc(g)}</label> <span class="muted">${on} of ${items.length}</span></summary>` +
        items.map((p) => `<label class="fac-check fac-item"><input type="checkbox" data-piece="${p.id}" ${off.has(p.id) ? '' : 'checked'}> ${A.esc(p.title.replace(/^Patient education: /, ''))}</label>`).join('') + '</details>';
    }).join('');
    $$('#facPickList details').forEach((d) => { if (open.has(d.querySelector('[data-group]').dataset.group)) d.open = true; });
    $$('#facPickList input').forEach((i) => { i.disabled = !canEdit; });
    $$('#facPickList input').forEach((i) => { const g = i.dataset.group && T.filter((p) => (p.kind === 'card' ? 'Business cards' : p.group) === i.dataset.group && all.includes(p)); if (g) i.indeterminate = g.some((p) => off.has(p.id)) && g.some((p) => !off.has(p.id)); });
    $('#facPickCount').textContent = (all.length - [...off].filter((id) => all.some((p) => p.id === id)).length) + ' of ' + all.length + ' shown';
    $('#facPickHint').hidden = canEdit;
  }
  $('#facPickList').addEventListener('change', (e) => {
    if (!canEdit) return;
    const f = FACILITIES[facility], off = hiddenSet();
    const ids = e.target.dataset.group
      ? T.filter((p) => (p.facility === f.pieces || p.facility === 'both') && ((p.kind === 'card' ? 'Business cards' : p.group) === e.target.dataset.group)).map((p) => p.id)
      : [e.target.dataset.piece];
    // a Spanish handout follows its English one
    ids.slice().forEach((id) => { if (T.some((p) => p.id === id + '-es')) ids.push(id + '-es'); });
    ids.forEach((id) => { if (e.target.checked) off.delete(id); else off.add(id); });
    const s = A.getSettings(); s[facility + 'Hide'] = [...off].join(',');
    saveShared(s); applyFacility(); renderAll();
    if (!$('#tab-education').hidden) renderEducation();
  });

  facSel.addEventListener('change', () => {
    facility = facSel.value; write(FAC_KEY, facility);
    pieceFilter = 'all'; write(FILTER_KEY, pieceFilter);
    applyFacility(); renderAll(); renderCard();
  });
  filterSel.addEventListener('change', () => {
    pieceFilter = filterSel.value; write(FILTER_KEY, pieceFilter);
    syncUrl(); renderAll();
  });
  applyFacility();

  function renderAll() {
    const loc = active();
    const host = $('#pieces');
    const bundle = bundleOf(pieceFilter);
    const shown = bundle ? bundle.items.map((it) => T.find((p) => p.id === it.id)).filter((p) => p && !offFor(p)) : T.filter((p) => p.kind !== 'card' && p.kind !== 'web' && p.group !== 'Events' && p.group !== 'Patient education' && (p.facility === baseFac() || p.facility === 'both') && !offFor(p) && (pieceFilter === 'all' || p.id === pieceFilter || 'group:' + p.group === pieceFilter)).sort(byGroup);
    let lastGroup = null;
    const bundleHead = bundle ? (() => {
      const rows = bundle.items.map((it, i) => {
        const p = T.find((x) => x.id === it.id); if (!p) return '';
        const n = p.kind === 'file' ? 0 : p.pages.reduce((t, pg) => t + A.countPlaceholders(A.fill(pg.html, loc)), 0);
        return `<li><span class="bundle-num">${i + 1}</span><div class="bundle-what"><b>${A.esc(p.title)}</b><span class="muted">${A.esc(it.role)} · ${A.esc(p.size)}</span></div>
          <span class="badge ${n ? 'badge-warn' : 'badge-ok'}">${n ? n + ' placeholder' + (n > 1 ? 's' : '') + ' left' : 'Ready'}</span>
          <a class="btn primary" href="print.html?piece=${p.id}" target="_blank" rel="noopener">Print / PDF</a></li>`;
      }).join('');
      return `<section class="bundle-card"><h2 class="group-head">${A.esc(bundle.title)}</h2><p class="muted">${A.esc(bundle.note)}</p>
        <ol class="bundle-list">${rows}</ol>
        <p class="muted bundle-foot">Everything below is filled in for <b>${A.esc((loc && loc.locationName) || 'the selected location')}</b>. The folder prints on 18 × 12 stock; the form and slick sheet print on letter. Print each one separately (use Print-shop PDF for the printer).</p></section>`;
    })() : '';
    host.innerHTML = bundleHead + shown.map((p) => {
      if (p.kind === 'file') {
        const head = !bundle && p.group !== lastGroup ? `<h2 class="group-head">${A.esc(p.group)}</h2>` : ''; lastGroup = p.group;
        return head + `<article class="piece" data-id="${p.id}">
        <header class="piece-head">
          <div><h3>${A.esc(p.title)}</h3><p class="muted">${A.esc(p.size)}</p></div>
          <div class="piece-actions">
            <span class="badge badge-ok">Print-ready file</span>
            <a class="btn primary" href="${p.pdf}" download>Download PDF</a>
          </div>
        </header>
        <figure class="page file-preview"><a href="${p.pdf}" target="_blank" rel="noopener"><img src="${p.preview}" alt="Preview of ${A.esc(p.title)}" loading="lazy"></a>
        <figcaption>Finished design supplied as a PDF. Send it to the printer as-is.</figcaption></figure>
      </article>`;
      }
      const pages = p.pages.map((pg) => ({ ...pg, filled: A.fill(pg.html, loc) }));
      const n = pages.reduce((s, pg) => s + A.countPlaceholders(pg.filled), 0);
      const heading = !bundle && p.group !== lastGroup ? `<h2 class="group-head">${A.esc(p.group)}</h2>` : ''; lastGroup = p.group;
      return heading + `<article class="piece" data-id="${p.id}">
        <header class="piece-head">
          <div><h3>${A.esc(p.title)}</h3><p class="muted">${A.esc(p.size)}</p></div>
          <div class="piece-actions">
            <span class="badge ${n ? 'badge-warn' : 'badge-ok'}">${n ? n + ' placeholder' + (n > 1 ? 's' : '') + ' left' : 'Ready to print'}</span>
            <a class="btn primary" href="print.html?piece=${p.id}" target="_blank" rel="noopener">Print / PDF</a>
          </div>
        </header>
        <div class="pages">${pages.map((pg) => `
          <figure class="page"><div class="page-frame" data-w="${pg.w}" data-h="${pg.h}"><div class="sheet" style="width:${pg.w}px;height:${pg.h}px">${pg.filled}</div></div>
          <figcaption>${A.esc(pg.label)}</figcaption></figure>`).join('')}
        </div>
      </article>`;
    }).join('');
    layoutAll();
  }

  function layoutAll() {
    $$('.page-frame').forEach((f) => {
      const w = +f.dataset.w, h = +f.dataset.h, cw = f.clientWidth;
      if (!cw) return;
      const s = cw / w;
      f.style.height = Math.round(h * s) + 'px';
      f.firstElementChild.style.transform = `scale(${s})`;
    });
  }
  new ResizeObserver(() => layoutAll()).observe(document.body);


  /* ---------- patient education ---------- */
  // two-page handouts for every test and procedure, browsed by topic or search; each prints on its own
  const ED_ORDER = ['Vascular tests', 'Heart tests', 'Artery treatments', 'Vein treatments', 'Joint and pain treatments', 'Hemorrhoid treatment'];
  // search looks at the title, topic and the words on the handout's front page
  const edCache = new Map();
  const edText = (p) => { if (!edCache.has(p.id)) edCache.set(p.id, (p.title + ' ' + p.topic + ' ' + p.pages[0].html.replace(/<[^>]+>/g, ' ')).toLowerCase()); return edCache.get(p.id); };
  let edTopic = 'all', edQuery = '', edLang = read('ajpvc.edLang.v1') || 'en';
  function renderEducation() {
    const every = T.filter((p) => p.group === 'Patient education' && !offFor(p));
    const langOf = (p) => p.lang || 'en';
    $('#edLang').innerHTML = [['en', 'English'], ['es', 'Español'], ['both', 'Both']].map(([k, n]) =>
      `<button type="button" class="chip${k === edLang ? ' is-on' : ''}" data-lang="${k}" aria-pressed="${k === edLang}">${n} <span>${k === 'both' ? every.length : every.filter((p) => langOf(p) === k).length}</span></button>`).join('');
    const all = every.filter((p) => edLang === 'both' || langOf(p) === edLang);
    const topics = ED_ORDER.filter((t) => all.some((p) => p.topic === t));
    $('#edTopics').innerHTML = [['all', 'All topics']].concat(topics.map((t) => [t, t])).map(([k, n]) => {
      const c = k === 'all' ? all.length : all.filter((p) => p.topic === k).length;
      return `<button type="button" class="chip${k === edTopic ? ' is-on' : ''}" data-topic="${A.esc(k)}" aria-pressed="${k === edTopic}">${A.esc(n)} <span>${c}</span></button>`;
    }).join('');
    const q = edQuery.toLowerCase();
    const shown = all.filter((p) => (edTopic === 'all' || p.topic === edTopic) && (!q || edText(p).includes(q)))
      .sort((a, b) => ED_ORDER.indexOf(a.topic) - ED_ORDER.indexOf(b.topic));
    const card = (p) => {
      const pg = p.pages[0];
      return `<article class="ed-card" data-id="${p.id}">
        <a class="ed-thumb" href="print.html?piece=${p.id}" target="_blank" rel="noopener" aria-label="Open ${A.esc(p.title)} to print">
          <div class="page-frame" data-w="${pg.w}" data-h="${pg.h}"><div class="sheet" style="width:${pg.w}px;height:${pg.h}px">${A.fill(pg.html, active())}</div></div></a>
        <div class="ed-meta"><h3>${A.esc(p.title.replace(/^(Patient education|Educación para pacientes): /, ''))}${langOf(p) === 'es' ? ' <span class="lang-tag" lang="es">Español</span>' : ''}</h3><p class="muted">${A.esc(p.size)}</p>
        <a class="btn primary" href="print.html?piece=${p.id}" target="_blank" rel="noopener">Print / PDF</a></div>
      </article>`;
    };
    $('#edPieces').innerHTML = shown.length
      ? ED_ORDER.filter((t) => shown.some((p) => p.topic === t)).map((t) => `<h2 class="group-head ed-head">${A.esc(t)}</h2><div class="ed-grid">${shown.filter((p) => p.topic === t).map(card).join('')}</div>`).join('')
      : `<p class="muted">No handouts match “${A.esc(edQuery)}”.</p>`;
    $('#edCount').textContent = shown.length + ' of ' + all.length + ' handouts';
    layoutAll();
  }
  $('#edTopics').addEventListener('click', (e) => { const b = e.target.closest('[data-topic]'); if (b) { edTopic = b.dataset.topic; renderEducation(); } });
  $('#edSearch').addEventListener('input', (e) => { edQuery = e.target.value.trim(); renderEducation(); });
  $('#edLang').addEventListener('click', (e) => { const b = e.target.closest('[data-lang]'); if (b) { edLang = b.dataset.lang; write('ajpvc.edLang.v1', edLang); renderEducation(); } });

  /* ---------- events ---------- */
  // a shared list of events (same passcode as locations); event flyers fill from the selected event
  const EV_API = '/api/events', EV_KEY = 'ajpvc.events.v1', EV_ACTIVE = 'ajpvc.activeEvent.v1';
  let events = [], evShared = false, evLoaded = false;
  let activeEv = read(EV_ACTIVE);
  const evPending = new Map();
  const evUid = () => 'ev-' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  const evBlank = () => ({ id: evUid(), eventName: 'New event', date: '', time: '', place: '', address: '', note: '' });
  const curEv = () => events.find((e) => e.id === activeEv);
  const evStatus = (m, warn) => { const el = $('#evSaveState'); el.textContent = m; el.classList.toggle('warn', !!warn); };
  const evCanEdit = () => !evShared || canEdit;
  async function evApi(method, body, query = '') {
    const res = await fetch(EV_API + query, { method, headers: { 'Content-Type': 'application/json', 'x-edit-passcode': passcode }, body: body ? JSON.stringify(body) : undefined });
    if (res.status === 204) return null;
    const data = await res.json().catch(() => ({}));
    if (!res.ok) { const e = new Error(data.error || 'Request failed (' + res.status + ')'); e.status = res.status; throw e; }
    return data;
  }
  function evCache() { write(EV_KEY, JSON.stringify(events)); }
  async function loadEvents() {
    try { events = (await evApi('GET')).map((e) => ({ ...evBlank(), ...e })); evShared = true; }
    catch (e) { evShared = false; try { events = JSON.parse(read(EV_KEY)) || []; } catch (x) { events = []; } }
    evLoaded = true;
    if (!curEv()) activeEv = events[0] ? events[0].id : '';
    evCache();
  }
  function evSave(ev) {
    evCache();
    if (!evShared) { evStatus('Saved in this browser only.'); return; }
    clearTimeout(evPending.get(ev.id)); evStatus('Saving…');
    evPending.set(ev.id, setTimeout(async () => {
      evPending.delete(ev.id);
      try { await evApi('PUT', ev); if (!evPending.size) evStatus('Saved to the shared list. Everyone sees this.'); }
      catch (err) { evStatus(err.status === 401 ? 'Unlock editing on the Location materials tab first.' : 'Not saved: ' + err.message, true); }
    }, 700));
  }
  function evPicker() {
    const sel = $('#evSelect');
    sel.innerHTML = events.length ? events.map((e) => `<option value="${e.id}">${A.esc(e.eventName || 'Untitled')}${e.date ? ' · ' + A.esc(e.date) : ''}</option>`).join('') : '<option value="">No events yet</option>';
    sel.value = activeEv || '';
  }
  function evForm() {
    const ev = curEv() || {}, f = $('#evForm');
    ['eventName', 'date', 'time', 'place', 'address', 'note'].forEach((k) => { if (document.activeElement !== f.elements[k]) f.elements[k].value = ev[k] || ''; });
    const on = evCanEdit();
    $('#evFields').disabled = !on || !curEv(); $('#newEv').disabled = !on;
    $('#evLockNote').textContent = on ? (evShared ? 'Editing the shared event list.' : 'Shared list unavailable here, so events are saved in this browser only.') : 'View only. To add or change events, unlock editing on the Location materials tab.';
  }
  function evGallery() {
    const ev = curEv(), extra = A.eventValues(ev), loc = active();
    const shown = T.filter((p) => p.group === 'Events' && !offFor(p) && (p.facility === baseFac() || p.facility === 'both'));
    $('#evPieces').innerHTML = shown.map((p) => {
      const pages = p.pages.map((pg) => ({ ...pg, filled: A.fill(pg.html, loc, p.event ? extra : null) }));
      const n = pages.reduce((t, pg) => t + A.countPlaceholders(pg.filled), 0);
      const href = 'print.html?piece=' + p.id + (p.event && ev ? '&event=' + encodeURIComponent(ev.id) : '');
      return `<article class="piece" data-id="${p.id}">
        <header class="piece-head">
          <div><h3>${A.esc(p.title)}</h3><p class="muted">${A.esc(p.size)}${p.event ? ' · <b>Fills from the event</b>' : ''}</p></div>
          <div class="piece-actions">
            <span class="badge ${n ? 'badge-warn' : 'badge-ok'}">${n ? n + ' placeholder' + (n > 1 ? 's' : '') + ' left' : 'Ready to print'}</span>
            <a class="btn primary" href="${href}" target="_blank" rel="noopener">Print / PDF</a>
          </div>
        </header>
        <div class="pages">${pages.map((pg) => `
          <figure class="page"><div class="page-frame" data-w="${pg.w}" data-h="${pg.h}"><div class="sheet" style="width:${pg.w}px;height:${pg.h}px">${pg.filled}</div></div>
          <figcaption>${A.esc(pg.label)}</figcaption></figure>`).join('')}
        </div>
      </article>`;
    }).join('');
    layoutAll();
  }
  async function renderEvents() {
    if (!evLoaded) { evStatus('Loading events…'); await loadEvents(); evStatus(evShared ? '' : 'Shared list unavailable here, so events are saved in this browser only.'); }
    if (activeEv) write(EV_ACTIVE, activeEv);
    evPicker(); evForm(); evGallery();
  }
  $('#evForm').addEventListener('input', (e) => {
    const ev = curEv(); const k = e.target.name;
    if (!ev || !evCanEdit() || !k || !(k in ev)) return;
    ev[k] = e.target.value; evSave(ev);
    if (k === 'eventName' || k === 'date') evPicker();
    evGallery();
  });
  $('#evSelect').addEventListener('change', (e) => { activeEv = e.target.value; write(EV_ACTIVE, activeEv); evForm(); evGallery(); });
  $('#newEv').addEventListener('click', () => {
    if (!evCanEdit()) return;
    const ev = evBlank(); events.push(ev); activeEv = ev.id; write(EV_ACTIVE, activeEv);
    evSave(ev); evPicker(); evForm(); evGallery(); $('#evForm').elements.eventName.select();
  });
  $('#deleteEv').addEventListener('click', async () => {
    const ev = curEv(); if (!ev || !evCanEdit() || !confirm(`Delete "${ev.eventName}"${evShared ? ' for everyone' : ''}?`)) return;
    try {
      if (evShared) { clearTimeout(evPending.get(ev.id)); evPending.delete(ev.id); await evApi('DELETE', null, '?id=' + encodeURIComponent(ev.id)); }
      events = events.filter((x) => x.id !== ev.id); activeEv = events[0] ? events[0].id : ''; write(EV_ACTIVE, activeEv);
      evCache(); evPicker(); evForm(); evGallery(); evStatus('Event deleted.');
    } catch (err) { evStatus(err.status === 401 ? 'Unlock editing on the Location materials tab first.' : err.message, true); }
  });

  /* ---------- business cards ---------- */
  // one person's card, saved in this browser; the print page reads the same key
  const CARD_KEY = 'ajpvc.card.v1';
  const MAIN_OFFICE = { id: 'main', locationName: 'Bakersfield (Main)', street: '5020 Commerce Drive', city: 'Bakersfield', state: 'CA', zip: '93309' };
  let card = {};
  try { card = JSON.parse(localStorage.getItem(CARD_KEY)) || {}; } catch (e) {}
  const cardPiece = () => T.find((p) => p.id === 'card-' + baseFac());
  const offices = () => [MAIN_OFFICE, ...locations.filter((l) => l.street)];
  function saveCard() {
    const o = offices().find((x) => x.id === card.officeId) || MAIN_OFFICE;
    card.office = { locationName: o.locationName, street: o.street, city: o.city, state: o.state, zip: o.zip, phone: o.phone, email: o.email, website: o.website };
    write(CARD_KEY, JSON.stringify(card));
  }
  function renderCard() {
    const f = $('#cardForm'), sel = $('#cardOffice');
    sel.innerHTML = offices().map((o) => `<option value="${A.esc(o.id)}">${A.esc(o.locationName || 'Untitled')} · ${A.esc([o.street, o.city].filter(Boolean).join(', '))}</option>`).join('');
    if (!offices().some((o) => o.id === card.officeId)) card.officeId = 'main';
    sel.value = card.officeId;
    ['name', 'title', 'direct', 'cell', 'email'].forEach((k) => { if (document.activeElement !== f.elements[k]) f.elements[k].value = card[k] || ''; });
    $('#cardPhotoClear').hidden = !card.photo;
    saveCard();
    const p = cardPiece(); if (!p) return;
    $('#cardTitle').textContent = p.title;
    $('#cardPrint').href = 'print.html?piece=' + p.id;
    const extra = A.cardValues(card);
    $('#cardPreview').innerHTML = '<div class="card-pages">' + p.pages.map((pg) =>
      `<figure class="page"><div class="page-frame" data-w="${pg.w}" data-h="${pg.h}"><div class="sheet" style="width:${pg.w}px;height:${pg.h}px">${A.fill(pg.html, card.office, extra)}</div></div><figcaption>${A.esc(pg.label)}</figcaption></figure>`).join('') + '</div>';
    layoutAll();
  }
  // shrink a chosen photo to a small square JPEG so it fits in browser storage and prints sharply at card size
  function loadPhoto(file) {
    return new Promise((resolve, reject) => {
      const img = new Image(), url = URL.createObjectURL(file);
      img.onload = () => {
        const side = Math.min(img.naturalWidth, img.naturalHeight), out = 360;
        const c = document.createElement('canvas'); c.width = c.height = out;
        // crop to a centred square, biased toward the top where the face usually is
        const sx = (img.naturalWidth - side) / 2, sy = Math.max(0, (img.naturalHeight - side) * 0.2);
        c.getContext('2d').drawImage(img, sx, sy, side, side, 0, 0, out, out);
        URL.revokeObjectURL(url); resolve(c.toDataURL('image/jpeg', 0.86));
      };
      img.onerror = () => { URL.revokeObjectURL(url); reject(new Error('unreadable')); };
      img.src = url;
    });
  }
  $('#cardForm').addEventListener('input', (e) => {
    const k = e.target.name; if (!k || k === 'photo') return;
    if (k === 'office') card.officeId = e.target.value; else card[k] = e.target.value;
    renderCard();
  });
  $('#cardPhoto').addEventListener('change', async (e) => {
    const file = e.target.files && e.target.files[0]; if (!file) return;
    try { card.photo = await loadPhoto(file); } catch (x) { alert('That image could not be read. Try a JPEG or PNG file.'); }
    e.target.value = '';
    renderCard();
  });
  $('#cardPhotoClear').addEventListener('click', () => { delete card.photo; renderCard(); });
  $('#cardOrder').addEventListener('click', () => {
    document.querySelector('.tab[data-tab="order"]').click();
    const q = document.querySelector('#qtyGrid input[name="qty_business_cards"]');
    if (q) { if (!+q.value) q.value = 1; q.focus(); }
  });
  function cardDetails() {
    const o = card.office || {};
    return [`Card style: ${cardPiece() ? cardPiece().title : ''}`, `Name: ${card.name || ''}`, `Title: ${card.title || ''}`, `Direct: ${card.direct || ''}`,
      `Cell: ${card.cell || ''}`, `Email: ${card.email || ''}`, `Office: ${[o.street, [o.city, o.state].filter(Boolean).join(', '), o.zip].filter(Boolean).join(' ')}`,
      `Photo: ${card.photo ? 'attached (card_photo)' : 'none'}`].join('\n');
  }

  /* ---------- landing pages ---------- */
  // a finished, self-contained web page for one location: the same design as the canvas, filled in
  function landingHtml(loc) {
    const p = T.find((x) => x.id === 'landing'); if (!p) return { html: '', left: 0 };
    let body = A.fill(p.pages[0].html, loc);
    const left = A.countPlaceholders(body);
    body = body.replace(/<mark class="ph">([\s\S]*?)<\/mark>/g, '$1')      // plain text in the exported code
      .replace(/(src=")assets\//g, '$1' + location.origin + '/assets/');    // images load from this site
    const v = A.values(loc), city = v.CITY || 'your area';
    const title = `Joint pain treatment in ${city} | Advanced Joint Pain & Vascular Center`;
    const desc = `Minimally invasive, image-guided care for knee, hip, shoulder, hand and heel pain at ${v.LOCATION_NAME || 'Advanced Joint Pain & Vascular Center'}${v.FULL_ADDRESS ? ', ' + v.FULL_ADDRESS : ''}. Call ${v.PHONE}.`;
    const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${A.esc(title)}</title>
<meta name="description" content="${A.esc(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@600;700;800&family=Public+Sans:wght@400;600&display=swap">
<style>
body { margin: 0; }
a { color: #16306E; } a:hover { color: #C8231E; }
img { max-width: 100%; }
@media (max-width: 640px) { h1 { font-size: 36px !important; } h2 { font-size: 28px !important; } section > div { padding-top: 48px !important; padding-bottom: 48px !important; } }
</style>
</head>
<body>
<!-- Location landing page: ${A.esc(v.LOCATION_NAME || 'Untitled location')}. Generated by the AJPVC print app. -->
${body}
</body>
</html>
`;
    return { html, left };
  }
  function fileSlug(loc) { return 'ajpvc-' + ((A.values(loc).CITY || A.values(loc).LOCATION_NAME || 'location').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')) + '.html'; }
  let landingW = 1280;
  function renderLanding() {
    const sel = $('#landingLocation');
    const keep = sel.value || activeId;
    sel.innerHTML = locations.map((l) => `<option value="${l.id}">${A.esc(l.locationName || 'Untitled')}</option>`).join('');
    sel.value = locations.some((l) => l.id === keep) ? keep : (locations[0] || {}).id || '';
    const loc = locations.find((l) => l.id === sel.value) || {};
    const { html, left } = landingHtml(loc);
    $('#landingCode').value = html;
    const w = $('#landingWarn');
    w.hidden = !left;
    w.textContent = left ? `${left} detail${left > 1 ? 's are' : ' is'} still missing for this location (for example the featured provider, address or hours). Fill them in on the Location materials tab; the code shows the bracketed placeholder until then.` : '';
    const f = $('#landingFrame');
    f.srcdoc = html.replace(/<form /, '<form onsubmit="return false" ');
    f.style.width = landingW + 'px';
    f.onload = () => { try { f.style.height = f.contentDocument.documentElement.scrollHeight + 'px'; } catch (e) {} layoutLanding(); };
  }
  function layoutLanding() {
    const box = $('.landing-frame'), f = $('#landingFrame'); if (!box.clientWidth) return;
    const sc = Math.min(1, box.clientWidth / landingW);
    f.style.transform = `scale(${sc})`;
    box.style.height = Math.round((parseFloat(f.style.height) || 2000) * sc) + 'px';
  }
  new ResizeObserver(() => layoutLanding()).observe($('.landing-frame'));
  $('#landingLocation').addEventListener('change', renderLanding);
  /* ---------- specialty mini sites (second view of the Landing pages tab) ---------- */
  (function () {
    const grid = $('#miniGrid'), M = window.AJPVC_MINISITES || [];
    if (!grid) return;
    grid.innerHTML = M.map((m) => `
      <article class="mini-card">
        <a class="thumb" href="${A.esc(m.preview)}" target="_blank" rel="noopener" aria-label="Open the ${A.esc(m.name)} preview"><img src="${A.esc(m.thumb)}" alt="" loading="lazy"></a>
        <div class="mini-body">
          <span class="tag${m.hub ? ' hub' : ''}">${A.esc(m.code)}</span>
          <h3>${A.esc(m.name)}</h3>
          <p>${m.hub ? 'The network hub. Links to every center.' : 'Covers ' + A.esc(m.covers.slice(0, 3).join(', ').toLowerCase()) + ' and more.'}</p>
          <div class="mini-actions">
            <a class="btn primary small" href="${A.esc(m.preview)}" target="_blank" rel="noopener">Preview</a>
            <a class="btn ghost small" href="${A.esc(m.zip)}" download>Download .zip</a>
          </div>
        </div>
      </article>`).join('');
    $$('.lp-switch button').forEach((b) => b.addEventListener('click', () => {
      $$('.lp-switch button').forEach((x) => x.classList.toggle('is-on', x === b));
      $('#lpLocations').hidden = b.dataset.lp !== 'loc';
      $('#lpMini').hidden = b.dataset.lp !== 'mini';
      if (b.dataset.lp === 'loc') layoutLanding();
    }));
  })();

  $$('.landing-preview .seg button').forEach((b) => b.addEventListener('click', () => {
    $$('.landing-preview .seg button').forEach((x) => x.classList.toggle('is-on', x === b));
    landingW = +b.dataset.w; renderLanding();
  }));
  $('#landingCopy').addEventListener('click', async () => {
    const t = $('#landingCode'), b = $('#landingCopy');
    try { await navigator.clipboard.writeText(t.value); } catch (e) { t.select(); document.execCommand('copy'); }
    b.textContent = 'Copied'; setTimeout(() => { b.textContent = 'Copy code'; }, 1600);
  });
  $('#landingDownload').addEventListener('click', () => {
    const loc = locations.find((l) => l.id === $('#landingLocation').value) || {};
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([$('#landingCode').value], { type: 'text/html' }));
    a.download = fileSlug(loc); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  });

  /* ---------- orders ---------- */
  // what each orderable item is, shown under its preview on the order form
  const ORDER_DESC = {
    'trifold': 'Patient brochure on joint pain and vascular care, with this location’s address, hours and map.',
    'patient-folder': 'Pocket folder for new-patient paperwork and handouts.',
    'provider-folder': 'Pocket folder for referring-provider packets.',
    'flyer': 'Grand opening flyer with this location’s open house and community talk details.',
    'provider-flyer': 'Introduces this location’s featured provider and services. Two flyers per letter sheet.',
    'postcard': 'Direct-mail postcard announcing this location.',
    'art-18x24': 'Five watercolor joint prints (knee, hip, shoulder, hand, heel) for the waiting room.',
    'art-24x36': 'The same five watercolor joint prints at the larger 24 × 36 size.',
    'mousepad': 'Branded mousepad for front desks and referring offices.',
    'card': 'Personal business cards. Set the name, title, phone and photo on the Business cards tab first.',
    'newsletter-2026-11': 'Patient newsletter: new satellite locations, a joint-pain spotlight and more.',
    'provider-newsletter-2026-11': 'Newsletter for referring providers: locations, referral tips, GAE and TAME.',
    'vasc-guide': 'Patient guide to artery and vein conditions and how they are treated.',
    'joint-guide': 'Patient guide to joint and tendon pain and the treatment options.',
    'joint-guide-es': 'Spanish edition of the joint and tendon pain patient guide.',
    'vasc-guide-es': 'Spanish edition of the arteries and veins patient guide.',
    'provider-sheets': 'Six one-page clinical summaries for referring providers, one per service line.',
    'refer-card': 'Pocket card for providers: when to refer, red flags and how to refer.',
    'provider-guide': 'Booklet for referring providers covering our services and the referral process.',
    'flip-joint': 'Exam-room tent flip chart: pictures face the patient, talking points face the provider.',
    'flip-vasc': 'Exam-room tent flip chart for artery and vein conditions.',
    'pi-referral-form': 'Two-sided referral form for personal injury law firms.',
    'sheet-gae-pfe': 'Two-sided sheet on genicular artery embolization (knee OA) and plantar fascia embolization, supplied as a print-ready PDF.',
    'poster-hvlc-joint-pain': 'Joint pain wall poster, supplied as a print-ready PDF.',
    'general-folder': 'Pocket folder for any audience: who we are, how it works, how to reach us, with the medical director.',
    'slick-personal-injury': 'One-page referral sheet for personal injury attorneys and case managers.',
    'slick-workers-comp': 'One-page referral sheet for workers’ compensation adjusters and employers.',
    'slick-corrections': 'One-page referral sheet for correctional health teams.',
    'referral-form': 'Two-sided physician order form for referrals.'
  };
  const pieceFor = (key) => T.find((p) => p.id === (key === 'card' ? 'card-' + baseFac() : key));
  // turn the plain quantity list into cards with a preview, a description and the quantity box
  function buildOrderCatalog() {
    const grid = $('#qtyGrid'); if (grid.dataset.built) return;
    const groups = {};
    $$('#qtyGrid label[data-piece]').forEach((l) => {
      const key = l.dataset.piece, input = l.querySelector('input'), p = pieceFor(key) || {};
      const raw = l.textContent.trim(), m = raw.match(/^(.*?)\s*\(([^)]*)\)\s*$/);
      const title = m ? m[1] : raw, unit = m ? m[2] : '';
      l.className = 'qty-item'; l.textContent = '';
      l.innerHTML = `<div class="qty-thumb"></div><div class="qty-body"><span class="qty-title">${A.esc(title)}</span>` +
        `<span class="qty-desc">${A.esc(ORDER_DESC[key] || '')}</span><span class="qty-meta">${A.esc(p.size || '')}</span>` +
        `<span class="qty-field"><span>Quantity${unit ? ' <small>(' + A.esc(unit) + ')</small>' : ''}</span></span></div>`;
      l.querySelector('.qty-field').appendChild(input);
      const g = key === 'card' ? 'Business cards' : (p.group || 'Other');
      (groups[g] = groups[g] || []).push(l);
    });
    grid.textContent = '';
    Object.keys(groups).sort((a, b) => gIdx(a) - gIdx(b)).forEach((g) => {
      const sec = document.createElement('section'); sec.className = 'qty-group';
      sec.innerHTML = `<h3>${A.esc(g)}</h3><div class="qty-list"></div>`;
      groups[g].forEach((l) => sec.querySelector('.qty-list').appendChild(l));
      grid.appendChild(sec);
    });
    grid.dataset.built = '1';
  }
  // previews use the location picked on the order form (business cards use the card details)
  function renderOrderThumbs() {
    buildOrderCatalog();
    const loc = locations.find((l) => l.id === $('#orderLocation').value) || active() || {};
    $$('#qtyGrid .qty-item').forEach((l) => {
      const box = l.querySelector('.qty-thumb');
      if (l.hidden) { box.innerHTML = ''; return; }
      const p = pieceFor(l.dataset.piece);
      if (!p) { box.innerHTML = ''; return; }
      if (p.kind === 'file') { box.innerHTML = `<img src="${p.preview}" alt="" loading="lazy">`; return; }
      const pg = p.pages[0], isCard = p.kind === 'card';
      const html = isCard ? A.fill(pg.html, card.office, A.cardValues(card)) : A.fill(pg.html, loc);
      box.innerHTML = `<div class="qty-frame" data-w="${pg.w}" data-h="${pg.h}"><div class="sheet" style="width:${pg.w}px;height:${pg.h}px">${html}</div></div>`;
    });
    layoutThumbs();
  }
  function layoutThumbs() {
    $$('#qtyGrid .qty-frame').forEach((f) => {
      const box = f.parentElement, bw = box.clientWidth, bh = box.clientHeight; if (!bw) return;
      const w = +f.dataset.w, h = +f.dataset.h, sc = Math.min(bw / w, bh / h);
      f.style.width = Math.round(w * sc) + 'px'; f.style.height = Math.round(h * sc) + 'px';
      f.firstElementChild.style.transform = `scale(${sc})`;
    });
  }
  new ResizeObserver(() => layoutThumbs()).observe($('#qtyGrid'));
  $('#orderLocation').addEventListener('change', renderOrderThumbs);
  // show each group heading only when it has items for this facility
  function syncOrderGroups() {
    $$('#qtyGrid .qty-group').forEach((g) => { g.hidden = !$$('.qty-item', g).some((l) => !l.hidden); });
  }

  function fillOrderLocations() {
    const sel = $('#orderLocation');
    sel.innerHTML = locations.map((l) => `<option value="${l.id}">${A.esc(l.locationName || 'Untitled')}</option>`).join('');
    sel.value = activeId;
    renderOrderThumbs(); syncOrderGroups();
  }

  $('#orderForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const f = e.target, err = $('#orderError');
    const qty = $$('#qtyGrid input').reduce((s, i) => s + (+i.value || 0), 0);
    if (!qty) { err.textContent = 'Add a quantity for at least one item.'; err.hidden = false; return; }
    const MIN_QTY = 50;
    const low = $$('#qtyGrid label[data-piece]').filter((l) => { const n = +l.querySelector('input').value || 0; return n > 0 && n < MIN_QTY; });
    if (low.length) {
      err.textContent = `The minimum is ${MIN_QTY} of any piece. Raise or clear: ` + low.map((l) => (l.querySelector('.qty-title') || l).textContent.trim()).join(', ') + '.';
      err.hidden = false; low[0].scrollIntoView({ block: 'center' }); return;
    }
    const loc = locations.find((l) => l.id === f.elements.location.value) || {};
    const v = A.values(loc);
    $('#orderLocationDetails').value = [
      `Location: ${v.LOCATION_NAME}`, `Address: ${v.FULL_ADDRESS}`, `Hours: ${v.HOURS}`,
      `Open house: ${v.OPEN_HOUSE_DATE} ${v.OPEN_HOUSE_TIME}`.trim(), `Community talk: ${v.TALK_DATE} at ${v.TALK_VENUE}`
    ].join('\n');
    const cq = f.elements.qty_business_cards;
    $('#orderCardDetails').value = cq && +cq.value ? cardDetails() : '';
    const data = new FormData(f);
    data.set('location', v.LOCATION_NAME || 'Untitled');
    const withPhoto = !!(cq && +cq.value && card.photo);
    if (withPhoto) data.set('card_photo', await (await fetch(card.photo)).blob(), (card.name || 'card').replace(/[^A-Za-z0-9]+/g, '-') + '-photo.jpg');
    else data.delete('card_photo');
    try {
      const res = withPhoto
        ? await fetch('/', { method: 'POST', body: data })
        : await fetch('/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams(data).toString() });
      if (!res.ok) throw new Error(String(res.status));
      // then ask the site to build a PDF of each ordered piece and email them to the marketing team
      const items = $$('#qtyGrid label[data-piece]').map((l) => {
        const i = l.querySelector('input'), p = pieceFor(l.dataset.piece);
        return { piece: p ? p.id : l.dataset.piece, qty: +i.value || 0, label: p ? p.title : l.dataset.piece };
      }).filter((x) => x.qty > 0);
      const fd = Object.fromEntries(new FormData(f));
      ['card_photo'].forEach((k) => delete fd[k]);
      fetch('/.netlify/functions/order-pdfs-background', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...fd, location: loc, items, card: items.some((x) => x.piece.startsWith('card-')) ? card : null })
      }).catch(() => {});
      err.hidden = true; f.hidden = true; $('#orderDone').hidden = false; f.reset();
    } catch (x) {
      const code = /^\d+$/.test(x.message) ? x.message : '';
      err.textContent = code === '404'
        ? 'The order could not be sent (error 404): Netlify is not accepting this form yet. In Netlify, turn on Forms → Form detection, then redeploy the site.'
        : `The order could not be sent${code ? ' (error ' + code + ')' : ''}. Check your connection and try again. Orders only work on the live Netlify site.`;
      err.hidden = false;
    }
  });
  $('#orderAgain').addEventListener('click', () => { $('#orderForm').hidden = false; $('#orderDone').hidden = true; fillOrderLocations(); });

  /* ---------- external order view ---------- */
  // /order (or ?view=order) is the link to share outside the team: only the catalog and the order form,
  // with no location editing, business cards, landing pages or order manager.
  const EXT = new URLSearchParams(location.search).get('view') === 'order' || /\/order\/?$/.test(location.pathname);
  function applyExt() {
    document.body.classList.add('ext');
    document.title = 'Order printed materials';
    const card = $('#qtyGrid label[data-piece="card"]'); if (card) card.remove();      // cards need the Business cards tab
    const note = $('#tab-order .order-wrap > .muted'); if (note) note.textContent = 'Choose the location, pick the pieces you need (minimum 50 of any piece) and submit. The marketing team prints and ships your order.';
    $('.tab[data-tab="order"]').click();
  }

  /* ---------- start ---------- */
  async function start() {
    const browserLocs = A.loadLocations();
    const list = await loadShared();
    if (list) {
      locations = list;
      const ids = new Set(list.map((l) => l.id));
      localOnly = browserLocs.filter((l) => !ids.has(l.id) && (l.street || l.city || l.hours || l.map));
    } else {
      locations = browserLocs.length ? browserLocs.map((l) => ({ ...blank(), ...l })) : [blank()];
    }
    if (!active()) activeId = locations[0] ? locations[0].id : '';
    A.setActiveId(activeId);
    if (shared && passcode) {
      try { await api('POST', null, '?check=1'); setEditable(true); }
      catch (e) { lock(); }
    } else setEditable(!shared);
    cacheLocally();
    refreshPicker(); loadForm(); renderAll();
    status(shared ? (locations.length ? 'Showing the shared location list.' : 'No shared locations yet. Unlock editing to add one.') : 'Saved in this browser only.');
    if (EXT) applyExt();
    if (document.fonts) document.fonts.ready.then(layoutAll);
  }
  start();
})();
