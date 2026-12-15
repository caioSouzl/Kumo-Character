// Renderiza a assinatura em sequência PNG (fundo transparente quando fundo=transparente).
// Uso: node render.cjs <pasta-saida> "<parametros da URL>" [fps]
// Ex.:  node render.cjs quadros "icone=6&fundo=transparente&modo=solido" 30
// Se a saída terminar em .png, grava só o quadro final.
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

(async () => {
  const [out, params = '', fpsArg = '30'] = process.argv.slice(2);
  if (!out) { console.error('Uso: node render.cjs <pasta-saida> "<parametros>" [fps]'); process.exit(1); }
  const fps = +fpsArg;
  const soUltimo = out.endsWith('.png'); // saída .png = só o quadro final (marca d'água estática)
  fs.mkdirSync(soUltimo ? path.dirname(out) : out, { recursive: true });
  const page = path.resolve(__dirname, '..', 'assinatura.html');
  const browser = await chromium.launch();
  const tab = await browser.newPage({ viewport: { width: 400, height: 400 } });
  await tab.goto(`file://${page}?render=1&${params}`);
  const [W, H] = await tab.evaluate(() => window.tamanhoCanvas());
  await tab.setViewportSize({ width: W, height: H });
  const dur = await tab.evaluate(() => window.duracao());
  const total = Math.round(dur * fps) + 1;
  const stage = await tab.$('#stage');
  if (soUltimo) {
    await tab.evaluate(t => window.renderAt(t), dur);
    await stage.screenshot({ path: out, omitBackground: true });
    await browser.close(); console.log(`quadro final ${W}x${H} em ${out}`); return;
  }
  for (let i = 0; i < total; i++) {
    await tab.evaluate(t => window.renderAt(t), i / fps);
    await stage.screenshot({ path: path.join(out, `q${String(i).padStart(4, '0')}.png`), omitBackground: true });
  }
  await browser.close();
  console.log(`${total} quadros ${W}x${H} @${fps}fps em ${out}`);
})();
