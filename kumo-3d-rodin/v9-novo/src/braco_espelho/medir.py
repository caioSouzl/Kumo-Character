"""Quanto a mão e o antebraço entram no corpo, quadro a quadro, no Comemorar e no Cair. Só leitura: usa a conta de src/mao_integrada/medir.py.
  blender -b <arquivo.blend> --python src/braco_espelho/medir.py -- <saida.json> 0 1"""
import sys; s=open('src/mao_integrada/medir.py').read(); s=s.replace("('hand', 'dedo', 'polegar'))) > .5]","('hand', 'dedo', 'polegar','forearm'))) > .5]").replace("in acs[PT::DE]","in [x for x in acs if x.name in ('Comemorar','Cair')]").replace("print('MEDIR_OK', len(R))","[print('ENT',a,l,[round(x[0]) for x in R[a][l]]) for a in R for l in 'LR']")
exec(compile(s,'m','exec'))
