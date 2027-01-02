# Registro da referência e1e15 (cauda sem saltos no oficial)

**Aprovação:** em 31/12, depois do vídeo e da pergunta "Você aprova a cauda nova nessas três animações, e posso incluir também a `Cauda_Irritada` e a `Cauda_Alegre`? Se sim, faço os testes que faltam e, se tudo passar, salvo no oficial e atualizo o estúdio", o Caio respondeu "Sim, pode seguir corrigindo os outros problemas".

| Arquivo | md5 | sha256 |
|---|---|---|
| `V9-O/correcao/kumo_v9_O_corrigido_e1e15.blend` (nova referência) | `0d7dd5117c98a1a1c3565a873ab77d3c` | `8b7e70f1a35501a621796c73737cbf11b9a785954a5f95af954194e17efc2259` |
| `V9-O/correcao/kumo_v9_O_corrigido_e1e14.blend` (guardado, sem mudança) | `5c1208c54dfe2f7e180f1fe8d1bbd63b` | `17c721ed9ac3f9a997602cafcafbe5eb42526c78fc89c3a9d6f397e600b7e838` |

O e1e15 é idêntico, byte a byte, a `experimental/kumo_v9_O_exp_e1e14_cauda_5.blend`. Para voltar atrás, basta usar o e1e14.

- **O que entrou:** o giro dos ossos da cauda em `Cauda_Contracao`, `Cauda_Curva`, `Cauda_Extensao`, `Cauda_Irritada` e `Cauda_Alegre` ([relatório](../CAUDA_SALTO.md)).
- **O que não mudou:** malha, pesos, ossos, materiais e as outras 39 animações. De 21.763 itens comparados, mudaram 520 curvas, todas da cauda nessas cinco.
- **Não entrou:** o braço reto em quatro gestos, que ainda espera a aprovação do Caio.

## Conferência completa (`src/conferir_tudo.py`), tudo passou
- **Arquivos congelados:** 49 de 49 `.blend` e 27 de 27 antigos iguais.
- **Animações de corpo:** nada piorou contra a base.
- **Trocas no Godot:** 744 trocas, sem piora.
- **Estúdio:** o modelo da página é o mesmo do Blender. As 44 animações carregam sem erro em computador e celular.

## Pele nas duas que entraram depois do vídeo (antes → depois)
| | Irritada | Alegre |
|---|---|---|
| Maior dobra numa junta | 102° → 16° | 79° → 44° |
| Cauda entrando nela mesma | 69 → 15 cm² | 141 → 42 cm² |
| Arestas com mais do dobro do tamanho | 24 → 4 | 5 → 5 |

**Fica como estava:** na `Cauda_Extensao`, as arestas muito esticadas subiram de 24 para 28.
