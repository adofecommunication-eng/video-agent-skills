// Affiche A3 recto verso : PDF + aperçus PNG.
const {chromium} = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const dir = __dirname, prev = process.argv[2];
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1587, height: 1123}});
  await p.goto('file://' + path.join(dir, 'depliant-a3.html'), {waitUntil: 'networkidle'});
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({path: path.join(dir, 'Depliant-GEI-A3-ouvert-A4-ferme.pdf'), width: '420mm', height: '297mm', printBackground: true, preferCSSPageSize: true});
  if (prev) { fs.mkdirSync(prev, {recursive: true}); const s = await p.$$('section.sheet'); for (let i = 0; i < s.length; i++) await s[i].screenshot({path: path.join(prev, `dep-${i + 1}.png`)}); }
  await b.close();
})();
