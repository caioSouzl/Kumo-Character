// Gera os arquivos estáticos do ícone escolhido: SVG e PNG (1024 px) em cada cor.
// Uso: node estaticos.cjs <pasta-saida> [icone] [prefixo-dos-nomes]
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const window = {};
eval(fs.readFileSync(path.resolve(__dirname, '..', 'icones.js'), 'utf8'));
const CORES = { preto: '#2B2218', branco: '#FFFDF3', verde: '#708C32' };

(async () => {
  const [out, iconeArg = '6', pref = 'kumo-assinatura'] = process.argv.slice(2);
  const ic = window.KUMO_ICONES[iconeArg];
  const [w, h] = ic.vb;
  const traco = Math.max(w, h) * 0.035, m = traco; // folga para o contorno
  const vb = `${-m} ${-m} ${w + 2 * m} ${h + 2 * m}`;
  const versoes = {
    ...Object.fromEntries(Object.entries(CORES).map(([nome, cor]) => [nome,
      `<path fill="${cor}" fill-rule="evenodd" d="${ic.body}"/>`])),
    solido: `<path fill="${CORES.branco}" stroke="${CORES.branco}" stroke-width="${traco.toFixed(1)}" stroke-linejoin="round" d="${ic.sil}"/>` +
            `<path fill="${CORES.preto}" fill-rule="evenodd" d="${ic.body}"/>`,
  };
  fs.mkdirSync(path.join(out, 'svg'), { recursive: true });
  fs.mkdirSync(path.join(out, 'png'), { recursive: true });
  const browser = await chromium.launch();
  const tab = await browser.newPage();
  for (const [nome, corpo] of Object.entries(versoes)) {
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb}">${corpo}</svg>\n`;
    fs.writeFileSync(path.join(out, 'svg', `${pref}-${nome}.svg`), svg);
    const W = Math.round(1024 * (w + 2 * m) / Math.max(w + 2 * m, h + 2 * m));
    const H = Math.round(1024 * (h + 2 * m) / Math.max(w + 2 * m, h + 2 * m));
    await tab.setViewportSize({ width: W, height: H });
    await tab.setContent(`<style>html,body{margin:0;background:transparent}svg{display:block;width:${W}px;height:${H}px}</style>${svg}`);
    await (await tab.$('svg')).screenshot({ path: path.join(out, 'png', `${pref}-${nome}-1024.png`), omitBackground: true });
  }
  await browser.close();
  console.log('estáticos em', out);
})();
