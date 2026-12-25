"""Imagens da validação final. 1) python3 … tarefas <pasta npz> <tarefas.npz>   2) blender … src/auditoria_corpo/fotos.py   3) python3 … folhas <pasta das fotos> <saida>"""
import sys, json; sys.path[:0] = ["src/auditoria_corpo", "src/juntas_ombro"]; V = (('orig', 'V9-O\noriginal'), ('G25', 'G25'), ('g1', 'Corrigida'))
# folha 1: O_Apontar e O_Duvida; vista escolhida pelo lado que entra
A = [('O_Apontar', 0, 'tqE'), ('O_Apontar', 7, 'tqE'), ('O_Apontar', 10, 'tqE'), ('O_Apontar', 18, 'tqE'), ('O_Duvida', 0, 'tqE'), ('O_Duvida', 8, 'tqE'), ('O_Duvida', 24, 'tqE'), ('O_Duvida', 43, 'tqD')]
# folha 2: repouso e tipos de movimento
B = [('repouso', 0, 'frente', 'repouso (sem ação)'), ('Parado', 24, 'frente', 'parado'), ('KQ_Parado', 30, 'frente', 'perto do tronco'), ('Caminhar', 6, 'frente', 'perto do tronco'), ('Acenar', 24, 'frente', 'erguido'), ('Comemorar', 15, 'frente', 'erguidos'), ('O_Mostrar', 22, 'frente', 'para o lado'), ('Apontar', 15, 'frente', 'para o lado')]
# folha 3: onde a corrigida perde da G25
C = [('O_Acenar', 28, 'tqD', 'g'), ('Cair', 2, 'tqE', 'g'), ('Comemorar', None, 'tqE', 'g'), ('KQ_Dancar', None, 'tqD', 'g'), ('O_Agachar', 13, 'tqtD', 'g'), ('KQ_Andar > Parado', None, 'tqD', 'tr')]
if __name__ == '__main__':
    if sys.argv[1] == 'tarefas':
        from tarefas import *; D, OUT = sys.argv[2:4]; T = Tarefas(D); T.versao('trG25'); T.versao('trg1'); I = PARTES.index; esc = {}
        def alvo(c, X): return X[np.where(np.isin(c.pv, [I('tronco')]) & c.corpo)[0]].mean(0) + np.array((0, 0, .10))
        def dois(n, v, a, q, vi, esc=1.05): c, X = T.malha(v, a, q); al = alvo(c, X); T.add(f'{n}_a', c, X, vi, al, esc); T.add(f'{n}_x', c, X, vi, al, esc, modo='enterrado', raio=1)
        def pior(a, tr):   # quadro em que a corrigida mais entra
            v = 'trg1' if tr else 'g1'; c, L = T.versao(v); k = np.where(L.fac.astype(str) == a)[0]; r = []
            for j in k: X = L.deform(c.W, j, np.arange(c.nv)); _, f, q = c.medir(X); m = (f > 0) & (q >= 0) & np.isin(c.pq, [I(x) for x in ('antebraco.E', 'antebraco.D', 'mao.E', 'mao.D')]) ; m &= np.isin(c.pf[q], [I(x) for x in ('tronco', 'cabeca', 'pescoco')]); r.append(f[m].max() if m.any() else 0)
            return int(np.argmax(r))
        for v, _ in V:
            for i, (a, q, vi) in enumerate(A): dois(f'A_{v}_{i}', v, a, q, vi)
            for i, (a, q, vi, _) in enumerate(B): c, X = T.malha(v, a, q); T.add(f'B_{v}_{i}', c, X, vi, None, 1.95)
        for i, (a, q, vi, t) in enumerate(C):
            q = pior(a, t == 'tr') if q is None else q; esc[i] = q
            for v, _ in V:
                if t == 'tr' and v == 'orig': continue
                dois(f'C_{v}_{i}', ('tr' + v) if t == 'tr' else v, a, q, vi, 1.25)
        json.dump(esc, open(OUT + '.json', 'w')); T.salvar(OUT)
    else:
        import json, os; from folha import folha, f as fonte; from PIL import Image, ImageDraw; F, O, J = sys.argv[2:5]; esc = json.load(open(J)); tab = json.load(open(sys.argv[5])); ex = lambda p: p if os.path.exists(p) else None
        li = [l for v, n in V for l in (n, 'por dentro\n(vermelho =\nenterrado)')]
        g = Image.new('RGB', (150 + 8 * 235, 80 + 3 * 330), 'white'); d = ImageDraw.Draw(g); d.text((12, 10), 'Repouso e tipos de movimento do braço', font=fonte(24), fill='black')   # retrato: corta as laterais vazias
        for c, (a, q, _, t) in enumerate(B): d.multiline_text((150 + c * 235 + 117, 40), t if a == 'repouso' else f'{a} q{q}\n{t}', font=fonte(15), fill='black', anchor='ma', align='center')
        for l, (v, n) in enumerate(V):
            d.multiline_text((75, 80 + l * 330 + 165), n, font=fonte(15), fill='black', anchor='mm', align='center')
            for c in range(8): g.paste(Image.open(f'{F}/B_{v}_{c}.jpg').crop((75, 0, 445, 520)).resize((235, 330), Image.LANCZOS), (150 + c * 235, 80 + l * 330))
        g.save(f'{O}/8_repouso_e_tipos_de_movimento.jpg', quality=88)
        def forte(p):   # deixa o vermelho de "enterrado" bem visível
            import numpy as np; from PIL import Image
            a = np.asarray(Image.open(p).convert('RGB')).astype(float); d = np.clip((a[..., 0] - a[..., 1:].mean(-1) - 6) / 22, 0, 1)[..., None]; Image.fromarray((a * (1 - d) + np.array((255, 40, 30)) * d).astype('uint8')).save(p[:-4] + 'f.jpg', quality=92); return p[:-4] + 'f.jpg'
        x = lambda p: None if not os.path.exists(p) else forte(p) if p.endswith('_x.jpg') else p
        def mm(a, alvo): return f"{a}: " + ' / '.join(str(tab[v]['acoes'][a].get(alvo, [0, 0])[1]) for v, _ in V)
        r = '    '.join(mm(a, b) for a, b in (('O_Acenar', 'cabeça'), ('Cair', 'cabeça'), ('Comemorar', 'cabeça'), ('KQ_Dancar', 'tronco'), ('O_Agachar', 'cabeça')))
        folha(f'{O}/7_O_Apontar_e_O_Duvida.jpg', 'O_Apontar e O_Duvida: antebraço e mão contra o tronco', [f'{a} q{q}' for a, q, _ in A], li, lambda l, c: x(f"{F}/A_{V[l // 2][0]}_{c}_{'ax'[l % 2]}.jpg"), T=270)
        folha(f'{O}/9_onde_a_corrigida_perde.jpg', 'Onde a corrigida ainda entra no corpo, às vezes mais que a G25', [f'{a} q{esc[str(i)]}' if t == 'g' else f'troca {a}' for i, (a, _, _, t) in enumerate(C)], li, lambda l, c: x(f"{F}/C_{V[l // 2][0]}_{c}_{'ax'[l % 2]}.jpg"), T=330, rodape='pior quadro, em mm (original / G25 / corrigida)    ' + r + '    KQ_Andar > Parado: – / 0 / 60')
        print('FOLHAS_OK')
