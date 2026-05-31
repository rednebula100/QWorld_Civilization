"""Simulation loop: per-tick logic for population growth, expansion, and conflict."""
import numpy as np
from civilization import Civilization

# Per-tile resource yields  (water / sand / grass / forest / mountain)
TILE_FOOD   = {0: 0, 1: 1, 2: 4, 3: 2, 4: 1}
TILE_PROD   = {0: 0, 1: 1, 2: 1, 3: 3, 4: 2}
TILE_SCI    = {0: 0, 1: 0, 2: 2, 3: 1, 4: 3}

FOOD_TO_CAP = 25    # 1 food unit sustains 25 people

# (food_mult, prod_mult, sci_mult) per tech level
TECH_MULT = [
    (1.0, 1.0, 1.0),   # lv0 Primitive
    (1.5, 1.0, 1.0),   # lv1 Agriculture  — farming revolution
    (1.5, 1.5, 1.0),   # lv2 Feudal       — mills, craft guilds
    (2.0, 3.0, 1.5),   # lv3 Industry     — machines, rail
    (2.5, 3.0, 2.0),   # lv4 Modern       — green revolution, computers
    (3.0, 4.0, 3.0),   # lv5 Future       — synthetic food, nanotech
]

VALID_SPAWN    = {2, 3}
CIV_NAMES      = ["Alpha", "Beta", "Gamma", "Delta", "Epsilon"]
CIV_COLORS     = [(220, 60, 60), (60, 120, 220), (60, 200, 80), (220, 180, 40), (180, 60, 220)]
MIN_SPAWN_DIST = 20
EXPAND_EVERY   = 5
EXPAND_THRESH  = 15.0
DOMINATION     = 0.70
MAX_TICKS      = 2000
TECH_THRESHOLDS = [0, 50, 150, 300, 500, 800]
TECH_NAMES      = ["Primitive", "Agriculture", "Feudal", "Industry", "Modern", "Future"]


