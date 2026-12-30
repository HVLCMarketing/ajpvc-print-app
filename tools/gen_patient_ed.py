#!/usr/bin/env python3
"""Patient education handouts for every procedure and test on heartandleg.com.
Two letter pages each (front/back), both HVLC and AJPVC logos.  Reuses helpers and the four vein
handouts' content from gen_vein_ed.py.  Run: python3 tools/gen_patient_ed.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import gen_vein_ed as V
from gen_vein_ed import NAVY, RED, SAND, TINT, INK, GRAY, LINE, mont, P, H2, KICK, DOT, CHECK, bullets, col, doc, frame, lab, VEIN_DEFS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'source') + '/'
ASSETS = json.load(open(os.path.join(ROOT, 'tools/pieces.json')))['assets']
BYNAME = {v: k for k, v in ASSETS.items()}
def B(name):
    return '/_blob/' + (BYNAME[name] if name in BYNAME else name)

PAIN = {'ankle': 'step-pain-ankle.jpg', 'hand': 'step-pain-hand.jpg', 'knee': 'step-pain-knee.jpg', 'shoulder': 'step-pain-shoulder.jpg', 'hip': 'step-pain-hip.jpg', 'back': 'step-pain-back.jpg'}
GOAL = {k: v.replace('pain', 'goal') for k, v in PAIN.items()}

# ---------------- header / footer with both logos ----------------
def head(label, small=False):
    h = 46 if small else 58
    return (f'<div style="height: 6px; flex: none; background: linear-gradient(90deg, {NAVY} 0%, {NAVY} 62%, {RED} 62%, {RED} 100%)"></div>'
            f'<div style="flex: none; padding: {"10px 44px 8px" if small else "14px 44px 12px"}; display: flex; justify-content: space-between; align-items: center; gap: 16px">'
            f'<div style="display: flex; align-items: center; gap: 16px">'
            f'<img src="{B("logo-hvlc.png")}" alt="Heart Vascular &amp; Leg Center" style="height: {h}px; width: {round(h * 2.127)}px; object-fit: contain; display: block">'
            f'<span style="width: 1px; height: {h - 10}px; background: {LINE}"></span>'
            f'<img src="{B("logo-ajpvc-division.png")}" alt="Advanced Joint Pain &amp; Vascular Center, a Division of Heart Vascular &amp; Leg Center" style="height: {h}px; width: {round(h * 3.93)}px; object-fit: contain; display: block"></div>'
            f'<div style="text-align: right; display: flex; flex-direction: column; gap: 3px">{KICK("Patient education")}<p style="{mont(14, 700)}">{label}</p></div></div>')

def foot(n, short):
    return (f'<div style="flex: none; margin: 0 44px; padding: 8px 0 14px; border-top: 1px solid {LINE}; display: flex; justify-content: space-between; font-size: 10.5px; color: {GRAY}">'
            f'<span>Heart Vascular &amp; Leg Center · Advanced Joint Pain &amp; Vascular Center · heartandleg.com · 661-324-4100</span>'
            f'<span style="font-weight: 700; color: {NAVY}">{short} · {n} of 2</span></div>')

def page(body):
    return f'<div style="width: 816px; height: 1056px; box-sizing: border-box; background: #FFFFFF; color: {INK}; font-family: \'Public Sans\', sans-serif; display: flex; flex-direction: column; overflow: hidden">{body}</div>'

def figure(name, alt, cap, pos='50% 50%', h=214, fit='cover'):
    return (f'<div style="display: flex; flex-direction: column; gap: 5px"><div style="height: {h}px; border-radius: 12px; overflow: hidden; border: 1px solid {LINE}; background: #FFFFFF">'
            f'<img src="{B(name)}" alt="{alt}" style="width: 100%; height: 100%; object-fit: {fit}; object-position: {pos}; display: block"></div>'
            f'<p style="margin: 0; font-size: 11px; line-height: 1.35; color: {GRAY}; text-align: center">{cap}</p></div>')

def stages(imgs, joint, cap):
    labels = ['Inflamed area', 'Treatment', 'Goal']
    alts = [f'Illustration of an inflamed, painful {joint}', 'Illustration of a catheter delivering tiny particles into small abnormal blood vessels', f'Illustration of a calmer {joint} with inflammation reduced']
    cells = ''.join(f'<div style="display: flex; flex-direction: column; gap: 4px; align-items: center"><img src="{B(im)}" alt="{alts[i]}" style="width: 88px; height: 88px; object-fit: cover; border-radius: 10px; border: 1px solid {LINE}; display: block"><span style="font-size: 11px; font-weight: 700; color: {NAVY}">{labels[i]}</span></div>' for i, im in enumerate(imgs))
    return (f'<div style="background: {TINT}; border-radius: 12px; padding: 12px 10px 10px; display: flex; flex-direction: column; gap: 8px">'
            f'<div style="display: flex; justify-content: space-between; gap: 6px">{cells}</div>'
            f'<p style="margin: 0; font-size: 11px; line-height: 1.35; color: {GRAY}; text-align: center">{cap} · Simplified illustration</p></div>')

def visual(v):
    if v[0] == 'svg': return v[1]()
    if v[0] == 'img': return figure(*v[1:])
    if v[0] == 'stages': return stages(v[1], v[2], v[3])
    return ''

# ---------------- extra diagrams ----------------
def diag_abi():
    s = '<rect x="0" y="0" width="320" height="170" fill="#F4F7FC"/>'
    # simple figure lying down: arm and ankle cuffs
    s += '<rect x="20" y="96" width="280" height="12" rx="6" fill="#DDE3EE"/>'
    s += '<circle cx="40" cy="80" r="13" fill="#F1CDB3" stroke="#C99A7C"/><path d="M53 82 H 255" stroke="#F1CDB3" stroke-width="18" stroke-linecap="round"/>'
    s += '<path d="M70 72 L 120 50" stroke="#F1CDB3" stroke-width="9" stroke-linecap="round"/>'
    s += f'<rect x="88" y="50" width="22" height="16" rx="3" transform="rotate(-24 99 58)" fill="{NAVY}"/>'
    s += f'<rect x="232" y="72" width="22" height="20" rx="3" fill="{NAVY}"/>'
    s += lab(99, 34, 'Arm cuff', 'middle'); s += lab(243, 62, 'Ankle cuff', 'middle')
    s += f'<rect x="96" y="122" width="128" height="36" rx="8" fill="#FFFFFF" stroke="{LINE}"/>'
    s += lab(160, 137, 'Ankle pressure ÷ arm pressure', 'middle', NAVY, 10)
    s += lab(160, 151, '= your ABI', 'middle', RED, 11)
    return frame(s, 'ABI: comparing blood pressure at the ankle and the arm')

def diag_duplex():
    s = '<rect x="0" y="0" width="320" height="170" fill="#F4F7FC"/>'
    s += '<path d="M40 30 C 60 20, 90 22, 100 40 L 120 150 L 70 150 L 46 60 Z" fill="#F1CDB3" stroke="#C99A7C"/>'
    s += '<path d="M76 40 C 84 80, 88 110, 96 148" stroke="#C8231E" stroke-width="4" fill="none"/>'
    s += f'<rect x="96" y="62" width="34" height="18" rx="5" transform="rotate(-20 113 71)" fill="#DDE3EE" stroke="#6B768C"/>'
    s += f'<rect x="150" y="34" width="150" height="100" rx="8" fill="#0E1F4D"/>'
    s += '<path d="M160 104 L 175 104 L 182 60 L 190 112 L 198 98 L 215 104 L 230 104 L 237 60 L 245 112 L 253 98 L 270 104 L 290 104" fill="none" stroke="#4FC1C6" stroke-width="2"/>'
    s += lab(225, 52, 'Blood-flow signal', 'middle', '#FFFFFF')
    s += lab(118, 100, 'Handheld probe', 'start')
    return frame(s, 'Ultrasound: a probe and gel show blood flow, with no needles or radiation')

def diag_athero():
    s = '<rect x="0" y="0" width="320" height="170" fill="#FBEFE6"/>'
    s += '<path d="M10 52 H 310 V 118 H 10 Z" fill="#E85A4F"/><path d="M10 52 H 310" stroke="#B7352C" stroke-width="3"/><path d="M10 118 H 310" stroke="#B7352C" stroke-width="3"/>'
    s += '<path d="M160 52 C 190 52, 200 70, 230 70 C 255 70, 270 52, 300 52 Z" fill="#F3E3A0" stroke="#C9AE4F"/>'
    s += '<path d="M160 118 C 190 118, 200 102, 230 102 C 255 102, 270 118, 300 118 Z" fill="#F3E3A0" stroke="#C9AE4F"/>'
    s += '<path d="M10 85 H 150" stroke="#3A3F4B" stroke-width="5" stroke-linecap="round"/>'
    s += '<ellipse cx="160" cy="85" rx="16" ry="9" fill="#9AA3B5" stroke="#3A3F4B"/>'
    for x in (30, 60, 90, 120):
        s += f'<circle cx="{x}" cy="{70 + (x % 3) * 8}" r="3" fill="#F3E3A0"/>'
    s += lab(60, 40, 'Plaque is removed', 'middle', '#7A6512'); s += lab(235, 140, 'Plaque narrowing the artery', 'middle', '#7A6512')
    s += lab(70, 160, 'Catheter device', 'middle', NAVY)
    return frame(s, 'Atherectomy: a catheter device removes plaque from inside the artery')

def diag_phleb():
    s = '<rect x="0" y="0" width="320" height="170" fill="url(#sk)"/>'
    s += '<path d="M20 120 C 60 60, 100 140, 150 80 S 240 60, 300 110" fill="none" stroke="#5B6FBF" stroke-width="8" stroke-linecap="round" opacity=".8"/>'
    for x, y in ((62, 92), (150, 80), (238, 74)):
        s += f'<path d="M{x - 4} {y - 22} l 8 0" stroke="#3A3F4B" stroke-width="2"/>'
    s += '<path d="M150 30 L 150 72 q 0 8 -8 8" fill="none" stroke="#3A3F4B" stroke-width="2.5" stroke-linecap="round"/>'
    s += lab(160, 36, 'Small hook', 'start'); s += lab(160, 152, 'Bulging vein removed through tiny openings', 'middle')
    return frame(s, 'Phlebectomy: tiny skin openings, no stitches usually needed')

# ---------------- shared text ----------------
EMB_DURING = ['A small puncture is made at the wrist or groin after numbing medicine.', 'You get medicine to help you relax and stay comfortable.', 'The procedure often takes 1 to 2 hours, plus recovery time.']
EMB_AFTER = ['Most people go home the same day with a small bandage.', 'Someone must drive you home after sedation.', 'Follow-up visits check your pain and function, often at about 1 and 3 months.']
EMB_HOME = ['Rest the day of the procedure, then return to light activity as advised.', 'Keep the puncture site clean and dry; avoid heavy lifting with that arm or leg for a few days.', 'Mild soreness in the treated area for a few days is common.', 'Take your usual medicines unless your doctor tells you otherwise.']
EMB_SIDE = ['Bruising or tenderness at the puncture site', 'Temporary soreness or a flare of pain in the treated area', 'Temporary skin color change over the treated area']
EMB_RARE = 'Rare risks include a reaction to contrast dye, bleeding or injury at the artery puncture, infection, and reduced blood flow to nearby skin or tissue.'
EMB_BEFORE = ['Imaging and an exam confirm where the pain comes from.', 'Tell us about allergies, especially to contrast dye, kidney problems, and blood thinners.', 'Follow your eating and drinking instructions, and arrange a ride home.']
CATH_BEFORE = ['Tell us about allergies, especially to contrast dye or iodine, kidney disease, diabetes medicines such as metformin, and blood thinners.', 'Follow your instructions for not eating or drinking beforehand.', 'Arrange for someone to drive you home.']
CATH_SIDE = ['Bruising or a small lump at the puncture site', 'Soreness at the wrist or groin for a few days']

EMB_CALL = ['A growing lump, bleeding or severe pain at the puncture site', 'A cold, pale, numb or weak hand or leg on the treated side', 'Fever, spreading redness, or skin sores over the treated area']
CATH_CALL = EMB_CALL[:2] + ['Fever or spreading redness at the puncture site']
VEIN_CALL = ['New or worsening pain, swelling or warmth in your calf or thigh', 'Spreading redness, fever or drainage at a needle site', 'Bleeding that does not stop with firm pressure']
TEST_CALL = None

EMB_BOX = ('Your consultation comes first', 'We review your history, exam and imaging before recommending treatment. Coverage varies by plan; our team checks benefits and any prior authorization before your procedure.')

def tame(key, joint, label, h1, sub, cond_p, signs, img, goal_task, cand, stage_key=None, pos='50% 50%', extra_side=None):
    imgs = [PAIN[stage_key], 'step-treatment.jpg', GOAL[stage_key]] if stage_key else ['embolization-step1.png', 'embolization-step2.png', 'embolization-step3.png']
    return dict(file='PatEdTame' + key.capitalize(), key='tame-' + key, short=f'TAME · {label}', name=f'TAME for {joint} pain', group='Joint pain', kind='procedure',
        h1=h1, sub=sub,
        cond=dict(h=f'Why does {joint} pain persist?', p=cond_p, signs=signs, img=img, pos=pos),
        visual=('stages', imgs, joint, 'How TAME works'),
        what=f'Transcatheter arterial microembolization (TAME) is a minimally invasive, image-guided procedure. Through a small puncture, a specialist guides a thin catheter to the tiny arteries around the {joint} and delivers microscopic particles that reduce blood flow to abnormal vessels linked to inflammation. The goal is less pain and {goal_task}, without surgery on the joint.',
        treats=f'TAME is considered when {joint} pain continues despite treatments such as rest, physical therapy, medicine or injections. It does not cure arthritis, and results vary.',
        fit=('Is it right for me?', cand), box=EMB_BOX,
        before=EMB_BEFORE, during=EMB_DURING, after=EMB_AFTER, home=EMB_HOME,
        side=EMB_SIDE + (extra_side or []), rare=EMB_RARE, call=EMB_CALL,
        tips=('Measuring success', [f'Name one task you want back, such as {goal_task}', 'Keep doing the exercises your therapist recommends', 'Improvement can build over several weeks']))

H = []
# ---------------- tests ----------------
H.append(dict(file='PatEdABI', key='abi', short='ABI test', name='Ankle-brachial index (ABI)', group='Tests', kind='test',
    h1='A simple check of the blood flow to your legs', sub='A painless office test that compares blood pressure at your ankles and arms.',
    cond=dict(h='Why check leg circulation?', p='Fatty plaque can narrow the arteries that carry blood to the legs. This is called peripheral artery disease, or PAD. It is common, often silent, and linked to a higher risk of heart attack and stroke. Signs can include:',
        signs=['Calf, thigh or hip pain when walking that eases with rest', 'Cold, pale or numb feet', 'Sores on the toes or feet that heal slowly', 'Weak pulses in the feet', 'Shiny skin or hair loss on the legs', 'Many people have no symptoms at all'],
        img='pad-arteries.jpg', alt='A healthy artery beside an artery narrowed by plaque', cap='Healthy artery (left) and an artery narrowed by plaque (right)'),
    visual=('svg', diag_abi),
    what='The ankle-brachial index compares the blood pressure in your ankles with the blood pressure in your arms. Blood pressure cuffs are placed on both arms and ankles, and a small handheld ultrasound device listens to the blood flow. If the pressure at the ankle is much lower than at the arm, an artery in the leg may be narrowed.',
    treats='In general, an ABI of 0.90 or lower suggests PAD, and a value above 1.40 can mean the arteries are stiff and need other tests. Some people also have an exercise ABI: the test is repeated after a short walk on a treadmill.',
    fit=('Why might I need this test?', 'Your provider may order an ABI if you have leg pain with walking, a slow-healing foot wound, weak foot pulses, or risk factors such as diabetes, smoking, high blood pressure or high cholesterol. It is often the first test for PAD.'),
    box=('No needles, no radiation', 'The test is done lying down in the office. It takes about 15 to 30 minutes, and most people find it no more uncomfortable than a routine blood pressure check.'),
    before=['Wear loose clothing so the cuffs can go on your arms and ankles.', 'Ask whether to avoid smoking, caffeine or exercise beforehand.', 'Take your usual medicines unless told otherwise.'],
    during=['You rest lying down for a few minutes first.', 'Cuffs inflate one at a time on your arms and ankles.', 'A small probe with gel listens to the blood flow at each spot.'],
    after=['You can return to normal activities right away.', 'Your provider reviews the numbers and explains them.', 'If the result is abnormal, an ultrasound may be the next step.'],
    home_h='Protecting your circulation', home=['Walk most days; short, regular walks help build better circulation.', 'If you smoke, quitting is one of the most important steps for your arteries.', 'Take the medicines prescribed for blood pressure, cholesterol and diabetes.', 'Check your feet daily for cuts, color changes or sores.'],
    side=['Brief pressure or squeezing while a cuff inflates', 'Tired legs after an exercise ABI'],
    rare='The test is very safe. Tell the technologist if you have a dialysis access, a blood clot or a recent surgery on an arm or leg.',
    call=['A foot or leg that becomes suddenly cold, pale, painful or numb', 'A foot sore with spreading redness, fever or drainage'], call_title='Get care right away for',
    pic2=None, tips=('Understanding your number', ['1.00 to 1.40: usually normal', '0.91 to 0.99: borderline', '0.90 or lower: suggests PAD', 'Above 1.40: stiff arteries; other tests needed'])))

H[-1].update(visual=('wide', 'abi-how.png', 'Three steps: blood pressure is measured in both arms while you rest flat; ankle pressures are measured using cuffs and a Doppler probe; the ankle systolic pressure divided by the arm systolic pressure gives the ABI, calculated separately for each leg', 'Ankle-brachial index · Simplified illustration'),
    cond=dict(H[-1]['cond'], img=None), wide_w=560,
    what_short='You rest lying down while blood pressure cuffs are placed on both arms and ankles, and a small handheld Doppler probe listens to the blood flow. The ankle pressure is divided by the arm pressure to give a separate ABI for each leg. In general, 0.90 or lower suggests PAD. Some people also have an exercise ABI, repeated after a short treadmill walk.')

H.append(dict(file='PatEdArterialUS', key='arterial-ultrasound', short='Arterial ultrasound', name='Arterial ultrasound (duplex)', group='Tests', kind='test',
    h1='Seeing how blood flows through your arteries', sub='A painless ultrasound that shows narrowing or blockage, with no needles or radiation.',
    cond=dict(h='What does it look for?', p='Arteries carry oxygen-rich blood from the heart to the body. Plaque can narrow them and slow blood flow. A duplex ultrasound shows both the artery itself and how fast blood moves through it, so your provider can see where flow is reduced. It can be used to check:',
        signs=['Leg arteries, for peripheral artery disease', 'Neck (carotid) arteries, for stroke risk', 'The abdominal aorta, for widening (aneurysm)', 'Kidney (renal) arteries', 'Arteries after a stent or bypass', 'Flow to a slow-healing wound'],
        img='circulation.jpg', alt='Diagram of arteries carrying blood from the heart to the legs and veins carrying it back', cap='Arteries carry blood to the legs; veins carry it back'),
    visual=('svg', diag_duplex),
    what='A trained technologist moves a small handheld probe over your skin with warm gel. Sound waves create pictures of the artery, and the machine measures the speed of blood flow. Areas where blood speeds up or slows down can point to a narrowing.',
    treats='Ultrasound is often done after an abnormal ABI, before a procedure to plan treatment, or after a procedure to make sure an artery is staying open.',
    fit=('Why might I need this test?', 'Your provider may order an arterial ultrasound for leg pain when walking, a weak pulse, a wound that will not heal, a noise (bruit) heard over an artery, or follow-up after a stent, bypass or aneurysm repair.'),
    box=('Preparing for an abdominal scan', 'For an ultrasound of the aorta or kidney arteries, you may be asked not to eat for several hours beforehand so gas in the bowel does not block the view. Leg and neck scans usually need no preparation.'),
    before=['Wear loose, comfortable clothing.', 'Follow any instructions about not eating before an abdominal scan.', 'Bring a list of your medicines and any prior test results.'],
    during=['You lie on an exam table; the room may be dimmed.', 'Gel and a probe are moved over the area; you may hear whooshing sounds of blood flow.', 'Most scans take 30 to 60 minutes.'],
    after=['Wipe off the gel and return to normal activities.', 'A physician reviews the images and measurements.', 'Your provider will go over the results and next steps with you.'],
    home_h='Protecting your circulation', home=['Walk most days to help circulation.', 'If you smoke, ask us about help quitting.', 'Take the medicines prescribed for your heart and arteries.', 'Keep your follow-up visits, especially after a stent or bypass.'],
    side=['Mild pressure from the probe, especially over a sore area', 'Cool, sticky gel on the skin'],
    rare='Ultrasound has no known risks. It uses sound waves, not radiation.',
    call=['A foot or leg that becomes suddenly cold, pale, painful or numb', 'Sudden weakness, facial droop or trouble speaking: call 911'], call_title='Get care right away for',
    pic2=None, tips=('Good to know', ['No needles and no radiation', 'Safe to repeat over time', 'Results guide whether a procedure is needed'])))

H[-1].update(visual=('wide', 'arterial-us-how.png', 'Three steps: a probe and gel are moved over the leg; the image shows the artery wall and blood-flow channel to identify plaque, narrowing or blockage; Doppler measures the speed and direction of blood flow', 'Arterial duplex ultrasound · Simplified illustration, not to scale'),
    cond=dict(H[-1]['cond'], img=None), wide_w=580,
    what_short='A trained technologist moves a small handheld probe over your skin with warm gel. Sound waves create pictures of the artery, and Doppler measures the speed and direction of blood flow. Areas where blood speeds up or slows down show where an artery may be narrowed or blocked.')

H.append(dict(file='PatEdAngiogram', key='angiogram', short='Angiogram', name='Angiogram', group='Tests', kind='procedure', what_h='What is an angiogram?',
    h1='A detailed map of your arteries', sub='An X-ray test with contrast dye that shows exactly where an artery is narrowed or blocked.',
    cond=dict(h='Why map the arteries?', p='When symptoms and other tests suggest a narrowed or blocked artery, an angiogram shows its exact location and length. That detail helps your physician decide on treatment. It is often used for:',
        signs=['Leg pain when walking that limits daily life', 'Pain at rest or a wound that will not heal', 'Planning angioplasty, stenting or atherectomy', 'Abnormal results on an ABI or ultrasound', 'Narrowing in kidney or other arteries', 'Planning embolization procedures'],
        img='circulation.jpg', alt='Diagram of the arteries and veins of the body', cap='Arteries carry blood from the heart to the legs'),
    visual=('img', 'angio.jpg', 'Three panels: an angiogram with contrast dye, a balloon widening an artery, and a stent holding it open', 'Angiogram, angioplasty and stenting', '50% 50%', 170, 'contain'),
    what='During an angiogram, a specialist places a thin, flexible tube called a catheter into an artery through a small puncture at the wrist or groin. Contrast dye is injected through the catheter, and X-ray images show the dye flowing through your arteries, revealing any narrowing or blockage.',
    treats='If a significant narrowing is found, it can often be treated during the same procedure with angioplasty, a stent or atherectomy. Your physician will talk with you about this possibility beforehand.',
    fit=('Why might I need this test?', 'An angiogram is usually recommended when symptoms are significant and noninvasive tests such as an ABI or ultrasound suggest a blockage that may need treatment.'),
    box=('Tell us about allergies and kidneys', 'Contrast dye can affect the kidneys and, rarely, cause an allergic reaction. Tell us about any dye allergy, kidney disease or diabetes medicines before your procedure, and we will plan around them.'),
    before=CATH_BEFORE, during=['Numbing medicine is given at the wrist or groin, and you receive medicine to help you relax.', 'You may feel warmth as the dye is injected.', 'The test usually takes about an hour, plus recovery time.'],
    after=['Pressure or a closure device seals the puncture; you rest while it heals.', 'You go home the same day if no treatment was needed.', 'Someone must drive you home.'],
    home=['Drink plenty of fluids to help clear the dye, unless told to limit fluids.', 'Avoid heavy lifting and strenuous activity for a few days.', 'Keep the puncture site clean and dry; you may shower the next day unless told otherwise.', 'Do not stop blood thinners or other prescribed medicines unless your doctor tells you to.'],
    side=CATH_SIDE, rare='Rare risks include an allergic reaction to the dye, kidney injury, bleeding or injury at the artery puncture, a blood clot, and infection.', call=CATH_CALL,
    pic2=None, tips=('Good to know', ['Treatment may happen in the same visit', 'A wrist puncture often allows sitting up sooner', 'Ask what the images showed before you leave'])))

H[-1].update(visual=('wide', 'angiogram-how.png', 'Three steps: a thin catheter is guided through an artery using X-ray imaging; contrast dye helps X-rays show areas of narrowing or blockage; your care team reviews the images to help plan your treatment', 'How an angiogram works · Simplified illustration, not to scale'),
    cond=dict(H[-1]['cond'], img=None, signs=['Leg pain when walking that limits daily life', 'Pain at rest or a wound that will not heal', 'Planning angioplasty, stenting or atherectomy', 'Abnormal results on an ABI or ultrasound', 'Narrowing in kidney or other arteries', 'Planning embolization procedures']), wide_w=640)

# ---------------- arterial procedures ----------------
H.append(dict(file='PatEdAngioplasty', key='angioplasty', short='Angioplasty', name='Angioplasty and stenting', group='Arteries', kind='procedure', what_h='What are angioplasty and stenting?',
    h1='Reopening a narrowed artery without open surgery', sub='A balloon, and sometimes a small mesh stent, restores blood flow through a narrowed artery.',
    cond=dict(h='What is peripheral artery disease?', p='Over time, fatty plaque can build up inside the arteries that carry blood to the legs, narrowing them and reducing blood flow. This is peripheral artery disease (PAD). It can cause:',
        signs=['Leg pain or cramping when walking', 'Pain in the feet at rest, often at night', 'Sores or wounds on the feet that heal slowly', 'Cold, pale or discolored feet', 'Weak or missing foot pulses', 'In severe cases, risk to the limb'],
        img='pad-arteries.jpg', alt='A healthy artery beside an artery narrowed by plaque', cap='Healthy artery (left) and an artery narrowed by plaque (right)'),
    visual=('img', 'angio.jpg', 'Three panels: an angiogram with contrast dye, a balloon widening an artery, and a stent holding it open', 'Angiogram, angioplasty and stenting', '50% 50%', 170, 'contain'),
    what='During angioplasty, a specialist guides a thin catheter to the narrowed artery through a small puncture at the wrist or groin. A tiny balloon is inflated to widen the artery and press the plaque against its walls, then removed. If needed, a stent, a small mesh tube, is left in place to help keep the artery open.',
    treats='Angioplasty is usually done with an angiogram, which maps the arteries first. It is used to improve walking, relieve pain at rest, and help wounds heal by improving blood flow.',
    fit=('Is it right for me?', 'Treatment may be recommended when PAD limits your daily activities despite walking exercise and medicine, or when there is pain at rest or a wound that will not heal. Your physician will discuss the location of the narrowing and all options, including surgery.'),
    box=('Your medicines matter', 'After a stent, you will usually take blood-thinning medicines such as aspirin and another antiplatelet drug. Do not stop them unless your heart or vascular doctor tells you to, even for another procedure.'),
    before=CATH_BEFORE, during=['Numbing medicine is given at the puncture site, and you receive medicine to help you relax.', 'You may feel pressure when the balloon is inflated.', 'The procedure often takes 1 to 2 hours, plus recovery time.'],
    after=['Many people go home the same day; some stay overnight.', 'Someone must drive you home.', 'Follow-up ultrasound checks that the artery stays open.'],
    home=['Walk as advised; a regular walking program helps keep arteries open.', 'Avoid heavy lifting and strenuous activity for a few days.', 'Take your blood thinners and cholesterol medicine exactly as prescribed.', 'If you smoke, quitting greatly improves how long the result lasts.'],
    side=CATH_SIDE + ['Mild leg soreness or tiredness'], rare='Rare risks include bleeding or injury at the puncture, a reaction to contrast dye, kidney injury, a blood clot, and re-narrowing of the artery over time.', call=CATH_CALL,
    pic2=None, tips=('Keeping arteries open', ['Walk most days', 'Take antiplatelet and statin medicines', 'Control blood pressure and blood sugar', 'Keep every follow-up scan'])))

H[-1].update(name='Angioplasty', what_h='What is angioplasty?',
    h1='Widening a narrowed artery with a small balloon', sub='A minimally invasive way to restore blood flow through a narrowed artery, without open surgery.',
    cond=dict(H[-1]['cond'], img=None),
    visual=('wide', 'angioplasty-how.png', 'Three steps: plaque buildup narrows the channel for blood flow; a small balloon is inflated to press plaque against the wall and widen the artery; the balloon is deflated and removed, leaving a wider channel for blood flow', 'How angioplasty works · Simplified illustration, not to scale · Individual results vary'), wide_w=640,
    what='During angioplasty, a specialist guides a thin catheter to the narrowed artery through a small puncture at the wrist or groin. A tiny balloon is inflated to press the plaque against the artery wall and widen the channel, then deflated and removed. Sometimes a stent is also placed to help keep the artery open; it has its own handout.',
    box=('Done with an angiogram', 'An angiogram maps the blockage first, and treatment usually happens in the same session. Plan as you would for an angiogram: fasting instructions, a medicine review and a ride home.'),
    home=['Walk as advised; a regular walking program helps keep arteries open.', 'Avoid heavy lifting and strenuous activity for a few days.', 'Take your blood thinners and cholesterol medicine exactly as prescribed.', 'If you smoke, quitting greatly improves how long the result lasts.'])

import copy
H.append(copy.deepcopy(H[-1]))
H[-1].update(file='PatEdStent', key='stenting', short='Stenting', name='Stenting', what_h='What is a stent?',
    h1='Helping keep a narrowed artery open', sub='A small mesh tube placed inside the artery supports it after it is widened.',
    visual=('wide', 'stent-how.png', 'Three steps: plaque buildup narrows the channel for blood flow; a balloon expands a small metal mesh stent inside the artery; the catheter is removed and the stent stays in place to help keep the artery open', 'How stenting works · Balloon-expandable stent shown · Simplified illustration, not to scale · Individual results vary'),
    what='A stent is a small mesh tube, usually made of metal. Through a small puncture at the wrist or groin, the specialist guides it on a catheter to the narrowed area, often right after angioplasty. The stent is expanded against the artery wall, by a balloon or on its own, and stays in place permanently to help keep the artery open. Some stents are coated with medicine that helps prevent re-narrowing.',
    treats='A stent may be used when an artery narrows again right after angioplasty, when the artery wall is torn or very stiff, or in places where a stent tends to last longer.',
    fit=('Is it right for me?', 'Your physician decides during the procedure whether a stent is needed, based on how the artery responds to angioplasty and where the narrowing is. Ask beforehand how likely a stent is for you.'),
    box=('Your medicines matter', 'After a stent, you will usually take blood-thinning medicines such as aspirin and another antiplatelet drug. Do not stop them unless your heart or vascular doctor tells you to, even for another procedure.'),
    during=['Numbing medicine is given at the puncture site, and you receive medicine to help you relax.', 'You may feel pressure while the stent is expanded.', 'The procedure often takes 1 to 2 hours, plus recovery time.'],
    after=['Many people go home the same day; some stay overnight.', 'Someone must drive you home.', 'Follow-up ultrasound checks that the stent stays open.'],
    home=['Take antiplatelet medicines every day, exactly as prescribed.', 'Walk as advised; a regular walking program helps keep arteries open.', 'Avoid heavy lifting and strenuous activity for a few days.', 'Tell every doctor and dentist that you have a stent.'],
    rare='Rare risks include bleeding or injury at the puncture, a reaction to contrast dye, kidney injury, a blood clot in the stent, and re-narrowing inside the stent over time.',
    tips=('Living with a stent', ['Never stop blood thinners on your own', 'Carry your stent card if you were given one', 'Keep every follow-up scan', 'Walking and not smoking help it last']))

H.append(dict(file='PatEdAtherectomy', key='atherectomy', short='Atherectomy', name='Atherectomy', group='Arteries', kind='procedure', what_h='What is atherectomy?',
    h1='Removing plaque from inside a blocked artery', sub='A catheter-based device clears hardened plaque so blood can flow again.',
    cond=dict(h='When plaque hardens', p='In peripheral artery disease, plaque narrows the arteries to the legs. Some plaque becomes hard or calcified and does not respond well to a balloon alone. Symptoms of PAD can include:',
        signs=['Leg pain or cramping when walking', 'Foot pain at rest, often at night', 'Slow-healing sores on the feet', 'Cold or discolored feet', 'Weak foot pulses', 'Numbness or tired legs'],
        img='pad-arteries.jpg', alt='A healthy artery beside an artery narrowed by plaque', cap='Healthy artery (left) and an artery narrowed by plaque (right)'),
    visual=('svg', diag_athero),
    what='Atherectomy uses a thin catheter with a tiny cutting, sanding or laser tip to remove plaque from inside the artery. The specialist guides it to the blockage through a small puncture at the wrist or groin, using X-ray and contrast dye. It is often combined with balloon angioplasty, and sometimes a stent.',
    treats='Atherectomy can help treat blockages that are long, hard or in places where a stent is less suitable, such as near joints.',
    fit=('Is it right for me?', 'It may be recommended when PAD limits walking despite exercise and medicine, or causes pain at rest or a slow-healing wound. Your physician will explain why atherectomy is suggested for your blockage and the alternatives.'),
    box=('Done with an angiogram', 'An angiogram is performed first to map the blockage. Treatment usually happens in the same session, so plan as you would for an angiogram: fasting instructions, medicine review and a ride home.'),
    before=CATH_BEFORE, during=['Numbing medicine is given at the puncture site, and you receive medicine to help you relax.', 'You may feel pressure but should not feel the device working.', 'The procedure often takes 1 to 2 hours, plus recovery time.'],
    after=['Many people go home the same day; some stay overnight.', 'Someone must drive you home.', 'Follow-up ultrasound checks blood flow.'],
    home=['Walk as advised, building up gradually.', 'Avoid heavy lifting and strenuous activity for a few days.', 'Take blood thinners and cholesterol medicine as prescribed.', 'Check your feet daily and keep wounds clean.'],
    side=CATH_SIDE + ['Mild leg soreness'], rare='Rare risks include bleeding or injury at the puncture, damage to the artery wall, small pieces of plaque traveling downstream, a reaction to contrast dye, and re-narrowing over time.', call=CATH_CALL,
    pic2=None, tips=('Keeping arteries open', ['Walk most days', 'Take antiplatelet and statin medicines', 'Do not smoke', 'Keep every follow-up visit'])))

H[-1].update(visual=('wide', 'atherectomy-how.png', 'Three steps: plaque buildup narrows the artery and limits blood flow; a specialized catheter with an atherectomy device removes or reduces the plaque; a wider channel can help improve blood flow', 'How atherectomy works · Simplified illustration, not to scale · Individual results vary'),
    cond=dict(H[-1]['cond'], img=None), wide_w=640)

H.append(dict(file='PatEdWoundCare', key='wound-care', short='Foot wound care', name='Foot wound care', group='Arteries', kind='procedure', what_h='How we treat foot wounds',
    h1='Helping a stubborn foot wound heal', sub='A team approach that treats the wound and the circulation problem behind it.',
    cond=dict(h='Why do some foot wounds not heal?', p='Healing needs good blood flow, oxygen and protection from pressure and infection. Poor circulation from artery disease, leaking veins, diabetes and nerve damage can all keep a wound from closing. Warning signs include:',
        signs=['A sore that has not improved in 2 weeks', 'A wound on the toes, heel or ankle', 'Black, gray or yellow tissue in the wound', 'Drainage, odor or spreading redness', 'Swelling or darkened skin around the ankle', 'Numbness, so you may not feel the wound'],
        img='circulation.jpg', alt='Diagram of arteries and veins carrying blood to and from the legs', cap='Healing depends on blood flow in arteries and veins'),
    visual=None, keyfacts=('Our wound care approach', ['Check circulation with ABI and ultrasound', 'Clean the wound and remove unhealthy tissue', 'Choose dressings that fit the wound', 'Take pressure off the area (offloading)', 'Treat infection and swelling', 'Restore blood flow when arteries are blocked']),
    what='Wound care at our practice starts by finding out why the wound is not healing. We check the circulation, then treat the wound itself with cleaning, removal of dead tissue (debridement), dressings and pressure relief. When narrowed arteries or leaking veins are part of the problem, treating them can be the step that lets the wound finally close.',
    treats='For qualifying wounds, treatments may also include compression for vein-related ulcers and hyperbaric oxygen therapy. Your care team will explain each part of the plan.',
    fit=('Who should be seen?', 'Anyone with a foot or leg wound that is not improving, especially people with diabetes, peripheral artery disease, vein disease or reduced feeling in the feet. Early care lowers the risk of infection and serious complications.'),
    box=('Visits add up to healing', 'Wounds often need regular visits, sometimes weekly, to clean, measure and adjust treatment. Keeping each appointment and following home care makes a real difference.'),
    before=['Bring a list of medicines, including diabetes medicines and blood thinners.', 'Wear shoes that are easy to remove.', 'Bring any recent test results or imaging.'],
    during=['We measure and photograph the wound to track progress.', 'Circulation tests may be done the same day or scheduled soon after.', 'The wound is cleaned and dressed; numbing medicine is used if needed.'],
    after=['You receive instructions for dressing changes.', 'We schedule follow-up visits and any needed tests or procedures.', 'Your primary care provider is kept informed.'],
    home_h='Caring for your wound at home', home=['Keep the dressing clean and dry, and change it exactly as instructed.', 'Stay off the foot or use the offloading shoe or device you were given.', 'Check both feet every day; never walk barefoot.', 'Keep blood sugar in your target range, and do not smoke.'],
    side=['Mild soreness after cleaning or debridement', 'Some drainage on the dressing as the wound heals'],
    rare='Wounds can become infected or worsen despite treatment, especially with poor circulation or high blood sugar. Early reporting of changes helps prevent serious complications.',
    call=['Spreading redness, warmth or swelling', 'Fever, chills, foul odor or increasing drainage', 'New black skin or a foot that turns cold, pale or very painful'],
    pic2=None, tips=('Daily foot check', ['Look at the tops, bottoms and between the toes', 'Use a mirror or ask for help', 'Report cuts, blisters or color changes early'])))

# ---------------- veins ----------------
def vein(h, **over):
    d = dict(file=h['file'].replace('VeinEd', 'PatEd'), key=h['key'], short=h['short'], name=h['name'], group='Veins', kind='procedure', h1=h['h1'], sub=h['sub'],
        cond=dict(h='Why do veins cause leg problems?', p='Veins carry blood back up to your heart. Tiny one-way valves inside them keep blood from flowing backward. When those valves weaken, blood leaks back and pools in the leg. This is called venous insufficiency, or reflux. Common signs include:',
                  signs=V.COMMON_SYMPTOMS, img='vein-valves.jpg', alt='Inside a vein: a healthy valve closes to keep blood moving up, while a weak valve lets blood leak back and pool', cap='Healthy valve (left) and weak valve (right)'),
        visual=('svg', h['diagram']), what=h['what'], treats=h['treats'],
        fit=('Is it right for me?', 'Treatment may be an option if you have symptoms like those above and an ultrasound shows a leaking vein. Your specialist will recommend the approach that fits your veins, your health and your goals. Other options may include compression stockings, a different vein procedure, or a combination of treatments.'),
        box=('Your visit starts with an ultrasound', 'A painless duplex ultrasound shows which veins are leaking. Many insurance plans require documented symptoms and a trial of compression stockings before approving treatment. Our team will check your coverage.'),
        cosmetic=h.get('cosmetic'), before=h['before'], during=h['during'], after=h['after'], home=h['home'], side=h['side'], rare=h['rare'], call=VEIN_CALL,
        pic2=('vein-closure.jpg', 'Before treatment a faulty vein lets blood pool; after treatment the problem vein is closed and blood returns through healthy veins', 'Before and after: blood reroutes through healthy veins') if h['closure'] else None,
        tips=None if h['closure'] else ('Getting the best result', ['Plan for more than one session', 'Results appear gradually; new spider veins can form over time', 'Treating a leaking deeper vein first can help results last']))
    d.update(over)
    return d

VH = {h['key']: h for h in V.H}
H.append(vein(VH['rfa']))
H[-1].update(visual=('wide', 'rfa-how.png', 'Three steps: ultrasound guides the RFA catheter and local anesthetic numbs the area around the vein; controlled radiofrequency heat shrinks the vein wall as the catheter is withdrawn in stages; the closed vein is bypassed as blood flows through a nearby healthy vein', 'How RFA works · Simplified illustration, not to scale'),
    cond=dict(H[-1]['cond'], img=None), wide_w=580, what_h='What is RFA?',
    what_short='Guided by ultrasound, a vein specialist places a thin catheter into the faulty vein through a small needle entry, and numbing medicine is placed along the vein. The catheter tip delivers controlled heat that seals the vein as it is slowly pulled back. Blood then flows through nearby healthy veins, and the closed vein is gradually absorbed. RFA is usually used for the larger leaking veins under the skin (the saphenous veins).',
    fit=('Is it right for me?', 'Treatment may be an option if you have symptoms like these and an ultrasound shows a leaking vein. Your specialist will recommend the approach that fits your veins and your goals.'),
    box=('Your visit starts with an ultrasound', 'A painless duplex ultrasound shows which veins are leaking. Many plans require documented symptoms and a trial of compression stockings first; our team checks your coverage.'))
H.append(vein(VH['venaseal']))
H[-1].update(visual=('wide', 'venaseal-how.png', 'Three steps: ultrasound guides a thin catheter into the affected vein; small amounts of medical adhesive and gentle pressure bring the vein walls together; the sealed vein closes and blood flows through a nearby healthy vein', 'How VenaSeal works · Simplified illustration, not to scale'),
    cond=dict(H[-1]['cond'], img=None), wide_w=590, sub='A non-heat treatment that closes the faulty vein with medical adhesive.',
    what_short='Guided by ultrasound, the specialist places a thin catheter into the faulty vein through one small needle entry. Small amounts of medical adhesive are placed inside the vein while gentle pressure on the skin holds the walls together. The vein is sealed shut, and blood flows through nearby healthy veins. Because no heat is used, numbing along the whole vein is not needed.',
    fit=('Is it right for me?', 'Treatment may be an option if you have symptoms like these and an ultrasound shows a leaking vein. VenaSeal is not used in people allergic to the adhesive.'),
    box=('Your visit starts with an ultrasound', 'A painless duplex ultrasound shows which veins are leaking. Many plans require documented symptoms and a trial of compression stockings first; our team checks your coverage.'))
H.append(vein(VH['varithena'], visual=('wide', 'varithena-how.png', 'Three steps: a small needle or catheter injects microfoam into the vein; the foam displaces blood and contacts the vein lining; the treated vein closes and blood flows through a nearby healthy vein', 'How Varithena works · Simplified illustration, not to scale')))
H[-1]['cond'] = dict(H[-1]['cond'], img=None)
H[-1]['sub'] = 'A non-heat treatment for leaking and twisting veins.'
H[-1]['fit'] = ('Is it right for me?', 'Treatment may be an option if you have symptoms like these and an ultrasound shows a leaking vein. Your specialist will recommend the approach that fits your veins and your goals.')
H[-1]['box'] = ('Your visit starts with an ultrasound', 'A painless duplex ultrasound shows which veins are leaking. Many plans require documented symptoms and a trial of compression stockings first; our team checks your coverage.')
H[-1]['what_short'] = 'Varithena is a prescription medicine made as a fine microfoam. Guided by ultrasound, the specialist injects it into the faulty vein through a small needle or catheter. The foam pushes the blood out and irritates the vein lining so the vein closes, and blood flows through nearby healthy veins. It can treat leaking saphenous veins and twisting varicose veins that a catheter cannot easily follow.'
H.append(vein(VH['sclero'], name='Sclerotherapy', short='Sclerotherapy', what_h='What is sclerotherapy?'))
H[-1].update(visual=('wide', 'sclero-how.png', 'Three steps: a fine needle delivers a treatment solution directly into a small surface vein; the vein walls stick together, closing the treated vein; treated veins gradually fade over weeks to months', 'How sclerotherapy works · Simplified illustration, not to scale · Individual results vary · More than one treatment may be needed'),
    cond=dict(h='What are spider veins?', p='Spider veins are small red, blue or purple veins close to the surface of the skin. Small varicose veins are slightly larger and may bulge a little. They can be a cosmetic concern, and some people also notice aching, itching or burning over them. Common reasons they appear include:',
              signs=['Family history of vein problems', 'Standing or sitting for long periods', 'Pregnancy and hormone changes', 'Getting older', 'Weight gain', 'Past leg injury or vein treatment'], img=None),
    wide_w=640,
    what_short='During sclerotherapy, a specialist injects a medicine called a sclerosant into small surface veins through a very fine needle. The medicine irritates the vein lining so the walls stick together and the vein closes. Over the following weeks, the body absorbs the treated vein and it fades from view. Larger or deeper veins may need ultrasound-guided foam sclerotherapy, which has its own handout.',
    treats='Sclerotherapy treats spider veins and small varicose veins. It is also often used after a larger vein has been closed to clear the remaining surface veins.',
    fit=('Is it right for me?', 'Sclerotherapy may be a good fit for spider veins and small surface veins. If you also have symptoms such as aching or swelling, an ultrasound may be recommended first to check for a leaking deeper vein, since treating it first can help results last.'),
    box=('A short office visit', 'Most sessions take 15 to 45 minutes, and you can walk right away. Our team will review any costs with you before treatment.'))

def diag_ugfs():
    s = V.skin_and_vein()
    s += '<path d="M10 82 C 80 76, 140 86, 190 84 L 190 120 C 140 126, 80 118, 10 124 Z" fill="#F4F7FC" stroke="#24408A" stroke-width="1.4"/>'
    import random
    random.seed(7)
    for _ in range(70):
        x = random.uniform(16, 186); y = random.uniform(88, 118); r = random.uniform(1.6, 4.2)
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#FFFFFF" stroke="#9FB2D9" stroke-width=".8"/>'
    # ultrasound probe on the skin
    s += '<rect x="214" y="4" width="56" height="30" rx="7" fill="#E4E8F0" stroke="#6B768C" stroke-width="1.4"/><rect x="230" y="-6" width="24" height="12" rx="3" fill="#C9D0DC" stroke="#6B768C"/>'
    s += '<path d="M222 36 L 196 140 L 288 140 L 262 36 Z" fill="#7FD3E0" opacity=".22"/>'
    # needle into the vein
    s += '<path d="M70 0 L 92 88" stroke="#3A3F4B" stroke-width="3" stroke-linecap="round"/><rect x="50" y="-4" width="34" height="14" rx="3" transform="rotate(14 67 3)" fill="#DDE3EE" stroke="#6B768C"/>'
    s += lab(98, 26, 'Needle', 'start')
    s += lab(208, 56, 'Ultrasound probe', 'end')
    s += lab(12, 150, 'Foam fills the vein and pushes blood out', 'start', NAVY)
    s += lab(255, 108, 'Larger vein', 'middle', '#FFFFFF')
    return frame(s, 'Ultrasound-guided foam sclerotherapy: foam is injected into a larger vein while ultrasound shows its position')

H.append(vein(dict(file='VeinEdUGFS', key='ugfs', short='Foam sclerotherapy', name='Ultrasound-guided foam sclerotherapy',
    h1='Closing larger leaking veins with a guided foam', sub='An in-office treatment for varicose veins that are too deep or too large for standard sclerotherapy.',
    what='Ultrasound-guided foam sclerotherapy (UGFS) uses the same kind of medicine as sclerotherapy, mixed into a foam. While watching on ultrasound, the specialist injects the foam into a larger or deeper vein through a small needle. The foam pushes blood out of the vein and irritates its lining so the vein closes. Blood then flows through nearby healthy veins, and the closed vein is gradually absorbed.',
    treats='UGFS can treat varicose veins below the skin surface that cannot be seen well, veins that return after earlier treatment, and branches left after a larger vein has been closed.',
    diagram=diag_ugfs, closure=True,
    before=['An ultrasound maps the leaking veins before treatment.', 'Tell us about allergies, blood thinners, any history of blood clots or migraine, and if you are pregnant.', 'Bring or plan to buy prescribed compression stockings.'],
    during=['The treatment is done in the office and usually takes 20 to 45 minutes.', 'You may feel a small pinch with each injection.', 'Ultrasound is used throughout to guide the needle and watch the foam.'],
    after=['You can walk right away and return to most daily activities.', 'Treated veins close over the next several weeks.', 'A follow-up ultrasound may check the result, and more sessions may be needed.'],
    home=['Wear compression stockings as directed, often for 1 to 2 weeks.', 'Walk at least 10 minutes several times a day.', 'Avoid heavy exercise, hot tubs and long periods of sitting for a few days, as advised.', 'Firm, tender lumps along treated veins are common and usually soften over weeks.'],
    side=['Bruising or tenderness at injection sites', 'Firm, tender areas along the vein that fade over weeks', 'Brown staining over treated veins, which usually fades'],
    rare='Rare risks include a blood clot in a deep vein, an allergic reaction, a skin sore at an injection site, and brief vision changes or headache.')))
H[-1].update(what_h='What is foam sclerotherapy?',
    h1='Closing larger veins with a guided foam', sub='An in-office treatment for varicose veins too deep or large for standard sclerotherapy.',
    what_short='UGFS uses the same kind of medicine as sclerotherapy, mixed into a foam. Watching on ultrasound, the specialist injects the foam into a larger or deeper vein through a small needle. The foam pushes blood out and irritates the vein lining so the vein closes, and blood flows through nearby healthy veins.',
    box=('Your visit starts with an ultrasound', 'A painless duplex ultrasound shows which veins are leaking. Many plans require documented symptoms and a trial of compression stockings first; our team checks your coverage.'),
    visual=('wide', 'ugfs-how.png', 'Three steps: ultrasound helps guide the needle into the affected vein; the treatment foam displaces blood and contacts the inner lining of the vein; the treated vein closes over time while nearby healthy veins continue carrying blood', 'How ultrasound-guided foam sclerotherapy works · Simplified illustration, not to scale · Individual results vary'),
    cond=dict(H[-1]['cond'], img=None), wide_w=620,
    fit=('Is it right for me?', 'UGFS may be an option if you have symptoms such as aching, heaviness or swelling and an ultrasound shows a leaking vein. Your specialist may recommend it alone or together with another vein procedure.'))
# ---------------- venogram and venoplasty ----------------
def _vein_tube(narrow=True):
    s = '<rect x="0" y="0" width="320" height="170" fill="#FBEFE6"/>'
    s += '<path d="M10 58 C 100 56, 130 58, 140 60 C 160 74, 180 74, 200 60 C 230 56, 280 56, 310 58 L 310 116 C 280 118, 230 118, 200 114 C 180 100, 160 100, 140 114 C 130 116, 100 118, 10 116 Z" fill="url(#vb)" stroke="#24408A" stroke-width="1.4"/>' if narrow else ''
    return s

def diag_venogram():
    s = _vein_tube()
    # artery crossing over the vein, pressing on it
    s += '<path d="M150 0 C 160 40, 180 60, 170 87 C 160 120, 185 140, 190 170" fill="none" stroke="#D9473C" stroke-width="22" stroke-linecap="round" opacity=".9"/>'
    # contrast dye in the vein (dark) up to the narrowing
    s += '<path d="M10 66 C 80 64, 120 66, 138 68 L 138 106 C 120 108, 80 110, 10 108 Z" fill="#2A2F3A" opacity=".55"/>'
    s += '<path d="M10 87 H 60" stroke="#3A3F4B" stroke-width="5" stroke-linecap="round"/>'
    s += lab(12, 48, 'Catheter and contrast dye', 'start', NAVY)
    s += lab(202, 22, 'Artery pressing on vein', 'start', '#9E2A22')
    s += lab(250, 92, 'Vein', 'middle', '#FFFFFF')
    s += lab(150, 140, 'Narrowed area', 'end', NAVY) + '<path d="M152 136 L 166 104" stroke="#16306E" stroke-width="1.4"/>'
    return frame(s, 'Venogram: contrast dye and X-ray show a narrowed or blocked vein')

def diag_venoplasty():
    s = '<rect x="0" y="0" width="320" height="170" fill="#FBEFE6"/>'
    s += '<path d="M10 58 C 120 56, 240 56, 310 58 L 310 116 C 240 118, 120 118, 10 116 Z" fill="url(#vb)" stroke="#24408A" stroke-width="1.4"/>'
    s += '<path d="M10 87 H 120" stroke="#3A3F4B" stroke-width="5" stroke-linecap="round"/>'
    s += '<rect x="120" y="66" width="110" height="42" rx="21" fill="#DCE6F5" stroke="#6B768C" stroke-width="1.4" opacity=".95"/>'
    for x in range(126, 230, 13):
        s += f'<path d="M{x} 66 L {x+13} 108 M{x+13} 66 L {x} 108" stroke="#7D8698" stroke-width="1.2"/>'
    s += '<path d="M230 87 L 244 87" stroke="#3A3F4B" stroke-width="3" stroke-linecap="round"/>'
    s += lab(175, 46, 'Balloon and stent widen the vein', 'middle', NAVY)
    s += lab(60, 140, 'Catheter', 'middle', NAVY)
    s += lab(270, 92, 'Vein', 'middle', '#FFFFFF')
    s += lab(175, 160, 'The stent stays to hold the vein open', 'middle', NAVY)
    return frame(s, 'Venoplasty: a balloon widens a narrowed vein, and a stent may be placed to keep it open')

OBSTRUCT_COND = dict(h='When a large vein is narrowed', p='The large veins in the pelvis and abdomen carry blood from the legs back to the heart. They can be narrowed by an artery pressing on them (May-Thurner syndrome) or scarred after a blood clot. Blood then backs up in the leg. Signs can include:',
    signs=['Swelling in one leg, often the left', 'Heaviness or aching that worsens with standing', 'Leg pain or tightness when walking', 'A past blood clot (DVT) in the leg', 'Varicose veins that return after treatment', 'Skin darkening or a sore near the ankle'], img=None)

H.append(dict(file='PatEdVenogram', key='venogram', short='Venogram', name='Venogram', group='Tests', kind='procedure', what_h='What is a venogram?',
    h1='A detailed map of your veins', sub='An X-ray test with contrast dye that shows where a vein is narrowed or blocked.',
    cond=OBSTRUCT_COND, visual=('svg', diag_venogram),
    what='During a venogram, a specialist places a thin tube called a catheter into a vein, often behind the knee or in the groin, through a small needle puncture. Contrast dye is injected, and X-ray images show the dye flowing through your veins. A tiny ultrasound camera inside the vein (IVUS) may also be used to measure narrowing more precisely.',
    treats='If a significant narrowing is found, it can often be treated in the same procedure with venoplasty and a vein stent. Your physician will talk with you about this possibility beforehand.',
    fit=('Why might I need this test?', 'A venogram is usually recommended when symptoms such as one-sided leg swelling continue and an ultrasound or other scan suggests a narrowed or blocked vein in the pelvis or abdomen.'),
    box=('Tell us about allergies and kidneys', 'Contrast dye can affect the kidneys and, rarely, cause an allergic reaction. Tell us about any dye allergy, kidney disease or diabetes medicines before your procedure, and we will plan around them.'),
    before=CATH_BEFORE, during=['You may lie on your stomach if the vein behind the knee is used.', 'Numbing medicine is given at the puncture site, and you receive medicine to help you relax.', 'The test usually takes about an hour, plus recovery time.'],
    after=['Pressure seals the puncture; you rest for a short time.', 'You go home the same day if no treatment was needed.', 'Someone must drive you home.'],
    home=['Drink plenty of fluids to help clear the dye, unless told to limit fluids.', 'Avoid heavy lifting and strenuous activity for a day or two.', 'Keep the puncture site clean and dry; you may shower the next day unless told otherwise.', 'Do not stop blood thinners or other prescribed medicines unless your doctor tells you to.'],
    side=['Bruising or a small lump at the puncture site', 'Soreness behind the knee or in the groin for a few days'],
    rare='Rare risks include an allergic reaction to the dye, kidney injury, bleeding at the puncture, a blood clot, and infection.', call=VEIN_CALL,
    pic2=None, tips=('Good to know', ['Treatment may happen in the same visit', 'Ask what the images showed before you leave', 'Keep your follow-up visit'])))

H.append(dict(file='PatEdVenoplasty', key='venoplasty', short='Venoplasty', name='Venoplasty and vein stenting', group='Veins', kind='procedure', what_h='What is venoplasty?',
    h1='Reopening a narrowed vein to improve blood flow', sub='A balloon widens the vein, and a stent is often placed to help keep it open.',
    cond=OBSTRUCT_COND, visual=('svg', diag_venoplasty),
    what='Venoplasty is done during a venogram. Through a small puncture, often behind the knee or in the groin, the specialist guides a catheter to the narrowed vein. A balloon is inflated to widen it. Because large veins tend to narrow again, a vein stent, a mesh tube, is often placed to hold the vein open. A tiny ultrasound camera (IVUS) helps choose the stent size and position.',
    treats='Venoplasty and stenting are used for narrowing of the large pelvic veins, such as May-Thurner syndrome or scarring after a clot. The goal is less swelling, aching and heaviness, and better healing of skin changes or sores.',
    fit=('Is it right for me?', 'Treatment may be recommended when leg swelling or pain affects daily life despite compression and other care, and a venogram or IVUS confirms a significant narrowing. Your physician will discuss the benefits, risks and alternatives.'),
    box=('Your medicines matter', 'After a vein stent, you will usually take a blood thinner or antiplatelet medicine for a period of time. Do not stop it unless your vascular doctor tells you to.'),
    before=CATH_BEFORE, during=['Numbing medicine is given at the puncture site, and you receive medicine to help you relax or sleep.', 'You may feel pressure or an ache in the back or pelvis when the balloon is inflated.', 'The procedure often takes 1 to 2 hours, plus recovery time.'],
    after=['Many people go home the same day; some stay overnight.', 'Someone must drive you home.', 'Follow-up ultrasound checks that the stent stays open.'],
    home=['Take blood thinners exactly as prescribed.', 'Walk several times a day to keep blood moving.', 'Wear compression stockings if advised.', 'Avoid heavy lifting and strenuous activity for about a week, as advised.'],
    side=['Bruising or soreness at the puncture site', 'Back or pelvic aching for a few days as the stent settles'],
    rare='Rare risks include bleeding, a blood clot in the stent or leg veins, movement of the stent, a reaction to contrast dye, and re-narrowing over time.', call=VEIN_CALL,
    pic2=None, tips=('Getting the best result', ['Never stop blood thinners on your own', 'Keep every follow-up scan', 'Stay active and keep a healthy weight'])))

H.append(vein(dict(file='VeinEdPhlebectomy', key='phlebectomy', short='Phlebectomy', name='Ambulatory phlebectomy',
    h1='Removing bulging varicose veins through tiny openings', sub='An in-office treatment for ropy surface veins, often paired with vein closure.',
    what='During ambulatory phlebectomy, the specialist marks the bulging veins while you stand, then numbs the skin. Through tiny openings a few millimeters long, a small hook gently removes sections of the vein. The openings are so small that stitches are usually not needed, and blood flows through healthier veins.',
    treats='Phlebectomy treats bulging varicose veins close to the skin surface. It is often done after, or along with, a procedure that closes the leaking deeper vein feeding them.',
    diagram=diag_phleb, closure=False,
    before=['An ultrasound maps your veins, and the veins to remove are marked.', 'Tell us about blood thinners, allergies and any history of blood clots.', 'Bring or plan to buy prescribed compression stockings.'],
    during=['The procedure is done in the office and usually takes 30 to 60 minutes.', 'Numbing medicine is injected along the marked veins.', 'You stay awake; most people feel pressure or tugging, not pain.'],
    after=['You walk out the same day with a compression wrap or stocking.', 'Most people return to normal activities within a day or two.', 'We check your leg at a follow-up visit.'],
    home=['Wear compression as directed, often for about 1 to 2 weeks.', 'Walk several times a day.', 'Avoid strenuous exercise and heavy lifting for about a week, or as advised.', 'Keep the small openings clean and dry until they close.'],
    side=['Bruising and tenderness along the treated veins', 'Small lumps or firmness under the skin that soften over weeks', 'Small patches of numbness that usually improve'],
    rare='Rare risks include infection, bleeding, nerve irritation, small scars and a blood clot.'),
    what_h='What is phlebectomy?', tips=('Getting the best result', ['Small marks fade over weeks to months', 'Wear compression as directed', 'Treating the feeding vein helps results last'])))

H[-1].update(visual=('wide', 'phlebectomy-how.png', 'Three steps: local anesthetic numbs the area and tiny skin openings are made; a small hook removes the bulging vein in sections through these openings; small dressings and a compression wrap support recovery, and stitches are usually not needed', 'Ambulatory phlebectomy · Simplified illustration, not to scale'),
    cond=dict(H[-1]['cond'], img=None), wide_w=580,
    what_short='The specialist marks the bulging veins while you stand, then numbs the skin. Through tiny openings a few millimeters long, a small hook gently removes sections of the vein. Stitches are usually not needed. Phlebectomy is often done after, or along with, a procedure that closes the leaking deeper vein feeding the bulging veins.',
    fit=('Is it right for me?', 'Phlebectomy may be an option for bulging varicose veins close to the skin surface. Your specialist will recommend the approach that fits your veins and your goals.'),
    box=('Your visit starts with an ultrasound', 'A painless duplex ultrasound shows which veins are leaking. Many plans require documented symptoms and a trial of compression stockings first; our team checks your coverage.'))

# ---------------- embolization ----------------
H.append(dict(file='PatEdGAE', key='gae', short='GAE', name='Genicular artery embolization (GAE)', group='Joint pain', kind='procedure',
    h1='Easing knee arthritis pain without replacing the joint', sub='A minimally invasive procedure that targets inflamed blood vessels around the knee.',
    cond=dict(h='Why does knee arthritis hurt?', p='Osteoarthritis wears down the cartilage and inflames the lining of the knee. That inflammation drives the growth of abnormal small blood vessels, which bring more inflammation and pain-sensing nerve fibers. Signs include:',
        signs=['Knee pain with walking, stairs or standing', 'Stiffness after rest or in the morning', 'Swelling or a feeling of grinding', 'Pain that limits sleep or activity', 'Little relief from medicine, therapy or injections', 'Being told you may need a knee replacement'],
        img='healthy-vs-painful-joint.jpg', alt='A healthy knee joint beside an inflamed, arthritic knee', cap='Healthy knee (left) and an inflamed, arthritic knee (right)'),
    visual=('stages', [PAIN['knee'], 'step-treatment.jpg', GOAL['knee']], 'knee', 'How GAE works'),
    what='GAE is an image-guided procedure. Through a small puncture at the groin or wrist, a specialist guides a thin catheter to the genicular arteries, the small arteries around the knee, and delivers microscopic particles that reduce blood flow to the abnormal vessels linked to inflammation. The goal is less pain and better function, without replacing the joint.',
    treats='GAE is most often considered for adults with mild to moderate knee osteoarthritis whose pain continues despite medicine, therapy or injections. It does not regrow cartilage or cure arthritis, and some people still need a knee replacement later.',
    fit=('Is it right for me?', 'A consultation reviews your X-rays or MRI, how pain limits your day, and what you have tried. GAE may also be considered if you are not ready for, or not a good candidate for, surgery, or have pain after a knee replacement.'),
    box=EMB_BOX, before=EMB_BEFORE, during=EMB_DURING, after=EMB_AFTER, home=EMB_HOME, side=EMB_SIDE, rare=EMB_RARE, call=EMB_CALL,
    pic2=None, tips=('Measuring success', ['Name one activity you want back, such as walking farther', 'Keep strengthening exercises going', 'Improvement can build over several weeks'])))

H[-1].update(visual=('wide', 'gae-how.png', 'Three steps: an inflamed knee lining (synovium) may develop abnormal small blood vessels; a tiny microcatheter delivers embolic particles into selected abnormal vessels; the goal is less inflammation, less knee pain and more comfortable movement', 'How GAE works · Simplified illustration, not to scale · Individual results vary'),
    cond=dict(H[-1]['cond'], img=None), wide_w=560, what_h='What is GAE?',
    what_short='GAE is an image-guided procedure. Through a small puncture at the groin or wrist, a specialist guides a thin catheter to the small arteries around the knee and delivers microscopic particles that reduce blood flow to the abnormal vessels linked to inflammation. The goal is less pain and better function.')

H.append(dict(file='PatEdPFE', key='pfe', short='PFE', name='Plantar fascia embolization (PFE)', group='Joint pain', kind='procedure',
    h1='Relief for heel pain that will not go away', sub='A minimally invasive option for long-lasting plantar fasciitis.',
    cond=dict(h='What is plantar fasciitis?', p='The plantar fascia is a thick band of tissue along the bottom of the foot. When it becomes irritated and inflamed, it causes heel pain. Most cases improve with time and home care, but some last many months. Signs include:',
        signs=['Sharp heel pain with the first steps in the morning', 'Pain after standing or sitting for a while', 'Pain that worsens after activity', 'Tenderness on the bottom of the heel', 'Little relief from stretching, inserts or injections', 'Pain lasting several months or longer'],
        img='render-heel.png', alt='Illustration of the foot with the inflamed heel area highlighted', cap='Inflammation where the plantar fascia meets the heel', pos='60% 60%'),
    visual=('stages', ['embolization-step1.png', 'embolization-step2.png', 'embolization-step3.png'], 'heel', 'How embolization works'),
    what='Plantar fascia embolization is an image-guided procedure. Through a small puncture, a specialist guides a thin catheter to the small arteries of the heel and delivers microscopic particles that reduce blood flow to abnormal vessels linked to chronic inflammation. The goal is less heel pain and easier walking.',
    treats='PFE is considered for heel pain from plantar fasciitis that continues despite stretching, supportive shoes, inserts, therapy or injections.',
    fit=('Is it right for me?', 'Your evaluation confirms the diagnosis and checks for other causes of heel pain, such as a stress fracture or a pinched nerve. PFE may be an option if conservative care has not helped enough after several months.'),
    box=EMB_BOX, before=EMB_BEFORE, during=EMB_DURING, after=EMB_AFTER, home=EMB_HOME[:2] + ['Keep stretching and wearing supportive shoes as advised.', 'Mild heel soreness for a few days is common.'], side=EMB_SIDE, rare=EMB_RARE, call=EMB_CALL,
    pic2=None, tips=('Measuring success', ['Track your first-step pain each morning', 'Keep stretching the calf and foot', 'Improvement can build over several weeks'])))

H[-1].update(visual=('wide', 'pfe-how.png', 'Three steps: abnormal small blood vessels may develop near the painful plantar fascia at the heel; a tiny microcatheter delivers embolic material into selected abnormal vessels; the goal is reduced abnormal blood flow, less heel pain and more comfortable walking', 'How plantar fascia embolization works · Simplified illustration, not to scale · Individual results vary'),
    cond=dict(H[-1]['cond'], img=None), wide_w=640, what_h='What is PFE?')

H.append(tame('hip', 'hip', 'Hip', 'Hip pain slowing you\u00a0down?', 'A minimally invasive option for persistent hip pain from arthritis or inflammation.',
    'Arthritis and chronic inflammation in and around the hip can cause pain that makes walking, sleeping and getting up from a chair harder. Abnormal small blood vessels can grow in inflamed tissue and add to the pain. Signs include:',
    ['Pain in the groin, outer hip or buttock', 'Pain when walking or climbing stairs', 'Stiffness getting out of a car or chair', 'Pain lying on the affected side', 'Limping or shorter walks', 'Being told you may need a hip replacement'],
    'photo-hip.jpg', 'easier walking and sleep', 'TAME may be an option for adults with persistent hip pain from osteoarthritis or inflammation that has not improved enough with other care. Your evaluation confirms the hip is the source of pain, since back and tendon problems can feel similar.', 'hip', '62% 40%'))
H.append(tame('shoulder', 'shoulder', 'Shoulder', 'Shoulder pain limiting your reach?', 'A minimally invasive option for persistent shoulder pain, including frozen shoulder and arthritis.',
    'Conditions such as frozen shoulder (adhesive capsulitis), tendon problems and arthritis inflame the shoulder. Abnormal small blood vessels can grow in that inflamed tissue and add to pain and stiffness. Signs include:',
    ['Pain reaching overhead or behind your back', 'Trouble dressing or fastening a seatbelt', 'Night pain, especially lying on that side', 'Stiffness that limits motion', 'Little relief from therapy or injections', 'Being told surgery is the next step'],
    'photo-shoulder-hi.jpg', 'easier reaching and dressing', 'TAME may be an option for adults with shoulder pain that persists despite therapy, medicine or injections. Your evaluation looks at the cause of pain, including tendon tears or nerve problems that need different care.', 'shoulder', '70% 35%'))
H.append(tame('hand', 'hand', 'Hand', 'Hand pain making everyday tasks harder?', 'A minimally invasive option for arthritis pain in the thumb and finger joints.',
    'Osteoarthritis in the hand often affects the base of the thumb and the finger joints. Inflamed joint lining can grow abnormal small blood vessels that add to pain. Signs include:',
    ['Pain when pinching, gripping or twisting', 'Trouble opening jars or turning keys', 'Stiff or swollen finger joints', 'Aching at the base of the thumb', 'Little relief from splints or hand therapy', 'Dropping things or weaker grip'],
    'photo-hand.jpg', 'easier gripping', 'TAME may be an option for adults with hand or thumb pain from osteoarthritis that persists despite splints, hand therapy, medicine or injections. Tingling or numbness may point to a nerve problem that needs a different evaluation.', 'hand', '60% 40%'))
H.append(tame('back', 'lower back', 'Back', 'Living with chronic low back pain?', 'A minimally invasive option for back pain from arthritis of the small spinal joints.',
    'Arthritis in the small joints of the lower spine (facet joints) and the joints where the spine meets the pelvis (sacroiliac joints) can cause ongoing inflammation and pain. Signs include:',
    ['Aching in the low back or buttock', 'Pain with standing, twisting or bending back', 'Stiffness, especially in the morning', 'Pain that mostly stays in the back', 'Little relief from therapy or medicine', 'Back pain lasting six months or longer'],
    'photo-back.jpg', 'easier standing and walking', 'TAME may be an option when exam and prior treatment point to the facet or sacroiliac joints. Shooting leg pain, numbness or weakness may point to a pinched nerve and needs a different evaluation.', 'back', '50% 30%'))
H.append(tame('wrist', 'wrist', 'Wrist', 'Wrist pain that will not settle down?', 'A minimally invasive option for persistent wrist pain from arthritis or inflammation.',
    'Arthritis, old injuries and chronic tendon inflammation can leave the wrist painful long after other symptoms settle. Abnormal small blood vessels in inflamed tissue can add to the pain. Signs include:',
    ['Pain when lifting, pushing up or turning the wrist', 'Stiffness or reduced motion', 'Swelling over the wrist', 'Pain with typing, gripping or carrying', 'Lasting pain after an old injury', 'Little relief from bracing or therapy'],
    'photo-hand.jpg', 'easier use of your hand and wrist', 'TAME may be an option for adults with wrist pain that persists despite bracing, therapy, medicine or injections. Tingling or numbness may point to carpal tunnel or another nerve problem that needs different care.', None, '50% 40%'))
H.append(tame('ankle', 'ankle', 'Ankle', 'Ankle pain keeping you off your feet?', 'A minimally invasive option for persistent ankle pain from arthritis or inflammation.',
    'Arthritis and chronic inflammation, often after an old sprain or fracture, can make the ankle painful and stiff. Abnormal small blood vessels in inflamed tissue can add to the pain. Signs include:',
    ['Pain when walking, especially on uneven ground', 'Stiffness or swelling around the ankle', 'Pain after standing for a while', 'A history of sprains or fractures', 'Little relief from bracing or therapy', 'Being told surgery is the next step'],
    'photo-ankle.jpg', 'easier walking', 'TAME may be an option for adults with ankle pain from arthritis or inflammation that persists despite bracing, therapy, medicine or injections. Your evaluation checks for other causes such as tendon tears or nerve problems.', 'ankle', '30% 75%'))
H.append(tame('elbow', 'elbow', 'Elbow', 'Elbow pain that makes gripping hurt?', 'A minimally invasive option for persistent elbow pain, including tennis elbow.',
    'Repeated strain can inflame the tendons on the outside of the elbow (tennis elbow) or the inside (golfer\'s elbow), and arthritis can affect the joint itself. Abnormal small blood vessels in the inflamed tissue can keep pain going. Signs include:',
    ['Pain on the outside or inside of the elbow', 'Pain when gripping, lifting or shaking hands', 'Weak grip', 'Pain with twisting, such as opening a door', 'Pain lasting several months', 'Little relief from rest, bracing or injections'],
    'photo-elbow.jpg', 'easier gripping and lifting', 'TAME may be an option for adults with elbow pain that persists for months despite rest, bracing, therapy or injections. Your evaluation checks for nerve or joint problems that need different care.', None, '45% 55%'))

H.append(dict(file='PatEdHAE', key='hae', short='HAE', name='Hemorrhoidal artery embolization (HAE)', group='Hemorrhoids', kind='procedure',
    h1='Treating bleeding hemorrhoids without surgery', sub='A minimally invasive procedure that reduces blood flow to internal hemorrhoids.',
    cond=dict(h='What causes hemorrhoid bleeding?', p='Hemorrhoids are cushions of blood vessels in the lower rectum. When they become enlarged, they can bleed, swell or bulge. Internal hemorrhoids are fed by small arteries. Signs include:',
        signs=['Bright red blood on toilet paper or in the bowl', 'Repeated bleeding that returns after treatment', 'Swelling or a feeling of fullness', 'Tissue that bulges out and goes back in', 'Low blood count (anemia) from bleeding', 'Little relief from fiber, creams or banding'],
        img=None),
    visual=('stages', ['embolization-step1.png', 'embolization-step2.png', 'embolization-step3.png'], 'area', 'How embolization works'),
    what='Hemorrhoidal artery embolization is an image-guided procedure. Through a small puncture at the wrist or groin, a specialist guides a thin catheter to the small arteries that supply the internal hemorrhoids and blocks them with tiny coils or particles. With less blood flow, the hemorrhoids can shrink and bleed less.',
    treats='HAE is considered for internal hemorrhoids that keep bleeding despite diet changes, medicines or office treatments, and for people who prefer or need to avoid surgery. No instruments are placed in the rectum.',
    fit=('Is it right for me?', 'Rectal bleeding has many causes, so an evaluation, often including a colonoscopy, comes first to make sure hemorrhoids are the source. Your physician will discuss how HAE compares with banding and surgery for you.'),
    box=EMB_BOX, before=['A recent colonoscopy or exam confirms the source of bleeding.', 'Tell us about allergies, especially to contrast dye, kidney problems and blood thinners.', 'Follow your eating and drinking instructions, and arrange a ride home.'],
    during=EMB_DURING, after=EMB_AFTER[:2] + ['A follow-up visit checks how the bleeding has changed.'],
    home=['Rest the day of the procedure, then return to light activity as advised.', 'Keep the puncture site clean and dry; avoid heavy lifting for a few days.', 'Eat a high-fiber diet and drink fluids to keep stools soft.', 'Some bleeding can continue for a short time before it improves.'],
    side=['Bruising or tenderness at the puncture site', 'Mild rectal discomfort or pressure for a few days', 'Some bleeding for a short time afterward'],
    rare='Rare risks include a reaction to contrast dye, bleeding or injury at the artery puncture, infection, and reduced blood flow to the rectum. Hemorrhoids can return, and some people need another treatment.',
    call=['Heavy rectal bleeding or passing clots', 'Severe rectal or abdominal pain, or fever', 'A growing lump, bleeding or severe pain at the puncture site'],
    pic2=None, tips=('Preventing flare-ups', ['Eat plenty of fiber and drink water', 'Avoid straining or long sitting on the toilet', 'Stay active'])))


H[-1].update(visual=('wide', 'hae-how.png', 'Three steps: enlarged internal hemorrhoids supplied by feeding arteries can cause bleeding; a small microcatheter delivers embolic material, such as tiny coils, into selected feeding arteries; reducing blood flow to the hemorrhoids aims to reduce bleeding', 'How hemorrhoidal artery embolization works · Simplified illustration, not to scale · Individual results vary'),
    wide_w=560, what_h='What is HAE?')

# ---------------- more tests (from the vascular patient guide) and heart tests ----------------
def monitor(trace, label):
    return (f'<rect x="150" y="30" width="155" height="96" rx="8" fill="#0E1F4D"/>'
            f'<path d="{trace}" fill="none" stroke="#4FC1C6" stroke-width="2"/>' + lab(228, 48, label, 'middle', '#FFFFFF'))
EKGTRACE = 'M158 96 H 176 L 180 92 L 184 96 H 190 L 194 70 L 199 112 L 203 96 H 214 L 220 90 L 226 96 H 240 L 244 92 L 248 96 H 254 L 258 70 L 263 112 L 267 96 H 278 L 284 90 L 290 96 H 300'
def person(extra=''):
    s = '<rect x="0" y="0" width="320" height="170" fill="#F4F7FC"/>'
    s += '<circle cx="74" cy="40" r="20" fill="#F1CDB3" stroke="#C99A7C"/><path d="M34 160 C 34 96, 50 70, 74 70 C 98 70, 114 96, 114 160 Z" fill="#9DB6F2" stroke="#6B85C9"/>'
    return s + extra

def diag_venous_us():
    s = '<rect x="0" y="0" width="320" height="170" fill="#F4F7FC"/>'
    s += '<path d="M50 14 C 66 10, 92 12, 100 26 L 112 156 L 66 156 L 50 40 Z" fill="#F1CDB3" stroke="#C99A7C"/><path d="M80 24 C 86 70, 90 110, 92 154" stroke="#3F63BF" stroke-width="5" fill="none"/>'
    s += '<rect x="90" y="54" width="32" height="16" rx="5" transform="rotate(-18 106 62)" fill="#DDE3EE" stroke="#6B768C"/>'
    s += '<path d="M40 112 q -12 6 0 14" fill="none" stroke="#C8231E" stroke-width="2.4"/>' + lab(6, 142, 'Calf squeeze', 'start', RED)
    s += monitor('M158 80 H 300', 'Blood flow over time')
    s += '<path d="M160 80 H 200 L 206 60 L 214 80 H 232 L 238 104 L 260 104 L 268 80 H 300" fill="none" stroke="#F28C28" stroke-width="2.2"/>'
    s += lab(250, 118, 'Backward flow = reflux', 'middle', '#FFB27A', 10)
    return frame(s, 'Venous ultrasound: checking whether valves let blood flow backward')

def diag_dvt():
    s = '<rect x="0" y="0" width="320" height="170" fill="#FBEFE6"/>'
    for x0, lbl, clot in ((30, 'Normal vein flattens', False), (180, 'Vein with a clot stays round', True)):
        s += f'<ellipse cx="{x0 + 50}" cy="70" rx="38" ry="26" fill="#3F63BF" stroke="#24408A" stroke-width="1.4"/>'
        if clot: s += f'<ellipse cx="{x0 + 50}" cy="70" rx="24" ry="16" fill="#7A2E2E"/>'
        s += f'<path d="M{x0 + 50} 26 V 40" stroke="#16306E" stroke-width="2"/><rect x="{x0 + 36}" y="8" width="28" height="18" rx="5" fill="#DDE3EE" stroke="#6B768C"/>'
        s += f'<ellipse cx="{x0 + 50}" cy="128" rx="38" ry="{3 if not clot else 24}" fill="#3F63BF" stroke="#24408A" stroke-width="1.4"/>'
        if clot: s += f'<ellipse cx="{x0 + 50}" cy="128" rx="24" ry="14" fill="#7A2E2E"/>'
        s += lab(x0 + 50, 162, lbl, 'middle')
    s += lab(160, 100, 'Gentle press', 'middle', GRAY, 9.5)
    return frame(s, 'Clot ultrasound: a vein that will not press flat may hold a clot')

def diag_mapping():
    s = '<rect x="0" y="0" width="320" height="170" fill="#F4F7FC"/>'
    s += '<path d="M20 70 C 90 58, 200 58, 300 66 L 300 104 C 200 110, 90 112, 20 104 Z" fill="#F1CDB3" stroke="#C99A7C"/>'
    s += '<path d="M28 88 C 110 80, 200 84, 296 84" stroke="#3F63BF" stroke-width="5" fill="none"/>'
    for x in (70, 140, 210, 270):
        s += f'<path d="M{x} 50 V 74" stroke="{RED}" stroke-width="1.6"/>' + lab(x, 44, '3.1 mm' if x == 70 else '2.8 mm' if x == 140 else '2.6 mm' if x == 210 else '2.4 mm', 'middle', RED, 9.5)
    s += '<rect x="34" y="62" width="14" height="50" rx="4" fill="#16306E" opacity=".85"/>' + lab(40, 130, 'Soft band', 'middle')
    s += lab(170, 140, 'Size and depth measured along the vein', 'middle')
    return frame(s, 'Vein mapping: measuring veins before an access or bypass procedure')

def diag_spp():
    s = '<rect x="0" y="0" width="320" height="170" fill="#F4F7FC"/>'
    s += '<path d="M40 30 L 60 120 C 64 140, 90 150, 140 150 C 170 150, 176 132, 150 126 L 110 118 L 92 30 Z" fill="#F1CDB3" stroke="#C99A7C"/>'
    s += f'<rect x="62" y="72" width="40" height="22" rx="4" fill="{NAVY}"/><circle cx="118" cy="134" r="6" fill="#F28C28"/>'
    s += lab(82, 64, 'Cuff', 'middle') + lab(118, 162, 'Laser sensor', 'middle', '#B4570C')
    s += monitor('M158 100 H 190 C 210 100, 215 60, 235 60 S 270 60, 300 60', 'Skin pressure')
    return frame(s, 'Skin perfusion pressure: how well blood reaches the skin')

def diag_carotid():
    s = person('<path d="M88 50 C 92 62, 92 70, 90 80" stroke="#C8231E" stroke-width="4" fill="none"/>'
               '<rect x="92" y="50" width="30" height="14" rx="4" transform="rotate(30 107 57)" fill="#DDE3EE" stroke="#6B768C"/>')
    s += monitor('M158 96 C 170 96, 172 66, 180 66 S 192 96, 205 96 C 217 96, 219 66, 227 66 S 239 96, 252 96 C 264 96, 266 66, 274 66 S 286 96, 300 96', 'Neck artery flow')
    s += lab(126, 146, 'Probe on the neck', 'start')
    return frame(s, 'Carotid ultrasound: checking the neck arteries that supply the brain')

def diag_aorta():
    s = person('<path d="M74 72 V 140" stroke="#C8231E" stroke-width="7"/><ellipse cx="74" cy="118" rx="9" ry="13" fill="#E85A4F" opacity=".9"/>'
               '<path d="M74 100 L 56 106 M74 100 L 92 106" stroke="#C8231E" stroke-width="3"/>'
               '<rect x="96" y="106" width="30" height="14" rx="4" fill="#DDE3EE" stroke="#6B768C"/>')
    s += lab(126, 146, 'Aorta and kidney arteries', 'start')
    s += monitor('M158 96 C 170 96, 172 66, 180 66 S 192 96, 205 96 C 217 96, 219 66, 227 66 S 239 96, 252 96 C 264 96, 266 66, 274 66 S 286 96, 300 96', 'Measurements')
    return frame(s, 'Abdominal ultrasound: measuring the aorta and kidney arteries')

def heart(cx, cy, r=1.0):
    return (f'<path d="M{cx} {cy + 26 * r} C {cx - 40 * r} {cy}, {cx - 34 * r} {cy - 30 * r}, {cx - 14 * r} {cy - 30 * r} C {cx - 4 * r} {cy - 30 * r}, {cx} {cy - 22 * r}, {cx} {cy - 16 * r} '
            f'C {cx} {cy - 22 * r}, {cx + 4 * r} {cy - 30 * r}, {cx + 14 * r} {cy - 30 * r} C {cx + 34 * r} {cy - 30 * r}, {cx + 40 * r} {cy}, {cx} {cy + 26 * r} Z" fill="#E85A4F" stroke="#B7352C" stroke-width="1.5"/>')

def diag_echo():
    s = person(heart(80, 104, .7) + '<rect x="94" y="88" width="30" height="14" rx="4" transform="rotate(-25 109 95)" fill="#DDE3EE" stroke="#6B768C"/>')
    s += '<rect x="150" y="30" width="155" height="96" rx="8" fill="#0E1F4D"/><path d="M228 38 L 176 116 Q 228 128 280 116 Z" fill="#26375F"/>'
    s += '<ellipse cx="212" cy="96" rx="16" ry="12" fill="none" stroke="#C9D6F0" stroke-width="2"/><ellipse cx="246" cy="96" rx="14" ry="11" fill="none" stroke="#C9D6F0" stroke-width="2"/>'
    s += lab(228, 146, 'Moving pictures of the heart', 'middle')
    return frame(s, 'Echocardiogram: ultrasound pictures of the heart')

def diag_stress():
    s = '<rect x="0" y="0" width="320" height="170" fill="#F4F7FC"/>'
    s += '<path d="M14 150 L 130 136" stroke="#3A3F4B" stroke-width="10" stroke-linecap="round"/><path d="M118 136 L 128 70 L 140 70" stroke="#3A3F4B" stroke-width="4" fill="none"/>'
    s += '<circle cx="66" cy="44" r="12" fill="#F1CDB3" stroke="#C99A7C"/><path d="M66 56 L 62 96 L 46 140 M62 96 L 80 138 M64 66 L 88 82 M64 66 L 44 84" stroke="#6B85C9" stroke-width="7" stroke-linecap="round" fill="none"/>'
    s += monitor(EKGTRACE, 'Heart rhythm')
    s += lab(70, 166, 'Treadmill walk', 'middle')
    return frame(s, 'Stress test: watching the heart while it works harder')

def diag_ekg():
    s = person(''.join(f'<circle cx="{x}" cy="{y}" r="4" fill="#FFFFFF" stroke="#16306E" stroke-width="1.6"/>' for x, y in ((60, 92), (88, 92), (66, 106), (74, 110), (82, 112), (90, 112))))
    s += monitor(EKGTRACE, 'Heartbeat signal')
    s += lab(126, 146, 'Small stickers (electrodes)', 'start')
    return frame(s, 'EKG: recording the heart\u2019s electrical activity')

def diag_holter():
    s = person(f'<rect x="58" y="86" width="34" height="14" rx="5" fill="#FFFFFF" stroke="#16306E" stroke-width="1.6"/>'
               f'<rect x="96" y="120" width="22" height="30" rx="4" fill="{NAVY}"/><path d="M75 100 C 80 116, 92 126, 98 130" stroke="#16306E" stroke-width="1.4" fill="none"/>')
    s += lab(126, 150, 'Zio patch, or Holter with wires', 'start')
    s += monitor(EKGTRACE, 'Every heartbeat')
    return frame(s, 'Heart monitors: recording your rhythm during daily life')

VASC_TEST_SIDE_CALL = ['A leg that becomes suddenly cold, pale, painful or numb', 'Sudden swelling, pain or warmth in one leg']
HEART_SIGNS = ['Chest pain, pressure or tightness', 'Shortness of breath with activity', 'A racing, pounding or skipping heartbeat', 'Dizziness or fainting', 'Swelling in the feet or ankles', 'A heart murmur, or checks before surgery']
HEART_CALL = ['A new or worsening racing or irregular heartbeat with dizziness', 'Fainting or nearly fainting']
HEART_COND = dict(h='Why test the heart?', p='Your heart, arteries and veins work as one system. People with artery disease often have heart disease too, and heart tests help us find problems early and choose safe treatment. Your provider may order heart testing for:', signs=HEART_SIGNS,
                  img='circulation.jpg', alt='Diagram of the heart pumping blood through the arteries and veins', cap='The heart pumps blood through arteries; veins return it')
VEIN_COND = dict(h='Why look at the veins?', p='Veins carry blood back up to your heart, with one-way valves that keep it from flowing backward. Ultrasound shows whether valves leak, whether a vein is blocked by a clot, and how large the veins are. It is often ordered for:',
                 signs=['Aching, heavy or tired legs', 'Swelling in the ankles or lower legs', 'Bulging varicose veins', 'Skin darkening or a sore near the ankle', 'Sudden swelling or pain in one leg', 'Planning a vein procedure'],
                 img='vein-valves.jpg', alt='Inside a vein: a healthy valve closes to keep blood moving up, while a weak valve lets blood leak back and pool', cap='Healthy valve (left) and weak valve (right)')
ART_COND = dict(h='Why check the arteries?', p='Plaque can narrow arteries anywhere in the body. Narrowing in the legs causes peripheral artery disease (PAD); in the neck it raises stroke risk; and a weakened, widened aorta (aneurysm) can be dangerous without causing symptoms. Testing may be ordered for:',
                signs=['Leg pain when walking that eases with rest', 'A wound on the foot or leg that heals slowly', 'Cold, pale or numb feet', 'A noise (bruit) heard over an artery', 'High blood pressure that is hard to control', 'Smoking history or family history of aneurysm'],
                img='pad-arteries.jpg', alt='A healthy artery beside an artery narrowed by plaque', cap='Healthy artery (left) and an artery narrowed by plaque (right)')

def test(file, key, short, name, group, h1, sub, cond, diag, what, treats, why, box, before, during, after, home, feel, rare, call, tips, home_h=None, call_title='Get care right away for'):
    return dict(file=file, key=key, short=short, name=name, group=group, kind='test', h1=h1, sub=sub, cond=cond, visual=('svg', diag), what=what, treats=treats,
                fit=('Why might I need this test?', why), box=box, before=before, during=during, after=after, home=home, home_h=home_h or 'After your test', side=feel, rare=rare,
                call=call, call_title=call_title, pic2=None, tips=tips)

NO_PREP = ['Wear loose, comfortable clothing.', 'Eat and take your usual medicines unless told otherwise.', 'Bring a list of your medicines.']
US_AFTER = ['Wipe off the gel and go back to your normal day.', 'A physician reviews the images and measurements.', 'Your provider will go over the results and next steps with you.']
US_FEEL = ['Mild pressure from the probe', 'Cool gel on the skin']
US_RARE = 'Ultrasound has no known risks. It uses sound waves, not radiation, and needs no needles.'

H.append(test('PatEdVenousUS', 'venous-ultrasound', 'Venous ultrasound', 'Venous reflux ultrasound', 'Tests',
    'Finding out whether your leg veins are leaking', 'A painless ultrasound that checks the valves in your leg veins.', VEIN_COND, diag_venous_us,
    'A technologist moves a small probe with warm gel along your leg. To test the valves, they briefly squeeze your calf or ask you to bear down while watching the blood flow. When a valve is weak, blood flows backward for longer than it should. This is called reflux.',
    'The test is usually done standing or with your legs lower than your heart, so gravity shows how the valves work. It maps which veins leak and helps plan treatment.',
    'Your provider may order this test for aching, swelling, varicose veins, skin changes or a sore near the ankle. Most insurance plans require it before vein treatment.',
    ('Plan for about an hour', 'Both legs are often checked, and you may need to stand for part of the test. Tell the technologist if you feel lightheaded; you can sit or lie down at any time.'),
    ['Wear loose shorts or bring a pair to change into.', 'Eat and take your usual medicines.', 'Bring any compression stockings you wear.'],
    ['You stand or lie with your legs lower than your heart.', 'Gel and a probe move along the veins of your leg.', 'Your calf may be squeezed briefly to test the valves.'],
    US_AFTER, ['You can drive and return to your normal day.', 'Keep wearing compression stockings if they were prescribed.', 'Walk most days to help circulation.'], US_FEEL + ['Brief pressure when the calf is squeezed'], US_RARE,
    VASC_TEST_SIDE_CALL, ('What the results guide', ['Which veins leak and how much', 'Whether treatment may help', 'Which procedure fits your veins'])))

H[-1].update(visual=('wide', 'venous-us-how.png', 'Three steps: an ultrasound probe on the leg shows the veins and blood flow; a brief calf squeeze and release tests flow direction; a valve that does not close fully lets blood flow backward toward the foot', 'Venous ultrasound · Simplified illustration, not to scale'),
    what_h='How does the test work?', cond=dict(VEIN_COND, img=None), wide_w=640,
    what_short='A technologist moves a small probe with warm gel along your leg. To test the valves, they briefly squeeze and release your calf while watching the blood flow. When a valve is weak, blood flows backward for longer than it should, called reflux. The test is usually done standing or with your legs lower than your heart.',
    fit=('Why might I need this test?', 'Your provider may order it for aching, swelling, varicose veins, skin changes or a sore near the ankle. Most insurance plans require it before vein treatment.'),
    box=('Plan for about an hour', 'Both legs are often checked, and you may stand for part of the test. Tell the technologist if you feel lightheaded; you can sit or lie down at any time.'))

H.append(test('PatEdClotUS', 'dvt-ultrasound', 'Clot ultrasound', 'Blood clot (DVT) ultrasound', 'Tests',
    'Checking quickly for a blood clot in the leg', 'A same-day ultrasound, available for most insurance plans, when a clot is suspected.',
    dict(h='What is a DVT?', p='A deep vein thrombosis (DVT) is a blood clot in a deep vein, usually in the leg. It needs prompt treatment, because part of a clot can break loose and travel to the lungs. Signs of a DVT include:',
         signs=['Sudden swelling in one leg', 'Pain or tenderness in the calf or thigh', 'Warmth or redness of the skin', 'A heavy, tight feeling in the leg', 'Recent surgery, travel or bed rest', 'A past clot or a family history of clots'],
         img='vein-valves.jpg', alt='Illustration of blood flow inside leg veins', cap='Deep veins carry most of the blood back to the heart'),
    diag_dvt,
    'A technologist presses gently on the veins of your leg with an ultrasound probe. A healthy vein squeezes flat under gentle pressure; a vein that holds a clot does not. The test also shows blood flow through the vein.',
    'If a clot is found, treatment usually starts with blood-thinning medicine, and some people need a procedure. If no clot is found, your provider will look for other causes of your symptoms.',
    'Your provider orders this test when a clot is suspected, such as new swelling or pain in one leg, especially after surgery, travel, an injury or bed rest.',
    ('Same-day testing', 'When a clot is suspected, an ultrasound can often be done the same day. Tell our team your symptoms when you call so we can schedule quickly.'),
    ['Tell us when the swelling or pain started.', 'Bring a list of your medicines, including blood thinners.', 'Wear loose clothing.'],
    ['You lie down while gel and a probe are moved along the leg.', 'The technologist presses gently on the veins.', 'The test usually takes 30 to 45 minutes.'],
    ['Results are often available the same day.', 'If a clot is found, we start treatment right away.', 'Follow-up scans may check that the clot is resolving.'],
    ['Take blood thinners exactly as prescribed if they are started.', 'Do not massage a swollen, painful leg.', 'Walk as advised once treatment begins.'], ['Mild tenderness where a sore leg is pressed', 'Cool gel on the skin'], US_RARE,
    ['Worsening swelling, pain or skin color change in the leg', 'Bleeding that will not stop while on a blood thinner'],
    ('Lowering clot risk', ['Move your legs often on long trips', 'Stay active after surgery as advised', 'Ask about compression stockings']), call_title='Call us right away for'))

H[-1].update(visual=('wide', 'dvt-us-how.png', 'Three steps: an ultrasound probe examines the deep veins of the leg; a normal vein compresses fully under probe pressure; a vein that does not compress fully may contain a clot', 'How ultrasound checks for a DVT · Simplified illustration, not to scale'),
    cond=dict(H[-1]['cond'], img=None), wide_w=660)

H.append(test('PatEdVeinMapping', 'vein-mapping', 'Vein mapping', 'Vein mapping ultrasound', 'Tests',
    'Measuring your veins before a procedure', 'A painless ultrasound that shows the size and path of your veins.', VEIN_COND, diag_mapping,
    'Vein mapping uses ultrasound to measure the size, depth and path of your veins. A soft band (tourniquet) may be placed on the arm or leg to fill the veins so they are easier to measure. The technologist marks or records the measurements along the vein.',
    'Mapping is used to plan a dialysis access (fistula or graft) in the arm, or a bypass that uses one of your own veins, and sometimes before a vein treatment.',
    'Your surgeon or specialist orders vein mapping when they need to know which vein is large and healthy enough to use for a procedure.',
    ('Protecting the arm for dialysis', 'If you may need dialysis access, ask that blood draws and IVs be done in the other arm, so its veins stay healthy for the fistula.'),
    NO_PREP, ['You sit or lie with the arm or leg supported.', 'A soft band may be tightened above the area for a short time.', 'Most tests take 30 to 60 minutes.'],
    US_AFTER, ['You can go back to your normal day.', 'Keep your planning appointment with your surgeon.', 'Protect the mapped arm from blood draws if dialysis access is planned.'], US_FEEL + ['Tightness from the band while it is on'], US_RARE,
    VASC_TEST_SIDE_CALL, ('What the results guide', ['Which vein is best to use', 'Where the surgeon will work', 'Whether another test is needed'])))

H[-1].update(visual=('wide', 'vein-mapping-how.png', 'Three steps: an ultrasound probe locates the veins beneath the skin; vein diameter and depth are measured along its course; the vein map of the arm or leg helps plan dialysis access or bypass surgery', 'Vein mapping · Simplified illustration, not to scale'),
    what_h='How does the test work?', cond=dict(VEIN_COND, img=None), wide_w=560,
    what_short='Ultrasound is used to find your veins and measure their size, depth and path. A soft band may be placed on the arm or leg to fill the veins so they are easier to measure. The map is used to plan a dialysis access (fistula or graft) or a bypass that uses one of your own veins.',
    fit=('Why might I need this test?', 'Your surgeon or specialist orders vein mapping when they need to know which vein is large and healthy enough to use for a procedure.'))

H.append(test('PatEdSPP', 'spp', 'Skin perfusion pressure', 'Skin perfusion pressure (SPP)', 'Tests',
    'Measuring how well blood reaches your skin', 'A painless test that helps show whether a wound has enough blood flow to heal.',
    dict(h='Why measure skin blood flow?', p='A wound on the foot or leg needs blood flow to heal. Skin perfusion pressure measures how much blood reaches the skin near a wound, especially in people whose arteries are too stiff for an accurate ABI. It may be ordered for:',
         signs=['A foot or leg wound that is slow to heal', 'Diabetes or kidney disease with stiff arteries', 'Planning wound care or hyperbaric oxygen', 'Checking blood flow after a procedure', 'Deciding whether circulation treatment is needed', 'Planning where an amputation would heal, if ever needed'],
         img='circulation.jpg', alt='Diagram of arteries and veins carrying blood to and from the legs', cap='Healing depends on blood flow reaching the skin'),
    diag_spp,
    'A small laser sensor is placed on the skin, and a blood pressure cuff over it inflates and then slowly loosens. The sensor detects the moment blood flow returns to the skin. That pressure shows how well the skin is supplied with blood.',
    'Low values suggest the wound may not heal without improving circulation. Results help your team decide on wound care, hyperbaric oxygen or a procedure to restore blood flow.',
    'Your provider may order SPP for a wound that is not healing, or when other circulation tests cannot give a clear answer because the arteries are stiff.',
    ('Lie still for the best reading', 'Several spots may be measured on the foot or leg. The test takes about 30 to 60 minutes, and lying still helps the sensor get accurate readings.'),
    NO_PREP[:1] + ['Ask whether to avoid smoking and caffeine beforehand.', 'Bring a list of your medicines.'],
    ['You lie down and rest for a few minutes.', 'A sensor and cuff are placed on the foot or leg.', 'The cuff inflates and slowly releases at each spot.'],
    ['You can go back to your normal day.', 'Your provider explains the results.', 'Wound care or circulation treatment is planned if needed.'],
    ['Keep wound dressings clean and dry as instructed.', 'Check your feet every day.', 'Keep your follow-up appointments.'],
    ['Tightness while the cuff is inflated', 'Warmth from the sensor'], 'The test is very safe. Tell us if you have a fragile skin area where a cuff should not be placed.',
    ['A foot that becomes suddenly cold, pale, painful or numb', 'Spreading redness, fever or drainage from a wound'],
    ('What the results guide', ['Whether a wound can heal as is', 'Whether circulation should be improved', 'Choice of wound treatments'])))

H.append(test('PatEdCarotidUS', 'carotid-ultrasound', 'Carotid ultrasound', 'Carotid ultrasound', 'Tests',
    'Checking the arteries that carry blood to your brain', 'A painless ultrasound of the neck that looks for narrowing that can raise stroke risk.',
    dict(h='What is carotid artery disease?', p='The carotid arteries in your neck supply the brain. Plaque can narrow them, and pieces can break off and travel to the brain. Narrowing often causes no symptoms until a stroke or mini-stroke. Testing may be ordered for:',
         signs=['A mini-stroke (TIA) or stroke', 'A noise (bruit) heard over the neck', 'Brief vision loss in one eye', 'Peripheral artery disease elsewhere', 'Smoking, diabetes or high cholesterol', 'Follow-up after carotid treatment'],
         img='circulation.jpg', alt='Diagram of the body\u2019s arteries and veins', cap='The carotid arteries carry blood to the brain'),
    diag_carotid,
    'You lie on your back with your head turned slightly. A technologist moves a small probe with gel along each side of your neck. The images show plaque in the artery wall, and the machine measures how fast blood flows, which shows how narrow the artery is.',
    'Results help your provider decide whether medicines, closer monitoring or a procedure to treat the narrowing is right for you.',
    'Your provider may order this test after a stroke or mini-stroke, when a bruit is heard, or if you have artery disease elsewhere and risk factors.',
    ('Know the signs of stroke', 'Sudden face drooping, arm or leg weakness, or trouble speaking are emergencies. Call 911 right away, even if the symptoms go away.'),
    ['Wear a shirt with an open collar; remove necklaces.', 'Eat and take your usual medicines.', 'Bring a list of your medicines.'],
    ['You lie on your back with your head turned to one side.', 'Gel and a probe move along your neck.', 'The test usually takes 20 to 40 minutes.'],
    US_AFTER, ['Take your blood pressure and cholesterol medicines as prescribed.', 'If you smoke, ask us about help quitting.', 'Keep follow-up scans if a narrowing is being watched.'], US_FEEL, US_RARE,
    ['Sudden face drooping, weakness or numbness on one side: call 911', 'Sudden trouble speaking, seeing or walking: call 911'],
    ('Lowering stroke risk', ['Control blood pressure and cholesterol', 'Take antiplatelet medicine if prescribed', 'Do not smoke'])))

H[-1].update(visual=('wide', 'carotid-us-how.png', 'Three steps: a probe and gel examine the arteries on both sides of the neck; ultrasound images help identify plaque buildup and narrowing in the carotid artery; Doppler measures the speed and direction of blood flow', 'How a carotid ultrasound works · Simplified illustration, not to scale'),
    cond=dict(H[-1]['cond'], img=None), wide_w=640)

H.append(test('PatEdAortaUS', 'aorta-renal-ultrasound', 'Aorta & kidney artery ultrasound', 'Aortic and renal artery ultrasound', 'Tests',
    'Checking the main artery in your abdomen', 'A painless ultrasound that measures the aorta and the arteries to your kidneys.', ART_COND, diag_aorta,
    'You lie on your back while a technologist moves a probe with gel over your abdomen. The test measures the width of the aorta to look for an aneurysm, a weak, bulging area, and checks blood flow in the arteries to the kidneys, where narrowing can cause hard-to-control high blood pressure.',
    'If an aneurysm is found, its size decides whether it is watched with repeat scans or treated. Narrowed kidney arteries may be treated with medicine or, sometimes, a stent.',
    'Your provider may order this test for screening if you are an older adult who has smoked or has a family history of aneurysm, for high blood pressure that is hard to control, or after aortic treatment.',
    ('Come with an empty stomach', 'You will usually be asked not to eat for several hours beforehand, often 6 to 8, so gas in the bowel does not block the view. Take your medicines with a sip of water unless told otherwise.'),
    ['Follow your instructions for not eating beforehand.', 'Take your medicines with a sip of water unless told otherwise.', 'Wear loose clothing.'],
    ['You lie on your back; you may be asked to turn or hold your breath.', 'Gel and a probe move over your abdomen.', 'The test usually takes 30 to 60 minutes.'],
    US_AFTER + [], ['You can eat and return to your normal day.', 'Keep repeat scans if an aneurysm is being watched.', 'Take your blood pressure medicines as prescribed.'], ['Pressure from the probe on the abdomen', 'Cool gel on the skin'], US_RARE,
    ['Sudden severe pain in the abdomen, back or side: call 911', 'Fainting or feeling faint with abdominal or back pain: call 911'],
    ('Good to know', ['No needles and no radiation', 'Screening can find an aneurysm before it causes problems', 'Results guide how often to recheck'])))

H[-1].update(visual=('wide', 'aorta-us-how.png', 'Three steps: an ultrasound probe on the abdomen views the blood vessels; the scan measures the diameter of the abdominal aorta and checks for enlargement; Doppler evaluates blood flow in the renal arteries to the kidneys and helps identify narrowing', 'Aortic and renal artery ultrasound · Simplified illustration, not to scale'),
    cond=dict(ART_COND, img=None), wide_w=560,
    what_short='You lie on your back while a technologist moves a probe with gel over your abdomen. The test measures the width of the aorta to look for an aneurysm, a weak, bulging area, and checks blood flow in the arteries to the kidneys, where narrowing can cause hard-to-control high blood pressure.')

H.append(test('PatEdEcho', 'echocardiogram', 'Echocardiogram', 'Echocardiogram (echo)', 'Heart',
    'Seeing your heart pump, chamber by chamber', 'A painless ultrasound of the heart that shows its size, pumping strength and valves.', HEART_COND, diag_echo,
    'An echocardiogram uses ultrasound to make moving pictures of your heart. A technologist places a probe with gel on your chest and takes views from several angles. The images show how strongly the heart pumps, the size of each chamber, and how well the valves open and close.',
    'Sometimes a contrast medicine is given through an IV to make the pictures clearer. An echo can also be combined with a stress test (stress echo).',
    'Your provider may order an echo for shortness of breath, swelling, a heart murmur, chest pain, an irregular heartbeat, or before a procedure or surgery.',
    ('No preparation needed', 'You can eat, drink and take your medicines as usual. The test takes about 30 to 60 minutes, and you will change into a gown that opens in the front.'),
    NO_PREP, ['You lie on your left side; the room may be dimmed.', 'Gel and a probe move over your chest while pictures are taken.', 'You may be asked to breathe out and hold your breath briefly.'],
    US_AFTER, ['You can drive and return to your normal day.', 'Take your medicines as prescribed.', 'Keep your follow-up visit to review the results.'], ['Pressure from the probe on the chest', 'Cool gel on the skin'],
    'A standard echo has no known risks. If a contrast medicine is used, allergic reactions are rare.',
    HEART_CALL, ('What an echo shows', ['How strongly the heart pumps', 'How well the valves work', 'The size of each chamber'])))

H[-1].update(visual=('wide', 'echo-how.png', 'Three steps: a probe and gel on the chest create moving pictures of the heart; the images show the heart size, movement and how well it pumps; the test checks valve movement and blood flow through the heart', 'How an echocardiogram works · Simplified illustration, not to scale'),
    cond=dict(H[-1]['cond'], img=None), wide_w=640)

H.append(test('PatEdStress', 'stress-test', 'Stress test', 'Stress test and stress echo', 'Heart',
    'Watching your heart while it works harder', 'A test that checks for narrowed heart arteries by monitoring your heart during exercise.', HEART_COND, diag_stress,
    'During a stress test, you walk on a treadmill while your heart rhythm, blood pressure and symptoms are monitored. The pace and incline increase every few minutes. In a stress echo, ultrasound pictures of the heart are taken before and right after exercise to see whether any area pumps less well when the heart works harder.',
    'If you cannot exercise, a medicine can make the heart work as if you were exercising. Our staff watches you closely the whole time and stops the test if needed.',
    'Your provider may order a stress test for chest pain or shortness of breath with activity, to check known heart disease, or before a procedure or an exercise program.',
    ('Ask about your medicines', 'Some heart medicines, such as beta blockers, may need to be held before the test. Do not stop any medicine unless your provider tells you to, and avoid caffeine if instructed.'),
    ['Do not eat for a few hours beforehand if instructed.', 'Wear comfortable clothes and walking shoes.', 'Ask which medicines to take or hold, and whether to avoid caffeine.'],
    ['Stickers for the EKG and a blood pressure cuff are placed.', 'You walk on the treadmill as it speeds up, usually for under 15 minutes.', 'Plan for about an hour in all.'],
    ['You rest until your heart rate returns to normal.', 'You can usually drive and return to your day.', 'Your provider explains the results and next steps.'],
    ['Rest if you feel tired; resume normal activity as you feel able.', 'Take your medicines as prescribed.', 'Keep your follow-up visit.'], ['Tired legs and breathlessness during exercise', 'Brief flushing or headache if a medicine is used'],
    'Serious problems are rare. Chest discomfort, dizziness or an abnormal heart rhythm can occur, and our staff is trained to respond right away. Tell staff about any symptoms during the test.',
    ['Chest pain or pressure after the test: call 911', 'Fainting or a racing heartbeat that does not settle'],
    ('Getting an accurate test', ['Exercise as long as you safely can', 'Tell staff about any symptoms', 'Follow medicine instructions exactly']), call_title='Get care right away for'))

H[-1].update(visual=('wide', 'stress-test-how2.png', 'Three steps: chest sensors record your heartbeat and an arm cuff checks your blood pressure; your care team monitors you as the treadmill speed and incline gradually increase; your heart rhythm and blood pressure are checked as you recover', 'Exercise stress test · Simplified illustration, not to scale · Tell your care team how you feel throughout the test'),
    cond=dict(HEART_COND, img=None), wide_w=660,
    what_short='During a stress test, you walk on a treadmill while your heart rhythm, blood pressure and symptoms are monitored. In a stress echo, ultrasound pictures of the heart are taken before and right after exercise. If you cannot exercise, a medicine can make the heart work as if you were exercising. Our staff watches you closely the whole time and stops the test if needed.')

H.append(test('PatEdEKG', 'ekg', 'EKG', 'Electrocardiogram (EKG)', 'Heart',
    'A quick recording of your heart\u2019s electrical activity', 'A painless test that takes only a few minutes in the office.', HEART_COND, diag_ekg,
    'An electrocardiogram records the electrical signal that starts each heartbeat. Small sticky pads (electrodes) are placed on your chest, arms and legs and connected to a machine for a few seconds while you lie still. No electricity is sent into your body.',
    'An EKG can show your heart rate and rhythm, signs of a past or current heart attack, and strain on the heart. It is often the first heart test.',
    'Your provider may order an EKG for chest pain, a racing or irregular heartbeat, dizziness, shortness of breath, before a procedure, or as part of a routine checkup.',
    ('Done in minutes', 'The whole visit usually takes about 10 minutes. Avoid lotion or oil on your chest that day so the stickers stay on well.'),
    ['Avoid lotion or oil on your chest.', 'Wear a top that is easy to remove or open.', 'Take your usual medicines.'],
    ['Small stickers are placed on your chest, arms and legs.', 'You lie still and breathe normally for a few seconds.', 'Some hair may be trimmed so the stickers stick.'],
    ['The stickers are removed and you can leave.', 'Your provider reviews the tracing.', 'More tests may be ordered if needed.'],
    ['Go back to your normal day.', 'Take your medicines as prescribed.', 'Keep your follow-up visit.'], ['A slight tug when the stickers come off', 'Mild skin redness under the stickers'],
    'An EKG has no known risks. It only records signals from your heart.', HEART_CALL,
    ('What an EKG shows', ['Heart rate and rhythm', 'Signs of a past heart attack', 'Strain on the heart'])))

H[-1].update(visual=('wide', 'ekg-how.png', 'Three steps: small adhesive sensors are placed on the chest, arms and legs; you rest still while the machine records the heart electrical activity; your care team checks your heart rate, rhythm and electrical signals', 'How an EKG works · Simplified illustration, not to scale'),
    cond=dict(H[-1]['cond'], img=None), wide_w=640)

H.append(test('PatEdHolter', 'heart-monitor', 'Heart monitor', 'Holter and Zio heart monitors', 'Heart',
    'Recording your heartbeat during daily life', 'A small wearable monitor that captures heart rhythm problems a short EKG can miss.', HEART_COND, diag_holter,
    'A Holter monitor records every heartbeat for 24 to 48 hours through stickers on your chest connected by wires to a small recorder. A Zio patch is a single adhesive monitor worn on the chest for up to 14 days, with no wires. Both record your rhythm while you go about your normal day.',
    'You keep a simple log of symptoms, or press the button on the device, so your provider can match how you felt with what your heart was doing at that moment.',
    'Your provider may order a monitor for palpitations, skipped or racing beats, dizziness, fainting, or to check how well a treatment is controlling an irregular rhythm.',
    ('Keep a symptom log', 'Write down or press the button when you feel symptoms, with the time and what you were doing. This is often the most useful part of the results.'),
    ['Shower before your visit; the Holter must stay dry once it is on.', 'Avoid lotion on your chest.', 'Wear a top that opens in the front.'],
    ['Stickers or a patch are placed on your chest, after cleaning and sometimes trimming hair.', 'You learn how to log symptoms.', 'Placement takes about 15 to 30 minutes.'],
    ['Wear the monitor for the full time and do your usual activities.', 'Return the Holter, or mail the Zio patch in its box.', 'Your provider reviews the results, often in 1 to 2 weeks.'],
    ['Keep a Holter dry; do not shower or swim while wearing it.', 'A Zio patch is water-resistant: brief showers are fine, but avoid soaking or swimming.', 'Do not remove the monitor early unless told to.', 'Keep it away from magnets and electric blankets as instructed.'],
    ['Mild itching or redness under the stickers or patch'], 'Monitors are very safe. Tell us if your skin is sensitive to adhesives.', HEART_CALL,
    ('Getting the most from your monitor', ['Live your normal day', 'Log every symptom with the time', 'Return the device promptly']), home_h='While you wear the monitor'))


h_holter = next(x for x in H if x['key'] == 'heart-monitor')
h_holter.update(visual=('wide', 'holter-how.png', 'Holter monitor: small chest sensors connect by wires to a portable recorder. Zio patch: an adhesive chest patch records the heart rhythm without external wires. Both record the heart rhythm; note any symptoms and when they happen in a symptom log', 'Holter monitor and Zio patch · Simplified illustration, not to scale · Follow your care team\u2019s wear and care instructions'),
    cond=dict(h_holter['cond'], img=None), wide_w=700, what_h='How do the monitors work?')

# supplied "How TAME works" illustrations: full-width picture in place of the stage thumbnails
def tame_wide(key, img, joint):
    h = next(x for x in H if x['key'] == key)
    h.update(visual=('wide', img, f'Three steps: abnormal small vessels develop around inflamed {joint} tissue; a microcatheter delivers embolic material into selected small vessels; the goal is reduced abnormal blood flow and relief of symptoms',
                     f'How TAME works for the {joint} · Simplified illustration, not to scale · Individual results vary'),
             cond=dict(h['cond'], img=None), wide_w=560, what_h='What is TAME?',
             what_short=f'Transcatheter arterial microembolization (TAME) is a minimally invasive, image-guided procedure. Through a small puncture, a specialist guides a thin catheter to the tiny arteries around the {joint} and delivers microscopic particles that reduce blood flow to abnormal vessels linked to inflammation. It does not cure arthritis, and results vary.')

tame_wide('tame-ankle', 'tame-ankle-how.png', 'ankle')
tame_wide('tame-shoulder', 'tame-shoulder-how.png', 'shoulder')
tame_wide('tame-hip', 'tame-hip-how.png', 'hip')
tame_wide('tame-hand', 'tame-hand-how.png', 'hand')
tame_wide('tame-wrist', 'tame-wrist-how.png', 'wrist')
tame_wide('tame-back', 'tame-back-how.png', 'lower back')
tame_wide('tame-elbow', 'tame-elbow-how.png', 'elbow')

# ---------------- pages ----------------
def p1(h):
    band = (f'<div style="flex: none; background: {NAVY}; padding: 20px 44px 20px; display: flex; flex-direction: column; gap: 8px">'
            f'<p style="{mont(12, 800, "#FFFFFF", f"; align-self: flex-start; background: {RED}; border-radius: 4px; padding: 5px 11px; letter-spacing: .14em; text-transform: uppercase")}">{h["name"]}</p>'
            f'<h1 style="{mont(31, 800, "#FFFFFF", "; line-height: 1.12")}">{h["h1"]}</h1>'
            f'<p style="margin: 0; font-family: \'Montserrat\', sans-serif; font-weight: 700; font-size: 16px; line-height: 1.4; color: #FFFFFF">{h["sub"]}</p></div>')
    c = h['cond']
    signs = (f'<div style="display: grid; grid-template-columns: {"1fr 1fr" if c.get("img") else "1fr 1fr 1fr"}; gap: 6px 18px">' + ''.join(
        f'<div style="display: flex; gap: 8px; align-items: flex-start">{DOT}<p style="margin: 0; font-size: 12.5px; line-height: 1.4">{s}</p></div>' for s in c['signs']) + '</div>')
    left = col(H2(c['h']), P(c['p']), signs, gap=9)
    if c.get('img'):
        why = (f'<div style="display: grid; grid-template-columns: 1fr 268px; gap: 24px; align-items: center">' + left
               + figure(c['img'], c.get('alt', ''), c.get('cap', ''), c.get('pos', '50% 50%')) + '</div>')
    else:
        why = left
    if h.get('visual'):
        vis = visual(h['visual'])
    else:
        t, items = h['keyfacts']
        vis = (f'<div style="background: {TINT}; border-radius: 12px; padding: 14px 16px; display: flex; flex-direction: column; gap: 8px"><p style="{mont(14, 800)}">{t}</p>' + bullets(items, 12.5, CHECK, 6) + '</div>')
    if h.get('visual') and h['visual'][0] == 'wide':
        _, im, alt, cap = h['visual']
        what = (f'<div style="display: flex; flex-direction: column; gap: 6px; border-top: 1px solid {LINE}; padding-top: 12px">'
                + H2(h.get('what_h') or ('How does the test work?' if h['kind'] == 'test' else f'What is {h["short"].split(" · ")[0]}?'))
                + f'<img src="{B(im)}" alt="{alt}" style="width: {h.get('wide_w', 540)}px; max-width: 100%; height: auto; display: block; margin: 0 auto; border-radius: 10px; border: 1px solid {LINE}">'
                + f'<p style="margin: 0; font-size: 11px; color: {GRAY}; text-align: center">{cap}</p>'
                + P(h.get('what_short') or h['what'], 13.5) + '</div>')
    else:
      what = (f'<div style="display: grid; grid-template-columns: 300px 1fr; gap: 24px; align-items: start; border-top: 1px solid {LINE}; padding-top: 16px">'
            + vis + col(H2(h.get('what_h') or (f'What is {h["short"].split(" · ")[0]}?' if h['kind'] == 'procedure' else 'How does the test work?')), P(h['what']), P(h['treats'], 13, f'; color: {GRAY}'), gap=8) + '</div>')
    ft, fx = h['fit']; bt, bx = h['box']
    fit = (f'<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px; border-top: 1px solid {LINE}; padding-top: 16px">'
           + col(H2(ft, 17), P(fx, 13), gap=7)
           + f'<div style="background: {TINT}; border-left: 5px solid {NAVY}; border-radius: 0 10px 10px 0; padding: 12px 16px; display: flex; flex-direction: column; gap: 6px">'
           + f'<p style="{mont(14, 800)}">{bt}</p>' + P(bx, 12.5)
           + ('<p style="margin: 0; font-size: 12.5px; line-height: 1.45"><b>Cosmetic note:</b> treatment of spider veins for appearance only is usually not covered by insurance.</p>' if h.get('cosmetic') else '')
           + '</div></div>')
    body = head(h['group'] if h['group'] != 'Tests' else 'Tests') + band + f'<div style="flex: 1; min-height: 0; padding: 16px 44px 0; display: flex; flex-direction: column; gap: 14px">{why}{what}{fit}</div>' + foot(1, h['short'])
    return page(body)

def p2(h):
    def card(title, items, color):
        return (f'<div style="border: 1px solid {LINE}; border-top: 5px solid {color}; border-radius: 10px; padding: 10px 13px; display: flex; flex-direction: column; gap: 6px; min-width: 0">'
                f'<p style="{mont(15, 800)}">{title}</p>' + bullets(items, 12, DOT, 4) + '</div>')
    expect = col(H2('What to expect'), f'<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px">' + card('Before', h['before'], NAVY) + card('During', h['during'], '#3F63BF') + card('After', h['after'], RED) + '</div>', gap=10)
    home_h = h.get('home_h', 'Caring for yourself at home' if h['group'] not in ('Veins',) else 'Caring for your leg at home')
    home_box = col(H2(home_h, 17), P('Your care team will give you instructions for your visit. Typical guidance includes:', 12.5, f'; color: {GRAY}'), bullets(h['home'], 12.5, CHECK, 5), gap=7)
    if h.get('pic2'):
        side = figure(h['pic2'][0], h['pic2'][1], h['pic2'][2], '50% 100%', 176)
    else:
        tt, items = h['tips']
        side = (f'<div style="background: {SAND}; border-radius: 12px; padding: 14px 16px; display: flex; flex-direction: column; gap: 7px"><p style="{mont(14, 800)}">{tt}</p>' + bullets(items, 12.5, DOT, 6) + '</div>')
    row = f'<div style="display: grid; grid-template-columns: 1fr 300px; gap: 24px; align-items: start; border-top: 1px solid {LINE}; padding-top: 12px">{home_box}{side}</div>'
    risks = (f'<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px">'
             f'<div style="background: {TINT}; border-radius: 10px; padding: 12px 16px; display: flex; flex-direction: column; gap: 7px">'
             f'<p style="{mont(14, 800)}">{"Possible side effects" if h["kind"] == "procedure" else "What it feels like"}</p>' + bullets(h['side'], 12, DOT, 4) + P(h['rare'], 12, f'; color: {GRAY}') + '</div>'
             f'<div style="border: 2px solid {RED}; border-radius: 10px; padding: 12px 16px; display: flex; flex-direction: column; gap: 7px">'
             f'<p style="{mont(14, 800, RED)}">{h.get("call_title", "Call us right away if you have")}</p>' + bullets(h['call'], 12, DOT, 4)
             + f'<p style="margin: 0; font-size: 12.5px; line-height: 1.45"><b>Call 911</b> for chest pain, sudden shortness of breath, signs of stroke or heavy bleeding.</p></div></div>')
    cta = (f'<div style="flex: none; background: {NAVY}; color: #FFFFFF; padding: 12px 44px; display: grid; grid-template-columns: 1fr auto; gap: 24px; align-items: center">'
           f'<div style="display: flex; flex-direction: column; gap: 5px"><p style="{mont(19, 800, "#FFFFFF")}">Questions about your {"test" if h["kind"] == "test" else "care"}?</p>'
           f'<p style="margin: 0; font-size: 13.5px; line-height: 1.4; color: #D9E1F2">Call our team or request an appointment online.</p>'
           f'<p style="{mont(26, 800, "#FFFFFF", "; line-height: 1.1; margin-top: 2px")}">661-324-4100</p></div>'
           f'<div style="background: #FFFFFF; border-radius: 10px; padding: 7px 7px 6px; display: flex; flex-direction: column; align-items: center; gap: 3px; width: 112px; box-sizing: border-box">'
           f'<img src="{B("qr-refer-online.png")}" alt="QR code to request an appointment online" style="width: 90px; height: 90px; display: block">'
           f'<p style="{mont(9.5, 800, NAVY, "; text-align: center; line-height: 1.2")}">Scan to request<br>an appointment</p></div></div>')
    note = f'<p style="margin: 0; font-size: 10.5px; line-height: 1.45; color: {GRAY}">This handout is general information, not medical advice. Individual results vary, and not everyone is a candidate. Your physician will review the benefits, risks and alternatives with you. Follow the specific instructions your care team gives you.</p>'
    body = (head(h['short'], True) + f'<div style="flex: 1; min-height: 0; padding: 2px 44px 0; display: flex; flex-direction: column; gap: 12px">{expect}{row}{risks}<div style="flex: 1"></div>{note}</div>'
            + '<div style="height: 10px; flex: none"></div>' + cta + foot(2, h['short']))
    return page(body)

ES = json.load(open(os.path.join(ROOT, 'tools/patient_ed_es.json')))
FIT_PATH = os.path.join(ROOT, 'tools/patient_ed_es_fit.json')
FIT = json.load(open(FIT_PATH)) if os.path.exists(FIT_PATH) else {}
def es_text(s, missing):
    import re
    core = s.strip()
    if not core or not re.search(r'[A-Za-z]{2}', core) or '{' in core: return s
    m = re.fullmatch(r'(.*) · ([12]) of 2', core)
    if m: out = es_text(m.group(1), missing).strip() + f' · {m.group(2)} de 2'
    elif core in ES: out = ES[core]
    else: missing.append(core); out = core
    return s[:len(s) - len(s.lstrip())] + out + s[len(s.rstrip()):]

def spanish(hs):
    import re
    missing = []
    for h in hs:
        for n in (1, 2):
            src = open(OUT + h['file'] + f'{n}.dc.html').read()
            head_, body = src.split('<x-dc>', 1) if '<x-dc>' in src else ('', src)
            body = re.sub(r'>([^<>]+)<', lambda m: '>' + es_text(m.group(1), missing) + '<', body)
            body = re.sub(r'(alt|aria-label)="([^"]+)"', lambda m: f'{m.group(1)}="' + es_text(m.group(2), missing).replace('"', '&quot;') + '"', body)
            # Spanish runs longer: per-page fit (smaller wide picture, then a slight zoom) from patient_ed_es_fit.json
            fx = FIT.get(h['file'] + str(n), {})
            if fx.get('w'): body = re.sub(r'(<img [^>]*style="width: )\d+(px; max-width: 100%)', lambda m: m.group(1) + str(fx['w']) + m.group(2), body, count=1)
            if fx.get('z'): body = body.replace('flex: 1; min-height: 0; padding: ', f'zoom: {fx["z"]}; flex: 1; min-height: 0; padding: ', 1)
            head_ = head_.replace('<html lang="en">', '<html lang="es">')
            head_ = re.sub(r'<title>Patient education: (.*), page (\d)</title>', lambda m: f'<title>Educación para pacientes: {es_text(m.group(1), missing).strip()}, página {m.group(2)}</title>', head_)
            open(OUT + h['file'] + f'Es{n}.dc.html', 'w').write(head_ + ('<x-dc>' if head_ else '') + body)
    return sorted(set(missing))

if __name__ == '__main__':
    only = sys.argv[1:]
    for h in H:
        if only and h['key'] not in only: continue
        open(OUT + h['file'] + '1.dc.html', 'w').write(doc(f'Patient education: {h["name"]}, page 1', p1(h)))
        open(OUT + h['file'] + '2.dc.html', 'w').write(doc(f'Patient education: {h["name"]}, page 2', p2(h)))
    json.dump([[h['file'], h['key'], h['short'], h['name'], h['group']] for h in H], open('/home/claude/work/ped_list.json', 'w'))
    print(len(H), 'handouts')
    # Spanish editions: the English pages with every visible string (and alt text) swapped from patient_ed_es.json
    missing = spanish([h for h in H if not only or h['key'] in only])
    if missing: print('Spanish: no translation yet for', len(missing), 'strings (left in English):', missing[:8])
