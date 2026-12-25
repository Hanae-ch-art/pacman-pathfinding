"""Pac-Man sur grille pondérée. Les fantômes utilisent les algorithmes de algos.py.
Lancer : python pacman.py   |  Flèches/ZQSD, E chemins, P pause, R rejouer, Échap."""
import math
import os
import random
import pygame
import algos
from carte import charger_carte, cases_libres

CARTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cartes', 'pacman.txt')
T, HUD = 30, 44
TERRAIN = {'h': (25, 70, 30), 'b': (80, 50, 20), '~': (15, 45, 100)}
TOUCHES = {(-1, 0): (pygame.K_UP, pygame.K_z, pygame.K_w), (1, 0): (pygame.K_DOWN, pygame.K_s),
           (0, -1): (pygame.K_LEFT, pygame.K_q, pygame.K_a), (0, 1): (pygame.K_RIGHT, pygame.K_d)}
# nom, couleur, algorithme
PROFILS = [('Blinky', (230, 40, 40), 'Dijkstra'), ('Pinky', (255, 140, 200), 'A*'),
           ('Inky', (60, 220, 220), 'BFS')]


class Fantome:
    def __init__(self, case, nom, couleur, algo, attente):
        self.depart = self.case = case
        self.nom, self.couleur, self.algo = nom, couleur, algo
        self.attente = self.delai = attente
        self.chemin, self.peur = [], False