class Simulation:
    def __init__(self, world: np.ndarray, n_civs: int = 3):
        self.world = world
        self.height, self.width = world.shape
        self.total_tiles = self.height * self.width
        self.tick_count = 0
        self.civs: list[Civilization] = []
        self._owner: dict[tuple, int] = {}
        self._rng = np.random.default_rng()
        self.border_pairs: set = set()
        self._spawn(n_civs)

    # ------------------------------------------------------------------ spawn
    def _spawn(self, n_civs: int):
        valid = np.array(
            [(x, y) for y in range(self.height) for x in range(self.width)
             if self.world[y, x] in VALID_SPAWN]
        )
        self._rng.shuffle(valid)

        placed: list[tuple] = []
        for tile in valid:
            x, y = int(tile[0]), int(tile[1])
            if all(abs(x - px) + abs(y - py) >= MIN_SPAWN_DIST for px, py in placed):
                civ = Civilization(
                    id=len(placed),
                    name=CIV_NAMES[len(placed)],
                    color=CIV_COLORS[len(placed)],
                    home=(x, y),
                    territory={(x, y)},
                )
                self.civs.append(civ)
                self._owner[(x, y)] = civ.id
                placed.append((x, y))
                if len(placed) == n_civs:
                    break

    # --------------------------------------------------------------- helpers
    def _neighbors(self, x: int, y: int):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height:
                yield nx, ny

    # ------------------------------------------------------------------ tick
    def tick(self):
        self.tick_count += 1

        for civ in self.civs:
            if civ.dead:
                continue
            civ.just_leveled_up = False
            if civ.level_up_flash > 0:
                civ.level_up_flash -= 1

        alive = [c for c in self.civs if not c.dead]

        # 1. compute food / production / science with tech multipliers
        for civ in alive:
            raw_food = sum(TILE_FOOD[self.world[y, x]] for x, y in civ.territory)
            raw_prod = sum(TILE_PROD[self.world[y, x]] for x, y in civ.territory)
            raw_sci  = sum(TILE_SCI[self.world[y, x]]  for x, y in civ.territory)
            fm, pm, sm = TECH_MULT[civ.tech_level]
            civ.food       = raw_food * fm
            civ.production = raw_prod * pm
            civ.science    = raw_sci  * sm

        # 2. population: smooth growth → carrying cap → famine decline
        for civ in alive:
            cap = civ.food * FOOD_TO_CAP
            if cap <= 0:
                # no food at all → severe famine
                civ.famine = True
                civ.population = max(1.0, civ.population * 0.97)
                continue
            ratio = civ.population / cap
            if ratio < 0.9:
                civ.famine = False
                growth = min(civ.population * 0.02, 5.0)
            elif ratio <= 1.0:
                # near cap: taper growth to zero
                civ.famine = False
                t = (1.0 - ratio) / 0.1   # 1→0 as ratio 0.9→1.0
                growth = min(civ.population * 0.02, 5.0) * t
            else:
                # over cap: famine — population declines
                civ.famine = True
                over = min((ratio - 1.0), 1.0)
                growth = -civ.population * 0.03 * over
            civ.population = max(1.0, civ.population + growth)

        # 3. tech progression via science density
        for civ in alive:
            if civ.tech_level < 5:
                sci_density = civ.science / max(1, len(civ.territory))
                sci_mult = 1.0 + sci_density * 0.3
                civ.tech_points += civ.population * 0.001 * sci_mult
                while (civ.tech_level < 5
                       and civ.tech_points >= TECH_THRESHOLDS[civ.tech_level + 1]):
                    civ.tech_level += 1
                    civ.just_leveled_up = True
                    civ.level_up_flash = 30

        # 4. expansion: production-driven, blocked during famine
        if self.tick_count % EXPAND_EVERY == 0:
            for civ in alive:
                if civ.famine or civ.population < EXPAND_THRESH:
                    continue
                frontier = list(dict.fromkeys(
                    (nx, ny)
                    for x, y in civ.territory
                    for nx, ny in self._neighbors(x, y)
                    if (nx, ny) not in self._owner
                ))
                if not frontier:
                    continue
                n = min(max(1, int(civ.production / 10)), 20)
                n = min(n, len(frontier))
                for i in self._rng.choice(len(frontier), n, replace=False):
                    tx, ty = frontier[i]
                    civ.territory.add((tx, ty))
                    self._owner[(tx, ty)] = civ.id

        # 5. conflict: famine weakens defense; extinction allowed
        for civ in alive:
            took = False
            atk = 1 if civ.tech_level >= 3 else 0
            tiles = list(civ.territory)
            self._rng.shuffle(tiles)
            for x, y in tiles:
                if took:
                    break
                for nx, ny in self._neighbors(x, y):
                    other_id = self._owner.get((nx, ny))
                    if other_id is None or other_id == civ.id:
                        continue
                    other = self.civs[other_id]
                    if other.dead:
                        continue
                    dfn = 1 if other.tech_level >= 2 else 0
                    if other.famine:
                        dfn = max(0, dfn - 1)   # starving armies fight poorly
                    if len(civ.territory) + atk > len(other.territory) + dfn:
                        other.territory.discard((nx, ny))
                        civ.territory.add((nx, ny))
                        self._owner[(nx, ny)] = civ.id
                        if not other.territory:
                            other.dead = True
                        took = True
                        break

        # 6. border pairs for trade line rendering (every 5 ticks)
        if self.tick_count % 5 == 0:
            self.border_pairs = set()
            for (x, y), civ_id in self._owner.items():
                for nx, ny in self._neighbors(x, y):
                    other_id = self._owner.get((nx, ny))
                    if other_id is not None and other_id != civ_id:
                        self.border_pairs.add(frozenset([civ_id, other_id]))

    # --------------------------------------------------------------- is_over
    def is_over(self) -> bool:
        if self.tick_count >= MAX_TICKS:
            return True
        alive = [c for c in self.civs if not c.dead]
        if len(alive) <= 1:
            return True
        return any(len(c.territory) / self.total_tiles > DOMINATION for c in alive)
