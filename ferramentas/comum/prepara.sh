#!/bin/bash
# monta a pasta de trabalho: bash ferramentas/comum/prepara.sh apelido modelo.glb [pasta de ferramentas de um monstro parecido]
# ex.: bash ferramentas/comum/prepara.sh caos "caos emperor dragon.glb" chaos_emperor_dragon
set -e
AQ=$(cd "$(dirname "$0")/../.." && pwd);mkdir -p /root/w/in /root/w/$1/sons;cp "$AQ"/ferramentas/comum/* /root/w/;cp "$2" /root/w/in/$1.glb;cp "$AQ"/blade_knight/1_Normal_Blade_Knight.glb /root/w/escudo.glb
[ -n "$3" ] && cp "$AQ"/ferramentas/$3/* /root/w/
[ -n "$3" ] && [ -f "$AQ/ferramentas/sons/$3.py" ] && cp "$AQ/ferramentas/sons/$3.py" /root/w/
ln -sfn "$AQ"/ferramentas/sons/fontes /root/w/fontes;ls /root/w
