#!/bin/bash
# Refaz a versão Roblox inteira a partir do oficial (só leitura), em cerca de 1 minuto.
#   bash construir.sh <kumo_v9_O_corrigido_e1e16.blend> <pasta de trabalho, fora do repositório> <pasta da entrega>
set -e -o pipefail
AQUI=$(cd "$(dirname "$0")" && pwd); OF=$(realpath "$1"); T=$(realpath -m "$2"); E=$(realpath -m "$3"); rm -rf "$T/m"; mkdir -p "$T/tex" "$T/m" "$E/texturas"
antes=$(md5sum < "$OF"); b() { blender -t 2 -b "$@" 2>&1 | tee -a "$T/registro.txt" | grep -E "^(CORPO|MONTAR|TEX|CAUDA|EXP|CONF|EXTRAIR)|Error" || true; }; : > "$T/registro.txt"
b "$OF" --python "$AQUI/extrair.py" -- "$T/k.npz" "$T/tex"
b --python "$AQUI/corpo.py" -- "$T/k.npz" "$T/e1.blend"
b "$T/e1.blend" --python "$AQUI/cauda.py" -- "$T/tex" "$T/m" 512 &
b "$T/e1.blend" --python "$AQUI/montar.py" -- "$T/k.npz" "$T/e1_pecas.npz" "$T/tex" "$T/m"
b "$T/m/montado.blend" --python "$AQUI/texturizar.py" -- "$T/k.npz" "$T/e1_pecas.npz" "$T/m/olho.npz" "$T/tex" "$T/m" 1024
b "$T/m/texturizado.blend" --python "$AQUI/expressoes.py" -- "$T/m/olho.npz" "$T/m"; wait
b --python "$AQUI/conferir.py" -- "$T/m"
grep -q "CONF PASSOU" "$T/registro.txt" || { echo "NÃO PASSOU: nada foi copiado para a entrega"; exit 1; }
[ "$antes" = "$(md5sum < "$OF")" ] || { echo "P0: o oficial mudou"; exit 1; }
cp "$T/m/Kumo_Roblox.fbx" "$T/m/Kumo_Cauda.fbx" "$T/m/Kumo_Roblox.blend" "$E/"; cp "$T"/m/Kumo_{ALB,NOR,RGH,MET}.png "$T"/m/Kumo_Cauda_{ALB,NOR,RGH,MET}.png "$E/texturas/"; grep "^CONF" "$T/registro.txt" > "$E/conferencia.txt"; echo "ENTREGA OK; o oficial continua igual"
