#!/usr/bin/env python3
"""Generate the six AJPVC procedure flyers (TAME ankle/hand/shoulder/hip/back, GAE knee)."""
import json
OUT = '/home/claude/ajpvc-print-app/source/'
NAVY, NAVY2, RED, SAND, TINT, INK, GRAY = '#16306E', '#0E1F4D', '#C8231E', '#F7F6F2', '#F2F5FA', '#1B2440', '#4A5568'
B = lambda i: '/_blob/' + i
LOGO = '923f0cd788722ccd6eb90c5ceb9de20e'
TREAT = '665a1430ccc2167f1345a896457480f9'
STAGES = {'ankle': ('12f2e6169d0c615183d4b750b0a6ab48', '8fab2c462ed782decca8a445d0d0dd51'), 'hand': ('2512a14e8c5d62668ca2e173fe39e880', '1730ebbc971fe5798ddafb934237ff98'), 'knee': ('8d9f0d15f20d6470a2e85e01c5555583', 'c73234b015d10a44a9da991657ae83c0'), 'shoulder': ('8ac044c282704a47a82453c2234d0cda', 'b93d92f6600040afa13bc5c218e07c4e'), 'hip': ('e620b6838cd9693f11ac9d14a77c936a', '7cdcab6db3168aacebcadff1bb18dd0b'), 'back': ('0bdfa4e404c8d3374e09ffe16e63ca31', '75b56316891d0d448514feaf7b7ca12b')}
QR = '16d36ec4eedb75ca44140c1ec605dcee'

