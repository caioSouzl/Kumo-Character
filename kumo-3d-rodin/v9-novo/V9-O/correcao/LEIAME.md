# Correção do V9-O, etapas 1 a 3 (cópia experimental)

O original `V9-O/kumo_v9_O.blend` não foi alterado. Esta pasta guarda uma cópia corrigida: `kumo_v9_O_corrigido_e1e3.blend`.

Regras seguidas: geometria idêntica, aparência em repouso idêntica (diferença < 0,001 mm), pesos da cauda idênticos, soma dos pesos = 1.

## Etapa 1: ossos dos braços (`src/correcao_e1_ombros.py`)
- Ombro e braço passam pelo centro da malha do braço (reta ajustada nos centros a 50/70/85/100 %).
- Desvio do osso do braço até o centro da malha: E 20,1 → 3,3 mm; D 46,5 → 6,5 mm.
- Rolagens e limites do lado D espelhados do lado E.
- 29 animações reassadas: erro máximo 0,0°.
- Detalhes: `e1.json`.

## Etapa 2: pesos do ombro (`src/correcao_e2_pesos_ombro.py`)
- Transição peito → ombro → braço refeita por campo harmônico (286 vértices E, 325 D).
- Faixa do ombro E: 1,52 → 0,97 × raio.
- Ombro D a 90°: 8 → 3 cruzamentos.
- A 120°, o ombro D ainda rasga. Causa: a malha está fundida (ver abaixo).
- Detalhes: `e2.json`.

## Etapa 3: pescoço (`src/correcao_e3_pescoco.py`)
- Transição peito → pescoço → cabeça refeita (785 vértices).
- Peso da cabeça no tronco: 103 → 0 vértices.
- Vértices comandados pelo pescoço: 28 → 101.
- Ao dobrar o pescoço, o ombro D se mexe menos (50 → 40 mm).
- No máximo 4 ossos por vértice (6 vértices cortados).
- Detalhes: `e3.json` e `auditoria_e3.json`.

## Imagens
- `cmp_ombro.R.jpg` e `cmp_ombro.L.jpg`: original / e1 / e2 a 0, 45, 90 e 120°.
- `cmp_pescoco.jpg`: original e e3, de lado e de trás.
- `fusao.jpg`: em vermelho, onde a malha do braço está colada no corpo (103 vértices). O lado interno do braço D está colado no tronco; as duas mãos estão coladas no quadril.

## Pendente
- Separar a malha fundida (muda a geometria): precisa de aprovação do Caio.
- 15 vértices de `thigh.L` na base da cauda: sem resposta, não mexidos.
- Etapas 4 (joelhos, cotovelos, tornozelos, quadril), 5 (corretivos) e 6 (auditoria final).
- A Central continua com o V9-O original.
