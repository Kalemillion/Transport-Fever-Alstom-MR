#!/bin/bash
# Éclairage des salles : bash lumiere.sh [lux] [kelvins] [sans]      -> maquettes/lumiere/{mr3v,mr6v,mrv} (scène, vues.jpg, carte_lux.png, bilan.json) et lampes_jeu.json ; « sans » : pas d'images
# lit les mods construits dans jeu/tf3, ne change rien. Python avec lupa, numpy et pillow. RAMES="mrv" pour une seule rame ; environ 15 min pour les trois.
cd "$(dirname "$0")"; export PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1; R="$(cygpath -m "$(cd ../../..; pwd)")"; O="${SORTIE:-$R/maquettes/lumiere}"; T="$(cygpath -m "$(mktemp -d)")"; trap 'rm -rf "$T"' EXIT; B="$(ls -d "/c/Program Files/Blender Foundation/"Blender*/blender.exe | tail -1)"
mkdir -p "$T/a/scripts" "$T/controle"; cp ../controle_mod.py "$T/a/scripts/"      # copie : le contrôle écrit son rapport à côté de lui, celui du dossier reste intact
for r in ${RAMES:-mr3v mr6v mrv}; do
  f=mr; [ $r = mrv ] && f=mrv; [ -f "$T/$f.npz" ] || python "$T/a/scripts/controle_mod.py" "$R/jeu/tf3/kalemillion_alstom_mr" "$T/$f.npz" >"$T/log" || { tail -5 "$T/log"; exit 1; }
  "$B" -b --factory-startup --python-exit-code 1 -P scene.py -- "$T/$f.npz" $r "$O/$r" "${1:-150}" "${2:-4500}" $3 2>&1 | grep -E "^(LUX|REGLAGE|SURFACES|VUE|SCENE_OK)|Error|Traceback|  File"; [ ${PIPESTATUS[0]} = 0 ] || exit 1
  [ -n "$3" ] || python planche.py "$O/$r"
done
python lampes_jeu.py "$O"
