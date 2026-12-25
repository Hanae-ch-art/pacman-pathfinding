# Pac-Man : recherche de plus court chemin

Jeu Pac-Man en Python où les fantômes poursuivent le joueur avec BFS,
Dijkstra et A* sur une grille pondérée (TP « Le Labyrinthe hanté »).

## Algorithmes
| Fantôme | Algorithme | Principe |
|---|---|---|
| Blinky | Dijkstra | chemin de coût minimal |
| Pinky | A* | coût réel + distance de Manhattan, vise devant Pac-Man |
| Inky | BFS | chemin avec le moins de cases, ignore les coûts |

## Coûts du terrain
Sol 1, herbe 2, boue 5, eau 10.

## Lancer le jeu
    python -m pip install pygame-ce
    python pacman.py

## Commandes
Flèches/ZQSD : se déplacer. E : chemins. P : pause. R : rejouer. Échap : quitter.

## Aide utilisée
Code réalisé avec l'aide de Claude (IA).