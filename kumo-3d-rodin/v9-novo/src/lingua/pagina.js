// A língua na página do estúdio: toca as duas animações quadro a quadro, mede a peça e confere os botões da aba Rosto. Só leitura.
// node src/lingua/pagina.js <pasta do three@0.147.0> <saida.json> <pasta das fotos>
const { chromium } = require('playwright'), fs = require('fs'), http = require('http'), path = require('path'); const [, , TRES, SAI, FOTOS] = process.argv, R = path.resolve(__dirname, '../../..');
const TIPO = { '.html': 'text/html', '.json': 'application/json', '.jpg': 'image/jpeg', '.wasm': 'application/wasm' };
const srv = http.createServer((q, r) => { const f = path.join(R, path.normalize('/' + decodeURIComponent(q.url.split('?')[0]))); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TIPO[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] }), c = await b.newContext({ viewport: { width: 1280, height: 800 } }), erros = [];
  await c.route('https://**', (r) => { const m = r.request().url().match(/three@0\.147\.0\/([^?]*)/); return m ? r.fulfill({ path: path.join(TRES, m[1]), contentType: 'text/javascript' }) : r.abort(); });
  const p = await c.newPage(); p.on('pageerror', (e) => erros.push(e.message));
  await p.goto(`http://localhost:${srv.address().port}/v6-dev/kumo-central/index.html`); await p.click('.modelo[data-modelo="v9"]'); await p.waitForFunction(() => document.querySelector('#loading').hidden, null, { timeout: 120000 });
  await p.evaluate(() => { window.medirLingua = () => { const K = window.__kumo; K.scene.updateMatrixWorld(true); const o = {}; for (const n in K.bones) if (/^lingua_/.test(n) && !/controle|mira/.test(n)) o[n] = new THREE.Vector3().setFromMatrixPosition(K.bones[n].matrixWorld).toArray();
    const m = K.meshes().find((x) => x.userData.nome === 'Kumo_Lingua'), P = m.geometry.attributes.position, lo = [9, 9, 9], hi = [-9, -9, -9], v = new THREE.Vector3(); m.skeleton.update();
    for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i); m.boneTransform(i, v); v.applyMatrix4(m.matrixWorld); v.toArray().forEach((x, k) => { lo[k] = Math.min(lo[k], x); hi[k] = Math.max(hi[k], x); }); } return { ossos: o, caixa: [lo, hi] }; }; });
  const r = await p.evaluate(() => { const K = window.__kumo, R = {}; for (const [a, n] of [['Lingua_Lancar', 28], ['Boca_Abrir', 26]]) { const M = K.mixer(); M.stopAllAction(); const ac = M.clipAction(K.clipes().find((x) => x.name === a)); ac.reset().play(); R[a] = []; for (let q = 1; q <= n; q++) { ac.time = q / 24; M.update(0); R[a].push(window.medirLingua()); } M.stopAllAction(); } return R; });
  fs.writeFileSync(SAI, JSON.stringify(r)); await p.reload(); await p.click('.modelo[data-modelo="v9"]'); await p.waitForFunction(() => document.querySelector('#loading').hidden, null, { timeout: 120000 });
  await p.click('.tab[data-tab="rosto"]'); await p.click('#linguaMira'); await p.waitForTimeout(700); await p.screenshot({ path: `${FOTOS}/mirar.png` });
  await p.locator('#linguaAlc').fill('0.6'); await p.evaluate(() => window.__kumo.ctrlSet && document.querySelector('#linguaAlc').dispatchEvent(new Event('input'))); await p.waitForTimeout(700); await p.screenshot({ path: `${FOTOS}/alcance.png` });
  await p.evaluate(() => document.querySelector('#csContorno').click()); await p.waitForTimeout(1500); await p.screenshot({ path: `${FOTOS}/contorno.png` });
  await p.evaluate(() => [...document.querySelectorAll('#csCores button')].find((x) => x.dataset.cor !== 'verde').click()); await p.waitForTimeout(6000); await p.screenshot({ path: `${FOTOS}/cor.png` });
  console.log('PAGINA', JSON.stringify({ erros })); await b.close(); srv.close();
})().catch((e) => { console.error(e); process.exit(1); });
