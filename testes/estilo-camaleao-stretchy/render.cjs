// Abre o editor (dev server local), carrega o .stretch pelo input de arquivo do próprio app e captura quadros do canvas.
const { chromium } = require('playwright'); // precisa de 'npm i playwright' e do Chromium já instalado
const path = require('path');
const [, , stretch, outDir, frames] = process.argv;   // frames: "0,42" ou "all"
const fs = require('fs'); fs.mkdirSync(outDir, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1 });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('http://localhost:5180/', { waitUntil: 'networkidle' });
  await p.waitForTimeout(1500);
  const input = p.locator('input[type=file]').first();
  await input.setInputFiles(stretch);
  await p.waitForTimeout(2500);
  await p.evaluate(async () => {
    const E = await import('/src/store/editorStore.js');
    E.useEditorStore.setState({ editorMode: 'animation', view: { zoom: 0.78, panX: 150, panY: 40 } });
    const A = await import('/src/store/animationStore.js');
    A.useAnimationStore.setState({ activeAnimationId: 'anim_cam', isPlaying: false, loop: false });
  });
  const list = frames === 'all' ? [...Array(96).keys()] : frames.split(',').map(Number);
  for (const f of list) {
    await p.evaluate(async (t) => {
      const A = await import('/src/store/animationStore.js');
      A.useAnimationStore.setState({ currentTime: t, isPlaying: false });
    }, f / 24 * 1000);
    await p.waitForTimeout(120);
    await p.screenshot({ path: path.join(outDir, `f${String(f).padStart(3, '0')}.png`), clip: { x: 220, y: 40, width: 754, height: 690 } });
  }
  console.log('frames', list.length, 'erros', errs.slice(0, 5));
  await b.close();
})().catch(e => { console.error('FALHA', e.message); process.exit(1); });