TAME_FULL = 'transcatheter arterial microembolization'
F = [
 dict(file='ProcFlyerAnkle', label='Ankle', abbr='TAME', joint='ankle', chip='TAME for ankle pain',
      h1='Considering ankle surgery? Explore TAME first.',
      sub='A minimally invasive option for ankle pain caused by osteoarthritis.',
      hero='5acd9182c01904ae658e141a30fd6f4d', hpos='30% 78%', flip=True,
      ill='053debe36da020ca39678a85ed621b31', ipos='58% 50%', ialt='Person holding a painful ankle',
      what=f'TAME ({TAME_FULL}) is an image-guided procedure. Through a tiny catheter placed in an artery, a specialist blocks selected small blood vessels that feed inflammation around the ankle joint. The goal is less pain and easier movement, without surgery on the joint.',
      cand='Adults with ongoing ankle pain from osteoarthritis that has not improved enough with medication, bracing, injections or physical therapy.',
      checks=['Targets inflammation linked to osteoarthritis', 'May reduce pain and stiffness', 'No incision in the joint and no implant'],
      steps=['Osteoarthritis can inflame the ankle and grow abnormal small blood vessels, adding to pain and stiffness.',
             'Guided by live X-ray, tiny particles are delivered to block selected abnormal vessels.',
             'Less pain and inflammation, and easier walking and everyday movement.']),
 dict(file='ProcFlyerHand', label='Hand', abbr='TAME', joint='hand', chip='TAME for hand pain',
      h1='Hand pain making everyday tasks harder?',
      sub='Thumb or finger arthritis? Ask whether TAME can help you grip with less pain.',
      hero='f8f968e180a6745c32fec0b07de94d85', hpos='60% 40%',
      ill='e92ff972e0b4180944a7201f65417dad', ipos='45% 50%', ialt='Illustration of hand and finger joints with inflammation highlighted',
      what=f'TAME ({TAME_FULL}) is an image-guided procedure. Through a tiny catheter placed in an artery, a specialist blocks selected small blood vessels that feed inflammation in the hand and finger joints. The goal is less pain and easier use of your hands, without surgery.',
      cand='Adults with ongoing hand or thumb pain from osteoarthritis that has not improved enough with splints, hand therapy, medication or injections.',
      checks=['Targets inflammation linked to osteoarthritis', 'May reduce pain and stiffness', 'May make gripping and daily tasks easier'],
      steps=['Osteoarthritis can inflame the hand and finger joints and cause pain when you pinch or grip.',
             'Guided by live X-ray, tiny particles are delivered to block selected abnormal vessels.',
             'Less pain and inflammation, and easier gripping, pinching and daily tasks.']),
 dict(file='ProcFlyerKnee', label='Knee', abbr='GAE', joint='knee', chip='GAE for knee pain',
      h1='Considering knee replacement? Explore GAE first.',
      sub='GAE may ease knee pain from osteoarthritis without surgery.',
      hero='45ef71ffb266a8e964ab36f64b00566e', hpos='35% 40%', flip=True,
      ill='cc75a28a12b7ef9d828c5fae8f88b63c', ipos='50% 45%', ialt='Illustration of the knee joint with inflamed blood vessels highlighted', ibg='#EEF0F3',
      what='GAE (genicular artery embolization) is an image-guided procedure. Through a tiny catheter placed in an artery, a specialist blocks selected small arteries around the knee that feed inflammation from osteoarthritis. The goal is less pain and better function, without replacing the joint.',
      cand='Adults with ongoing knee pain from osteoarthritis that has not improved enough with medication, injections or physical therapy.',
      checks=['May relieve chronic knee pain', 'May improve walking and mobility', 'A non-surgical option with no implant'],
      steps=['Osteoarthritis can inflame the knee lining and grow abnormal small blood vessels around the joint.',
             'Guided by live X-ray, tiny particles block selected abnormal branches of the genicular arteries.',
             'Less pain and inflammation, and easier walking and movement.']),
 dict(file='ProcFlyerShoulder', label='Shoulder', abbr='TAME', joint='shoulder', chip='TAME for shoulder pain',
      h1='Shoulder pain limiting your reach?',
      sub='Been told you may need a shoulder replacement? Ask about TAME first.',
      hero='e9346d30189e34efb9bf1c4e63f19db2', hpos='70% 30%',
      ill='2c92825edc424a69232873149468f5ce', ipos='50% 22%', ialt='Illustration of the shoulder joint with inflammation highlighted',
      what=f'TAME ({TAME_FULL}) is an image-guided procedure. Through a tiny catheter placed in an artery, a specialist blocks selected small blood vessels that feed inflammation around the shoulder joint. The goal is less pain and better range of motion, without surgery.',
      cand='Adults with ongoing shoulder pain from osteoarthritis or chronic inflammation that has not improved enough with medication, injections or physical therapy.',
      checks=['Targets inflammation linked to osteoarthritis', 'May reduce pain and stiffness', 'May improve range of motion'],
      steps=['Osteoarthritis can inflame the shoulder joint, causing pain and limited motion.',
             'Guided by live X-ray, tiny particles are delivered to block selected abnormal vessels.',
             'Less pain and inflammation, and easier reaching, lifting and dressing.']),
 dict(file='ProcFlyerHip', label='Hip', abbr='TAME', joint='hip', chip='TAME for hip pain',
      h1='Hip pain slowing you&nbsp;down?',
      sub='Been told you may need a hip replacement? Ask about TAME first.',
      hero='bdadc4ca51678e5d70000c12c050d52d', hpos='62% 35%',
      ill='694590a12ed1dce9b8fbbaac50efe836', ipos='50% 25%', ialt='Illustration of the hip joint with inflammation highlighted',
      what=f'TAME ({TAME_FULL}) is an image-guided procedure. Through a tiny catheter placed in an artery, a specialist blocks selected small blood vessels that feed inflammation around the hip joint. The goal is less pain and easier movement, without replacing the joint.',
      cand='Adults with ongoing hip pain from osteoarthritis that has not improved enough with medication, injections or physical therapy.',
      checks=['Targets inflammation linked to osteoarthritis', 'May improve walking and daily activities', 'A non-surgical option with no implant'],
      steps=['Osteoarthritis can inflame the hip joint, causing pain and stiffness.',
             'Guided by live X-ray, tiny particles are delivered to block selected abnormal vessels.',
             'Less pain and inflammation, and easier walking, sitting and sleeping.']),
 dict(file='ProcFlyerBack', label='Back', abbr='TAME', joint='back', chip='TAME for low back pain',
      h1='Living with chronic low back pain?',
      sub='Before considering back surgery, ask whether TAME could help.',
      hero='2a79dd0b0889cbd5f3b898b30fd8c9c9', hpos='50% 30%',
      ill='8818c3b6d7631f0dedfcce016f0b5f3d', ipos='50% 55%', ialt='Illustration of the lower spine with inflammation highlighted', ibg='#FFFFFF',
      what=f'TAME ({TAME_FULL}) is an image-guided procedure. Through a tiny catheter placed in an artery, a specialist blocks selected small blood vessels that feed inflammation around arthritic joints of the lower spine. The goal is less pain and easier movement, without back surgery.',
      cand='Adults with low back pain lasting six months or more from arthritis of the facet or sacroiliac joints that has not improved enough with therapy, medication or injections. Leg pain from a pinched nerve needs a different evaluation.',
      checks=['Targets inflammation linked to spinal arthritis', 'May improve mobility and daily activities', 'A non-surgical option'],
      steps=['Arthritis in the small joints of the spine can cause inflammation, stiffness and chronic back pain.',
             'Guided by live X-ray, tiny particles are delivered to block selected abnormal vessels.',
             'Less pain and inflammation, and easier standing, bending and walking.']),
]

