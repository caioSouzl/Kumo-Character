# Registro da referência e1e16 (a língua no oficial)

**Aprovação:** em 01/01, depois do vídeo e da pergunta "Você aprova a língua nova? Se sim, faço os testes que faltam e, se tudo passar, salvo no oficial, atualizo o estúdio e começo as KQ numa cópia", o Caio respondeu "sim aprovado".

| Arquivo | md5 | sha256 |
|---|---|---|
| `V9-O/correcao/kumo_v9_O_corrigido_e1e16.blend` (nova referência) | `204a2a11f01582d9503b059a08f03f85` | `726685a1aeab664a8b5420ca75a57061af10a64a2d6e032436961d63bd9ae440` |
| `V9-O/correcao/kumo_v9_O_corrigido_e1e15.blend` (guardado, sem mudança) | `0d7dd5117c98a1a1c3565a873ab77d3c` | `8b7e70f1a35501a621796c73737cbf11b9a785954a5f95af954194e17efc2259` |

O e1e16 é idêntico, byte a byte, a `experimental/kumo_v9_O_exp_e1e15_lingua.blend`. Para voltar atrás, basta usar o e1e15.

- **O que entrou:** a peça `Kumo_Lingua`, os 14 ossos `lingua_*` no meio da boca e a mira religada ([relatório](../LINGUA.md)).
- **O que não mudou:** pele, pesos, outros ossos e as 44 animações.
- **No estúdio:** os controles de língua da aba Rosto valem também no v9, e o contorno de desenho passa pela língua. Na troca de cor ela continua rosa, como o chão da boca.

## Testes que faltavam
| `Lingua_Lancar` (28 quadros) e `Boca_Abrir` (26) | Ossos | Peça |
|---|---|---|
| Blender × Godot 4.4 | 0,0 mm | 0,0 mm |
| Blender × página do estúdio | 0,0 mm | 0,0 mm |

## Conferência completa (`src/conferir_tudo.py`), tudo passou
- **Arquivos congelados:** 51 de 51 `.blend` e 27 de 27 antigos iguais.
- **Animações de corpo e trocas no Godot (744):** nada piorou contra a base.
- **Estúdio:** o modelo da página é o mesmo do Blender. As 44 animações carregam sem erro em computador e celular.

Scripts: `src/lingua/conferir_blender.py`, `conferir.gd`, `pagina.js` e `comparar.py`.
