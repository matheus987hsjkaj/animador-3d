# 2026-12-28: arquivo de alvo do ataque

- **Pedido:** a partir de agora, o ataque tem um arquivo para escolher o alvo. O usuário cuida dos monstros já prontos depois.
- **Entrega:** `ferramentas/alvo/alvo.py` (gera o `<monstro>_alvo.json`) e `ferramentas/alvo/alvo.js` (usa no app). Regra no `CLAUDE.md`. Nenhum `.glb` foi alterado.
- **Teste:** no Three.js, com Blue-Eyes, Ultimate, Hyozanryu e Z-Metal Tank só como cobaias; alvo reto, de lado, longe, perto, mais alto, e com escala e carta giradas.
- **Limites:** alvo colado no monstro: o efeito passa do alvo, porque tem um comprimento mínimo. Tiros paralelos, como os do Z-Metal Tank, não se juntam no alvo.
- **Pendências:** teste no app. O formato supõe Three.js; em outro motor, o `.json` serve, mas o `alvo.js` precisa ser reescrito.
