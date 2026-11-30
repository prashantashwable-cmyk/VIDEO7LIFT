// Draws the phone screens, monitor UI, notebook pages, calendar and wall logo used as textures in the
// 3D scenes, with correct Devanagari shaping. usage: node film3d/assets/ui/make_ui.js  -> film3d/assets/ui/*.png
const { chromium } = require('playwright');
const path = require('path');
const DIR = __dirname;
const FONTS = path.resolve(DIR, '../../../film/fonts');
const fs = require('fs');
// photos are embedded as data URIs: CSS background images are not awaited before the screenshot
const IMG = f => `data:image/jpeg;base64,${fs.readFileSync(path.join(DIR, f)).toString('base64')}`;

const BASE = `
@font-face{font-family:Mukta;font-weight:400;src:url(file://${FONTS}/mukta-devanagari-400-normal.woff2)}
@font-face{font-family:Mukta;font-weight:600;src:url(file://${FONTS}/mukta-devanagari-600-normal.woff2)}
@font-face{font-family:Mukta;font-weight:700;src:url(file://${FONTS}/mukta-devanagari-700-normal.woff2)}
@font-face{font-family:MuktaL;src:url(file://${FONTS}/mukta-latin-600-normal.woff2)}
@font-face{font-family:Tiro;src:url(file://${FONTS}/tiro-devanagari-marathi-devanagari-400-normal.woff2)}
*{box-sizing:border-box;margin:0;padding:0} body{font-family:Mukta,MuktaL,sans-serif}
.navy{background:#0b2d5b}.amber{color:#e9b949}`;

const PHONE = (body, bg = '#0e1726') => ({ w: 540, h: 1170, html: `<div style="width:540px;height:1170px;background:${bg};color:#fff;position:relative;overflow:hidden">
  <div style="display:flex;justify-content:space-between;padding:18px 34px 0;font:600 26px MuktaL">
  <span>9:41</span><span>▮▮▮ 4G ▮</span></div>${body}</div>` });

