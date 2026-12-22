// Renders a composition that exposes window.render(t) to video or stills.
//   node render.cjs <film_dir> <vertical|landscape> <cut> video
//   node render.cjs <film_dir> <vertical|landscape> <cut> stills 4.5,12,30
//   node render.cjs <film_dir> <vertical|landscape> <cut> sfx   (prints window.sfxEvents(cut) as JSON)
// Env: MUSIC=<version> is passed to the page as ?m= (for its credit line); FROM=<s> renders from
// that time on and OUT=<file> names the video, so one scene can be re-rendered and spliced in.
// The page is opened as index.html?f=<fmt>&c=<cut> and must set window.ready (a promise)
// and window.durations[cut]. Frames go as JPEGs straight into ffmpeg (x264, CRF 17, 30 fps).
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');
const [film, fmt, cut, mode, list] = process.argv.slice(2);
const dir = path.resolve(film);
const V = fmt === 'vertical'; const W = V ? 1080 : 1920, H = V ? 1920 : 1080;
const FPS = 30;
fs.mkdirSync(path.join(dir, 'out'), { recursive: true });
(async () => {
  const b = await chromium.launch();
  const p = await (await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 })).newPage();
  p.on('pageerror', (e) => console.log('pageerror', e.message));
  p.on('console', (m) => m.type() === 'error' && console.log('console', m.text()));
  await p.goto('file://' + path.join(dir, 'index.html') + `?f=${fmt}&c=${cut}&m=${process.env.MUSIC || ''}`, { waitUntil: 'load' });
  await p.evaluate(() => window.ready);
  const dur = await p.evaluate((c) => window.durations[c], cut);
  if (mode === 'sfx') console.log(JSON.stringify(await p.evaluate((c) => window.sfxEvents(c), cut)));
  else if (mode === 'stills') {
    for (const t of list.split(',').map(Number)) {
      await p.evaluate((t) => window.render(t), t);
      await p.screenshot({ path: path.join(dir, 'out', `s-${fmt}-${cut}-${t.toFixed(1)}.png`) });
    }
  } else {
    const out = path.join(dir, 'out', process.env.OUT || `${fmt}-${cut}-silent.mp4`);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const N = Math.round(FPS * dur), F0 = Math.round(FPS * (+process.env.FROM || 0));
    for (let i = F0; i < N; i++) {
      await p.evaluate((t) => window.render(t), i / FPS);
      const buf = await p.screenshot({ type: 'jpeg', quality: 94 });
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
      if (i % 300 === 0) console.log(fmt, cut, i, '/', N);
    }
    ff.stdin.end(); await new Promise((r) => ff.on('close', r));
    console.log('wrote', out, dur + 's');
  }
  await b.close();
})();
