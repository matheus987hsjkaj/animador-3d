#!/bin/bash
# refaz o Copycat do zero: bash ferramentas/copycat/faz.sh copycat.fbx SAIDA   (python com bpy, scipy e Pillow em $PY)
set -e
AQ=$(cd "$(dirname "$0")/../.." && pwd);PY=${PY:-$HOME/venv/bin/python};FBX=$(realpath "$1");mkdir -p "$2";OUT=$(realpath "$2");mkdir -p /root/w/cc
cp "$AQ"/ferramentas/comum/* /root/w/;cp "$AQ"/ferramentas/copycat/* /root/w/;cp "$AQ"/ferramentas/sons/copycat.py /root/w/;cp "$AQ"/blade_knight/1_Normal_Blade_Knight.glb /root/w/escudo.glb;cd /root/w
$PY prep_cc.py "$FBX" cc            # limpa, gira para a frente certa, textura 1024
$PY rig_cc.py corta                 # solta o espelho da faixa do chapeu
$PY pinta_cc.py                     # tira manchas escondidas da textura e reduz para ~30 mil tris
$PY rig_cc.py                       # esqueleto e pesos
$PY anim_cc.py "$OUT/Copycat"       # 7 clipes e efeitos, grava .blend e .glb
$PY copycat.py "$AQ/ferramentas/sons/fontes" "$OUT/sons";rm -f "$OUT"/sons/*.wav
$PY confere_cc.py "$OUT/Copycat" "$OUT/conferencia"
