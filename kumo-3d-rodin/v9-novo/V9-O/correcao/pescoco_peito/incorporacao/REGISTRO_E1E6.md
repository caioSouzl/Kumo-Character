# Registro da referência e1e6 (etapa 6: pescoço → peito)

**Aprovação:** Caio aprovou o teste hc como nova referência em 21/12/2026. O candidato foi renomeado, sem nenhuma outra mudança.

## Arquivos

| Arquivo | md5 | sha256 |
|---|---|---|
| `V9-O/correcao/kumo_v9_O_corrigido_e1e6.blend` (nova referência) | `9ab48cd424d56030b1ed147b5b597e55` | `006fcc144feffc421214e3a9772584cf1a6798212c5908455bac0f3c665d57d0` |
| `V9-O/correcao/kumo_v9_O_corrigido_e1e5.blend` (guardado, sem mudança) | `9541e8ea5656e540a45e4884a37c1bb0` | `8d53c623a7d034bd15d75bd3f074716dd52834e1f8c078172d37e9f3cafa5660` |

**Cópia experimental:** o e1e6 é idêntico, byte a byte, a `experimental/kumo_v9_O_exp_pescoco_hc.blend`.

**Commits:**
- `e770812`: candidato e auditoria.
- O commit que traz este arquivo faz o registro.

## Conferência final, no arquivo já renomeado (`integridade_e1e6_final.json`)

| Item | Resultado |
|---|---|
| Pesos que mudaram | Só `chest` e `neck`, em 124 vértices (z 1,034 a 1,146) |
| Esses 124 vértices são os previstos? | Sim, a mesma lista de `variante_hc_vertices.json` |
| Malha, faces, UVs, materiais, modificadores | Iguais ao e1e5 |
| Shape keys | As 6 `Corr_cabeca_*` (frente, trás, lado E/D, giro E/D): iguais em forma, limites e configuração |
| Drivers | Os 6 iguais |
| Ações | As 43 iguais |
| Ossos e constraints | Iguais |
| `head`, `shoulder.L/R`, `upper_arm.L/R` | Iguais |
| Cauda | Igual |
| `thigh.L` | Igual, incluindo os 15 vértices da base da cauda |
| Ossos por vértice | No máximo 4 com peso acima de 0,0001 |
| Repouso | Diferença máxima de 0,0001 mm |
| Arquivos oficiais (`auditoria/hashes-antes.sha256`) | 27 OK |
| V9-O original, e1e4a, e1e4b, e1e5 | md5 sem mudança |

## Evidências desta etapa (nesta pasta)

- `RELATORIO.md`: o relatório completo.
- `integridade.json` e `integridade_e1e6_final.json`.
- `conferencia_43_animacoes.json`.
- `comparacao_auditorias.json`: corretivas, cruzamentos, auditoria geral e repouso.
- `diagnostico_candidato.json`.
- `espessura_e1e5.json` e `espessura_candidato.json`.
- `variante_hc.json` e `variante_hc_vertices.json`.
- `direita_z113/`: 5 folhas e as medidas vértice a vértice.
- Etapa experimental anterior: `../teste_hc/`, incluindo `inclinacao/`.

## Para acompanhar (fora desta etapa)

- O_Agachar: +5% de esticamento no pescoço.
- `shoulder.R` no pescoço e `upper_arm.L` no alto do ombro E: investigar em cópias experimentais.
