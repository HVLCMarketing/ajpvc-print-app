#!/usr/bin/env python3
"""Generate the four vein-treatment patient education handouts (2 pages each, letter)."""
import json
OUT = '/home/claude/ajpvc-print-app/source/'
NAVY, NAVY2, RED, SAND, TINT, INK, GRAY, LINE = '#16306E', '#0E1F4D', '#C8231E', '#F7F6F2', '#F2F5FA', '#1B2440', '#4A5568', '#E2E6EE'
B = lambda i: '/_blob/' + i
LOGO = '18e76de6a85b1a7c5e3beeb2dfa222ca'
VALVES = '99abb2e1efde26ae6820c23c67edceb6'
CLOSURE = '9b93ed4395f59f877b6f41f9b73df22c'
QR = '16d36ec4eedb75ca44140c1ec605dcee'

def mont(size, weight=800, color=NAVY, extra=''):
    return f"margin: 0; font-family: 'Montserrat', sans-serif; font-weight: {weight}; font-size: {size}px; color: {color}{extra}"
P = lambda txt, size=13.5, extra='': f'<p style="margin: 0; font-size: {size}px; line-height: 1.5{extra}">{txt}</p>'
H2 = lambda txt, size=19: f'<h2 style="{mont(size)}; line-height: 1.2">{txt}</h2>'
KICK = lambda txt, color=RED: f'<p style="{mont(11, 800, color, "; letter-spacing: .16em; text-transform: uppercase")}">{txt}</p>'
DOT = f'<span style="flex: none; width: 7px; height: 7px; border-radius: 50%; background: {RED}; margin-top: 7px"></span>'
CHECK = f'<svg width="18" height="18" viewBox="0 0 22 22" aria-hidden="true" style="flex: none; display: block; margin-top: 1px"><circle cx="11" cy="11" r="11" fill="{NAVY}"/><path d="M6.2 11.4l3.1 3.1 6.5-6.8" fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def bullets(items, size=13, icon=DOT, gap=5):
    return f'<div style="display: flex; flex-direction: column; gap: {gap}px">' + ''.join(
        f'<div style="display: flex; gap: 9px; align-items: flex-start">{icon}<p style="margin: 0; font-size: {size}px; line-height: 1.45">{i}</p></div>' for i in items) + '</div>'

# ---------- diagrams (inline SVG, vector) ----------
VEIN_DEFS = '''<defs><linearGradient id="vb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5B7FD6"/><stop offset=".5" stop-color="#3F63BF"/><stop offset="1" stop-color="#2C4A9A"/></linearGradient>
<linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F6DCC8"/><stop offset="1" stop-color="#EBC3A8"/></linearGradient></defs>'''

def frame(inner, cap):
    return (f'<div style="background: {TINT}; border-radius: 12px; padding: 12px 12px 10px; display: flex; flex-direction: column; gap: 6px">'
            f'<svg viewBox="0 0 320 170" style="width: 100%; height: auto; display: block" role="img" aria-label="{cap}">{VEIN_DEFS}{inner}</svg>'
            f'<p style="margin: 0; font-size: 11px; line-height: 1.35; color: {GRAY}; text-align: center">{cap} · Simplified illustration</p></div>')

def lab(x, y, t, anchor='start', color=NAVY, size=10.5):
    return f'<text x="{x}" y="{y}" font-family="Public Sans, sans-serif" font-size="{size}" font-weight="700" fill="{color}" text-anchor="{anchor}">{t}</text>'

def skin_and_vein(closed_to=None):
    # skin band on top, open vein tube; optional closed (grey, narrowed) segment from x=20 to closed_to
    s = '<rect x="0" y="0" width="320" height="38" fill="url(#sk)"/><path d="M0 38 H320" stroke="#D9A98A" stroke-width="1.2"/>'
    s += '<rect x="0" y="38" width="320" height="132" fill="#FBEFE6"/>'
    s += '<path d="M10 82 C 80 76, 160 88, 310 80 L 310 122 C 160 130, 80 118, 10 124 Z" fill="url(#vb)" stroke="#24408A" stroke-width="1.4"/>'
    if closed_to:
        s += f'<path d="M10 96 C 60 94, 100 100, {closed_to} 98 L {closed_to} 108 C 100 110, 60 106, 10 110 Z" fill="#B9BFCB" stroke="#8A92A3" stroke-width="1.2"/>'
        s += f'<rect x="10" y="82" width="{closed_to - 10}" height="14" fill="#FBEFE6"/><rect x="10" y="110" width="{closed_to - 10}" height="16" fill="#FBEFE6"/>'
    return s

