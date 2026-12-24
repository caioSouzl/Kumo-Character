"""Versão de leitura (celular) do manual e da biblioteca. O texto oficial são os .md de estudos-animacao/. Precisa de pandoc.
python3 src/manual_animacao/pagina.py <estudos-animacao> <pasta de saida>"""
import sys, re, subprocess, shutil, os; from PIL import Image
E, O = sys.argv[1:3]; os.makedirs(f'{O}/img', exist_ok=True)
md = lambda f: open(f'{E}/{f}.md').read()
def html(t): return subprocess.run(['pandoc', '-f', 'gfm', '-t', 'html5', '--wrap=none'], input=t, capture_output=True, text=True, check=True).stdout
def limpar(h, pre):
    h = re.sub(r'<h1.*?</h1>', '', h, flags=re.S); h = re.sub(r'(<h[23]) id="([^"]*)"', lambda m: f'{m[1]} id="{pre}{len(m[2])}-{re.sub("[^a-z0-9]", "", m[2])[:18]}"', h)
    h = h.replace('href="04-PRINCIPIOS-ANIMACAO.md"', 'href="#principios"').replace('href="05-DEFORMACAO-E-RIG.md"', 'href="#rig"').replace('href="MANUAL-KUMO.md"', 'href="#manual"')
    h = re.sub(r'<a href="(?!https?:|#)[^"]*">(.*?)</a>', r'\1', h, flags=re.S); h = re.sub(r'<img src="manual/([^"]+)\.(?:jpg|png)" alt="([^"]*)"\s*/?>', r'<img src="img/\1.jpg" alt="\2" loading="lazy">', h)
    h = re.sub(r'<table>(?=(?:(?!</table>).)*<th[^>]*>(?:Estado|Primeira pergunta))', '<table class="stack">', h, flags=re.S); h = re.sub(r'<colgroup>.*?</colgroup>|<figcaption.*?</figcaption>', '', h, flags=re.S)
    return re.sub(r'<td([^>]*)>(limpa|pose|rig|pose \+ rig)</td>', lambda m: f'<td{m[1]}><b class="e {m[2].replace(" + ", "")}">{m[2]}</b></td>', h)
for f in os.listdir(f'{E}/manual'):
    if f.endswith(('.jpg', '.png')): Image.open(f'{E}/manual/{f}').convert('RGB').save(f'{O}/img/{f[:-4]}.jpg', quality=88)