const page = (title, lines, extra = '') => ({ w: 1400, h: 1000, html: `
<div style="width:1400px;height:1000px;display:flex;background:#f3efe4">
 ${[0, 1].map(i => `<div style="flex:1;position:relative;padding:70px 80px;
   background:repeating-linear-gradient(#f3efe4 0 58px,#9fb7d8 58px 60px);
   border-${i ? 'left' : 'right'}:3px solid #d7cfbd;box-shadow:inset ${i ? 18 : -18}px 0 30px rgba(0,0,0,.08)">
   ${i === 0 ? `<div style="font:56px Tiro;color:#1d3a8a;margin-bottom:24px;transform:rotate(-1.5deg)">${title}</div>
     ${lines.map(l => `<div style="font:44px Tiro;color:#22408f;line-height:60px;transform:rotate(${(Math.random() - .5) * 2}deg)">${l}</div>`).join('')}`
    : extra}</div>`).join('')}
</div>` });

const SCREENS = {
  // Vinayak's phone, on speaker, scene 02
  phone_call: PHONE(`
   <div style="text-align:center;margin-top:150px">
    <div style="width:210px;height:210px;border-radius:50%;background:#3b6db3;margin:0 auto;display:flex;align-items:center;justify-content:center;font:700 100px Mukta">सु</div>
    <div style="font:600 58px Mukta;margin-top:40px">सुधीर काका</div>
    <div style="font:400 36px Mukta;color:#9fb3cf;margin-top:10px">कॉल चालू · 00:24</div>
   </div>
   <div style="position:absolute;bottom:300px;left:0;right:0;display:flex;justify-content:space-around;padding:0 50px">
    ${[['🔊', 'स्पीकर', 1], ['🎙', 'म्यूट', 0], ['⌨', 'कीपॅड', 0]].map(([i, t, on]) => `<div style="text-align:center">
     <div style="width:120px;height:120px;border-radius:50%;background:${on ? '#fff' : '#26344d'};color:${on ? '#0e1726' : '#fff'};font:56px sans-serif;display:flex;align-items:center;justify-content:center">${i}</div>
     <div style="font:400 30px Mukta;margin-top:12px">${t}</div></div>`).join('')}
   </div>
   <div style="position:absolute;bottom:110px;left:50%;margin-left:-70px;width:140px;height:140px;border-radius:50%;background:#e5484d;font:70px sans-serif;display:flex;align-items:center;justify-content:center">✆</div>`),
  // the contact that gets shared at the end of scene 02
  phone_share: PHONE(`
   <div style="background:#16233a;padding:26px 34px;margin-top:16px;font:600 40px Mukta">← सुधीर काका</div>
   <div style="padding:34px">
    <div style="background:#24334f;border-radius:28px 28px 28px 6px;padding:26px 30px;font:400 38px/1.4 Mukta;max-width:440px">AIEC शी बोलून पाहा. तिथे कामाच्या प्रत्येक टप्प्याची नोंद ठेवता येते.</div>
    <div style="background:#fff;color:#0b2d5b;border-radius:24px;margin-top:30px;overflow:hidden;max-width:440px">
     <div style="background:#0b2d5b;color:#fff;padding:22px 28px;font:700 44px MuktaL">AIEC</div>
     <div style="padding:22px 28px;font:400 32px/1.4 Mukta">All India Elevators Company<br><b style="font-weight:600">संपर्क जतन करा</b></div>
    </div>
    <div style="margin:40px 0 0 auto;background:#2f6f4f;border-radius:28px 28px 6px 28px;padding:24px 30px;font:400 38px Mukta;width:fit-content">धन्यवाद, आत्ता फोन करतो.</div>
   </div>`),
  // Nikhil's camera, scene 03
  app_camera: PHONE(`
   <div style="position:absolute;top:120px;left:0;right:0;height:760px;background:url(${IMG('photo_sahyadri.jpg')}) center/cover"></div>
   <div style="position:absolute;top:120px;left:0;right:0;height:760px;background:
      linear-gradient(90deg,transparent 33%,rgba(255,255,255,.35) 33.3%,transparent 33.6%,transparent 66.4%,rgba(255,255,255,.35) 66.7%,transparent 67%),
      linear-gradient(transparent 33%,rgba(255,255,255,.35) 33.3%,transparent 33.6%,transparent 66.4%,rgba(255,255,255,.35) 66.7%,transparent 67%)"></div>
   <div style="position:absolute;top:140px;left:30px;background:rgba(11,45,91,.85);border-radius:14px;padding:8px 18px;font:600 28px Mukta">📍 पिंपरी-चिंचवड · GPS ✓</div>
   <div style="position:absolute;bottom:130px;left:50%;margin-left:-75px;width:150px;height:150px;border-radius:50%;border:10px solid #fff;background:#e9b949"></div>
   <div style="position:absolute;bottom:60px;left:0;right:0;text-align:center;font:600 32px Mukta;color:#e9b949">साइटचा फोटो</div>`, '#000'),
  // Nikhil's record form with the duplicate check, scene 03
  app_form: PHONE(`
   <div class="navy" style="padding:26px 34px;margin-top:16px;font:700 40px Mukta">AIEC · नवीन साइट नोंद</div>
   <div style="padding:26px 30px;background:#f4f6fa;color:#0e1726;height:1100px">
    <div style="display:flex;gap:18px">
     <div style="width:250px;height:190px;border-radius:16px;background:url(${IMG('photo_sahyadri.jpg')}) center/cover"></div>
     <div style="flex:1;font:400 30px/1.5 Mukta"><b style="font-weight:700;font-size:36px">सह्याद्री निवास</b><br>८ मजले · नवीन इमारत<br><span style="color:#2f7d4f;font-weight:600">📍 GPS ठिकाण जोडलं</span></div>
    </div>
    ${[['संपर्क', 'विनायक कुलकर्णी (बिल्डर)'], ['फोटो', '३ फोटो · फलक, प्रवेशद्वार, लिफ्टची जागा'], ['गरज', 'नवीन लिफ्ट · ८ थांबे']].map(([k, v]) => `
     <div style="background:#fff;border-radius:16px;padding:18px 22px;margin-top:20px;box-shadow:0 2px 6px rgba(0,0,0,.06)">
      <div style="font:600 26px Mukta;color:#64748b">${k}</div><div style="font:600 32px Mukta">${v}</div></div>`).join('')}
    <div style="background:#fff4d6;border:3px solid #e9b949;border-radius:16px;padding:18px 22px;margin-top:22px;font:600 30px/1.4 Mukta;color:#7a4b00">
      ⚠ या पत्त्यावर आधीची नोंद आहे का? तपासणी केली — नवीन संधी</div>
    <div style="display:flex;align-items:center;justify-content:space-between;background:#fff;border-radius:16px;padding:18px 22px;margin-top:20px;font:600 30px Mukta">
      पुन्हा संपर्कासाठी परवानगी <span style="background:#2f7d4f;color:#fff;border-radius:30px;padding:6px 22px">✓ हो</span></div>
    <div class="navy" style="color:#fff;text-align:center;border-radius:18px;padding:22px;margin-top:26px;font:700 38px Mukta">नोंद पाठवा</div>
   </div>`, '#0b2d5b'),
  // Swati's monitor, scene 04
  monitor_record: { w: 1600, h: 1000, html: `
   <div style="width:1600px;height:1000px;display:flex;background:#eef2f7;color:#0e1726">
    <div class="navy" style="width:300px;color:#fff;padding:40px 30px">
     <div style="font:700 64px MuktaL;color:#fff">AIEC</div><div style="font:400 24px Mukta;color:#9fb3cf;margin-bottom:50px">Elevator OS</div>
     ${['नवीन संधी', 'ग्राहक', 'प्रस्ताव', 'हिशेब', 'साइट तपासणी', 'सेवा'].map((t, i) => `<div style="font:600 32px Mukta;padding:16px 20px;border-radius:12px;margin-bottom:8px;${i === 0 ? 'background:#e9b949;color:#0b2d5b' : ''}">${t}</div>`).join('')}
    </div>
    <div style="flex:1;padding:44px 54px">
     <div style="display:flex;justify-content:space-between;align-items:center">
      <div><div style="font:600 28px Mukta;color:#64748b">नवीन संधी · आज, संध्याकाळ ६:१०</div><div style="font:700 60px Mukta">सह्याद्री निवास, पिंपरी-चिंचवड</div></div>
      <div style="background:#2f7d4f;color:#fff;border-radius:40px;padding:12px 30px;font:600 30px Mukta">नवीन</div></div>
     <div style="display:flex;gap:24px;margin-top:30px">
      <div style="width:470px;height:340px;border-radius:18px;background:url(${IMG('photo_sahyadri.jpg')}) center/cover"></div>
      <div style="width:330px;display:flex;flex-direction:column;gap:20px">
       <div style="height:160px;border-radius:18px;background:url(${IMG('photo_sign.jpg')}) center/cover"></div>
       <div style="height:160px;border-radius:18px;background:#d9e2ee;display:flex;align-items:center;justify-content:center;font:600 30px Mukta;color:#475569">📍 नकाशावर ठिकाण</div></div>
      <div style="flex:1;background:#fff;border-radius:18px;padding:26px 30px;font:400 30px/1.7 Mukta">
       <b style="font-weight:700">संपर्क:</b> विनायक कुलकर्णी<br><b style="font-weight:700">इमारत:</b> ८ मजले, नवीन<br><b style="font-weight:700">गरज:</b> नवीन लिफ्ट<br><b style="font-weight:700">परवानगी:</b> ✓ पुन्हा संपर्क</div></div>
     <div style="display:flex;gap:0;margin-top:40px;align-items:center">
      ${['नोंद', 'पडताळणी', 'प्रस्ताव', 'साइट तपासणी', 'काम'].map((t, i) => `<div style="flex:1;text-align:center">
       <div style="width:56px;height:56px;border-radius:50%;margin:0 auto;background:${i === 0 ? '#2f7d4f' : i === 1 ? '#e9b949' : '#cbd5e1'};color:#fff;font:700 30px Mukta;display:flex;align-items:center;justify-content:center">${i === 0 ? '✓' : i + 1}</div>
       <div style="font:600 28px Mukta;margin-top:10px;color:${i < 2 ? '#0e1726' : '#94a3b8'}">${t}</div></div>`).join('')}
     </div>
     <div style="display:flex;justify-content:space-between;align-items:center;margin-top:44px;background:#fff;border-radius:18px;padding:22px 30px">
      <div style="font:400 30px Mukta">नोंद केली: <b style="font-weight:700">निखिल शिंदे</b> · फील्ड कर्मचारी</div>
      <div class="navy" style="color:#fff;border-radius:14px;padding:14px 30px;font:700 30px Mukta">📞 निखिलला फोन करा</div></div>
    </div></div>` },
  // Vinayak's own building, as the customer sees it (scene 05)
  app_status: PHONE(`
   <div class="navy" style="padding:26px 34px;margin-top:16px;font:700 40px Mukta">AIEC · माझी लिफ्ट</div>
   <div style="padding:24px 30px;background:#f4f6fa;color:#0e1726;height:1100px">
    <div style="display:flex;gap:18px;align-items:center">
     <div style="width:200px;height:150px;border-radius:16px;background:url(${IMG('photo_sahyadri.jpg')}) center/cover"></div>
     <div style="font:400 30px/1.4 Mukta"><b style="font-weight:700;font-size:38px">सह्याद्री निवास</b><br>लिफ्ट · ८ थांबे</div></div>
    ${[['✓', 'प्रस्ताव मंजूर', 'done'], ['✓', 'टोकन रक्कम — बँकेत जमा', 'done'], ['●', 'साइट तयारी: शाफ्ट, खड्डा, वीज', 'now'],
       ['○', 'गुणवत्ता तपासणी', 'next'], ['○', 'माल पाठवणी', 'next'], ['○', 'बसवणी व सुपूर्दगी', 'next']].map(([i, t, st]) => `
     <div style="display:flex;align-items:center;gap:20px;background:#fff;border-radius:16px;padding:16px 22px;margin-top:16px;
       ${st === 'now' ? 'border:3px solid #e9b949' : ''}">
      <div style="width:56px;height:56px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;font:700 30px Mukta;
        background:${st === 'done' ? '#2f7d4f' : st === 'now' ? '#e9b949' : '#cbd5e1'};color:#fff">${i}</div>
      <div style="font:600 31px Mukta;color:${st === 'next' ? '#94a3b8' : '#0e1726'}">${t}</div></div>`).join('')}
    <div style="background:#0b2d5b;color:#fff;border-radius:16px;padding:20px 24px;margin-top:22px;font:600 30px/1.45 Mukta">
      पुढचं पाऊल: <span style="color:#e9b949">तुमच्याकडून</span> — शाफ्टचं माप तयार ठेवा<br>
      <span style="font-weight:400;color:#cbd5e1">जबाबदार: स्वाती देशमुख · निलेश पाटील</span></div>
   </div>`, '#0b2d5b'),
  aiec_logo: { w: 1600, h: 520, html: `<div style="width:1600px;height:520px;display:flex;align-items:center;justify-content:center;gap:50px;background:#0b2d5b;color:#fff">
    <div style="width:250px;height:330px;border:14px solid #e9b949;border-radius:20px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:20px">
     <div style="font:120px sans-serif;color:#e9b949;line-height:.8">▲</div><div style="font:120px sans-serif;color:#e9b949;line-height:.8">▼</div></div>
    <div><div style="font:700 210px MuktaL;letter-spacing:12px;line-height:1">AIEC</div>
     <div style="font:600 48px MuktaL;letter-spacing:7px;color:#cbd5e1">ALL INDIA ELEVATORS COMPANY</div>
     <div style="font:600 64px Mukta;color:#e9b949;margin-top:14px">विश्वासाची उंची</div></div></div>` },
  nb_numbers: page('फोन नंबर', ['शर्मा लिफ्ट — ९८२२·····१२', 'देशपांडे साहेब — ९८५०·····४७', 'मोरे (वायरिंग) — ९७६४·····०३', 'कोण तो लिफ्टवाला?? — ?'],
    `<div style="font:72px Tiro;color:#c0262d;margin-top:180px;padding:30px 40px;border:6px solid #c0262d;border-radius:50%;transform:rotate(-6deg);text-align:center">परत फोन<br>करायचा!</div>
     <div style="font:40px Tiro;color:#22408f;margin-top:60px;transform:rotate(2deg)">कोणाला? कधी? 🤔</div>`),
  nb_costs: page('अंदाजे किंमत', ['लिफ्ट (८ थांबे) — <s>१४ लाख</s>', '— <s>१६.५ लाख</s> ?', 'वायरिंग वेगळं?', 'हप्ते कसे?'],
    `<div style="font:48px Tiro;color:#22408f;margin-top:120px;transform:rotate(-2deg)">पैसे दिल्यावर<br>काम पुढे जाईल का?</div>`),
  nb_dates: page('कामाची तारीख', ['रहिवाशांना सांगितलं — दिवाळी', 'साइट तयारी — ?', 'माल कधी येणार — ?', 'सुरुवात — ??'],
    `<div style="font:56px Tiro;color:#c0262d;margin-top:160px;transform:rotate(-4deg)">वचन दिलंय!</div>`),
  calendar: { w: 600, h: 800, html: `<div style="width:600px;height:800px;background:#fff;color:#0e1726;padding:30px">
    <div style="background:#c0262d;color:#fff;text-align:center;font:700 54px Mukta;padding:16px;border-radius:10px">नोव्हेंबर २०२६</div>
    <div style="display:grid;grid-template-columns:repeat(7,1fr);gap:8px;margin-top:20px;text-align:center;font:600 26px Mukta;color:#64748b">
     ${['र', 'सो', 'मं', 'बु', 'गु', 'शु', 'श'].map(d => `<div>${d}</div>`).join('')}</div>
    <div style="display:grid;grid-template-columns:repeat(7,1fr);gap:10px;margin-top:10px;text-align:center;font:600 38px Mukta">
     ${Array.from({ length: 30 }, (_, i) => '०१२३४५६७८९'.split('')).map((digits, i) => `<div style="padding:14px 0;border-radius:8px;${i === 9 ? 'background:#e9b949' : ''}">${String(i + 1).split('').map(ch => digits[+ch]).join('')}</div>`).join('')}
    </div></div>` },
};

(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  for (const [name, s] of Object.entries(SCREENS)) {
    const p = await b.newPage({ viewport: { width: s.w, height: s.h } });
    await p.setContent(`<!doctype html><meta charset="utf-8"><style>${BASE}</style>${s.html}`, { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(150);
    await p.screenshot({ path: path.join(DIR, `${name}.png`) });
    await p.close();
    console.log('wrote', name);
  }
  await b.close();
})();