def diag_rfa():
    s = skin_and_vein(closed_to=120)
    s += '<path d="M120 103 L 318 101" stroke="#3A3F4B" stroke-width="5" stroke-linecap="round"/>'
    s += '<rect x="120" y="96" width="46" height="14" rx="5" fill="#F28C28"/>'
    for i, x in enumerate((128, 142, 156)):
        s += f'<path d="M{x} 92 q 4 -6 0 -12 q -4 -6 0 -12" fill="none" stroke="#F28C28" stroke-width="2" stroke-linecap="round" opacity=".9"/>'
    s += '<path d="M300 140 L 250 140" stroke="#3A3F4B" stroke-width="1.6" marker-end="url(#ar)"/>'
    s += '<defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10z" fill="#3A3F4B"/></marker></defs>'
    s += lab(312, 158, 'Catheter is slowly pulled back', 'end')
    s += lab(143, 62, 'Heat seals the vein wall', 'middle', '#B4570C')
    s += lab(62, 140, 'Closed vein', 'middle', '#5A6272')
    s += lab(250, 118, 'Faulty vein', 'middle', '#FFFFFF')
    return frame(s, 'RFA: a heated catheter tip closes the vein from the inside')

def diag_venaseal():
    s = skin_and_vein(closed_to=150)
    s += '<path d="M150 103 L 318 101" stroke="#3A3F4B" stroke-width="5" stroke-linecap="round"/>'
    for x in (40, 80, 120):
        s += f'<ellipse cx="{x}" cy="103" rx="9" ry="4.5" fill="#F3E3A0" stroke="#C9AE4F" stroke-width="1"/>'
    s += '<ellipse cx="156" cy="103" rx="7" ry="5" fill="#F3E3A0" stroke="#C9AE4F" stroke-width="1"/>'
    # ultrasound probe pressing
    s += '<rect x="88" y="6" width="44" height="26" rx="6" fill="#DDE3EE" stroke="#6B768C" stroke-width="1.4"/><path d="M110 34 L110 70" stroke="#16306E" stroke-width="2" marker-end="url(#ar2)"/>'
    s += '<defs><marker id="ar2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10z" fill="#16306E"/></marker></defs>'
    s += lab(140, 22, 'Gentle pressure seals the vein')
    s += lab(12, 150, 'Small amounts of medical adhesive', 'start', '#7A6512')
    s += lab(250, 118, 'Faulty vein', 'middle', '#FFFFFF')
    return frame(s, 'VenaSeal: medical adhesive seals the vein shut')

def diag_varithena():
    s = skin_and_vein()
    # foam filling left part
    s += '<path d="M10 82 C 80 76, 140 86, 190 84 L 190 120 C 140 126, 80 118, 10 124 Z" fill="#F4F7FC" stroke="#24408A" stroke-width="1.4"/>'
    import random
    random.seed(4)
    for _ in range(70):
        x = random.uniform(16, 186); y = random.uniform(88, 118); r = random.uniform(1.6, 4.2)
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#FFFFFF" stroke="#9FB2D9" stroke-width=".8"/>'
    s += '<path d="M60 0 L 74 86" stroke="#3A3F4B" stroke-width="3" stroke-linecap="round"/><rect x="40" y="-4" width="34" height="14" rx="3" transform="rotate(10 57 3)" fill="#DDE3EE" stroke="#6B768C"/>'
    s += lab(84, 30, 'Small needle or catheter')
    s += lab(12, 150, 'Foam fills the vein and pushes blood out', 'start', NAVY)
    s += lab(255, 108, 'Faulty vein', 'middle', '#FFFFFF')
    return frame(s, 'Varithena: a prescription microfoam closes the vein')

