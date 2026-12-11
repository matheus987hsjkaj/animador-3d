# Animador 3D: onde paramos (2026-12-11)

## Modelo
- Armor Fortress (`sp.blend`, Blender em `C:\Users\cauap\Documents\BlenderIA\armor_fortress\trabalho\`).
- Armature com 75 ossos, clipes: Idle, Summon, Attack, Defense, Defense_Idle, Damage, Destroy.
- NÃO salvo ainda: salvar com Ctrl+S no Blender.

## Feito no Blender (não salvo, não exportado)
- **Defense:** braços em X na frente do peito, pernas afastadas, joelhos dobrados, tronco inclinado 16°. 24 quadros, entra na guarda com desaceleração.
- **Defense_Idle:** mesma pose com respiração leve, 60 quadros, começa onde o Defense termina.
- **Idle:** refeito do zero. Pernas afastadas, joelhos levemente dobrados, respiração leve em loop de 60 quadros. Braços um pouco para frente na vista lateral (ajustar).
- **Escudo (`fx_shield`):** escala 0,001 em todos os clipes, exceto Defense e Defense_Idle.

## Pendente
1. **Summon:** monstro sobe de baixo para cima, saindo da carta. Exemplo enviado (`full_armed_dark_knight_lançer_v2.glb`) NÃO mostra subida: o quadril anda em z (+0,5 → -0,6) e a altura fica em ~0,085. Aguardando confirmação do jeito descrito pelo usuário.
2. **Idle:** braços para frente na vista lateral.
3. **Repositório `animador-3d`:** anexado e clonado em `/home/claude/animador-3d` (vazio). Nada commitado.
4. Exportar `.glb` e conferir os 7 clipes (script no skill `animador-yu-7-clipes`).

## Regras combinadas
- Respostas curtas, sem explicação salvo se pedir.
- Nada no `main` sem teste. Push/PR só com pedido explícito.
