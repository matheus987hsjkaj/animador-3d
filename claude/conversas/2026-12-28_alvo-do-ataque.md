# 2026-12-28: arquivo de alvo do ataque

- **Pedido:** a partir de agora, o ataque tem um arquivo para escolher o alvo. O usuário cuida dos monstros já prontos depois.
- **Entrega:** `ferramentas/alvo/` com `alvo.py` (gera o `meta.json`), `alvo.js` (usa no app) e `FORMATO.md`. Regra no `CLAUDE.md`. Nenhum `.glb` foi alterado.
- **Decisão:** a primeira versão tinha formato próprio (`<monstro>_alvo.json`). Foi trocada pelo padrão que já existia em `BlenderIA/mago/entrega`, com dois campos opcionais a mais: `feixes` e `chao`.
- **Teste:** no Three.js, com alvo na frente, de lado, longe, perto, mais alto, e com escala e carta giradas. Cobaias: Blue-Eyes, Ultimate, Hyozanryu, Z-Metal Tank e Kaiser Sea Horse (corpo a corpo). Sem os campos novos, o resultado é idêntico ao do `alvo.js` do mago.
- **Limites:** tiros paralelos, como os do Z-Metal Tank, não se juntam no alvo. No corpo a corpo, o golpe chega na altura em que foi animado.
- **Pendências:** teste no app. O formato supõe Three.js.
