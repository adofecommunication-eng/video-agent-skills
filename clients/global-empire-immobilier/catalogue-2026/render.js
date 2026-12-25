// Rend catalogue.html en PDF A4 + aperçus PNG des pages.
const {chromium} = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const dir = __dirname, prev = process.argv[2];
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 794, height: 1123}});
  await p.goto('file://' + path.join(dir, 'catalogue.html'), {waitUntil: 'networkidle'});
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({path: path.join(dir, 'Catalogue-GEI-2026-2027.pdf'), format: 'A4', printBackground: true, preferCSSPageSize: true});
  if (prev) {
    fs.mkdirSync(prev, {recursive: true});
    const pages = await p.$$('section.page');
    for (let i = 0; i < pages.length; i++) await pages[i].screenshot({path: path.join(prev, `p${String(i + 1).padStart(2, '0')}.png`)});
  }
  await b.close();
})();