def diag_sclero():
    s = '<rect x="0" y="0" width="320" height="170" fill="url(#sk)"/>'
    # left: spider veins; right: faded
    paths = ['M20 120 C 40 100, 60 110, 75 85 S 110 60, 130 70', 'M40 140 C 55 125, 70 130, 85 112', 'M75 85 C 80 70, 95 64, 100 45', 'M60 110 C 50 95, 35 90, 25 70', 'M95 120 C 110 110, 120 120, 140 105']
    for d in paths:
        s += f'<path d="{d}" fill="none" stroke="#B3324A" stroke-width="2.2" stroke-linecap="round" opacity=".85"/>'
    for d in paths:
        s += f'<path d="{d}" transform="translate(170 0)" fill="none" stroke="#C98A86" stroke-width="1.4" stroke-linecap="round" opacity=".28"/>'
    s += '<path d="M118 16 L 84 80" stroke="#3A3F4B" stroke-width="2.2" stroke-linecap="round"/><rect x="112" y="2" width="44" height="13" rx="3" transform="rotate(-62 130 9)" fill="#DDE3EE" stroke="#6B768C"/>'
    s += '<path d="M150 92 L 176 92" stroke="#16306E" stroke-width="2" marker-end="url(#ar3)"/><defs><marker id="ar3" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10z" fill="#16306E"/></marker></defs>'
    s += lab(75, 162, 'Fine needle treats small veins', 'middle')
    s += lab(245, 162, 'Veins fade over weeks', 'middle')
    return frame(s, 'Sclerotherapy: injections help small veins fade')

COMMON_SYMPTOMS = ['Aching, heavy or tired legs, especially by the end of the day', 'Swelling in the ankles or lower legs', 'Leg cramps or restless legs at night', 'Itching or burning over veins', 'Bulging, twisting varicose veins', 'Skin darkening or a slow-healing sore near the ankle']

