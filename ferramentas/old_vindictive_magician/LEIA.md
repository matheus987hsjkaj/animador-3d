# Old Vindictive Magician, nível normal
- Estado: entregue em 2026-12-28, aguardando aprovação do YutoShark. O `.glb` da pasta do monstro já é o completo (sons e alvo dentro).
- Referência do ataque: a Yugipedia não registra nome de ataque, e no anime (episódio 198) ele só vai para o cemitério. O golpe parte da carta: mão aberta avançando, chamas roxas e redemoinho vermelho no chão. O efeito dele destrói um monstro: por isso a garra espectral que se fecha no alvo quando ele fecha a mão.
- Pasta: `ferramentas/comum/prepara.sh velho modelo.glb`, mais os arquivos daqui em `/root/w`. Ordem: `prep_velho.py in/velho.glb velho`, `partes.py`, `rig_velho.py velho`, `anim_velho.py out/velho`, sons (`ferramentas/sons/old_vindictive_magician.py fontes SAIDA`; apagar os .wav), `monta_velho.sh`.
- `partes.py` separa as peças por cor, dobra e distância na malha. O esqueleto que veio no modelo tinha pesos espalhados e foi refeito.
- Rosto e cabelo seguem só a cabeça. O capacete cede aos poucos perto do casco das costas, senão o friso dourado estica. A cabeça gira no máximo 14 graus em relação ao tronco.
- O cajado manda e a mão direita acompanha (`sb`, `sd`); manto sem pernas: a barra fica no chão (`Hem*`) e o meio segue o quadril (`Mid*`).
- Medido: trocas e loops 0, nenhum deslize, folga do escudo acima de 0,08, estouro a 0,00 do alvo em 3 posições na prévia, com `blob:` bloqueado (`prev.cjs`). O bracelete esquerdo entra embaixo da capa quando o braço recua.
