// Rendu haute définition du panneau 12 m² (4 m x 3 m) : 2000x1500 CSS x4 = 8000x6000 px
const {chromium} = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const dir = __dirname, out = path.join(dir, 'impression');
  fs.mkdirSync(out, {recursive: true});
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 2000, height: 1500}, deviceScaleFactor: 4});
  await p.goto('file://' + path.join(dir, 'panneau-rives-12m2.html'), {waitUntil: 'networkidle'});
  await p.evaluate(() => document.fonts.ready);
  const el = await p.$('section.s');
  await el.screenshot({path: path.join(out, 'panneau-rives-opulence-12m2-8000x6000.jpg'), type: 'jpeg', quality: 95});
  await p.pdf({path: path.join(out, 'panneau-rives-opulence-12m2.pdf'), width: '2000px', height: '1500px', printBackground: true, pageRanges: '1'});
  await b.close();
})();
