# NEON SIEGE — Trabalho Final

Jogo de sobrevivência em arena feito com Python e Pygame. O trabalho combina
duas técnicas da disciplina:

- **Geração procedural com Perlin Noise:** gera rochas em posições diferentes
  a cada partida, preservando espaço livre ao redor do jogador.
- **Pathfinding A\*:** inimigos calculam rotas pela arena para contornar as
  rochas e alcançar o jogador.

O jogador e os inimigos colidem com as rochas, e os projéteis são bloqueados
por elas.

## Executar

Requer Python 3.10 ou mais recente. No Linux/macOS:

```sh
python -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python main.py
```

No Windows, substitua `./.venv/bin/python` por `.venv\\Scripts\\python.exe`.

## Controles

- **WASD:** mover
- **Mouse:** mirar; botão esquerdo ou **Espaço:** atirar
- **Setas:** mover e atirar na direção indicada
- **P** ou **Esc:** pausar
- **R:** reiniciar após o fim de jogo