CHECK = f'<svg width="22" height="22" viewBox="0 0 22 22" aria-hidden="true" style="flex: none; display: block"><circle cx="11" cy="11" r="11" fill="{RED}"/><path d="M6.2 11.4l3.1 3.1 6.5-6.8" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
PHONE = '<svg width="30" height="30" viewBox="0 0 24 24" aria-hidden="true" style="flex: none; display: block"><circle cx="12" cy="12" r="12" fill="#FFFFFF"/><path d="M8.6 6.2c.3-.3.8-.3 1.1 0l1.4 1.8c.3.3.3.8 0 1.1l-.9.9c.6 1.3 1.7 2.4 3 3l.9-.9c.3-.3.8-.3 1.1 0l1.8 1.4c.3.3.3.8 0 1.1l-.8 1c-.5.5-1.3.7-2 .4-2.8-1.1-5-3.3-6.1-6.1-.3-.7-.1-1.5.4-2z" fill="#16306E"/></svg>'
PIN = '<svg width="16" height="20" viewBox="0 0 16 20" aria-hidden="true" style="flex: none; display: block"><path d="M8 0C3.6 0 0 3.5 0 7.9 0 13.6 8 20 8 20s8-6.4 8-12.1C16 3.5 12.4 0 8 0z" fill="#F2A7A3"/><circle cx="8" cy="7.9" r="3" fill="#16306E"/></svg>'

def mont(size, weight=800, color=NAVY, extra=''):
    return f"margin: 0; font-family: 'Montserrat', sans-serif; font-weight: {weight}; font-size: {size}px; color: {color}{extra}"