class Jeu:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Pac-Man : Dijkstra, A*, BFS")
        g, _ = charger_carte(CARTE)
        self.ecran = pygame.display.set_mode((len(g[0]) * T, len(g) * T + HUD))
        self.police = pygame.font.SysFont(None, 26)
        self.voir = False
        self.nouvelle_partie()

    def nouvelle_partie(self):
        self.grille, infos = charger_carte(CARTE)
        self.depart = infos['joueur']
        self.super = set(infos['pieces'])
        self.departs = infos['fantomes']
        self.gommes = set(cases_libres(self.grille)) - self.super - set(self.departs) - {self.depart}
        self.score, self.vies, self.etat = 0, 3, 'jeu'
        self.replacer()

    def replacer(self):
        self.pac, self.dir, self.voulue = self.depart, (0, 0), (0, 0)
        self.t_pac, self.peur, self.horloge_mode = 0, 0, 0
        self.fantomes = [Fantome(c, *p, attente=1500 + 2000 * i)
                         for i, (c, p) in enumerate(zip(self.departs, PROFILS))]

    def libre(self, case):
        return case in algos.voisins(self.grille, self.pac) and case

    def bouger_pac(self, dt):
        self.t_pac -= dt
        if self.t_pac > 0:
            return
        for d in (self.voulue, self.dir):          # virage mémorisé, sinon tout droit
            suivante = (self.pac[0] + d[0], self.pac[1] + d[1])
            if d != (0, 0) and self.libre(suivante):
                self.dir, self.pac = d, suivante
                # racine carrée : le terrain ralentit sans figer le jeu
                self.t_pac = 150 * math.sqrt(algos.cout(self.grille, suivante))
                break
        else:
            return
        if self.pac in self.gommes:
            self.gommes.remove(self.pac)
            self.score += 10
        if self.pac in self.super:
            self.super.remove(self.pac)
            self.score += 50
            self.peur = 7000
            for f in self.fantomes:
                f.peur = True

    def cible(self, f):
        if self.horloge_mode % 27000 < 7000:       # mode dispersion : chacun dans son coin
            coins = {'Blinky': (1, 17), 'Pinky': (1, 1), 'Inky': (18, 17)}
            return coins[f.nom]
        if f.nom == 'Pinky':                       # vise jusqu'à 4 cases devant Pac-Man
            c = self.pac
            for _ in range(4):
                n = (c[0] + self.dir[0], c[1] + self.dir[1])
                if n not in algos.voisins(self.grille, c):
                    break
                c = n
            return c
        return self.pac

    def bouger_fantome(self, f, dt):
        f.delai -= dt
        if f.delai > 0:
            return
        options = algos.voisins(self.grille, f.case)
        if f.peur:                                 # fuir : voisine la plus loin de Pac-Man
            suivante = max(options, key=lambda v: algos.dijkstra(self.grille, v, self.pac).cout
                           + random.random())
            f.chemin = []
        else:
            but = self.cible(f)
            if but == f.case:
                but = self.pac
            f.chemin = algos.ALGORITHMES[f.algo](self.grille, f.case, but).chemin
            suivante = f.chemin[1] if len(f.chemin) > 1 else random.choice(options)
        f.case = suivante
        f.delai = (330 if f.peur else 200) * math.sqrt(algos.cout(self.grille, suivante))

    def collisions(self):
        for f in self.fantomes:
            if f.case != self.pac:
                continue
            if f.peur:
                self.score += 200
                f.case, f.peur, f.delai, f.chemin = f.depart, False, 2500, []
            else:
                self.vies -= 1
                if self.vies == 0:
                    self.etat = 'perdu'
                else:
                    self.replacer()
                return

    def mettre_a_jour(self, dt):
        if self.peur > 0:
            self.peur -= dt
            if self.peur <= 0:
                for f in self.fantomes:
                    f.peur = False
        else:
            self.horloge_mode += dt
        self.bouger_pac(dt)
        self.collisions()
        for f in self.fantomes:                    # un par un : pas de croisement sans contact
            self.bouger_fantome(f, dt)
            self.collisions()
        if not self.gommes and not self.super:
            self.etat = 'gagne'

    def centre(self, c):
        return c[1] * T + T // 2, c[0] * T + T // 2

    def dessiner(self):
        e = self.ecran
        e.fill((0, 0, 0))
        for i, rangee in enumerate(self.grille):
            for j, ch in enumerate(rangee):
                if ch == '#':
                    pygame.draw.rect(e, (30, 50, 190), (j * T + 2, i * T + 2, T - 4, T - 4), 2, 6)
                elif ch in TERRAIN:
                    pygame.draw.rect(e, TERRAIN[ch], (j * T, i * T, T, T))
        for c in self.gommes:
            pygame.draw.circle(e, (250, 210, 170), self.centre(c), 3)
        for c in self.super:
            pygame.draw.circle(e, (250, 210, 170), self.centre(c), 8)
        x, y = self.centre(self.pac)
        r = T // 2 - 3
        pygame.draw.circle(e, (255, 230, 0), (x, y), r)
        angle = math.atan2(self.dir[0], self.dir[1]) if self.dir != (0, 0) else 0
        bouche = 0.1 + 0.6 * abs(math.sin(pygame.time.get_ticks() / 90))
        pygame.draw.polygon(e, (0, 0, 0), [(x, y)] + [
            (x + (r + 3) * math.cos(angle + a), y + (r + 3) * math.sin(angle + a))
            for a in (-bouche, 0, bouche)])
        for f in self.fantomes:
            if self.voir and len(f.chemin) > 1:
                pygame.draw.lines(e, f.couleur, False, [self.centre(c) for c in f.chemin], 3)
            x, y = self.centre(f.case)
            couleur = (40, 40, 255) if f.peur else f.couleur
            pygame.draw.circle(e, couleur, (x, y - 2), r)
            pygame.draw.rect(e, couleur, (x - r, y - 2, 2 * r, r + 2))
            for dx in (-5, 5):
                pygame.draw.circle(e, (255, 255, 255), (x + dx, y - 4), 3)
        bas = len(self.grille) * T + 14
        texte = {'jeu': "E : chemins", 'pause': "PAUSE",
                 'gagne': "GAGNÉ ! R : rejouer", 'perdu': "PERDU ! R : rejouer"}[self.etat]
        e.blit(self.police.render(f"Score {self.score}   Vies {self.vies}   {texte}",
                                  True, (255, 255, 255)), (10, bas))
        pygame.display.flip()

    def lancer(self):
        horloge = pygame.time.Clock()
        while True:
            dt = min(horloge.tick(60), 50)
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE):
                    pygame.quit()
                    return
                if ev.type == pygame.KEYDOWN:
                    for d, touches in TOUCHES.items():
                        if ev.key in touches:
                            self.voulue = d
                    if ev.key == pygame.K_r:
                        self.nouvelle_partie()
                    elif ev.key == pygame.K_e:
                        self.voir = not self.voir
                    elif ev.key == pygame.K_p and self.etat in ('jeu', 'pause'):
                        self.etat = 'pause' if self.etat == 'jeu' else 'jeu'
            if self.etat == 'jeu':
                self.mettre_a_jour(dt)
            self.dessiner()


if __name__ == '__main__':
    Jeu().lancer()
