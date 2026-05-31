"""pygame-ce pixel art rendering: viewport system for quantum vs classical maps."""
import pygame
import numpy as np

# Fixed screen-pixel dimensions — never change with zoom
VIEW_PX_W = 1088
VIEW_PX_H = 800
PANEL_X   = 1100
MINI_SIZE = 200
MAP_W     = 128
MAP_H     = 128

TILE_COLORS = {
    0: (30,  100, 200),
    1: (210, 190, 130),
    2: (90,  170,  80),
    3: (40,  100,  50),
    4: (150, 140, 130),
}
_LABEL_BG = {"Quantum": (15, 55, 105), "Classical": (90, 45, 10)}
_PALETTE  = np.array([TILE_COLORS[i] for i in range(5)], dtype=np.uint8)

# ── City blueprints: 2-D lists of (R,G,B) or None (show terrain) ─────────────
_N = None

CITY_BLUEPRINTS = [
    # lv0 Primitive — 3×3 camp: tent + campfires
    [
        [_N,              (165, 112,  52), _N             ],
        [(220, 100,  30),  (145,  95,  40), (220, 100,  30)],
        [_N,              (190, 165, 120), _N             ],
    ],
    # lv1 Agriculture — 4×4 village: thatch roofs + crop fields
    [
        [(165,  70,  32), (165,  70,  32), (165,  70,  32), (165,  70,  32)],
        [(210, 180, 120), (210, 180, 120), (210, 180, 120), (210, 180, 120)],
        [( 80, 155,  60), ( 50, 110,  35), ( 80, 155,  60), ( 50, 110,  35)],
        [( 80, 155,  60), ( 50, 110,  35), ( 80, 155,  60), ( 50, 110,  35)],
    ],
    # lv2 Feudal — 5×5 castle: corner towers + keep + gate
    [
        [(100,  95, 110), (125, 120, 132), (125, 120, 132), (125, 120, 132), (100,  95, 110)],
        [(125, 120, 132), ( 85,  80,  75), ( 85,  80,  75), ( 85,  80,  75), (125, 120, 132)],
        [(125, 120, 132), ( 85,  80,  75), ( 60,  55,  65), ( 85,  80,  75), (125, 120, 132)],
        [(125, 120, 132), ( 85,  80,  75), ( 85,  80,  75), ( 85,  80,  75), (125, 120, 132)],
        [_N,              ( 38,  33,  28), ( 38,  33,  28), ( 38,  33,  28), _N             ],
    ],
    # lv3 Industry — 6×6 factory: chimneys + factory floor + rail yard
    [
        [(160, 155, 148), ( 88,  88, 100), (160, 155, 148), (160, 155, 148), ( 88,  88, 100), (160, 155, 148)],
        [( 88,  88, 100), ( 88,  88, 100), ( 88,  88, 100), ( 88,  88, 100), ( 88,  88, 100), ( 88,  88, 100)],
        [( 70,  68,  72), ( 70,  68,  72), ( 70,  68,  72), ( 70,  68,  72), ( 70,  68,  72), ( 70,  68,  72)],
        [( 95,  90, 105), ( 95,  90, 105), ( 40,  38,  42), ( 40,  38,  42), ( 95,  90, 105), ( 95,  90, 105)],
        [( 95,  90, 105), ( 95,  90, 105), ( 85,  65,  45), ( 85,  65,  45), ( 95,  90, 105), ( 95,  90, 105)],
        [( 40,  38,  42), ( 85,  65,  45), ( 40,  38,  42), ( 85,  65,  45), ( 40,  38,  42), ( 85,  65,  45)],
    ],
    # lv4 Modern — 7×7 city: glass towers + roads + park
    [
        [( 65, 130, 195), (255, 255, 175), ( 65, 130, 195), ( 45,  45,  55), ( 65, 130, 195), (255, 255, 175), ( 65, 130, 195)],
        [( 65, 130, 195), ( 65, 130, 195), ( 65, 130, 195), ( 45,  45,  55), ( 65, 130, 195), ( 65, 130, 195), ( 65, 130, 195)],
        [( 45,  45,  55), ( 45,  45,  55), ( 45,  45,  55), ( 45,  45,  55), ( 45,  45,  55), ( 45,  45,  55), ( 45,  45,  55)],
        [( 75, 150, 210), ( 75, 150, 210), ( 45,  45,  55), ( 60, 140,  60), ( 45,  45,  55), ( 85, 140, 200), ( 85, 140, 200)],
        [( 75, 150, 210), (255, 245, 130), ( 45,  45,  55), ( 60, 140,  60), ( 45,  45,  55), ( 85, 140, 200), (255, 245, 130)],
        [( 45,  45,  55), ( 45,  45,  55), ( 45,  45,  55), ( 45,  45,  55), ( 45,  45,  55), ( 45,  45,  55), ( 45,  45,  55)],
        [( 85, 140, 200), ( 85, 140, 200), ( 85, 140, 200), ( 45,  45,  55), ( 85, 140, 200), ( 85, 140, 200), ( 85, 140, 200)],
    ],
    # lv5 Future — 8×8 crystal megacity: glowing energy core
    [
        [_N,              ( 55, 185, 255), ( 55, 185, 255), ( 55, 185, 255), ( 55, 185, 255), ( 55, 185, 255), ( 55, 185, 255), _N             ],
        [( 55, 185, 255), (110, 215, 255), ( 30, 200, 180), (110, 215, 255), (110, 215, 255), ( 30, 200, 180), (110, 215, 255), ( 55, 185, 255)],
        [( 55, 185, 255), ( 30, 200, 180), (180, 240, 255), (180, 240, 255), (180, 240, 255), (180, 240, 255), ( 30, 200, 180), ( 55, 185, 255)],
        [( 55, 185, 255), (110, 215, 255), (180, 240, 255), (255, 255, 255), (255, 255, 255), (180, 240, 255), (110, 215, 255), ( 55, 185, 255)],
        [( 55, 185, 255), (110, 215, 255), (180, 240, 255), (255, 255, 255), (255, 255, 255), (180, 240, 255), (110, 215, 255), ( 55, 185, 255)],
        [( 55, 185, 255), ( 30, 200, 180), (180, 240, 255), (180, 240, 255), (180, 240, 255), (180, 240, 255), ( 30, 200, 180), ( 55, 185, 255)],
        [_N,              ( 55, 185, 255), ( 35,  35,  55), ( 35,  35,  55), ( 35,  35,  55), ( 35,  35,  55), ( 55, 185, 255), _N             ],
        [_N,              _N,              ( 35,  35,  55), ( 35,  35,  55), ( 35,  35,  55), ( 35,  35,  55), _N,              _N             ],
    ],
]

