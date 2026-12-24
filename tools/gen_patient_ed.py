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
H.append(vein(VH['venaseal']))
H.append(vein(VH['varithena']))
H.append(vein(VH['sclero'], name='Sclerotherapy and ultrasound-guided foam sclerotherapy', short='Sclerotherapy', what_h='What is sclerotherapy?'))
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

# ---------------- pages ----------------
def p1(h):
    band = (f'<div style="flex: none; background: {NAVY}; padding: 20px 44px 20px; display: flex; flex-direction: column; gap: 8px">'
            f'<p style="{mont(12, 800, "#FFFFFF", f"; align-self: flex-start; background: {RED}; border-radius: 4px; padding: 5px 11px; letter-spacing: .14em; text-transform: uppercase")}">{h["name"]}</p>'
            f'<h1 style="{mont(31, 800, "#FFFFFF", "; line-height: 1.12")}">{h["h1"]}</h1>'
            f'<p style="margin: 0; font-family: \'Montserrat\', sans-serif; font-weight: 700; font-size: 16px; line-height: 1.4; color: #FFFFFF">{h["sub"]}</p></div>')
    c = h['cond']
    signs = (f'<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 6px 18px">' + ''.join(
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

if __name__ == '__main__':
    only = sys.argv[1:]
    for h in H:
        if only and h['key'] not in only: continue
        open(OUT + h['file'] + '1.dc.html', 'w').write(doc(f'Patient education: {h["name"]}, page 1', p1(h)))
        open(OUT + h['file'] + '2.dc.html', 'w').write(doc(f'Patient education: {h["name"]}, page 2', p2(h)))
    json.dump([[h['file'], h['key'], h['short'], h['name'], h['group']] for h in H], open('/home/claude/work/ped_list.json', 'w'))
    print(len(H), 'handouts')
