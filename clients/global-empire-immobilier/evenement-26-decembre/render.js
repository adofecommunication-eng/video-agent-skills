// Rendu des kakémonos et du flyer GEI.
// Aperçus PNG (1x) dans ./apercu/ ; fichiers d'impression dans ./impression/ :
//  - kakémonos 85x200 cm : JPEG 3400x8000 px (~100 dpi) + PDF vectoriel
//  - flyer A5 avec 3 mm de fond perdu (154x216 mm) : PDF recto-verso au format réel
const {chromium} = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const dir = __dirname, html = 'file://' + path.join(dir, 'supports.html');
  for (const d of ['apercu', 'impression']) fs.mkdirSync(path.join(dir, d), {recursive: true});
  const b = await chromium.launch();

  const p = await b.newPage({viewport: {width: 1540, height: 2160}, deviceScaleFactor: 1});
  await p.goto(html, {waitUntil: 'networkidle'}); await p.evaluate(() => document.fonts.ready);
  for (const el of await p.$$('section.s')) {
    await el.screenshot({path: path.join(dir, 'apercu', (await el.getAttribute('data-name')) + '.png')});
  }

  const hd = await b.newPage({viewport: {width: 850, height: 2000}, deviceScaleFactor: 4});
  await hd.goto(html, {waitUntil: 'networkidle'}); await hd.evaluate(() => document.fonts.ready);
  for (const el of await hd.$$('section.s:not(.flyer)')) {
    const n = await el.getAttribute('data-name');
    await el.screenshot({path: path.join(dir, 'impression', n + '-85x200cm.jpg'), type: 'jpeg', quality: 95});
  }

  // PDF : on isole chaque support sur sa propre page
  const pdf = async (sel, file, w, h, scale) => {
    const q = await b.newPage();
    await q.goto(html, {waitUntil: 'networkidle'}); await q.evaluate(() => document.fonts.ready);
    await q.evaluate((sel) => {
      document.querySelectorAll('section.s').forEach(s => { if (!s.matches(sel)) s.remove(); });
      document.body.style.background = 'none';
      document.querySelectorAll('section.s').forEach(s => { s.style.margin = '0'; s.style.breakAfter = 'page'; });
    }, sel);
    await q.pdf({path: path.join(dir, 'impression', file), width: w, height: h, scale, printBackground: true, margin: {top: 0, right: 0, bottom: 0, left: 0}});
    await q.close();
  };
  await pdf('[data-name="kakemono-A-programmes"]', 'kakemono-A-programmes-85x200cm.pdf', '850px', '2000px', 1);
  await pdf('[data-name="kakemono-B-construction"]', 'kakemono-B-construction-85x200cm.pdf', '850px', '2000px', 1);
  await pdf('.flyer', 'flyer-A5-recto-verso-fond-perdu-3mm.pdf', '154mm', '216mm', 0.37795);
  await b.close();
})();
