"""Cor da emenda da mão esquerda, numa cópia nova do e1e12. As contas ficam em pintura.py.
  blender -b V9-O/correcao/kumo_v9_O_corrigido_e1e12.blend --python src/cor_emenda/aplicar.py -- ler <pasta>
  blender -b V9-O/correcao/kumo_v9_O_corrigido_e1e12.blend --python src/cor_emenda/aplicar.py -- gravar <pasta> <saida.blend>
  Só mudam o lugar da mão esquerda na textura (UV) e as três texturas. Recusa outra base e saída que já existe."""
import bpy, sys, os, json, hashlib, numpy as np
modo, D, *S = sys.argv[sys.argv.index('--') + 1:]; assert hashlib.md5(open(bpy.data.filepath, 'rb').read()).hexdigest() == 'ce9a97271215d00563063fc59b770e76', 'a base tem de ser o e1e12'; me = bpy.data.objects['Kumo'].data; IM = ('texture_diffuse', 'texture_metallic-texture_roughness', 'texture_normal')
def vet(d, a, k, t): v = np.empty(len(d) * k, t); d.foreach_get(a, v); return v.reshape(-1, k) if k > 1 else v
if modo == 'ler':
    os.makedirs(D, exist_ok=True); np.savez(D + '/malha.npz', uv=vet(me.uv_layers[0].data, 'uv', 2, np.float32), lv=vet(me.loops, 'vertex_index', 1, np.int32), co=vet(me.vertices, 'co', 3, np.float32), ini=vet(me.polygons, 'loop_start', 1, np.int32), tam=vet(me.polygons, 'loop_total', 1, np.int32), mao=np.array(json.load(open('V9-O/correcao/mao_tres/medidas/integrar.json'))['indices da mao trocada']))
    for n in IM: b = bpy.data.images[n].packed_file.data; assert b[:4] == b'\x89PNG'; open(f'{D}/{n}.png', 'wb').write(b)
    print('LER_OK')
else:
    assert not os.path.exists(S[0]) and 'experimental' in S[0]; q = np.load(D + '/novo_uv.npz'); uv = vet(me.uv_layers[0].data, 'uv', 2, np.float32); uv[q['cantos']] = q['uv']; me.uv_layers[0].data.foreach_set('uv', uv.ravel()); me.update()
    for n in IM: b = open(f'{D}/novo_{n}.png', 'rb').read(); i = bpy.data.images[n]; i.pack(data=b, data_len=len(b)); assert bytes(i.packed_file.data) == b
    bpy.ops.wm.save_as_mainfile(filepath=S[0], copy=True, compress=True); print('GRAVAR_OK', len(q['cantos']))
