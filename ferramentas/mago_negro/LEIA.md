# Mago Negro (dramático)
1. Modelo original em `/root/w/in/mago.glb`, pasta montada com `ferramentas/comum/prepara.sh`.
2. `rig.py` junta as peças, fecha o vão dos tornozelos, deixa o corpo ~10% mais alto (mais nas pernas) e refaz os pesos. O rosto só segue a cabeça, então não estica.
3. `ferramentas/sons/mago_negro.py fontes mago_negro/sons`.
4. `monta.sh PASTA`: anima, exporta, confere o alvo e grava o .glb completo e o .html.
5. `colM.sh` mede cruzamentos; `ajusta.py` procura punhos menos dobrados.

- `liso` em `clipes_mago.py` tira o para-e-anda entre as poses (média no tempo, pés exatos). Reutilizável.
- Esfera: `casca` virada para dentro faz o contorno e o brilho redondo de qualquer lado. No Cycles ela aparece errada; conferir na prévia .html.
- `meta.py` só começa a desviar os efeitos depois da ponta do cajado.
- Ataque original: esfera negra de magia que explode, com as cores da tela invertidas. Giro do cajado, levitação e selo são criação nossa.
