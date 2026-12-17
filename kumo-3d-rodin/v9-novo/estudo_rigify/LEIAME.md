# Teste Rigify no Kumo (17/12)

Origem: vídeo do @tresdglasses (TikTok, "Cómo crear el Rig con Rigify"): ativar o Rigify, adicionar o meta-rig humano, ajustar os ossos ao personagem, vincular a malha e clicar em Generate Rig.

Feito numa **cópia** (o `V9-O/kumo_v9_O.blend` e os arquivos oficiais não mudaram). Rodar nesta ordem, no Blender 5.2:

1. `src/rigify_gerar.py`: encaixa o meta-rig humano nas articulações do Kumo (coluna, pescoço, cabeça, ombros, braços, pernas, pés; sem dedos nem rosto) e gera o rig (212 ossos, com ossos DEF- no padrão Rigify).
2. `src/rigify_pesos.py`: passa os pesos atuais para os ossos DEF-. Braço, antebraço, coxa, canela, peito e pescoço dividem o peso entre os dois segmentos do Rigify. Soma dos pesos 1.0 em todos os vértices, nenhum vértice sem peso.
3. `src/rigify_pose_teste.py`: pose de teste e renders (`rigify_repouso_e_pose.png`: repouso frente/lado, pose frente/lado).

Resultado: no repouso a malha é a mesma (os pesos só mudaram de nome); em pose, FK do braço, IK da perna e inclinação da cabeça deformam sem estourar.

Limites desta etapa:
- Ficam rígidos, presos ao osso mais próximo: **cauda, olhos, língua, mandíbula, pálpebras, dedos e correções**. A cauda aprovada NÃO foi mexida, mas ainda não está ligada ao novo rig.
- O pé não tem osso de dedo no Kumo; o osso `toe` do Rigify existe só por exigência do Rigify e não tem peso.
- As ações O_ e UAL ainda são do rig antigo: não rodam neste rig sem retarget.
- Os ossos do Rigify usam os nomes `DEF-upper_arm.L`, `DEF-thigh.L`, `DEF-shin.L`... (os que o retarget KinemIQ e muitas ferramentas esperam).
