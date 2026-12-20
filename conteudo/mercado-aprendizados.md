# Aprendizados do mercado de conteúdo com IA

Resumo do que foi captado dos vídeos e posts que o Caio enviou (dez/2026). Serve de base para decidir formato, gancho e CTA do Kumo.

## 1. Referências analisadas

| Fonte | Formato | Números | O que ensina |
|---|---|---|---|
| @robertmckeaveney `Dg6x99WzwX5` | Reel | 380 mil curtidas | Zona segura de vídeo: olhos a ~21% do topo, legenda em 52–58%, nunca embaixo. Virou `video.md` |
| TikTok @speed.tec4 | Vídeo | n/d | Kaggle com GPU grátis. Fato: T4 x2, ~30 h/semana, sessões de 12 h, 29 GB RAM. Ressalvas: cota varia, sessão é temporária, T4 é fraca para vídeo pesado |
| TikTok @iacomjota1 | Vídeo | n/d | Open Generative AI. Fato: MIT, 14 estúdios, app desktop. Exagero: "não paga mais Higgsfield" (modelos pagos rodam na nuvem), "roda local" (o embutido é só imagem), "600+" inconsistente |
| @guilhermemorais.ia `DgtDWM6kbwJ` | Carrossel 12 slides | 1.497 curtidas, 368 comentários | 10 ferramentas de animação grátis. Um slide por ferramenta, mesma estrutura. CTA vende comunidade paga |
| @osantosslucas `DhLUy5loRGN` | Reel 96 s | 2.139 curtidas, 1.142 comentários | Estilo minimalista P&B com objetos 3D. Tema: tirar a "cara de IA" |
| Perfil "Lemon" `DfnLpaPoNIf` | Reel 39 s | 60.905 curtidas, 7.629 comentários | Aula com 2 personagens fixos e rótulos. Gerado com IA de vídeo (#seedance) |

Detalhe dos dois estilos de vídeo: `estilo-video.md`.

## 2. Padrões que se repetem

**Gancho**
- Uma dor concreta em 1 linha ("Por que a IA dá o corpo inteiro quando peço close-up?").
- Número + palavra-chave ("10 ferramentas").
- "Estão escondendo..." funciona, mas costuma ser exagero.

**Estrutura**
- Uma ideia por cena ou slide, com a mesma estrutura repetida (print, nome, 1 linha, 3 itens).
- Comparação lado a lado ensina mais que texto.
- Personagens ou objetos fixos criam identidade e permitem série.
- O fim tem piada ou virada, depois o CTA.

**CTA**
- "Comenta PALAVRA que eu mando X" é o padrão dominante e gera muito comentário (1.142, 7.629).
- Dois dos três exemplos usam isso para vender (skill, comunidade). O de Lemon manda uma cola grátis.

**A queixa em comum: "cara de IA"**
- Fonte cursiva que ninguém pediu, efeito sonoro em cada palavra, ilustrar palavra solta (moeda girando), prompt vago ("deixa mais profissional"), parâmetro errado (mais mm = plano mais fechado).
- O remédio é intenção: destacar só a palavra que muda o sentido, animar o caminho da ideia, pausa antes do resultado, parâmetro específico, identidade fixa.

**Exagero é comum**
- Três dos seis exemplos tinham afirmação inflada (nuvem pago vendido como grátis, "escondendo", "nível Hollywood", número de estrelas sem fonte).

## 3. Ferramentas citadas

- **Animação 2D grátis:** OpenToonz (o Ghibli usa versão customizada), Synfig, Pencil2D, Friction. Captura de movimento: FreeMoCap. Efeitos: Effekseer. Composição: Natron (mais parecido com Nuke). Licenças variam; conferir antes de uso comercial.
- **GPU grátis:** Kaggle (limitada).
- **Geração:** Open Generative AI (imagem local; vídeo pesado exige GPU NVIDIA/AMD ou nuvem paga), Seedance (vídeo).
- **Edição com IA:** Claude com skill de edição, voz clonada, música da biblioteca.
- **No repo (nossos forks):** opentoonz, coa_tools, rive-flutter, stretchystudio, remotion, hyperframes, gsap.

## 4. O que o Kumo pode usar

1. **Verificador de hype:** "é verdade ou exagero?" para posts virais de IA. Espaço aberto, combina com curiosidades e IA, e fortalece a confiança.
2. **Aula com personagem fixo** (estilo Lemon): Kumo pergunta, um segundo personagem responde, rótulo fixo por exemplo, piada final.
3. **Minimalista com objeto 3D** (estilo @osantosslucas): Kumo e a logo em render com sombra, uma ideia por cena.
4. **Carrossel de lista:** "10 ferramentas grátis para animar um personagem" (OpenToonz, Synfig, Pencil2D, Friction, FreeMoCap).
5. **CTA:** "comenta X que eu mando a cola" (grátis) ou só salvar/seguir. Nunca vender.
6. Sempre citar fonte e licença. Música e imagem só livres.

## 5. Já aplicado no Kumo

- Biotech Editorial como direção oficial (`marca.md`), 4 estilos × 4 famílias de cor, regra 60/30/10.
- Carrossel do polvo, 4 posts de exemplo, templates.
- Regras de vídeo vertical (`video.md` + overlay `zona-segura-video.png`).
- `igslides.sh` para baixar carrosséis do Instagram.
- Estilos de vídeo (`estilo-video.md`).

## 6. Pendências

- Escolher qual estilo de vídeo testar primeiro (precisa do SVG/PNG da logo).
- Carrossel "10 ferramentas" (aguardando confirmação).
- @ do TikTok e do YouTube.
- Cartilha ainda mostra o sistema antigo; atualizar para Biotech.
- Posts da lua, samambaia e RAMAC não estão salvos no repo.
