"""Folhas de imagens: antes (oficial e1e7) e depois (cópia com a pele da G25), fotografadas no Godot.
  python3 src/pele_oficial/folhas.py lista <pasta com c_*.npz e m_*.npz> <pasta das fotos>            escreve lista.json
  godot … --resolution 640x640 --script foto_lista.gd -- res://<e1e7|nova>.glb <pasta das fotos>/<e1e7|nova> <pasta das fotos>/lista.json
  python3 src/pele_oficial/folhas.py montar <pasta das fotos> <pasta de saída>
A câmera olha para o meio da pele alterada (média dos 105 vértices, ou só os de um lado), igual nas duas versões. Ângulo: 0 frente, negativo = lado direito dele, 180 costas."""
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
A = [('Parado', 0, 'Parado'), ('O_Correr', 5, 'O_Correr'), ('O_Acenar', 24, 'O_Acenar'), ('O_Agachar', 20, 'O_Agachar'), ('KQ_Conversar', 30, 'KQ_Conversar')]   # ação, quadro, nome
B = [('O_Agachar', 15, 'D', -80, 'O_Agachar q15, lado direito', 'A quina dura do ombro continua. Mudou de formato.'), ('O_Duvida', 13, 'D', -150, 'O_Duvida q13, por trás', 'Amassado pequeno novo na axila direita.'),
     ('KQ_Trotar', 17, 'D', -20, 'KQ_Trotar q17, de frente', 'Mais dobras na axila direita. Quase não aparece.'), ('Comemorar', 14, 'D', -20, 'Comemorar q14, de frente', 'Some a faixa esticada. Fica um recorte irregular.'),
     ('Pular', 17, 'E', 80, 'Pular q17, lado esquerdo', 'Mais dobras no fundo da axila. Quase não aparece.'), ('KQ_Levantar', 8, 'D', -20, 'KQ_Levantar q8, de frente', 'Entalhe pequeno novo embaixo do ombro.')]
F = lambda t, b=False: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", t); AZUL, CINZA, VERDE, FUNDO = (30, 38, 54), (92, 102, 122), (26, 115, 64), (255, 255, 255)
def lista(D, P):
    sys.path.insert(0, 'src/juntas_ombro'); from lbs import LBS
    L = LBS(f'{D}/m_nova.npz', f'{D}/c_nova.npz'); W, W0 = (np.load(f'{D}/c_{v}.npz')['W'] for v in ('nova', 'e1e7')); m = np.where(np.abs(W - W0).max(1) > 0)[0]; x = L.co[m, 0]; lado = {'D': m[x < -.1], 'E': m[x > -.1], 'os dois': m}; fac = L.fac.astype(str); assert len(m) == 105
    alvo = lambda a, q, l: L.deform(W, int(np.where(fac == a)[0][0]) + q, lado[l]).mean(0).tolist(); R = []
    for a, q, _ in A: R += [dict(nome=f'a_{a}_corpo', acao=a, t=q / 24, ang=-15, alvo=[-.14, .1, 1.0], tam=2.2), dict(nome=f'a_{a}_perto', acao=a, t=q / 24, ang=-15, alvo=alvo(a, q, 'os dois'), tam=.8)]
    for a, q, l, g, *_ in B: R.append(dict(nome=f'b_{a}', acao=a, t=q / 24, ang=g, alvo=alvo(a, q, l), tam=.5))
    json.dump(R, open(f'{P}/lista.json', 'w'), indent=0); print('LISTA_OK', len(R))
def montar(P, S):
    foto = lambda v, n: Image.open(f'{P}/{v}/{n}.jpg'); par = (('e1e7', 'ANTES', CINZA), ('nova', 'DEPOIS', VERDE))
    n = 420; c = 300; w = 2 * c + 2 * n + 30; im = Image.new('RGB', (w, 70 + len(A) * (n + 44)), FUNDO); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 62), fill=AZUL); d.text((16, 14), 'Antes (oficial e1e7) e depois (cópia com a pele da G25)', font=F(27, True), fill='white')
    for i, (a, q, nome) in enumerate(A):
        y = 70 + i * (n + 44); d.text((14, y + 6), f'{nome}, quadro {q}', font=F(24, True), fill=AZUL)
        for k, (v, t, cor) in enumerate(par):
            z = foto(v, f'a_{a}_corpo'); s = z.size[0]; z = z.crop((int(s * (.5 - c / n / 2)), 0, int(s * (.5 + c / n / 2)), s)).resize((c, n), Image.LANCZOS); im.paste(z, (k * (c + 6), y + 40)); im.paste(foto(v, f'a_{a}_perto').resize((n, n), Image.LANCZOS), (2 * (c + 6) + 10 + k * (n + 6), y + 40))
            for X in (k * (c + 6), 2 * (c + 6) + 10 + k * (n + 6)): d.rectangle((X, y + 40, X + 100, y + 68), fill=cor); d.text((X + 8, y + 43), t, font=F(18, True), fill='white')
    im.save(f'{S}/1_antes_depois.jpg', quality=90); n = 400; w = 4 * n + 34; im = Image.new('RGB', (w, 70 + (len(B) + 1) // 2 * (n + 76)), FUNDO); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 62), fill=AZUL); d.text((16, 14), 'Os piores quadros que achei na cópia, bem de perto', font=F(27, True), fill='white')
    for i, (a, q, l, g, nome, nota) in enumerate(B):
        X0, y = (i % 2) * (2 * n + 24), 70 + i // 2 * (n + 76); d.text((X0 + 10, y + 6), nome, font=F(21, True), fill=AZUL); d.text((X0 + 10, y + 36), nota, font=F(19), fill=(60, 66, 78))
        for k, (v, t, cor) in enumerate(par): X = X0 + k * (n + 5); im.paste(foto(v, f'b_{a}').resize((n, n), Image.LANCZOS), (X, y + 68)); d.rectangle((X, y + 68, X + 100, y + 96), fill=cor); d.text((X + 8, y + 71), t, font=F(18, True), fill='white')
    im.save(f'{S}/2_piores_quadros.jpg', quality=90); print('FOLHAS_OK')
if __name__ == '__main__': {'lista': lista, 'montar': montar}[sys.argv[1]](*sys.argv[2:4])
