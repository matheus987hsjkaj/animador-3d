#!/bin/bash
# Baby Dragon do zero: bash faz.sh "baby dragon.fbx"  (rodar em /root/w, com ferramentas/comum, ferramentas/baby_dragon e escudo.glb la dentro; PY = python com bpy, scipy e Pillow)
set -eo pipefail
PY=${PY:-python};mkdir -p baby saida
$PY prep_baby.py "$1" baby/prep.blend
$PY rig_baby.py
$PY anim_baby.py baby/1_Normal_Baby_Dragon
