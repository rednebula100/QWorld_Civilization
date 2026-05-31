"""Right panel: real-time civilization stats with food/production/science."""
import pygame
from simulation import TECH_NAMES, FOOD_TO_CAP

PANEL_X = 1100
PANEL_W = 300
PANEL_H = 800
BG      = (15, 15, 25)
BORDER  = (60, 60, 80)
WHITE   = (220, 220, 220)
DIM     = (140, 140, 160)
FAMINE  = (220, 60, 40)
FOOD_C  = (120, 210, 80)
PROD_C  = (210, 160, 60)
SCI_C   = (100, 180, 240)


def _fmt(n: float) -> str:
    if n >= 10_000: return f"{n/1000:.0f}K"
    if n >= 1_000:  return f"{n/1000:.1f}K"
    return str(int(n))


class UIPanel:
    def __init__(self):
        self._font  = pygame.font.Font(None, 16)
        self._small = pygame.font.Font(None, 14)

    def draw(self, surface: pygame.Surface, q_sim, c_sim):
        pygame.draw.rect(surface, BG, (PANEL_X, 0, PANEL_W, PANEL_H))
        pygame.draw.line(surface, BORDER, (PANEL_X, 0), (PANEL_X, PANEL_H), 1)

        y = 8
        y = self._section(surface, q_sim, "[ Quantum ]", y)
        y += 8
        self._section(surface, c_sim, "[ Classical ]", y)

    def _section(self, surface: pygame.Surface, sim, title: str, y: int) -> int:
        hdr = self._font.render(title, True, WHITE)
        surface.blit(hdr, (PANEL_X + 6, y))
        y += 18

        bar_max = PANEL_W - 12

        for civ in sorted(sim.civs, key=lambda c: (c.dead, -len(c.territory))):
            if civ.dead:
                pygame.draw.rect(surface, (50, 50, 55), (PANEL_X + 6, y + 1, 10, 10))
                fallen = self._font.render(f"x {civ.name} [Fallen]", True, (70, 70, 80))
                surface.blit(fallen, (PANEL_X + 20, y))
                y += 26
                continue

            # ── row 1: color swatch + name + tech + famine indicator ──────
            pygame.draw.rect(surface, civ.color, (PANEL_X + 6, y + 1, 10, 10))
            name_color = (255, 255, 60) if civ.level_up_flash > 0 else WHITE
            label = f"{civ.name} [{TECH_NAMES[civ.tech_level]}]"
            surface.blit(self._font.render(label, True, name_color), (PANEL_X + 20, y))
            if civ.famine:
                fam_txt = self._font.render("FAMINE", True, FAMINE)
                surface.blit(fam_txt, (PANEL_X + PANEL_W - fam_txt.get_width() - 4, y))
            y += 13

            # ── row 2: population vs carrying capacity + tile count ────────
            cap = civ.food * FOOD_TO_CAP
            pop_str = f"  pop:{_fmt(civ.population)}/{_fmt(cap)}  t:{len(civ.territory)}"
            surface.blit(self._font.render(pop_str, True, DIM), (PANEL_X + 6, y))
            y += 12

            # ── row 3: food / production / science ────────────────────────
            x = PANEL_X + 8
            for label, val, color in (
                ("F", civ.food,       FOOD_C),
                ("P", civ.production, PROD_C),
                ("S", civ.science,    SCI_C),
            ):
                txt = self._small.render(f"{label}:{_fmt(val)}", True, color)
                surface.blit(txt, (x, y))
                x += txt.get_width() + 8
            y += 12

            # ── row 4: territory bar ──────────────────────────────────────
            bar_w = int(len(civ.territory) / sim.total_tiles * bar_max)
            pygame.draw.rect(surface, (35, 35, 52), (PANEL_X + 6, y, bar_max, 4))
            pygame.draw.rect(surface, civ.color,    (PANEL_X + 6, y, max(1, bar_w), 4))
            y += 10

        return y