def build(f):
    j, A = f['joint'], f['abbr']
    flip = f.get('flip')
    grad = (f'linear-gradient(270deg, rgba(14,31,77,.96) 0%, rgba(14,31,77,.88) 44%, rgba(14,31,77,0) 74%)' if flip
            else f'linear-gradient(90deg, rgba(14,31,77,.96) 0%, rgba(14,31,77,.88) 44%, rgba(14,31,77,0) 74%)')
    side = 'right: 0' if flip else 'left: 0'
    checks = ''.join(f'<div style="display: flex; gap: 10px; align-items: center">{CHECK}<p style="margin: 0; font-size: 13.5px; font-weight: 600; line-height: 1.3; color: {INK}">{c}</p></div>' for c in f['checks'])
    pain, goal = STAGES[j]
    imgs = [pain, TREAT, goal]
    alts = [f'Illustration of an inflamed, painful {j} joint', 'Illustration of a catheter delivering tiny particles into small abnormal blood vessels', f'Illustration of a calm {j} joint with inflammation reduced']
    steps = ''.join(f'''<div style="display: flex; gap: 10px; align-items: flex-start; min-width: 0">
<div style="position: relative; flex: none; width: 80px; height: 80px"><img src="{B(imgs[i])}" alt="{alts[i]}" style="width: 80px; height: 80px; object-fit: cover; border-radius: 10px; display: block; border: 1px solid #E2E6EE; box-sizing: border-box"><span style="position: absolute; top: -6px; left: -6px; width: 24px; height: 24px; border-radius: 50%; background: {NAVY}; border: 2px solid #FFFFFF; color: #FFFFFF; font-family: 'Montserrat', sans-serif; font-weight: 800; font-size: 12px; line-height: 24px; text-align: center">{i + 1}</span></div>
<div style="display: flex; flex-direction: column; gap: 3px; min-width: 0"><p style="{mont(14, 800)}">{['The pain', 'The treatment', 'The goal'][i]}</p>
<p style="margin: 0; font-size: 12px; line-height: 1.4; color: {GRAY}">{s}</p></div></div>''' for i, s in enumerate(f['steps']))
    body = f'''<div style="width: 816px; height: 1056px; box-sizing: border-box; background: #FFFFFF; color: {INK}; font-family: 'Public Sans', sans-serif; display: flex; flex-direction: column; overflow: hidden">
<div style="height: 6px; flex: none; background: linear-gradient(90deg, {NAVY} 0%, {NAVY} 62%, {RED} 62%, {RED} 100%)"></div>
<div style="flex: none; padding: 14px 44px 12px; display: flex; justify-content: space-between; align-items: center">
<img src="{B(LOGO)}" alt="Advanced Joint Pain &amp; Vascular Center, a Division of Heart Vascular &amp; Leg Center" style="width: 290px; height: 70px; object-fit: contain; object-position: 0 50%; display: block">
<div style="text-align: right; display: flex; flex-direction: column; gap: 4px">
<p style="{mont(11, 800, RED, '; letter-spacing: .18em; text-transform: uppercase')}">Non-surgical joint pain care</p>
<p style="{mont(15, 700)}">Now seeing patients in Fresno</p>
</div>
</div>
<div style="position: relative; flex: none; height: 238px; overflow: hidden; background: {NAVY2}">
<img src="{B(f['hero'])}" alt="" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: {f['hpos']}; display: block">
<div style="position: absolute; inset: 0; background: {grad}"></div>
<div style="position: absolute; top: 0; bottom: 0; {side}; width: 490px; padding: 0 44px; box-sizing: border-box; display: flex; flex-direction: column; justify-content: center; gap: 12px">
<p style="{mont(12, 800, '#FFFFFF', f'; align-self: flex-start; background: {RED}; border-radius: 4px; padding: 6px 12px; letter-spacing: .14em; text-transform: uppercase')}">{f['chip']}</p>
<h1 style="{mont(36, 800, '#FFFFFF', '; line-height: 1.08; letter-spacing: -.01em')}">{f['h1']}</h1>
<p style="margin: 0; font-family: 'Montserrat', sans-serif; font-size: 18px; font-weight: 800; line-height: 1.35; color: #FFFFFF; text-shadow: 0 1px 2px rgba(0,0,0,.35)">{f['sub']}</p>
</div>
</div>
<div style="flex: none; padding: 20px 44px 0; display: grid; grid-template-columns: 236px 1fr; gap: 28px; align-items: stretch">
<div style="position: relative; border-radius: 14px; overflow: hidden; background: {f.get('ibg', '#05070C')}; min-height: 0"><img src="{B(f['ill'])}" alt="{f['ialt']}" style="position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: {f['ipos']}; display: block"></div>
<div style="display: flex; flex-direction: column; gap: 9px; min-width: 0">
<h2 style="{mont(22, 800)}">What is {A}?</h2>
<p style="margin: 0; font-size: 13.5px; line-height: 1.5">{f['what']}</p>
<div style="background: {TINT}; border-left: 5px solid {NAVY}; border-radius: 0 8px 8px 0; padding: 8px 14px"><p style="margin: 0; font-size: 12.5px; line-height: 1.45"><b style="color: {NAVY}">Who may be a candidate?</b> {f['cand']}</p></div>
<div style="display: flex; flex-direction: column; gap: 6px; margin-top: 1px">{checks}</div>
</div>
</div>
<div style="flex: none; padding: 18px 44px 0; display: flex; flex-direction: column; gap: 10px">
<div style="display: flex; align-items: center; gap: 14px"><p style="{mont(12, 800, RED, '; letter-spacing: .18em; text-transform: uppercase; white-space: nowrap')}">How {A} works</p><span style="flex: 1; height: 1px; background: #E2E6EE"></span></div>
<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px">{steps}</div>
</div>
<div style="flex: 1"></div>
<div style="flex: none; background: {NAVY}; color: #FFFFFF; padding: 16px 44px 14px; display: grid; grid-template-columns: 1fr auto; gap: 26px; align-items: center">
<div style="display: flex; flex-direction: column; gap: 6px; min-width: 0">
<p style="{mont(21, 800, '#FFFFFF', '; line-height: 1.15')}">Don’t let {j} pain control your life.</p>
<p style="margin: 0; font-size: 14px; line-height: 1.35; color: #D9E1F2">Schedule a consultation to find out whether {A} is right for you.</p>
<div style="display: flex; align-items: center; gap: 12px; margin-top: 2px">{PHONE}<p style="{mont(28, 800, '#FFFFFF', '; line-height: 1; white-space: nowrap')}">661-324-4100<span style="font-size: 20px; font-weight: 700; color: #F2A7A3">&nbsp; ext. 104</span></p></div>
<div style="display: flex; align-items: center; gap: 10px">{PIN}<p style="margin: 0; font-size: 14.5px; font-weight: 600; color: #FFFFFF">7206 N Milburn Ave, Suite 103, Fresno, CA 93722</p></div>
</div>
<div style="background: #FFFFFF; border-radius: 12px; padding: 8px 8px 7px; display: flex; flex-direction: column; align-items: center; gap: 3px; width: 122px; box-sizing: border-box">
<img src="{B(QR)}" alt="QR code to request an appointment online" style="width: 100px; height: 100px; display: block">
<p style="{mont(10.5, 800, NAVY, '; text-align: center; line-height: 1.2')}">Scan to request<br>an appointment</p>
</div>
</div>
<div style="flex: none; padding: 8px 44px 10px; background: {SAND}; font-size: 10px; line-height: 1.45; color: {GRAY}">Individual results vary; not everyone is a candidate. Your physician will review the benefits, risks and alternatives of {A} with you. A Division of Heart Vascular &amp; Leg Center · heartandleg.com</div>
</div>'''
    title = f"Procedure flyer: {A} for {j} pain"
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

for f in F:
    open(OUT + f['file'] + '.dc.html', 'w').write(build(f))
json.dump([[f['file'], f['label'], f['abbr'], f['joint']] for f in F], open('/home/claude/work/proc_list.json', 'w'))
print('ok')
