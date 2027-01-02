"""A cabeça que segue o olhar, por cima das animações (só leitura: nada é salvo no .blend).
 1) blender -b <oficial.blend> --python src/olhar_vivo/cabeca_andando.py -- <malhas.npz>
 2) ENTERRADO_SO=<enterrado.so> python3 src/olhar_vivo/cabeca_andando.py <malhas.npz> <c.npz> <saida.json>      c.npz: src/auditoria_corpo/extrair.py
  Em cada animação, um quadro a cada 3: a pose dela, e a mesma pose com a cabeça já virada para um olhar (à direita, à esquerda, para cima, para baixo).
  O giro é somado ao da animação: 30% no pescoço, o resto na cabeça, com os mesmos números de cabeca.py."""
import sys, json; import numpy as np
if '--' in sys.argv:
    import bpy, math; from mathutils import Quaternion; sys.dont_write_bytecode = True; sys.path.insert(0, 'src/olhar_vivo'); import cabeca
    r = bpy.data.objects['Kumo_Rig']; ob = bpy.data.objects['Kumo']; s = bpy.context.scene; pb = r.pose.bones; X, N, G = [], [], []
    LIM = [c for n in ('neck', 'head') for c in pb[n].constraints]; estado = [c.mute for c in LIM]; est = r['cabeca_estavel']; OLHA = {'sem olhar': (0, 0), 'direita': (2.8, 0), 'esquerda': (-2.8, 0), 'cima': (.5, 2.2), 'baixo': (1.6, -1.2)}
    def pele():
        e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); e.to_mesh_clear(); return (np.c_[v.reshape(-1, 3), np.ones(len(v) // 3)] @ np.array(ob.matrix_world).T)[:, :3].astype(np.float32)
    for a in ('Parado', 'O_Andar', 'Caminhar', 'Correr', 'O_Correr', 'O_Agachar_2', 'Pular', 'Comemorar'):
        ac = bpy.data.actions[a]
        for q in range(int(ac.frame_range[0]), int(ac.frame_range[1]) + 1, 3 if a != 'Parado' else 12):
            for o, (x, y) in OLHA.items():
                for c, m in zip(LIM, estado): c.mute = m
                r['cabeca_estavel'] = est
                for b in pb: b.location = (0, 0, 0); b.rotation_quaternion = (1, 0, 0, 0)
                r.animation_data.action = ac; r.animation_data.action_slot = ac.slots[0]; s.frame_set(q); bpy.context.view_layer.update()
                if o != 'sem olhar':
                    yaw, pit = cabeca.cabeca_para(x, y); R = Quaternion((0, 0, 1), math.radians(-yaw)) @ Quaternion((1, 0, 0), math.radians(-pit)); B = {n: pb[n].matrix.copy() for n in ('neck', 'head')}; local = pb['neck'].matrix.inverted() @ B['head']; r.animation_data.action = None
                    for c in LIM: c.mute = True
                    for n, k in (('neck', cabeca.PESCOCO), ('head', 1.0)):       # o giro é visto do peito, que se mexe com a animação
                        P = pb['chest'].matrix.to_quaternion() @ r.data.bones['chest'].matrix_local.to_quaternion().inverted(); W = P @ Quaternion().slerp(R, k) @ P.inverted(); M = (W @ B[n].to_quaternion()).to_matrix().to_4x4(); M.translation = pb[n].matrix.translation if n == 'neck' else (pb['neck'].matrix @ local).translation; pb[n].matrix = M; bpy.context.view_layer.update()
                X.append(pele()); N.append(f'{a}|{q}|{o}')
    np.savez(sys.argv[-1], X=np.array(X), nome=np.array(N)); print('MALHAS_OK', len(X)); sys.exit()
sys.dont_write_bytecode = True; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from concurrent.futures import ProcessPoolExecutor
Z = np.load(sys.argv[1]); X = Z['X'].astype(float); c = Corpo(sys.argv[2]); ID = PARTES.index; CIMA = [ID('cabeca'), ID('pescoco')]; E = c.edges; l0 = np.linalg.norm(c.co[E[:, 0]] - c.co[E[:, 1]], axis=1); pe = np.isin(c.pv, [ID('pescoco'), ID('tronco'), ID('cabeca')]) & (c.co[:, 2] > .85) & (c.co[:, 2] < 1.30) & c.corpo; e = pe[E].all(1) & (l0 > .005)
def um(k): _, f, q = c.medir(X[k]); o = np.where(q >= 0, c.pf[q], -1); m = (np.isin(c.pq, CIMA) | np.isin(o, CIMA)) & (f > .005); l = np.linalg.norm(X[k][E[e, 0]] - X[k][E[e, 1]], axis=1) / l0[e]; return [round(float(f[m].max(initial=0) * 1000), 1), round(float(c.aq[m].sum() * 1e4), 1), round(float(l.max()), 2), int((l > 2).sum()), int((l < .4).sum())]
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(um, range(len(X)), chunksize=10))
    T = {}
    for n, r in zip(Z['nome'], R): a, q, o = str(n).split('|'); T.setdefault(a, {}).setdefault(o, []).append(r)
    J = {'colunas': ['pele da cabeça ou do pescoço dentro do corpo (mm)', 'área (cm²)', 'maior esticada', 'arestas esticadas mais de 2x', 'arestas esmagadas'], 'pior de cada animação': {a: {o: np.array(v).max(0).tolist() for o, v in d.items()} for a, d in T.items()}}; json.dump(J, open(sys.argv[3], 'w'), ensure_ascii=False, indent=1)
    for a, d in J['pior de cada animação'].items(): print(a, d)