H = [
 dict(file='VeinEdRFA', key='rfa', short='RFA', name='Radiofrequency ablation (RFA)',
      h1='Closing a leaky vein with gentle heat', sub='A minimally invasive, in-office treatment for varicose veins and venous insufficiency.',
      what='During radiofrequency ablation, a vein specialist uses ultrasound to guide a thin, flexible tube called a catheter into the faulty vein through a small needle entry. The catheter tip delivers controlled heat to the vein wall, which seals the vein closed. Your blood then flows through nearby healthy veins, and the closed vein is gradually absorbed by the body.',
      treats='RFA is usually used for the larger veins under the skin (the great and small saphenous veins) that are leaking and feeding varicose veins.',
      diagram=diag_rfa, closure=True,
      before=['An ultrasound maps your veins and confirms reflux (backward flow).', 'Eat normally and wear loose, comfortable clothing.', 'Tell us about blood thinners, allergies and any history of blood clots.', 'Bring or plan to buy prescribed compression stockings.'],
      during=['The procedure is done in the office and usually takes about an hour.', 'Numbing medicine is injected along the vein, so you may feel several small needle sticks.', 'You stay awake. Most people feel pressure or warmth, not pain.'],
      after=['You walk out the same day.', 'Most people return to light daily activities within a day or two.', 'A follow-up ultrasound checks that the vein has closed.'],
      home=['Walk several times a day, starting the day of treatment.', 'Wear your compression stockings as directed, often for 1 to 2 weeks.', 'Avoid strenuous exercise and heavy lifting for about a week, or as your doctor advises.', 'Avoid sitting or standing still for long periods, including long trips, unless your doctor approves.',],
      side=['Bruising, tenderness or a pulling feeling along the treated vein for 1 to 2 weeks', 'Numbness or tingling near the treated area, which usually improves', 'Temporary skin discoloration over the vein'],
      rare='Rare risks include a blood clot in a deep vein, skin burn, infection and nerve injury.'),
 dict(file='VeinEdVenaSeal', key='venaseal', short='VenaSeal', name='VenaSeal closure system',
      h1='Sealing a leaky vein with medical adhesive', sub='A non-heat treatment that closes the faulty vein with a small amount of adhesive.',
      what='With the VenaSeal closure system, a vein specialist uses ultrasound to guide a thin catheter into the faulty vein through one small needle entry. Small amounts of a specially formulated medical adhesive are placed inside the vein, and gentle pressure on the skin holds the vein walls together. The vein is sealed shut, and your blood flows through nearby healthy veins.',
      treats='VenaSeal is used for the larger leaking veins under the skin (the saphenous veins). Because no heat is used, you do not need numbing medicine along the whole length of the vein.',
      diagram=diag_venaseal, closure=True,
      before=['An ultrasound maps your veins and confirms reflux (backward flow).', 'Tell us if you have ever reacted to adhesives such as super glue, nail or eyelash glue. VenaSeal is not used in people with that allergy.', 'Tell us about blood thinners and any history of blood clots.'],
      during=['The procedure is done in the office and usually takes less than an hour.', 'You feel a small needle stick where the catheter enters, and some pressure.', 'You stay awake throughout.'],
      after=['You walk out the same day, usually with a small bandage.', 'Many people return to normal activities right away.', 'A follow-up ultrasound checks that the vein has closed.'],
      home=['Walk several times a day, starting the day of treatment.', 'Your doctor will tell you whether you need compression stockings. Many patients do not.', 'Avoid strenuous exercise and heavy lifting for a few days, or as your doctor advises.', 'Avoid sitting still for long periods, including long trips, unless your doctor approves.', 'The adhesive stays in the closed vein permanently.'],
      side=['Mild bruising or tenderness where the catheter entered', 'In some people, redness, itching or tenderness along the vein days or weeks later. It is usually temporary and treatable; tell us if it happens.'],
      rare='Rare risks include an allergic reaction to the adhesive, a blood clot in a deep vein or the lungs, and infection.'),
 dict(file='VeinEdVarithena', key='varithena', short='Varithena', name='Varithena (polidocanol injectable foam)',
      h1='Closing veins with a prescription microfoam', sub='A non-heat treatment that can reach twisting veins that are hard to treat with a catheter.',
      what='Varithena is a prescription medicine made as a fine microfoam. Using ultrasound, a vein specialist injects it into the faulty vein through a small needle or catheter. The foam fills the vein, pushes the blood out and irritates the vein lining so the vein collapses and closes. Your blood then flows through nearby healthy veins.',
      treats='Varithena treats leaking saphenous veins and the visible varicose veins connected to them, including twisting veins that a catheter cannot easily follow.',
      diagram=diag_varithena, closure=True,
      before=['An ultrasound maps your veins and confirms reflux (backward flow).', 'Tell us about allergies, especially to polidocanol, and about blood thinners or any history of blood clots.', 'Bring or plan to buy prescribed compression stockings.'],
      during=['The procedure is done in the office and is often under an hour.', 'You may feel a small needle stick. No heat and no numbing along the vein are needed.', 'You are watched for at least 10 minutes afterward for any allergic reaction.'],
      after=['You walk out the same day.', 'Most people return to light daily activities the same day.', 'A follow-up ultrasound checks the treated veins.'],
      home=['Wear a compression stocking as directed, usually day and night for the first 2 weeks.', 'Walk at least 10 minutes every day for the first 4 weeks.', 'Avoid heavy exercise and long periods of sitting, such as long car or plane trips, as your doctor advises.', 'Tender, firm lumps along the vein can form as it closes. They usually soften over several weeks.'],
      side=['Pain, tenderness or bruising in the treated leg', 'Firm, tender areas along the vein that fade over weeks', 'Temporary skin discoloration over the vein'],
      rare='Rare risks include a blood clot in a deep vein, an allergic reaction and skin injury near the injection site.'),
 dict(file='VeinEdSclero', key='sclero', short='Sclerotherapy', name='Sclerotherapy',
      h1='Fading spider veins and small varicose veins', sub='Quick injections that help small, unwanted veins close and fade over time.',
      what='During sclerotherapy, a specialist injects a medicine called a sclerosant into small veins through a very fine needle. The medicine, given as a liquid or a foam, irritates the vein lining so the vein collapses and closes. Over the following weeks, the body absorbs the treated vein and it fades from view. Deeper veins may be treated with ultrasound guidance.',
      treats='Sclerotherapy treats spider veins and small varicose veins. It is also often used after a larger vein has been closed to clear the remaining surface veins.',
      diagram=diag_sclero, closure=False,
      before=['Avoid lotion or shaving the legs on the day of treatment.', 'Tell us about allergies, blood thinners, any history of blood clots, and if you are pregnant.', 'Bring or plan to buy prescribed compression stockings.'],
      during=['A session usually takes 15 to 45 minutes in the office.', 'You may feel small pinches or a brief sting with each injection.', 'Several sessions, a few weeks apart, are often needed for the best result.'],
      after=['You can walk right away and return to most daily activities.', 'Treated veins fade gradually over several weeks to a few months.', 'We will plan any additional sessions with you.'],
      home=['Wear compression stockings as directed, often for several days up to 2 weeks.', 'Walk daily to keep blood moving.', 'For a few days, avoid strenuous exercise, hot baths, hot tubs and saunas.', 'Protect treated skin from strong sun while it heals.'],
      side=['Bruising, itching or small raised red areas at injection sites', 'Brown lines or spots over treated veins, which usually fade', 'Tiny new red vessels near the treated area (matting)'],
      rare='Rare risks include a small skin sore at an injection site, an allergic reaction and a blood clot.',
      cosmetic=True),
]

