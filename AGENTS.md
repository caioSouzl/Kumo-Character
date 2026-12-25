# Kumo: instruções para agentes

Este repositório guarda o Kumo, um camaleão 3D: modelo, esqueleto (rig), animações e estudos. O dono é o Caio, e a aprovação visual é sempre dele.

## Quem faz o quê

| Quem | Papel |
|---|---|
| Caio | Decide e aprova |
| Claude | Altera os arquivos, em cópias experimentais |
| Codex | Só revisa: lê, comenta e aponta erros |

Codex: não altere arquivos, não crie commits, não abra pull requests e não junte nada à `main`. Se achar um erro, explique onde está e como corrigir. Quem corrige é o Claude, depois que o Caio concordar.

Escreva em português do Brasil, curto e direto, em linguagem simples. O Caio não é programador.

## O que está congelado

- **Modelo oficial:** `kumo-3d-rodin/v9-novo/V9-O/correcao/kumo_v9_O_corrigido_e1e7.blend`, md5 `6eb22982257fb59bd491c80fd5915682`.
- **Oficial anterior, guardado:** `kumo_v9_O_corrigido_e1e6.blend`, na mesma pasta, md5 `9ab48cd424d56030b1ed147b5b597e55`.
- **Candidata preferida (G25):** `kumo-3d-rodin/v9-novo/V9-O/correcao/experimental/kumo_v9_O_exp_juncoes_ABCD_Cr20_G25.blend`, md5 `ef2085e72428a078dbb2b30ddf81e57c`. Ela **não** é a oficial.
- **Arquivos antigos:** na raiz, `sha256sum -c kumo-3d-rodin/auditoria/hashes-antes.sha256` precisa dar 27 OK.
- **Cauda:** os pesos da cauda e os 15 vértices de `thigh.L` não são alterados.
- **Aparência:** nenhuma animação muda o Kumo parado.
- **Passo 2:** não começou e só começa com autorização do Caio.

## Onde ler antes de opinar

1. `estudos-animacao/DECISOES.md`: o que o Caio aprovou e o que está em aberto.
2. `estudos-animacao/MANUAL-KUMO.md`: o padrão técnico. O manual não autoriza nenhuma mudança.
3. `kumo-3d-rodin/v9-novo/V9-O/correcao/LEIAME.md`: o histórico das correções.

## Code Review Rules

- **Escopo:** revise só os arquivos citados na descrição do pull request. A `main` está muito atrás, então quase tudo aparece como novo. Isso não é defeito.
- **Arquivo congelado alterado é P0.** Compare pelo md5 ou pelo sha256 acima, não pelo diff com a `main`.
- **Escrita fora do autorizado é P1.** Um script grava só na cópia experimental, nunca por cima do arquivo de base, e só muda o que a descrição autoriza.
- **Conta errada é P1.** Procure unidade trocada (metro e milímetro), lado trocado (a direita do Kumo é o −x e ele olha para −y), quadro pulado, média ou porcentagem calculada errado e medida que não mede o que o nome diz.
- **Relatório diferente da medida é P1.** Os números do `.md` precisam bater com os `.json` da pasta `medidas/`.
- **Proposta apresentada como decisão é P1.** Só é "aprovado" o que está assim em `DECISOES.md`. Números de corte são propostas.

Para cada problema, diga o arquivo e a linha, o que acontece de errado e como conferir. Se não conseguiu conferir, diga isso.

Não aponte estilo de código: os scripts são ferramentas internas, compactas de propósito. Caminhos para uma pasta temporária também são esperados, porque os dados intermediários não vão para o repositório.

Não julgue a aparência do Kumo só pelo código. Isso pede ver as imagens e os vídeos, e a decisão é do Caio.
