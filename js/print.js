(function () {
  const A = window.AJPVC;
  const id = new URLSearchParams(location.search).get('piece');
  const piece = window.AJPVC_TEMPLATES.find((p) => p.id === id);
  if (!piece) { document.getElementById('printTitle').textContent = 'Unknown piece'; return; }

  // read the shared location list, falling back to this browser's copy
  fetch('/api/locations', { cache: 'no-store' })
    .then((r) => (r.ok ? r.json() : Promise.reject()))
    .catch(() => A.loadLocations())
    .then((locs) => evReady.then(() => A.settingsReady).then(() => locs))
    .then((locs) => draw((locs || []).find((l) => l.id === A.getActiveId()) || (locs || [])[0] || {}));

  // event flyers: the event comes from ?event=id, else the event last picked in the app
  let evExtra = null, evName = '';
  const evReady = !piece.event ? Promise.resolve() : fetch('/api/events', { cache: 'no-store' })
    .then((r) => (r.ok ? r.json() : Promise.reject()))
    .catch(() => { try { return JSON.parse(localStorage.getItem('ajpvc.events.v1')) || []; } catch (e) { return []; } })
    .then((list) => {
      let want = new URLSearchParams(location.search).get('event');
      if (!want) { try { want = localStorage.getItem('ajpvc.activeEvent.v1'); } catch (e) {} }
      const ev = (list || []).find((e) => e.id === want) || (list || [])[0] || {};
      evExtra = A.eventValues(ev); evName = ev.eventName || '';
    });

  let card = null;
  if (piece.kind === 'card') { try { card = JSON.parse(localStorage.getItem('ajpvc.card.v1')) || {}; } catch (e) { card = {}; } }

  function draw(loc) {
  if (card) loc = card.office || {};
  const extra = card ? A.cardValues(card) : evExtra;

  const [wIn, hIn] = piece.inches;
  document.title = card ? `${piece.title} · ${card.name || 'No name'}` : `${piece.title} · ${A.values(loc).LOCATION_NAME || 'AJPVC'}`;
  document.getElementById('printTitle').textContent = piece.title;
  document.getElementById('printMeta').textContent = ` · ${card ? (card.name || 'No name') : piece.event ? (evName || 'No event') : (A.values(loc).LOCATION_NAME || 'No location')} · ${piece.size}`;

  // print options: back sides turned 180° for two-sided printers that flip on the long edge,
  // and a 1/8 in bleed on every side for print shops
  const landscape = wIn > hIn, twoSided = piece.pages.length === 2 || piece.duplex;
  // letter-size pieces can print on A4 (scaled to fit, centered); on by default for Amerix
  const isLetter = (wIn === 8.5 && hIn === 11) || (wIn === 11 && hIn === 8.5);
  let facPick = ''; try { facPick = localStorage.getItem('ajpvc.facility.v1') || ''; } catch (e) {}
  const opts = { flip: !!(piece.duplex && landscape), bleed: false, marks: false, shop: false, booklet: !!piece.booklet, a4: isLetter && facPick === 'amerix' };
  const BLEED = 0.125;
  const optBox = document.getElementById('printOpts');
  optBox.innerHTML =
    (twoSided && landscape ? `<label class="opt"><input type="checkbox" id="optFlip" ${opts.flip ? 'checked' : ''}> Turn back side for two-sided printing</label>` : '') +
    (piece.booklet ? `<label class="opt" title="Two pages side by side on each 11 × 17 sheet, in the order that folds and staples into a booklet"><input type="checkbox" id="optBooklet" checked> Booklet: 2 pages per 11 × 17 sheet, two-sided (flip on short edge), fold and staple in the middle</label>` : '') +
    (isLetter ? `<label class="opt" title="Prints the letter-size design on A4 paper, scaled slightly to fit"><input type="checkbox" id="optA4" ${opts.a4 ? 'checked' : ''}> A4 paper</label>` : '') +
    `<label class="opt"><input type="checkbox" id="optBleed"> Add 1/8 in bleed (print shop)</label>` +
    `<label class="opt" title="Office printers cannot print to the paper edge. This prints the piece bigger than the paper size with trim marks, so you can cut it to a full-color edge."><input type="checkbox" id="optMarks"> Edge-to-edge on an office printer: bleed + trim marks on larger paper (11 × 17 for letter-size pieces)</label>`;
  if (piece.group === 'Waiting room art' || piece.kind === 'file') document.getElementById('printShopBtn').hidden = true;
  // ?shop=1 opens the page already in print-shop mode (used by the order function to build the emailed PDFs)
  if (new URLSearchParams(location.search).get('shop') === '1' && piece.group !== 'Waiting room art' && piece.kind !== 'file') opts.shop = true;
  let left = 0;
  function sheets() {
    left = 0;
    if (opts.booklet && !opts.shop) return spreads();
    const b = (opts.bleed || opts.marks || opts.shop) ? BLEED : 0, W = wIn + 2 * b, Hh = hIn + 2 * b;
    // trim marks: put the piece in the middle of a larger sheet (tabloid when it fits, else 3/4 in extra each side)
    let PW = W, PH = Hh;
    let ox0 = null;
    if (opts.shop) {
      // print-shop file: the page is the trim size plus bleed plus a 3/8 in slug that holds the crop marks
      PW = W + 0.75; PH = Hh + 0.75; ox0 = 0.375;
    } else if (opts.marks) {
      if (W <= 16 && Hh <= 10) { PW = 17; PH = 11; }
      else if (Hh <= 16 && W <= 10) { PW = 11; PH = 17; }
      else { PW = W + 1.5; PH = Hh + 1.5; }
    }
    // A4: the sheet is A4 and the piece is scaled down a little to fit inside it
    let k = 1;
    if (opts.a4 && !opts.shop && !opts.marks) {
      const a4w = landscape ? 297 / 25.4 : 210 / 25.4, a4h = landscape ? 210 / 25.4 : 297 / 25.4;
      k = Math.min(a4w / W, a4h / Hh); PW = a4w; PH = a4h; ox0 = null;
    }
    const ox = ox0 !== null ? ox0 : (PW - W * k) / 2, oy = ox0 !== null ? ox0 : (PH - Hh * k) / 2;
    document.getElementById('pageSize').textContent = `@page { size: ${PW}in ${PH}in; margin: 0; }`;
    const L = ox + b, R = ox + W - b, T = oy + b, B = oy + Hh - b, off = b + 0.0625, len = 0.25;
    const ln = (x, y, w, h) => `<div style="position:absolute;left:${x}in;top:${y}in;width:${w}in;height:${h}in;background:#000"></div>`;
    const px = 1 / 96;
    const markHtml = (opts.marks || opts.shop) ? [L, R].map((x) => [T, B].map((y) => {
      const sx = x === L ? -1 : 1, sy = y === T ? -1 : 1;
      return ln(sx < 0 ? x - off - len : x + off, y - px / 2, len, px) + ln(x - px / 2, sy < 0 ? y - off - len : y + off, px, len);
    }).join('')).join('') : '';
    document.getElementById('sheets').innerHTML = piece.pages.map((pg, i) => {
      const html = A.fill(pg.html, loc, extra); left += A.countPlaceholders(html);
      // each sheet is drawn at 96 px per inch, so it prints at true size
      const sc = (wIn * 96) / pg.w;
      const turn = opts.flip && i % 2 === 1 ? 'transform: rotate(180deg);' : '';
      // bleed: a slightly enlarged copy behind the page carries the edge colors past the trim line
      // the copy is clipped to the bleed band only, so nothing doubles up inside the trim area
      const bp = b * 96, wp = W * 96, hp = Hh * 96;
      const ring = `path(evenodd, 'M0 0H${wp}V${hp}H0Z M${bp} ${bp}H${wp - bp}V${hp - bp}H${bp}Z')`;
      const under = b ? `<div aria-hidden="true" style="position:absolute;left:0;top:0;width:${wp}px;height:${hp}px;clip-path:${ring}"><div class="sheet" style="width:${pg.w}px;height:${pg.h}px;transform:scale(${wp / pg.w}, ${hp / pg.h})">${html}</div></div>` : '';
      return `<div class="print-sheet" style="width:${PW}in;height:${PH}in"><div class="sheet-turn" style="position:absolute;inset:0;${turn}">${markHtml}` +
        `<div style="position:absolute;left:${ox}in;top:${oy}in;width:${W}in;height:${Hh}in;overflow:hidden;transform-origin:0 0;transform:scale(${k})">${under}` +
        `<div class="sheet" style="width:${pg.w}px;height:${pg.h}px;transform:translate(${b}in, ${b}in) scale(${sc})">${html}</div></div></div></div>`;
    }).join('');
  }

  // booklet (saddle stitch): each 11 x 17 sheet holds two pages side by side. Sheet n front = [last-2n, 2n+1],
  // back = [2n+2, last-2n-1], so the printed stack folds in half and staples into reading order.
  function spreads() {
    const n = piece.pages.length, total = Math.ceil(n / 4) * 4;
    const PW = wIn * 2, PH = hIn;
    document.getElementById('pageSize').textContent = `@page { size: ${PW}in ${PH}in; margin: 0; }`;
    const one = (i) => {
      if (i >= n) return '';
      // the back cover stays last when the page count is padded to a multiple of 4
      const pg = piece.pages[i];
      const html = A.fill(pg.html, loc, extra); left += A.countPlaceholders(html);
      const sc = (wIn * 96) / pg.w;
      return `<div class="sheet" style="width:${pg.w}px;height:${pg.h}px;transform:scale(${sc})">${html}</div>`;
    };
    const order = [];
    for (let s = 0; s < total / 4; s++) {
      order.push([total - 1 - 2 * s, 2 * s]);
      order.push([2 * s + 1, total - 2 - 2 * s]);
    }
    // blank padding pages go just before the back cover
    const map = (i) => (i < n - 1 ? i : i === total - 1 ? n - 1 : n);
    document.getElementById('sheets').innerHTML = order.map(([a, b2]) =>
      `<div class="print-sheet" style="width:${PW}in;height:${PH}in">` +
      `<div style="position:absolute;left:0;top:0;width:${wIn}in;height:${hIn}in;overflow:hidden">${one(map(a))}</div>` +
      `<div style="position:absolute;left:${wIn}in;top:0;width:${wIn}in;height:${hIn}in;overflow:hidden">${one(map(b2))}</div></div>`
    ).join('');
  }
  sheets();
  optBox.addEventListener('change', (e) => {
    if (e.target.id === 'optFlip') opts.flip = e.target.checked;
    if (e.target.id === 'optBleed') opts.bleed = e.target.checked;
    if (e.target.id === 'optMarks') opts.marks = e.target.checked;
    if (e.target.id === 'optBooklet') opts.booklet = e.target.checked;
    if (e.target.id === 'optA4') opts.a4 = e.target.checked;
    sheets();
  });

  if (left) {
    const w = document.getElementById('printWarn');
    w.textContent = `${left} placeholder${left > 1 ? 's' : ''} still highlighted`; w.hidden = false;
  }

  const imgs = Array.from(document.images).map((im) => im.complete ? Promise.resolve() : new Promise((r) => { im.onload = im.onerror = r; }));
  Promise.all([document.fonts ? document.fonts.ready : null, ...imgs]).then(() => {
    const b = document.getElementById('printBtn');
    b.disabled = false;
    b.addEventListener('click', () => {
      if (left && !confirm('Some placeholders are still highlighted and will print. Print anyway?')) return;
      window.print();
    });
    // print-shop PDF: trim size + 1/8 in bleed + crop marks on a slightly larger page, saved as a vector PDF
    const sb = document.getElementById('printShopBtn');
    if (piece.group === 'Waiting room art' || piece.kind === 'file') { sb.hidden = true; return; }
    sb.disabled = false;
    sb.addEventListener('click', () => {
      if (left && !confirm('Some placeholders are still highlighted and will print. Create the print-shop PDF anyway?')) return;
      const prevTitle = document.title, prev = { bleed: opts.bleed, marks: opts.marks };
      opts.shop = true; opts.bleed = false; opts.marks = false; sheets();
      const name = (card ? (piece.title + ' ' + (card.name || '')) : (piece.title + ' ' + ((piece.event ? evName : A.values(loc).LOCATION_NAME) || '')))
        .trim().replace(/[^A-Za-z0-9]+/g, '_').replace(/^_|_$/g, '');
      document.title = `${name}_PRINT-SHOP_${wIn}x${hIn}in_bleed-0.125in`;
      const done = () => {
        window.removeEventListener('afterprint', done);
        opts.shop = false; opts.bleed = prev.bleed; opts.marks = prev.marks; document.title = prevTitle; sheets();
      };
      window.addEventListener('afterprint', done);
      window.print();
    });
  });
  }
})();
