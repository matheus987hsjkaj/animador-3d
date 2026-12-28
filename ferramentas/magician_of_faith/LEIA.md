# Magician of Faith, nivel normal
- Estado: entregue, falta aprovar. O `.glb` desta pasta de monstro ja e o completo (sons e alvo dentro).
- Referencia do ataque: a Yugipedia nao registra nome de ataque; no episodio 25 ela so aparece virada para baixo e e destruida. O golpe parte do que a carta mostra (cajado com lua crescente e runas): a lua carrega e e lancada no alvo. Os gestos e as cores sao escolha nossa.
- Ferramentas comuns: `motor.py`, `rot.py`, `riglib.py`, `ren.py`, `col.py`, `chao.py`, `esc.py` (ramo `claude/sagan`, `ferramentas/comum`), `alvo.py` e `completo/junta.py` (ramo `claude/project-thread-93ey17`). Tudo em `/root/w`, com `escudo.glb` e o modelo em `in/faith.fbx`.
- Ordem: `python prep_fe.py in/faith.fbx fe`, `rig_fe.py fe`, `anim_fe.py out/fe` (inclui `clipes_fe.py` e `fx_fe.py`), `colf.sh`, `chao.py`, sons (`ferramentas/sons/magician_of_faith.py FONTES SAIDA`), `alvo.py ... 0,0.42,2.3`, `junta.py`.
- `rig_fe.py` le `fe/eixo.npz`: eixo do cajado, ponto `c=(.17137,-.11604,.38353)` e direcao `u=(.06131,-.08473,.99452)`, medido antes do deslocamento de `prep_fe.py`.
- O modelo veio sem esqueleto, com a mao direita colada na saia (cortada em `rig_fe.py`). O cajado e a mao esquerda sao uma peca so.
- Saia: 8 correntes de 2 ossos. A barra nao entra na carta e o pano que sobra se junta quando ela ajoelha (`KC` em `anim_fe.py`).
- Faiscas da carga (`fx_carga*`) e do estouro (`fx_faisca*`) tem ossos separados: com os mesmos ossos, o `alvo.py` erra o ponto de saida do projetil.
- Medido: loops e trocas 0; nenhum deslize de pe acima de 0,003; folga do escudo 0,157; estouro a 0,00 do alvo em 7 posicoes no Three.js. O rabo de cavalo encosta de leve na manga direita (Attack q40 a q54) e nas costas (Destroy).