_ZOOM_LEVELS = [4, 8, 12, 16, 24, 32]


class Renderer:
    def __init__(self):
        self._zoom_idx = 2          # default tile=12
        self._font_label = pygame.font.SysFont(None, 32)
        self._font_tick  = pygame.font.SysFont(None, 24)
        self._font_mini  = pygame.font.SysFont(None, 18)
        self._world_cache: dict = {}
        self._mini_cache:  dict = {}
        self._civ_overlay   = pygame.Surface((VIEW_PX_W, VIEW_PX_H), pygame.SRCALPHA)
        self._trade_overlay = pygame.Surface((VIEW_PX_W, VIEW_PX_H), pygame.SRCALPHA)

    # ── zoom ────────────────────────────────────────────────────────────────
    @property
    def tile(self) -> int:
        return _ZOOM_LEVELS[self._zoom_idx]

    @property
    def view_w(self) -> int:
        return VIEW_PX_W // self.tile

    @property
    def view_h(self) -> int:
        return VIEW_PX_H // self.tile

    def zoom(self, direction: int):
        """direction > 0 = zoom in (larger tiles), < 0 = zoom out."""
        new_idx = max(0, min(len(_ZOOM_LEVELS) - 1,
                             self._zoom_idx + (1 if direction > 0 else -1)))
        if new_idx != self._zoom_idx:
            self._zoom_idx = new_idx
            self._world_cache.clear()   # stale scale

    # ── world ───────────────────────────────────────────────────────────────
    def _make_world_surf(self, grid: np.ndarray) -> pygame.Surface:
        t   = self.tile
        big = np.repeat(np.repeat(grid, t, axis=0), t, axis=1)
        rgb = _PALETTE[big].transpose(1, 0, 2).copy()
        return pygame.surfarray.make_surface(rgb)

    def draw_world(self, surface: pygame.Surface, grid: np.ndarray,
                   cam_x: int, cam_y: int):
        key = (id(grid), self.tile)
        if key not in self._world_cache:
            self._world_cache[key] = self._make_world_surf(grid)
        t   = self.tile
        src = pygame.Rect(cam_x * t, cam_y * t, VIEW_PX_W, VIEW_PX_H)
        surface.blit(self._world_cache[key], (0, 0), src)

    # ── civilizations ───────────────────────────────────────────────────────
    def draw_civilizations(self, surface: pygame.Surface, simulation,
                           cam_x: int, cam_y: int):
        t  = self.tile
        vw = self.view_w
        vh = self.view_h
        self._civ_overlay.fill((0, 0, 0, 0))
        for civ in simulation.civs:
            if civ.dead:
                continue
            r, g, b = civ.color
            terr = civ.territory
            for x, y in terr:
                if not (cam_x <= x < cam_x + vw and cam_y <= y < cam_y + vh):
                    continue
                tx, ty = (x - cam_x) * t, (y - cam_y) * t
                pygame.draw.rect(self._civ_overlay, (r, g, b, 160), (tx, ty, t, t))
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if (x + dx, y + dy) not in terr:
                        if   dx == -1:
                            pygame.draw.line(self._civ_overlay, (r, g, b, 255),
                                (tx, ty), (tx, ty + t - 1))
                        elif dx ==  1:
                            pygame.draw.line(self._civ_overlay, (r, g, b, 255),
                                (tx + t - 1, ty), (tx + t - 1, ty + t - 1))
                        elif dy == -1:
                            pygame.draw.line(self._civ_overlay, (r, g, b, 255),
                                (tx, ty), (tx + t - 1, ty))
                        else:
                            pygame.draw.line(self._civ_overlay, (r, g, b, 255),
                                (tx, ty + t - 1), (tx + t - 1, ty + t - 1))
        surface.blit(self._civ_overlay, (0, 0))

    # ── cities (multi-tile pixel art) ───────────────────────────────────────
    def draw_cities(self, surface: pygame.Surface, simulation,
                    cam_x: int, cam_y: int):
        t  = self.tile
        vw = self.view_w
        vh = self.view_h
        for civ in simulation.civs:
            if civ.dead:
                continue
            bp   = CITY_BLUEPRINTS[civ.tech_level]
            rows = len(bp)
            cols = len(bp[0])
            hr   = rows // 2
            hc   = cols // 2
            hx, hy = civ.home
            for row in range(rows):
                for col in range(cols):
                    color = bp[row][col]
                    if color is None:
                        continue
                    wx = hx - hc + col
                    wy = hy - hr + row
                    if not (cam_x <= wx < cam_x + vw and cam_y <= wy < cam_y + vh):
                        continue
                    px = (wx - cam_x) * t
                    py = (wy - cam_y) * t
                    pygame.draw.rect(surface, color, (px, py, t, t))

    # ── minimap ─────────────────────────────────────────────────────────────
    def _make_mini_terrain(self, grid: np.ndarray) -> pygame.Surface:
        rgb = _PALETTE[grid].transpose(1, 0, 2).copy()
        return pygame.surfarray.make_surface(rgb)

    def draw_minimap(self, surface: pygame.Surface, grid: np.ndarray,
                     simulation, cam_x: int, cam_y: int, mx: int, my: int):
        key = id(grid)
        if key not in self._mini_cache:
            self._mini_cache[key] = self._make_mini_terrain(grid)

        mini = self._mini_cache[key].copy()
        pix  = pygame.surfarray.pixels3d(mini)
        for civ in simulation.civs:
            if civ.dead or not civ.territory:
                continue
            coords = np.array(list(civ.territory), dtype=np.int32)
            pix[coords[:, 0], coords[:, 1]] = civ.color
        for civ in simulation.civs:
            if civ.dead:
                continue
            hx, hy = civ.home
            x0, x1 = max(0, hx - 1), min(MAP_W, hx + 2)
            y0, y1 = max(0, hy - 1), min(MAP_H, hy + 2)
            pix[x0:x1, y0:y1] = (255, 255, 255)
        del pix

        scaled = pygame.transform.scale(mini, (MINI_SIZE, MINI_SIZE))
        surface.blit(scaled, (mx, my))

        vw = self.view_w
        vh = self.view_h
        sx, sy = MINI_SIZE / MAP_W, MINI_SIZE / MAP_H
        pygame.draw.rect(surface, (255, 255, 255), (
            mx + int(cam_x * sx),
            my + int(cam_y * sy),
            max(2, int(vw * sx)),
            max(2, int(vh * sy)),
        ), 1)

        lbl = self._font_mini.render("Minimap", True, (160, 160, 180))
        surface.blit(lbl, (mx, my - 18))

    # ── trade lines ─────────────────────────────────────────────────────────
    def draw_trade_lines(self, surface: pygame.Surface, simulation,
                         cam_x: int, cam_y: int):
        if not simulation.border_pairs:
            return
        t    = self.tile
        half = t // 2
        self._trade_overlay.fill((0, 0, 0, 0))
        for pair in simulation.border_pairs:
            ids = sorted(pair)
            if len(ids) != 2:
                continue
            ca, cb = simulation.civs[ids[0]], simulation.civs[ids[1]]
            if ca.dead or cb.dead:
                continue
            ax = (ca.home[0] - cam_x) * t + half
            ay = (ca.home[1] - cam_y) * t + half
            bx = (cb.home[0] - cam_x) * t + half
            by = (cb.home[1] - cam_y) * t + half
            pygame.draw.line(self._trade_overlay, (255, 255, 255, 80),
                             (ax, ay), (bx, by), 1)
        surface.blit(self._trade_overlay, (0, 0))

    # ── HUD ─────────────────────────────────────────────────────────────────
    def draw_label(self, surface: pygame.Surface, name: str):
        txt = self._font_label.render(name, True, (255, 255, 255))
        bg  = pygame.Surface((txt.get_width() + 12, txt.get_height() + 6))
        bg.fill(_LABEL_BG.get(name, (30, 30, 50)))
        bg.blit(txt, (6, 3))
        surface.blit(bg, (8, 8))

    def draw_hud(self, surface: pygame.Surface, tick: int, fps: float,
                 paused: bool, speed: int):
        info = f"Tick {tick}  |  {fps:.0f} fps  |  x{speed}  |  tile:{self.tile}px"
        if paused:
            info = "[ PAUSED ]  " + info
        txt = self._font_tick.render(info, True, (255, 255, 255))
        bg  = pygame.Surface((txt.get_width() + 8, txt.get_height() + 4))
        bg.fill((0, 0, 0))
        bg.blit(txt, (4, 2))
        surface.blit(bg, (VIEW_PX_W // 2 - bg.get_width() // 2, 8))