def head(page_label, small=False):
    return (f'<div style="height: 6px; flex: none; background: linear-gradient(90deg, {NAVY} 0%, {NAVY} 62%, {RED} 62%, {RED} 100%)"></div>'
            f'<div style="flex: none; padding: {"10px 44px 8px" if small else "14px 44px 12px"}; display: flex; justify-content: space-between; align-items: center">'
            f'<img src="{B(LOGO)}" alt="Advanced Joint Pain &amp; Vascular Center, a Division of Heart Vascular &amp; Leg Center" style="width: {240 if small else 290}px; height: {61 if small else 74}px; object-fit: contain; object-position: 0 50%; display: block">'
            f'<div style="text-align: right; display: flex; flex-direction: column; gap: 3px">{KICK("Patient education")}<p style="{mont(15, 700)}">{page_label}</p></div></div>')

def foot(n, short):
    return (f'<div style="flex: none; margin: 0 44px; padding: 8px 0 14px; border-top: 1px solid {LINE}; display: flex; justify-content: space-between; font-size: 10.5px; color: {GRAY}">'
            f'<span>Advanced Joint Pain &amp; Vascular Center · A Division of Heart Vascular &amp; Leg Center · heartandleg.com · 661-324-4100</span>'
            f'<span style="font-weight: 700; color: {NAVY}">{short} · {n} of 2</span></div>')

def col(*items, gap=10):
    return f'<div style="display: flex; flex-direction: column; gap: {gap}px; min-width: 0">' + ''.join(items) + '</div>'

def page(body):
    return f'<div style="width: 816px; height: 1056px; box-sizing: border-box; background: #FFFFFF; color: {INK}; font-family: \'Public Sans\', sans-serif; display: flex; flex-direction: column; overflow: hidden">{body}</div>'

