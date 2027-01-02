# Língua do Kumo v9 (31/12)

**Aprovada em 01/01: entrou no oficial como e1e16 ([registro](incorporacao/REGISTRO_E1E16.md)).** O texto abaixo é o da cópia. Em 31/12 o Caio tinha respondido "Sim, pode seguir corrigindo os outros problemas"; a língua era a segunda da lista.

Cópia: `experimental/kumo_v9_O_exp_e1e15_lingua.blend`, md5 `204a2a11f01582d9503b059a08f03f85`, feita a partir do e1e15.

## Causa
Em `Lingua_Lancar` só a boca abria. Eram três defeitos juntos:
- **A peça não existia.** Os ossos vieram do v8, mas a língua ficou para trás.
- **Os ossos estavam no lugar errado:** 5 cm abaixo do chão da boca e 10 cm fora do meio. O disparo sairia pelo queixo.
- **A mira estava desligada.** O osso `lingua_mira` girava em quatérnio e a conta dele é em Euler, então não tinha efeito.

## O que mudou
- Entrou a peça `Kumo_Lingua` (534 vértices, 1.064 triângulos), na mesma cor da língua pintada no chão da boca.
- Os 14 ossos `lingua_*` foram para o meio da boca, e a mira foi religada.
- A animação é a mesma: abre, dispara em 2 quadros, segura e volta em 12.

## Medidas
- **Língua cortando a pele:** zero em todos os quadros de `Lingua_Lancar` e `Boca_Abrir`, e em três quadros de cada uma das outras. O chão rosa não conta, porque é dele que ela sai.
- **Boca fechada:** fotos iguais, pixel a pixel, em cinco vistas.
- **Alcance:** a ponta chega a 2,3 m à frente do lábio, com o Kumo de 1,96 m.
- **Arquivo inteiro contra o e1e15:** 21.763 itens. Fora da língua, só mudaram números internos do Blender. Pele, pesos, outros ossos e animações são iguais.

## O que também muda
Com a boca aberta, em `Boca_Abrir`, a ponta da língua aparece um pouco sobre o chão rosa.

## Depois da aprovação
Exportação, Godot, estúdio e contorno de desenho foram testados (registro acima). As dobras escuras no canto da boca já existiam e não foram mexidas.

## Arquivos
`lingua_antes_depois.mp4`, `quadros.jpg`, `medidas/`. Scripts em `src/lingua/`.
