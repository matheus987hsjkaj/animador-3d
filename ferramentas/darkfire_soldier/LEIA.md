# Darkfire Soldier (nível normal): como refazer

`bash ferramentas/darkfire_soldier/faz.sh "Darkfire Soldier.fbx"` faz tudo do zero em `/root/w` e para no primeiro erro. O `.fbx` original não está no repositório.

1. `prep_dfs.py`: vira a frente, limpa, reduz para cerca de 30 mil triângulos (rosto e lâmina protegidos) e deixa a textura de cor em 1024. O `.fbx` só traz a cor.
2. `corte_dfs.py` (usa `partes_dfs.py` e `cls.py`): solta as duas ombreiras do corpo e cria o ombro de pele por baixo.
3. `rig_dfs.py`: esqueleto e pesos. `Sword` e `SwFire1-3` são a cimitarra e o fogo dela, `Pad.L/R` as ombreiras, `Hair*` e `Lock*` o cabelo, `Flame00-29` as línguas de fogo esculpidas (as duas saem no passo 4).
4. `sim_fogo.py` simula o fogo (fluido 2D) e guarda 8 quadros de cada chama, que fecham em volta. `fogo_dfs.py` tira a chama esculpida da espada, encolhe as línguas esculpidas das pernas e faz a pele de fogo brilhar (textura `Brasa`).
5. `anim_dfs.py SAIDA`: 7 clipes (`clipes_dfs.py`) e efeitos (`fx_dfs.py`).
   No fim, `enxuga.py` tira do .glb o que se repete e deixa o fogo só com luz própria.
6. `confere.py`, `salto.py`, `glbcheck.py`, `emenda.py` (o fogo fecha nas trocas), `vel.py`: conferência. `tres.mjs` toca os clipes no Three.js.

- **Carta:** é o Darkfire Soldier #1 (loiro, faixa vermelha, ombreiras pretas, chamas da cintura para baixo, cimitarra na mão esquerda). Não achei cena dele no anime; o golpe é nosso.
- **Fluidez:** `osc()` faz a respiração, a troca de peso, a cabeça, as mãos e os dedos nos dois clipes em laço; `vivo()` põe respiração por cima das poses seguradas dos outros.
- **Espada:** é interpolada na junta do punho (`rj`, `uj`), não no mundo, senão a lâmina dá trancos de até 120° por quadro quando o cabo comprido desvia do antebraço (`livra`). `junta_dfs.py` acha a junta que mais se aproxima de uma direção pedida.
- **Ombreira:** acompanha quase todo o braço quando ele sobe e pouco quando ele vai para trás.
- `pose.py saida.jpg W H colunas '[["CLIPE:quadro",yaw,dist,tx,ty,tz,u]]'` mostra poses em segundos, sem gravar; `tiras.py` faz folhas de quadros com os efeitos.
- Sons: `ferramentas/sons/darkfire_soldier.py`.
- **Fogo vivo:** `EMI` em `fx_dfs.py` lista os 15 pontos que queimam (cintura, pernas, pés, lâmina). Cada um tem 8 ossos filhos, um por quadro da chama simulada, e só 1 ou 2 ficam acesos por vez. `VOLTAS` é o número inteiro de voltas da chama por clipe, por isso as trocas fecham com o fogo aceso. `forca` diz a altura do fogo por clipe; a chama inclina para trás com a velocidade do corpo.
- Por pedido dele o fogo fica aceso em todos os clipes, então a regra de efeito em 0,0001 nas pontas não vale para `fx_emi*` e `fx_vivo*`.
- O esqueleto fica com 240 juntas; manter abaixo de 256.
