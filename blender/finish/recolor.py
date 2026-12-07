"""Recolore uma base PNG do Kumo (verde original) para as famílias de cor do Instagram.

Sem novo render: separa as regiões pela cor de cada pixel e troca a cor mantendo a luz.
  corpo (verde)                -> cor de 60%
  manchas (verde-amarelado)    -> cor de 30%
  aro da íris + contorno       -> cor de 10%
  barriga, branco do olho, pupila -> ficam como estão
A transição corpo/manchas é suave; o sombreado vem do brilho do pixel original.

python3 recolor.py base.png pasta_saida prefixo
"""
import os
import sys

import numpy as np
from PIL import Image

FAMILIAS = {
    "noite":      ("#9a6bff", "#3fb97d", "#f3c74f"),
    "tecnologia": ("#ffc83d", "#ff7a1a", "#14123a"),
    "creme":      ("#2f6bff", "#19c3d8", "#e0544b"),
    "rosa":       ("#3fb97d", "#17704c", "#f3c74f"),
}


def _rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def _hsv(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = mx - mn + 1e-9
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    s = np.where(mx > 0, (mx - mn) / (mx + 1e-9), 0)
    return h, s, mx


def _ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def recolor(img, body, spots, accent):
    a = np.asarray(img.convert("RGBA")).astype(float) / 255
    rgb, alpha = a[..., :3], a[..., 3]
    h, s, v = _hsv(rgb)
    vis = alpha > 0.05
    # máscaras (0..1)
    green = _ss(h, 0.12, 0.15) * (1 - _ss(h, 0.50, 0.56)) * _ss(s, 0.18, 0.30)
    spot_t = 1 - _ss(h, 0.18, 0.235)               # 1 = verde-amarelado (mancha), 0 = verde
    orange = (1 - _ss(h, 0.10, 0.13)) * _ss(s, 0.40, 0.55)   # aro da íris e contorno marrom
    orange = np.where(h > 0.9, _ss(s, 0.40, 0.55), orange)   # vermelhos que dão a volta no matiz
    keep_neutral = 1 - _ss(s, 0.18, 0.30)          # barriga, branco do olho, pupila
    # pupila: marrom-escura como o contorno, mas é uma mancha grossa (o contorno é linha fina).
    # O que sobra de escuro depois de uma erosão de ~8 px é pupila; ela não muda de cor.
    dark = ((v < 0.40) & vis).astype(np.uint8) * 255
    from PIL import ImageFilter
    core = Image.fromarray(dark).filter(ImageFilter.MinFilter(17))
    pupil = np.asarray(core.filter(ImageFilter.MaxFilter(23))).astype(float) / 255
    pupil = pupil * (v < 0.45)
    green *= 1 - keep_neutral
    orange *= (1 - keep_neutral) * (1 - pupil)
    # luz: brilho relativo à mediana de cada região
    def ref(mask):
        m = (mask > 0.5) & vis
        return np.median(v[m]) if m.any() else 0.6
    vg, va = ref(green), ref(orange)
    tb, ts, ta = _rgb(body), _rgb(spots), _rgb(accent)
    tgt = tb[None, None] * (1 - spot_t[..., None]) + ts[None, None] * spot_t[..., None]
    lit_g = np.clip(v / max(vg, 1e-3), 0.25, 1.6)[..., None]
    lit_a = np.clip(v / max(va, 1e-3), 0.35, 1.4)[..., None]
    new_g = np.clip(tgt * lit_g, 0, 1)
    new_a = np.clip(ta[None, None] * lit_a, 0, 1)
    out = rgb * (1 - green[..., None]) + new_g * green[..., None]
    out = out * (1 - orange[..., None]) + new_a * orange[..., None]
    o = np.dstack([out, alpha])
    return Image.fromarray((o * 255 + 0.5).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    base, outdir, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    img = Image.open(base)
    for nome, (b, sp, ac) in FAMILIAS.items():
        p = os.path.join(outdir, f"{prefix}_{nome}.png")
        recolor(img, b, sp, ac).save(p)
        print(p)
