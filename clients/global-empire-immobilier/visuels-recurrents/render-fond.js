// Rend les fonds bleus rayés GEI en 4K (PNG) dans ./png/
const {chromium} = require('playwright');
const path = require('path');
(async () => {
  const dir = __dirname;
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 3840, height: 3840}, deviceScaleFactor: 1});
  await p.goto('file://' + path.join(dir, 'fond-bleu-raye.html'), {waitUntil: 'networkidle'});
  for (const el of await p.$$('section.s')) {
    const name = await el.getAttribute('data-name');
    await el.screenshot({path: path.join(dir, 'png', name + '.png')});
  }
  await b.close();
})();
