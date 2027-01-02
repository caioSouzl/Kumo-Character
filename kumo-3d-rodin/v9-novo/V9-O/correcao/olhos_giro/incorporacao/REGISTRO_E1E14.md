# Registro da referência e1e14 (olhos que se movem no oficial)

**Aprovação:** em 30/12, depois do vídeo do olhar e da pergunta "Você aprova os olhos novos (reflexo seguindo 30%), para eu salvar no modelo oficial e atualizar no estúdio, já com essa velocidade?", o Caio respondeu "Sim, pode salvar no oficial e atualizar no estúdio".

| Arquivo | md5 | sha256 |
|---|---|---|
| `V9-O/correcao/kumo_v9_O_corrigido_e1e14.blend` (nova referência) | `5c1208c54dfe2f7e180f1fe8d1bbd63b` | `17c721ed9ac3f9a997602cafcafbe5eb42526c78fc89c3a9d6f397e600b7e838` |
| `V9-O/correcao/kumo_v9_O_corrigido_e1e13.blend` (guardado, sem mudança) | `2576ec09f8ea9a7f8c27df78012a42f7` | `295f06bb4cdf085462cf95d5e7183d1fb966074a1c172f93d6ff9106858fb97a` |

O e1e14 é idêntico, byte a byte, à cópia aprovada (`experimental/kumo_v9_O_exp_e1e13_olhos_giro_2.blend`). Para voltar atrás, basta usar o e1e13.

- **O que entrou:** os olhos que se movem, com reflexo seguindo 30% ([relatório](../v2/OLHOS_2.md)).
- **O que não mudou:** as 44 animações, os pesos e o resto do corpo.
- **Conferência (`conferencia.json`):** comparado com o e1e13, só mudou o que é olho. 23 arquivos guardados intactos.
- **Estúdio (`estudio.json`):** mostra o e1e14 e bate com o Blender em até 0,007 mm na íris.

## O olhar no estúdio

- O olho salta como o humano e pisca em salto grande. Os limites de cada olho são os do modelo.
- Losangos sobre os olhos (só na aba Rosto) e controles "Olhar" na mesma aba, que agora valem para o v9.
- Na linha do tempo, o olhar fica parado e salta no quadro seguinte, sem deslizar.
- **Não entrou:** as olhadinhas automáticas (são só do jogo) e a cabeça acompanhando os olhos.
- **As animações do arquivo continuam com o olhar lento.**
- **"Copiar animação" para o Blender** não leva o salto: no Blender, use `src/olhar_vivo/olhar.py`.

## O que continua imperfeito

- Uma lasquinha clara no canto inferior do olho.
- A pupila pode aparecer cortada olhando muito para cima ou para baixo.
- Não testado no Roblox.
