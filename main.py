"""Entry point: wires together world generation, simulation, rendering, and UI."""
import sys
import pygame
from world_gen import from_quantum, from_classical
from simulation import Simulation
from renderer import (Renderer, MAP_W, MAP_H,
                      VIEW_PX_W, VIEW_PX_H, PANEL_X, MINI_SIZE)
from ui import UIPanel

W, H   = 128, 128
N_CIVS = 4
FPS    = 30
SCROLL = 5

WIN_W, WIN_H = 1400, 800
MINI_X = PANEL_X + (300 - MINI_SIZE) // 2
MINI_Y = WIN_H - MINI_SIZE - 30


def _clamp(v: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, v))


def _map_max(renderer: Renderer):
    return (max(0, MAP_W - renderer.view_w),
            max(0, MAP_H - renderer.view_h))


def _draw_winner(surface: pygame.Surface, font: pygame.font.Font, sim):
    alive  = [c for c in sim.civs if not c.dead]
    winner = max(alive if alive else sim.civs, key=lambda c: len(c.territory))
    txt    = font.render(f"{winner.name} wins!", True, winner.color)
    bg     = pygame.Surface((txt.get_width() + 20, txt.get_height() + 10),
                             pygame.SRCALPHA)
    bg.fill((0, 0, 0, 190))
    bg.blit(txt, (10, 5))
    surface.blit(bg, (VIEW_PX_W // 2 - bg.get_width() // 2,
                      VIEW_PX_H // 2 - bg.get_height() // 2))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("QWorld Civilization")
    clock  = pygame.time.Clock()

    q_world = from_quantum(W, H)
    c_world = from_classical(W, H, seed=42)
    q_sim   = Simulation(q_world, n_civs=N_CIVS)
    c_sim   = Simulation(c_world, n_civs=N_CIVS)

    renderer = Renderer()
    ui       = UIPanel()
    font_win = pygame.font.SysFont(None, 48)

    # center camera on first quantum civ's home
    if q_sim.civs:
        hx, hy = q_sim.civs[0].home
        mmx, mmy = _map_max(renderer)
        cam_x = _clamp(hx - renderer.view_w // 2, 0, mmx)
        cam_y = _clamp(hy - renderer.view_h // 2, 0, mmy)
    else:
        cam_x, cam_y = 0, 0

    active     = 'q'
    dragging   = False
    drag_start = (0, 0)
    drag_cam   = (0, 0)
    speed      = 1
    paused     = False

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_TAB:
                    active = 'c' if active == 'q' else 'q'
                elif event.key in (pygame.K_LEFT,  pygame.K_a):
                    mmx, mmy = _map_max(renderer)
                    cam_x = _clamp(cam_x - SCROLL, 0, mmx)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    mmx, mmy = _map_max(renderer)
                    cam_x = _clamp(cam_x + SCROLL, 0, mmx)
                elif event.key in (pygame.K_UP,    pygame.K_w):
                    mmx, mmy = _map_max(renderer)
                    cam_y = _clamp(cam_y - SCROLL, 0, mmy)
                elif event.key in (pygame.K_DOWN,  pygame.K_s):
                    mmx, mmy = _map_max(renderer)
                    cam_y = _clamp(cam_y + SCROLL, 0, mmy)
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key in (pygame.K_EQUALS, pygame.K_KP_PLUS):
                    speed = min(speed + 1, 10)
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    speed = max(speed - 1, 1)

            elif event.type == pygame.MOUSEWHEEL:
                # zoom keeping viewport center fixed
                cx = cam_x + renderer.view_w // 2
                cy = cam_y + renderer.view_h // 2
                renderer.zoom(event.y)
                mmx, mmy = _map_max(renderer)
                cam_x = _clamp(cx - renderer.view_w // 2, 0, mmx)
                cam_y = _clamp(cy - renderer.view_h // 2, 0, mmy)

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if (MINI_X <= event.pos[0] < MINI_X + MINI_SIZE and
                        MINI_Y <= event.pos[1] < MINI_Y + MINI_SIZE):
                    rx = event.pos[0] - MINI_X
                    ry = event.pos[1] - MINI_Y
                    mmx, mmy = _map_max(renderer)
                    cam_x = _clamp(int(rx / MINI_SIZE * MAP_W) - renderer.view_w // 2, 0, mmx)
                    cam_y = _clamp(int(ry / MINI_SIZE * MAP_H) - renderer.view_h // 2, 0, mmy)
                elif event.pos[0] < PANEL_X:
                    dragging   = True
                    drag_start = event.pos
                    drag_cam   = (cam_x, cam_y)

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = False

            elif event.type == pygame.MOUSEMOTION and dragging:
                t = renderer.tile
                dx = (drag_start[0] - event.pos[0]) // t
                dy = (drag_start[1] - event.pos[1]) // t
                mmx, mmy = _map_max(renderer)
                cam_x = _clamp(drag_cam[0] + dx, 0, mmx)
                cam_y = _clamp(drag_cam[1] + dy, 0, mmy)

        if not paused:
            for _ in range(speed):
                if not q_sim.is_over():
                    q_sim.tick()
                if not c_sim.is_over():
                    c_sim.tick()

        world = q_world if active == 'q' else c_world
        sim   = q_sim   if active == 'q' else c_sim
        name  = "Quantum" if active == 'q' else "Classical"

        screen.fill((10, 10, 26))
        renderer.draw_world(screen, world, cam_x, cam_y)
        renderer.draw_civilizations(screen, sim, cam_x, cam_y)
        renderer.draw_trade_lines(screen, sim, cam_x, cam_y)
        renderer.draw_cities(screen, sim, cam_x, cam_y)
        renderer.draw_label(screen, name)
        renderer.draw_hud(screen, max(q_sim.tick_count, c_sim.tick_count),
                          clock.get_fps(), paused, speed)

        pygame.draw.line(screen, (60, 60, 80), (PANEL_X, 0), (PANEL_X, WIN_H), 1)
        ui.draw(screen, q_sim, c_sim)

        renderer.draw_minimap(screen, world, sim, cam_x, cam_y, MINI_X, MINI_Y)

        if sim.is_over():
            _draw_winner(screen, font_win, sim)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