def p1(h):
    band = (f'<div style="flex: none; background: {NAVY}; padding: 22px 44px 22px; display: flex; flex-direction: column; gap: 9px">'
            f'<p style="{mont(12, 800, "#FFFFFF", f"; align-self: flex-start; background: {RED}; border-radius: 4px; padding: 5px 11px; letter-spacing: .14em; text-transform: uppercase")}">{h["name"]}</p>'
            f'<h1 style="{mont(32, 800, "#FFFFFF", "; line-height: 1.12")}">{h["h1"]}</h1>'
            f'<p style="margin: 0; font-family: \'Montserrat\', sans-serif; font-weight: 700; font-size: 16px; line-height: 1.4; color: #FFFFFF">{h["sub"]}</p></div>')
    why = (f'<div style="display: grid; grid-template-columns: 1fr 268px; gap: 24px; align-items: center">'
           + col(H2('Why do veins cause leg problems?'),
                 P('Veins carry blood back up to your heart. Tiny one-way valves inside them keep blood from flowing backward. When those valves weaken, blood leaks back and pools in the leg. This is called venous insufficiency, or reflux. Common signs include:'),
                 f'<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 6px 18px">' + ''.join(
                     f'<div style="display: flex; gap: 8px; align-items: flex-start">{DOT}<p style="margin: 0; font-size: 12.5px; line-height: 1.4">{s}</p></div>' for s in COMMON_SYMPTOMS) + '</div>', gap=9)
           + f'<div style="display: flex; flex-direction: column; gap: 5px"><div style="height: 214px; border-radius: 12px; overflow: hidden; border: 1px solid {LINE}"><img src="{B(VALVES)}" alt="Inside a vein: a healthy valve closes to keep blood moving up, while a weak valve lets blood leak back and pool" style="width: 100%; height: 100%; object-fit: cover; object-position: 50% 50%; display: block"></div>'
           + f'<p style="margin: 0; font-size: 11px; color: {GRAY}; text-align: center">Healthy valve (left) and weak valve (right)</p></div></div>')
    what = (f'<div style="display: grid; grid-template-columns: 300px 1fr; gap: 24px; align-items: start; border-top: 1px solid {LINE}; padding-top: 16px">'
            + h['diagram']() + col(H2(f'What is {h["short"]}?'), P(h['what']), P(h['treats'], 13, f'; color: {GRAY}'), gap=8) + '</div>')
    fit = (f'<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px; border-top: 1px solid {LINE}; padding-top: 16px">'
           + col(H2('Is it right for me?', 17), P('Treatment may be an option if you have symptoms like those above and an ultrasound shows a leaking vein. Your specialist will recommend the approach that fits your veins, your health and your goals. Other options may include compression stockings, a different vein procedure, or a combination of treatments.', 13), gap=7)
           + f'<div style="background: {TINT}; border-left: 5px solid {NAVY}; border-radius: 0 10px 10px 0; padding: 12px 16px; display: flex; flex-direction: column; gap: 6px">'
           + f'<p style="{mont(14, 800)}">Your visit starts with an ultrasound</p>'
           + P('A painless duplex ultrasound shows which veins are leaking. Many insurance plans require documented symptoms and a trial of compression stockings before approving treatment. Our team will check your coverage before your procedure.', 12.5)
           + ('<p style="margin: 0; font-size: 12.5px; line-height: 1.45"><b>Cosmetic note:</b> treatment of spider veins for appearance only is usually not covered by insurance.</p>' if h.get('cosmetic') else '')
           + '</div></div>')
    body = head('Vein care') + band + f'<div style="flex: 1; min-height: 0; padding: 18px 44px 0; display: flex; flex-direction: column; gap: 16px">{why}{what}{fit}</div>' + foot(1, h['short'])
    return page(body)

