#!/usr/bin/env python3
"""Rebuild js/templates.js from the design canvas source files.

Usage:  python3 tools/sync.py
Reads   source/*.dc.html   (copies of the artboards from the AJPVC Launch Creative Kit canvas)
Writes  js/templates.js    (the templates the app fills with each location's details)

Location fields become {{TOKENS}}; images that point at the canvas asset store are
mapped to files in assets/ using tools/pieces.json. An image the map doesn't know
stops the sync, so a new picture added on the canvas is never silently dropped.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(ROOT, 'tools', 'pieces.json')))


def extract(html):
    body = html.split('<x-dc>', 1)[1].split('</x-dc>', 1)[0]
    body = re.sub(r'<helmet>.*?</helmet>', '', body, flags=re.S)
    return body.strip()


def page_size(html):
    m = re.search(r'"\$preview":\{"width":(\d+),"height":(\d+)\}', html)
    return int(m.group(1)), int(m.group(2))


def map_assets(body, fname):
    def sub(m):
        bid = m.group(1)
        if bid not in cfg['assets']:
            sys.exit(f'Unknown image {bid} in {fname}: download it into assets/ and add it to tools/pieces.json')
        return 'assets/' + cfg['assets'][bid]
    return re.sub(r'/_blob/([0-9a-f]{32})', sub, body)


# the main phone, referral email and website follow the selected location (blank = the main office's)
PHONE_P_RE = re.compile(r'\(661\) 324-4100')
PHONE_RE = re.compile(r'661-324-4100')
EMAIL_RE = re.compile(r'referrals@heartandleg\.com')
WEB_RE = re.compile(r'(?<![@\w./-])(?:www\.)?heartandleg\.com(?![\w/-])')


# shared contact details (edited once for everyone); each is wrapped so a blank value removes the line
LABELS = (r'(?:(?:\s*(?:·|&nbsp;•&nbsp;)\s*)?(?:Referral fax: |REFERRAL FAX: |FAX COMPLETED FORM TO: |Fax completed form to |FAX: |Fax: |Fax '
          r'|Provider direct line: |Provider direct · |Provider direct |REFERRAL COORDINATOR DIRECT LINE: |LIAISON: '
          r'|Prepare for Your Visit: |Patient visit preparation: |Our hand TAME page: |Our back TAME page: '
          r'|Practice hand TAME page: |Practice back TAME page: ))?')
SHARED = [('LINK_CONSULT', r'heartandleg\.com/first-consultation'), ('LINK_FIND', r'heartandleg\.com/find-a-center'),
          ('LINK_TAME_HAND', r'heartandleg\.com/tame-chronic-hand-pain'), ('LINK_TAME_BACK', r'heartandleg\.com/tame-chronic-back-pain'),
          ('FAX_P', r'\(661\) 324-4600'), ('FAX', r'661-324-4600'), ('DIRECT_P', r'\(661\) 459-9010'), ('DIRECT', r'661-459-9010'), ('LIAISON_P', r'\(661\) 440-7873'), ('LIAISON', r'661-440-7873'),
          ('EVENTS_EMAIL', r'marketing@heartandleg\.com'), ('EVENTS_PHONE', r'661-699-8829')]
SHARED_RE = [(k, re.compile('(' + LABELS + ')(?:' + v + ')')) for k, v in SHARED]


# coordinator placeholders on the referral slick sheets: filled in, cleared (removed) or left as [NAME] etc.
COORD = {'slick-personal-injury': 'PI', 'slick-workers-comp': 'WC', 'slick-corrections': 'CH'}
COORD_RE = [('NAME', re.compile(r'((?: · )?[A-Za-z\' ]+Coordinator: )\[NAME\]')), ('PHONE', re.compile(r'((?: · )?Direct: )\[PHONE\]')), ('EMAIL', re.compile(r'((?: · )?)\[EMAIL\]'))]


def contact_tokens(body, pid=''):
    def text(m):
        s = m.group(1)
        if pid in COORD:
            for f, rx in COORD_RE:
                k = COORD[pid] + '_' + f
                s = rx.sub(lambda mm: f'\x00span data-c="{k}"\x01' + mm.group(1) + '{{' + k + '}}\x00/span\x01', s)
        for k, rx in SHARED_RE:
            s = rx.sub(lambda mm: f'\x00span data-c="{k}"\x01' + mm.group(1) + '{{' + k + '}}\x00/span\x01', s)
        s = PHONE_P_RE.sub('{{PHONE_P}}', s)
        s = PHONE_RE.sub('{{PHONE}}', s)
        s = EMAIL_RE.sub('{{EMAIL}}', s)
        s = WEB_RE.sub('{{WEBSITE}}', s)
        return '>' + s + '<'
    return re.sub(r'>([^<]*)<', text, body).replace('\x00', '<').replace('\x01', '>')


out = []
for piece in cfg['pieces']:
    if piece.get('kind') == 'file':      # a finished, print-ready file supplied as-is
        entry = {k: piece[k] for k in ('id', 'title', 'size', 'inches', 'kind', 'pdf', 'preview') if k in piece}
        entry.update({'facility': piece.get('facility', 'ajpvc'), 'group': piece.get('group', 'Other'), 'pages': []})
        out.append(entry)
        continue
    pages = []
    for pg in piece['pages']:
        src = open(os.path.join(ROOT, 'source', pg['file']), encoding='utf-8').read()
        w, h = page_size(src)
        body = map_assets(extract(src), pg['file'])
        # the location map slot
        body = re.sub(r'<div style="([^"]*)">\[LOCATION MAP\]</div>',
                      r'<div class="map-slot" style="\1">{{MAP}}</div>', body)
        body = contact_tokens(body, piece['id'])
        for a, b in list(piece.get('tokens', {}).items()) + list(cfg['tokens'].items()):
            body = body.replace(a, b)
        # one-line headings that hold a phone number: keep on one line, shrinking a little for longer numbers
        body = re.sub(r'<div style="(font-family: \'Newsreader\', Georgia, serif; font-size: (\d+)px; font-weight: 600; line-height: 1;)">(To refer a (?:client|patient): )',
                      lambda m: f'<div data-fit-chars="{len(m.group(3)) + 14}" style="{m.group(1)} white-space: nowrap;">{m.group(3)}', body)
        # lines some facilities leave off (Amerix has no liaison)
        body = body.replace('<p style="margin: 0; flex: 1; font-size: 19px; line-height: 1.5; color: #D9E1F2">Physician and liaison cards.', '<p data-hide-for="amerix" style="margin: 0; flex: 1; font-size: 19px; line-height: 1.5; color: #D9E1F2">Physician and liaison cards.')
        # hours can be left off for a location: wrap them (with a weekday label) so they can be taken out
        body = re.sub(r'((?:Mon–Fri |Lun–Vie )?)\{\{HOURS\}\}', r'<span data-c="HOURS">\1{{HOURS}}</span>', body)
        # design tweaks ({{accent}} etc.) take their default value from the artboard's data-props
        dp = re.search(r"data-props='([^']*)'", src)
        props = json.loads(dp.group(1)) if dp else {}
        def tweak(m):
            p = props.get(m.group(1))
            if not isinstance(p, dict) or 'default' not in p:
                sys.exit(f'No default for {{{{{m.group(1)}}}}} in {pg["file"]}')
            return str(p['default'])
        body = re.sub(r'\{\{([a-z][A-Za-z0-9_]*)\}\}', tweak, body)
        pages.append({'label': pg['label'], 'w': w, 'h': h, 'html': body})
    entry = {k: piece[k] for k in ('id', 'title', 'size', 'inches')}
    entry['facility'] = piece.get('facility', 'ajpvc')
    if piece.get('kind'): entry['kind'] = piece['kind']
    if piece.get('duplex'): entry['duplex'] = True
    if piece.get('event'): entry['event'] = True
    if piece.get('booklet'): entry['booklet'] = True
    if piece.get('topic'): entry['topic'] = piece['topic']
    if piece.get('lang'): entry['lang'] = piece['lang']
    entry['group'] = piece.get('group', 'Other')
    entry['pages'] = pages
    out.append(entry)

js = '// Generated by tools/sync.py from the design canvas. Do not edit by hand.\nwindow.AJPVC_TEMPLATES = ' + json.dumps(out, ensure_ascii=False, indent=1) + ';\n'
open(os.path.join(ROOT, 'js', 'templates.js'), 'w', encoding='utf-8').write(js)
left = sorted(set(re.findall(r'\[[A-Z0-9][A-Z0-9 ,:&;/\-]*\]', js)))
print(f'Wrote js/templates.js: {len(out)} pieces, {sum(len(p["pages"]) for p in out)} pages')
print('Placeholders still fixed in the designs:', ', '.join(left) or 'none')
