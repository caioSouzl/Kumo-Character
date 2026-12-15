#!/usr/bin/env node
// Renderiza o lettering quadro a quadro no Chromium (Playwright), sem GPU.
//
//   node render.cjs --w 1920 --h 1080 --quadros 0.5,2.5,9.9 --saida ./provas
//   node render.cjs --w 3840 --h 2160 --video kumo-4k.mp4 --fps 30 --trabalhadores 2
//
// O three.js vem do CDN fixado no lettering.html. Se houver uma cópia local do
// repositório three.js (THREE_LOCAL, padrão /home/user/three.js), ela é usada no lugar.
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');
const os = require('os');
const { spawnSync } = require('child_process');

const RAIZ = path.resolve(__dirname, '..');
const A = {};
for (let i = 2; i < process.argv.length; i += 2) A[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
const W = +(A.w || 1920), H = +(A.h || 1080), FPS = +(A.fps || 30), DUR = +(A.dur || 10);
const TRAB = +(A.trabalhadores || 1);
const THREE_LOCAL = process.env.THREE_LOCAL || '/home/user/three.js';
const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.png': 'image/png' };

function servidor() {
  return new Promise((ok) => {
    const s = http.createServer((q, r) => {
      const rel = decodeURIComponent(q.url.split('?')[0]);
      const f = path.join(RAIZ, path.normalize(rel).replace(/^([/\\])+/, ''));
      if (!f.startsWith(RAIZ)) { r.writeHead(403); r.end(); return; }
      fs.readFile(f, (e, b) => {
        if (e) { r.writeHead(404); r.end(); return; }
        r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' });
        r.end(b);
      });
    }).listen(0, '127.0.0.1', () => ok(s));
  });
}

async function abrir(porta) {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  if (fs.existsSync(path.join(THREE_LOCAL, 'build/three.module.js'))) {
    await page.route('https://cdn.jsdelivr.net/npm/three@0.187.0/**', (rota) => {
      const rel = new URL(rota.request().url()).pathname.replace('/npm/three@0.187.0/', '');
      rota.fulfill({ path: path.join(THREE_LOCAL, rel), contentType: 'text/javascript' });
    });
  }
  page.on('console', (m) => console.log('[página]', m.text()));
  page.on('pageerror', (e) => console.log('[erro na página]', e.message));
  await page.goto(`http://127.0.0.1:${porta}/lettering.html?render&w=${W}&h=${H}`);
  await page.waitForFunction('window.pronto === true', null, { timeout: 600000 });
  const cdp = await page.context().newCDPSession(page);
  const foto = async (arquivo) => {
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true });
    fs.writeFileSync(arquivo, Buffer.from(data, 'base64'));
  };
  return { browser, page, foto };
}

async function quadros(porta, tempos, pasta, nome) {
  const { browser, page, foto } = await abrir(porta);
  console.log(JSON.stringify(await page.evaluate('window.info()')));
  for (const [i, t] of tempos.entries()) {
    const t0 = Date.now();
    await page.evaluate((x) => window.renderAt(x), t);
    await foto(path.join(pasta, nome(i, t)));
    if (i % 10 === 0 || tempos.length < 30) console.log(`quadro t=${t.toFixed(3)} s em ${Date.now() - t0} ms`);
  }
  await browser.close();
}

(async () => {
  const srv = await servidor();
  const porta = srv.address().port;
  try {
    if (A.quadros) {
      const pasta = path.resolve(A.saida || '.');
      fs.mkdirSync(pasta, { recursive: true });
      const tempos = A.quadros.split(',').map(Number);
      await quadros(porta, tempos, pasta, (i, t) => `q_${t.toFixed(2)}.png`);
    } else if (A.video) {
      const total = Math.round(DUR * FPS);
      const de = +(A.de || 0), ate = +(A.ate || total);
      const pasta = fs.mkdtempSync(path.join(A.tmp || os.tmpdir(), 'kumo-quadros-'));
      const lotes = Array.from({ length: TRAB }, () => []);
      for (let i = de; i < ate; i++) lotes[Math.floor(((i - de) * TRAB) / (ate - de))].push(i);
      const ini = Date.now();
      await Promise.all(lotes.map((lote) => quadros(porta, lote.map((i) => i / FPS), pasta,
        (j) => `q_${String(lote[j]).padStart(4, '0')}.png`)));
      console.log(`${ate - de} quadros em ${((Date.now() - ini) / 1000).toFixed(0)} s`);
      const saida = path.resolve(A.video);
      const crf = A.crf || '16';
      const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-start_number', String(de),
        '-i', path.join(pasta, 'q_%04d.png'), '-vf', 'scale=out_color_matrix=bt709:out_range=tv',
        '-c:v', 'libx264', '-preset', A.preset || 'slow', '-crf', crf, '-pix_fmt', 'yuv420p',
        '-x264-params', A.x264 || 'aq-mode=3:deblock=-1,-1',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
        '-movflags', '+faststart', saida], { stdio: 'inherit' });
      if (r.status !== 0) throw new Error('ffmpeg falhou');
      if (A.manter) console.log('quadros em', pasta);
      else fs.rmSync(pasta, { recursive: true, force: true });
      console.log('vídeo:', saida);
    }
  } finally {
    srv.close();
  }
})().catch((e) => { console.error(e); process.exit(1); });