p = Image.open(f'{E}/manual/1_peso.jpg'); p.crop((700, 100, 1400, 800)).save(f'{O}/img/capa.jpg', quality=90)
M = md('MANUAL-KUMO'); corpo = limpar(html('## 1.' + M.split('## 1.', 1)[1]), 'm'); sec = re.findall(r'<h2 id="([^"]+)">(\d+)\. (.*?)</h2>', corpo); corpo = re.sub(r'(<h2 id="[^"]+">)\d+\. ', r'\1', corpo); CUR = {'1': 'Corpo', '2': 'Braços', '3': 'Juntas', '4': 'Movimento', '5': 'Jeito dele', '6': 'Pose ou rig', '7': 'Passo a passo', '8': 'Lista', '9': 'As 43 hoje', '10': 'Atualizar'}
for i, n, t in sec: corpo = corpo.replace(f'(seção {n})', f'(<a href="#{i}">{CUR[n].lower()}</a>)').replace(f'da seção {n}', f'de <a href="#{i}">{CUR[n].lower()}</a>')
nav = ''.join(f'<a href="#{i}">{CUR[n]}</a>' for i, n, t in sec) + '<a href="#principios">Princípios</a><a href="#rig">Deformação e rig</a>'
corpo = corpo.replace('Os números das seções 1, 2, 3 e 9 mudam', 'Os números de corpo, braços, juntas e da tabela das 43 mudam'); corpo = re.sub(r'<p>(<img .*?>)</p>', r'<div class="fig">\1</div>', re.sub(r'<figure>\s*(<img .*?>)\s*</figure>', r'<p>\1</p>', corpo)); corpo = corpo.replace('<td>ok</td>', '<td class="ok">ok</td>')
bib = lambda f, i, t: f'<section class="bib" id="{i}"><div class="w"><h2>{t}</h2>{re.sub("<(/?)h2", r"<\1h3", limpar(html(md(f)), i[0]))}</div></section>'
K = [('75%', 'do volume é a cabeça. Ela decide o equilíbrio'), ('30°', 'acima da horizontal é o teto dos braços'), ('4 cm', 'é o que o quadril desce antes de o joelho direito estragar'), ('2 quadros', 'os olhos andam antes da cabeça')]
CSS = '''@import url("https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600&family=Nunito+Sans:wght@400;700&display=swap");
:root{color-scheme:light dark;--bg:light-dark(#fff,#12201a);--ink:light-dark(#1c2a22,#e9f0e6);--mu:light-dark(#53645a,#a9bcae);--ln:light-dark(#dfe6dc,#2b3f34);--sand:light-dark(#f6eeda,#1b2f25);--ver:#1b5e3b;--lima:#c9d45b;--lk:light-dark(#1b5e3b,#c9d45b)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:72px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 "Nunito Sans",system-ui,sans-serif;overflow-x:clip}
h1,h2,h3{font-family:Fredoka,"Nunito Sans",sans-serif;font-weight:600;line-height:1.1;text-wrap:balance}
h1{font-size:clamp(34px,7vw,52px);margin:0 0 16px}h2{font-size:clamp(27px,5vw,36px);margin:64px 0 16px}h3{font-size:21px;margin:34px 0 10px}
.w{max-width:860px;margin:auto;padding:0 18px}.capa{background:var(--ver);color:#fff}.capa .g{max-width:1120px;margin:auto;padding:36px 18px;display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:32px;align-items:center}
.capa img{width:100%;border-radius:18px;display:block}.capa p{font-size:19px;margin:0 0 12px;max-width:34em}.capa small{color:#cfe3d5;font-size:15px}
.k{background:var(--lima);color:#1c2a22}.k ul{max-width:1120px;margin:auto;padding:22px 18px;list-style:none;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px}.k b{display:block;font:600 34px/1.1 Fredoka,sans-serif}.k li{font-size:15.5px;line-height:1.35}
nav{background:var(--bg);border-bottom:1px solid var(--ln);z-index:2}nav div{max-width:1120px;margin:auto;padding:6px 18px;display:flex;gap:4px;overflow-x:auto}nav a{flex:none;padding:10px 12px;border-radius:10px;color:var(--ink);text-decoration:none;font-size:15px;font-weight:700}nav a:hover,nav a:focus-visible{background:var(--sand)}
a{color:var(--lk)}p,li{max-width:44em}li{margin:6px 0}ul,ol{padding-left:22px}img{max-width:100%;height:auto;border-radius:12px}figure{margin:20px 0}.fig{margin:20px 0;overflow-x:auto;border-radius:12px}.fig img{display:block;width:100%;cursor:zoom-in}.fig.z img{width:auto;max-width:none;cursor:zoom-out}.dica{color:var(--mu);font-size:15px;margin-top:28px}
table{border-collapse:collapse;width:100%;margin:18px 0;font-size:16px}th{text-align:left;color:var(--mu);font-size:14.5px}th,td{padding:10px 12px 10px 0;border-bottom:1px solid var(--ln);vertical-align:top}
blockquote{margin:24px 0;padding:18px 20px;background:var(--sand);border-radius:14px}blockquote p{margin:0}pre{background:var(--sand);padding:14px;border-radius:12px;font-size:14px;overflow-x:auto}code{font-size:.9em;overflow-wrap:anywhere}
.e{display:inline-block;padding:2px 10px;border-radius:99px;font-size:14px;white-space:nowrap;background:#f4b642;color:#2a1d05}.e.limpa{background:#4caf6b;color:#06210f}.e.poserig{background:#8c2f24;color:#fff}.e.rig{background:#5b3a2e;color:#fff}
.bib{background:var(--sand);margin-top:72px;padding:1px 0 56px}.bib+.bib{margin-top:0;border-top:1px solid var(--ln)}.bib pre,.bib blockquote{background:var(--bg)}input[type=checkbox]{width:20px;height:20px;margin:0 8px 0 0;vertical-align:-4px;accent-color:#1b5e3b}ul.task-list{list-style:none;padding:0}
@media(min-width:900px){nav{position:sticky;top:0}}
@media(max-width:700px){.capa .g{grid-template-columns:minmax(0,1fr);gap:20px;padding:26px 18px}.k ul{grid-template-columns:repeat(2,minmax(0,1fr))}table{font-size:15px}.stack thead,.stack .ok{display:none}.stack tr{display:grid;padding-block:12px;border-bottom:1px solid var(--ln)}.stack td{display:flow-root;border:0;padding:3px 0 3px 7.5em}.stack td::before{content:attr(data-l);float:left;width:7em;margin-left:-7.5em;color:var(--mu);font-size:14px}}'''
G = f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Manual de animação do Kumo</title>
<meta name="claude:search" content="Manual técnico de animação do personagem Kumo, com biblioteca de princípios de animação e de deformação e rig. Mostra o centro do peso, a zona livre dos braços, os limites das juntas, tempos em quadros, triagem entre erro de pose e de rig e uma lista de conferência.">
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{CSS}</style></head><body>
<header class="capa"><div class="g"><div><h1>Manual de animação do Kumo</h1><p>Movimento certo não conserta rig ruim, e rig bom não salva animação ruim. Antes de corrigir, descubra de quem é o erro.</p><small>Medido no próprio Kumo em 24/12/2026, só leitura. Onde está escrito "proposta", quem decide é o Caio.</small></div><img src="img/capa.jpg" alt="Kumo de lado, com o centro do peso marcado na base da cabeça e quase em cima da borda de trás dos pés"></div></header>
<div class="k"><ul>{''.join(f'<li><b>{a}</b>{b}</li>' for a, b in K)}</ul></div><nav aria-label="Seções"><div>{nav}</div></nav>
<main class="w" id="manual"><p class="dica">Toque em uma imagem para ampliar e toque de novo para voltar.</p>{corpo}</main>{bib('04-PRINCIPIOS-ANIMACAO', 'principios', 'Biblioteca 1: princípios de animação')}{bib('05-DEFORMACAO-E-RIG', 'rig', 'Biblioteca 2: deformação e rig')}
<script>{{for(const f of document.querySelectorAll('.fig'))f.addEventListener('click',()=>f.classList.toggle('z'));for(const c of document.querySelectorAll('.stack td'))c.dataset.l=c.closest('table').rows[0].cells[c.cellIndex].textContent;
document.querySelectorAll('input[type=checkbox]').forEach((e,i)=>{{e.disabled=false;e.id='c'+i;try{{e.checked=localStorage['kumo'+i]==='1'}}catch{{}}e.addEventListener('change',()=>{{try{{localStorage['kumo'+i]=e.checked?'1':'0'}}catch{{}}}})}})}}</script></body></html>'''
open(f'{O}/index.html', 'w').write(G); print('PAGINA_OK', len(G))
