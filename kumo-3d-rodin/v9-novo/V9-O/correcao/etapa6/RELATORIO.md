# Etapa 6: shape keys no exportador oficial

Aprovada pelo Caio em 19/12, separada da etapa 5. Muda uma linha de `central/exportar_central.py`:

```diff
-    export_morph=False, export_image_format='JPEG', export_jpeg_quality=88)
+    export_morph=True, export_image_format='JPEG', export_jpeg_quality=88)
```

As outras opções de shape key ficam no padrão do Blender 5.2: animação das shape keys ligada, normais ligadas.

## Como voltar

A versão anterior está guardada, intacta, em `central/historico/exportar_central_antes_etapa6.py`. Para voltar:

```
cp central/historico/exportar_central_antes_etapa6.py central/exportar_central.py
```

| Arquivo | SHA-256 |
|---|---|
| `central/exportar_central.py` (novo) | `6f262a57ab54aba6b7dadf0b27f1af43f62190dc3116235af8114be5f5da371d` |
| `central/historico/exportar_central_antes_etapa6.py` (anterior) | `ea5ff8988598ec59e7143ed5fc6c7efa011c79bde38d8ad905356cb2d5d07ce5` |

## Exportação nova

Uma cópia do e1e5 foi exportada com o exportador novo e com o anterior:

```
blender -b <copia_e1e5.blend> --python central/exportar_central.py -- kumo_v9_O_e1e5.glb
```

- Arquivo: `etapa6/kumo_v9_O_e1e5.glb`, SHA-256 `75f434b5b959abb9789e986afee46b559567147b9eaa80d76d1a12fe3fb2bfec`.
- É **idêntico, byte a byte**, ao glb validado no Godot (`godot/validacao/resultado/kumo_e1e5_com_shape_keys.glb`).
- O mesmo e1e5 pelo exportador anterior: SHA-256 `87a9e26dceb6f133e90544cad0dcd3cb3b23e53c6f1441504c6e27bc7329ca7e`.
- O e1e5 não foi alterado (md5 `9541e8ea5656e540a45e4884a37c1bb0`). A exportação roda numa cópia e não salva o .blend.

## Auditoria (`auditar_exportacao.py`, resultado em `auditoria_exportacao.json`)

Exportação nova comparada com a anterior, do mesmo e1e5:

| Item | Resultado |
|---|---|
| Shape keys | as 6 `Corr_cabeca_*`, na ordem certa, valor inicial 0 |
| Deslocamento de cada shape key | de 8 a 18 mm (frente 13,2 · trás 11,9 · lado_E 10,3 · lado_D 8,1 · giro_E 17,5 · giro_D 18,1) |
| Nós, repouso e hierarquia | iguais |
| Esqueleto (111 ossos) e matrizes de ligação | iguais |
| Posições, normais, UVs | iguais |
| Ossos e pesos de cada vértice | iguais |
| Triângulos e materiais | iguais |
| Animações | as mesmas 43 |
| Canais de ossos | 14.319 comparados, 0 diferentes |
| Trilhas de shape keys | 43, uma por animação; contra o Blender quadro a quadro, erro máximo 0,0000001 |

## Outros modelos que usam o exportador

Nenhum dos arquivos oficiais de hoje tem shape keys, então a troca não muda as exportações deles. Exportei cópias com os dois exportadores:

| Modelo | Exportador anterior | Exportador novo | Glb atual na Central |
|---|---|---|---|
| `kumo_v9.blend` | `68ddf33a…` | `68ddf33a…` (idêntico) | md5 `a387f750…`, igual |
| `V9-O/kumo_v9_O.blend` | `c790657c…` | `c790657c…` (idêntico) | md5 `b9bd74a3…`, igual |

Os glb da Central não foram trocados.

## Regras para integrar no jogo

Obrigatórias, e detalhadas em `godot/LEIAME_corretiva_cabeca.md`:
1. Calcular os 6 valores em tempo real com `corretiva_cabeca.gd`.
2. Não depender só dos valores gravados nas animações durante misturas, trocas suaves ou LookAt (erro de até 0,07 e, no LookAt, valor nenhum).
3. Importar a 24 fps e com o otimizador de animação do AnimationPlayer desligado.
4. No Godot 4.4, pôr o LookAtModifier3D no esqueleto antes de definir `bone_name`.
5. Dar ao LookAt um limite de ângulo. Sem limite, no trote a cabeça chegou a 89° e saltou 15,8° de um quadro para o outro.
