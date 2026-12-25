// Affiche A3 recto verso : PDF + aperçus PNG.
const {chromium} = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const dir = __dirname, prev = process.argv[2];
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1123, height: 1587}});
  await p.goto('file://' + path.join(dir, 'affiche-a3.html'), {waitUntil: 'networkidle'});
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({path: path.join(dir, 'Affiche-GEI-A3-recto-verso.pdf'), format: 'A3', printBackground: true, preferCSSPageSize: true});
  if (prev) { fs.mkdirSync(prev, {recursive: true}); const s = await p.$$('section.page'); for (let i = 0; i < s.length; i++) await s[i].screenshot({path: path.join(prev, `a3-${i + 1}.png`)}); }
  await b.close();
})();
