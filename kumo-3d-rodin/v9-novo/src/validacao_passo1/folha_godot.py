"""Blender × Godot lado a lado. python3 … tarefas <pasta npz> <tarefas.npz> | folhas <pasta foto_*> <pasta fotos.py> <saida>"""
import sys; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; P = [('O_Apontar', 10), ('O_Duvida', 8), ('O_Acenar', 28), ('Comemorar', 15), ('Correr', 4), ('KQ_Levantar', 12)]
T_ = [('O_Pensando > Parado', 4), ('Cair > Parado', 4), ('O_Apontar > Parado', 4), ('KQ_Andar > KQ_Trotar', 8), ('Caminhar > Piscar', 14), ('Parado > Cauda_Alegre', 14)]; VV = (('trbg1', 'Blender'), ('trgg1', 'Godot'))
if sys.argv[1] == 'tarefas':
    from tarefas import *; T = Tarefas(sys.argv[2])
    for v, _ in VV:
        for i, (a, q) in enumerate(T_): c, X = T.malha(v, a, q); T.add(f'T_{v}_{i}', c, X, 'tqD' if i < 4 else 'frente', np.array((0, .1, .95)), 2.1)
    T.salvar(sys.argv[3])
else:
    from PIL import Image, ImageDraw; import numpy as np; from folha import f; B, F, O = sys.argv[2:5]; w, h = 300, 320; fundo = lambda p: np.asarray(Image.open(p).convert('RGB')).astype(int); r = []
    def sil(p): a = fundo(p); return np.abs(a - a[2, 2]).max(-1) > 28
    g = Image.new('RGB', (110 + 6 * w, 84 + 3 * h + 56), 'white'); d = ImageDraw.Draw(g); d.text((12, 10), 'Cópia corrigida: o mesmo quadro no Blender e no Godot 4.4.1', font=f(24), fill='black')
    for c, (a, q) in enumerate(P):
        d.text((110 + c * w + w // 2, 56), f'{a} q{q}', font=f(16), fill='black', anchor='ma'); b, go = f'{B}/{a}_{q}_blender.png', f'{B}/{a}_{q}_godot.png'; sb, sg = sil(b), sil(go); x = np.full(sb.shape + (3,), 255, np.uint8); x[sb & sg] = (150, 160, 175); x[sb & ~sg] = (220, 40, 30); x[sg & ~sb] = (30, 80, 220); r.append(100 * (sb ^ sg).sum() / sb.sum())
        for l, im in enumerate((Image.open(b).convert('RGB'), Image.open(go).convert('RGB'), Image.fromarray(x))): g.paste(im.resize((w, h), Image.LANCZOS), (110 + c * w, 84 + l * h))
        d.text((110 + c * w + w // 2, 84 + 3 * h + 2), f'{r[-1]:.1f}% da silhueta'.replace('.', ','), font=f(15), fill='black', anchor='ma')
    for l, n in enumerate(('Blender', 'Godot', 'diferença\nda silhueta')): d.multiline_text((55, 84 + l * h + h // 2), n, font=f(15), fill='black', anchor='mm', align='center')
    d.text((12, 112 + 3 * h), 'A luz e a cor variam entre os dois programas; o que se compara aqui é a pose e a forma.', font=f(15), fill='black'); g.save(f'{O}/10_blender_x_godot.jpg', quality=88); print('silhueta %', np.round(r, 2))
    import json; J = json.load(open(sys.argv[5])); g = Image.new('RGB', (110 + 6 * w, 100 + 2 * 340 + 30), 'white'); d = ImageDraw.Draw(g); d.text((12, 10), 'Troca de ação em 0,25 s: a mesma hora da troca no Blender e no Godot (cópia corrigida)', font=f(24), fill='black')
    for c, (a, q) in enumerate(T_):
        x = J[a]; gr = max(('braços', 'pernas', 'tronco e cabeça', 'cauda'), key=lambda k: x[k][0]); d.multiline_text((110 + c * w + w // 2, 50), f'{a}\n{round(q / 60, 2)} s'.replace('.', ','), font=f(15), fill='black', anchor='ma', align='center'); d.text((110 + c * w + w // 2, 104 + 680), f'até {round(x[gr][0])} mm ({gr})', font=f(15), fill='black', anchor='ma')
        for l, (v, _) in enumerate(VV): g.paste(Image.open(f'{F}/T_{v}_{c}.jpg').crop((30, 0, 490, 520)).resize((w, 340), Image.LANCZOS), (110 + c * w, 100 + l * 340))
    for l, (_, n) in enumerate(VV): d.text((55, 100 + l * 340 + 170), n, font=f(16), fill='black', anchor='mm')
    g.save(f'{O}/11_trocas_blender_x_godot.jpg', quality=88); print('FOLHA_OK')
