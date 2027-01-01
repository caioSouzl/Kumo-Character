# Refazer as KQ, família do sentar: duas poses para escolher (em avaliação)

Base: `kumo_v9_O_corrigido_e1e16.blend`, só leitura. **Nenhum `.blend` foi criado nem alterado.** As poses estão em `poses.json` e a imagem em `opcoes.jpg`.

| | Hoje (`KQ_Sentado`) | A: num banquinho | B: no chão |
|---|---|---|---|
| Pés | um no ar, outro 77 mm abaixo do chão | os dois parados no chão | calcanhares no chão, pontas para cima |
| Joelhos (esquerdo / direito) | 85° / 0° | 93° / 70° | 25° / 0° |
| Mão ou antebraço dentro do tronco | 79 mm | não | 66 mm |
| Braço de cima dentro do tronco | 17 mm | 22 mm | 62 mm |
| Arestas esticadas mais de 2 vezes | 8 | 35 | 144 |

Para comparar, o `O_Agachar_2` aprovado tem 52 arestas esticadas.

- **A** está dentro do que o corpo aguenta. As mãos ficam logo acima das coxas; o contato exato é feito na animação. O banquinho das fotos não faz parte do modelo: no jogo, precisa de um assento de uns 10 cm.
- **B** é mais fofa, mas a pele da coxa e da virilha estica e os braços entram no corpo. Precisa de mais ajuste antes de animar.

Depois da escolha, `KQ_Sentar`, `KQ_Sentado` e `KQ_Levantar` são refeitas numa cópia, com vídeo antes e depois.

Ferramentas: `src/agachar/preparar.py`, `poses.py` e `medir.py`, e `src/kq/toco.py` (o banquinho das fotos).
