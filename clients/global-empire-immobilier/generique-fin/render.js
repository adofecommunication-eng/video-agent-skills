// Rend le générique image par image (30 i/s, 8 s) puis l'assemble en MP4 avec ffmpeg.
const {chromium} = require('playwright');
const path = require('path'), fs = require('fs'), {execFileSync} = require('child_process');
(async () => {
  const dir = __dirname, frames = path.join(dir, 'frames');
  fs.rmSync(frames, {recursive: true, force: true}); fs.mkdirSync(frames);
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1080, height: 1920}});
  await p.goto('file://' + path.join(dir, 'generique.html') + (process.env.NOIN ? '#noin' : ''), {waitUntil: 'networkidle'});
  await p.evaluate(() => document.fonts.ready);
  const FPS = 30, DUR = 15.5;
  for (let i = 0; i < FPS * DUR; i++) {
    await p.evaluate(t => window.seek(t), i / FPS);
    await p.screenshot({path: path.join(frames, String(i).padStart(4, '0') + '.png')});
  }
  await b.close();
  const out = path.join(dir, 'video-muette.mp4');
  execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-framerate', String(FPS), '-i', path.join(frames, '%04d.png'),
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'slow', '-movflags', '+faststart', out]);
  fs.copyFileSync(path.join(frames, String(Math.round(FPS*15)-1).padStart(4,'0')+'.png'), path.join(dir, 'generique-fin-gei-derniere-image.png'));
  fs.rmSync(frames, {recursive: true, force: true});
  console.log(out);
})();