def p2(h):
    def card(title, items, color):
        return (f'<div style="border: 1px solid {LINE}; border-top: 5px solid {color}; border-radius: 10px; padding: 10px 13px; display: flex; flex-direction: column; gap: 6px; min-width: 0">'
                f'<p style="{mont(15, 800)}">{title}</p>' + bullets(items, 12, DOT, 4) + '</div>')
    expect = (col(H2('What to expect'),
                  f'<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px">' + card('Before', h['before'], NAVY) + card('During', h['during'], '#3F63BF') + card('After', h['after'], RED) + '</div>', gap=10))
    home_box = col(H2('Caring for your leg at home', 17), P('Your care team will give you instructions for your treatment. Typical guidance includes:', 12.5, f'; color: {GRAY}'), bullets(h['home'], 12.5, CHECK, 5), gap=7)
    if h['closure']:
        pic = (f'<div style="display: flex; flex-direction: column; gap: 5px"><div style="height: 176px; border-radius: 12px; overflow: hidden; border: 1px solid {LINE}"><img src="{B(CLOSURE)}" alt="Before treatment a faulty vein lets blood pool; after treatment the problem vein is closed and blood returns through healthy veins" style="width: 100%; height: 100%; object-fit: cover; object-position: 50% 100%; display: block"></div>'
               f'<p style="margin: 0; font-size: 11px; color: {GRAY}; text-align: center">Before and after: blood reroutes through healthy veins</p></div>')
        row = f'<div style="display: grid; grid-template-columns: 1fr 300px; gap: 24px; align-items: start; border-top: 1px solid {LINE}; padding-top: 12px">{home_box}{pic}</div>'
    else:
        tips = (f'<div style="background: {SAND}; border-radius: 12px; padding: 14px 16px; display: flex; flex-direction: column; gap: 7px">'
                f'<p style="{mont(14, 800)}">Getting the best result</p>'
                + bullets(['Plan for more than one session', 'Results appear gradually; new spider veins can form over time', 'Treating a leaking deeper vein first can help results last'], 12.5, DOT, 6) + '</div>')
        row = f'<div style="display: grid; grid-template-columns: 1fr 300px; gap: 24px; align-items: start; border-top: 1px solid {LINE}; padding-top: 12px">{home_box}{tips}</div>'
    risks = (f'<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px">'
             f'<div style="background: {TINT}; border-radius: 10px; padding: 12px 16px; display: flex; flex-direction: column; gap: 7px">'
             f'<p style="{mont(14, 800)}">Possible side effects</p>' + bullets(h['side'], 12, DOT, 4)
             + P(h['rare'], 12, f'; color: {GRAY}') + '</div>'
             f'<div style="border: 2px solid {RED}; border-radius: 10px; padding: 12px 16px; display: flex; flex-direction: column; gap: 7px">'
             f'<p style="{mont(14, 800, RED)}">Call us right away if you have</p>'
             + bullets(['New or worsening pain, swelling or warmth in your calf or thigh', 'Spreading redness, fever or drainage at a needle site', 'Bleeding that does not stop with firm pressure'], 12, DOT, 4)
             + f'<p style="margin: 0; font-size: 12.5px; line-height: 1.45"><b>Call 911</b> for sudden shortness of breath, chest pain or coughing up blood.</p></div></div>')
    cta = (f'<div style="flex: none; background: {NAVY}; color: #FFFFFF; padding: 12px 44px; display: grid; grid-template-columns: 1fr auto; gap: 24px; align-items: center">'
           f'<div style="display: flex; flex-direction: column; gap: 5px"><p style="{mont(19, 800, "#FFFFFF")}">Questions about your vein treatment?</p>'
           f'<p style="margin: 0; font-size: 13.5px; line-height: 1.4; color: #D9E1F2">Call our team or request an appointment online.</p>'
           f'<p style="{mont(26, 800, "#FFFFFF", "; line-height: 1.1; margin-top: 2px")}">661-324-4100</p></div>'
           f'<div style="background: #FFFFFF; border-radius: 10px; padding: 7px 7px 6px; display: flex; flex-direction: column; align-items: center; gap: 3px; width: 112px; box-sizing: border-box">'
           f'<img src="{B(QR)}" alt="QR code to request an appointment online" style="width: 90px; height: 90px; display: block">'
           f'<p style="{mont(9.5, 800, NAVY, "; text-align: center; line-height: 1.2")}">Scan to request<br>an appointment</p></div></div>')
    note = f'<p style="margin: 0; font-size: 10.5px; line-height: 1.45; color: {GRAY}">This handout is general information, not medical advice. Individual results vary, and not everyone is a candidate. Your physician will review the benefits, risks and alternatives with you. Follow the specific instructions your care team gives you.</p>'
    body = (head(h['short'], True) + f'<div style="flex: 1; min-height: 0; padding: 2px 44px 0; display: flex; flex-direction: column; gap: 12px">{expect}{row}{risks}<div style="flex: 1"></div>{note}</div>'
            + f'<div style="height: 10px; flex: none"></div>' + cta + foot(2, h['short']))
    return page(body)

def doc(title, body):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@600;700;800&amp;family=Public+Sans:wght@400;600;700&amp;display=swap">
<style>
body{{margin:0}}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":816,"height":1056}}}}'>
class Component extends DCLogic {{
renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>
'''

for h in H:
    open(OUT + h['file'] + '1.dc.html', 'w').write(doc(f'Patient education: {h["name"]}, page 1', p1(h)))
    open(OUT + h['file'] + '2.dc.html', 'w').write(doc(f'Patient education: {h["name"]}, page 2', p2(h)))
json.dump([[h['file'], h['key'], h['short'], h['name']] for h in H], open('/home/claude/work/vein_list.json', 'w'))
print('ok')
