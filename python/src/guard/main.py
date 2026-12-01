"""Interactive pygame scene. Move with WASD; M switches FSM / BT; R resets."""

import argparse
import math
import sys
from pathlib import Path

import pygame

from guard.perception import in_vision_cone
from guard.simulation import OBSTACLES, WAYPOINTS, WORLD_SIZE, GuardSimulation

WIDTH, HEIGHT = 960, 720
WORLD_X, WORLD_Y, SCALE = 20, 74, 30
WORLD_PIXELS = int(WORLD_SIZE * SCALE)
PANEL_X = 646
BG = (20, 27, 34)
FIELD = (219, 226, 207)
GRID = (202, 211, 191)
GREEN = (49, 126, 76)
BLUE = (57, 132, 207)
RED = (192, 66, 58)
GOLD = (237, 184, 63)
TEXT = (232, 238, 242)
MUTED = (164, 178, 188)


def to_screen(position):
    return (round(WORLD_X + position[0] * SCALE), round(WORLD_Y + position[1] * SCALE))


def draw_text(screen, font, text, pos, color=TEXT):
    screen.blit(font.render(text, True, color), pos)


def draw_world(screen, simulation, font, small_font, fps):
    world_rect = pygame.Rect(WORLD_X, WORLD_Y, WORLD_PIXELS, WORLD_PIXELS)
    pygame.draw.rect(screen, FIELD, world_rect, border_radius=4)
    for meter in range(0, 21, 2):
        x = WORLD_X + meter * SCALE
        y = WORLD_Y + meter * SCALE
        pygame.draw.line(screen, GRID, (x, WORLD_Y), (x, WORLD_Y + WORLD_PIXELS), 1)
        pygame.draw.line(screen, GRID, (WORLD_X, y), (WORLD_X + WORLD_PIXELS, y), 1)
        draw_text(screen, small_font, str(meter), (x - 4, WORLD_Y + WORLD_PIXELS + 3), MUTED)
    pygame.draw.rect(screen, (119, 133, 107), world_rect, 2, border_radius=4)

    for obstacle in OBSTACLES:
        x, y, width, height = obstacle
        rect = pygame.Rect(
            WORLD_X + round(x * SCALE),
            WORLD_Y + round(y * SCALE),
            round(width * SCALE),
            round(height * SCALE),
        )
        pygame.draw.rect(screen, (104, 112, 111), rect, border_radius=5)
        pygame.draw.rect(screen, (75, 83, 83), rect, 2, border_radius=5)

    for index, waypoint in enumerate(WAYPOINTS):
        center = to_screen(waypoint)
        pygame.draw.circle(screen, GOLD, center, 7)
        pygame.draw.circle(screen, (92, 80, 44), center, 7, 1)
        draw_text(screen, small_font, str(index + 1), (center[0] + 7, center[1] - 14), (94, 77, 36))

    guard = to_screen(simulation.guard)
    player = to_screen(simulation.player)
    half_angle = math.radians(30)
    cone_points = [guard]
    for step in range(21):
        angle = -half_angle + 2 * half_angle * step / 20
        dx = simulation.guard_dir[0] * math.cos(angle) - simulation.guard_dir[1] * math.sin(angle)
        dy = simulation.guard_dir[0] * math.sin(angle) + simulation.guard_dir[1] * math.cos(angle)
        cone_points.append(to_screen((simulation.guard[0] + dx * 10, simulation.guard[1] + dy * 10)))
    cone_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    pygame.draw.polygon(cone_surface, (66, 147, 166, 45), cone_points)
    screen.blit(cone_surface, (0, 0))

    if in_vision_cone(simulation.guard, simulation.guard_dir, simulation.player):
        pygame.draw.line(screen, (54, 142, 162), guard, player, 2)
    pygame.draw.circle(screen, (224, 132, 83), guard, round(1.5 * SCALE), 1)
    pygame.draw.circle(screen, GREEN, guard, 13)
    pygame.draw.circle(screen, (27, 76, 46), guard, 13, 2)
    facing = (guard[0] + round(simulation.guard_dir[0] * 18), guard[1] + round(simulation.guard_dir[1] * 18))
    pygame.draw.line(screen, (250, 249, 229), guard, facing, 3)
    pygame.draw.circle(screen, BLUE, player, 11)
    pygame.draw.circle(screen, (25, 70, 120), player, 11, 2)
    pygame.draw.circle(screen, (255, 255, 255), player, 3)
    draw_text(screen, small_font, simulation.state.name, (guard[0] - 28, guard[1] - 29), (28, 53, 39))

    pygame.draw.rect(screen, (28, 37, 46), (PANEL_X, WORLD_Y, 294, WORLD_PIXELS), border_radius=8)
    draw_text(screen, font, "СТРАЖНИК", (PANEL_X + 18, WORLD_Y + 16))
    draw_text(screen, small_font, f"Режим: {simulation.mode}", (PANEL_X + 18, WORLD_Y + 56), GOLD)
    draw_text(screen, small_font, f"Состояние: {simulation.state.name}", (PANEL_X + 18, WORLD_Y + 82))
    draw_text(screen, small_font, f"FPS: {fps:5.1f}", (PANEL_X + 18, WORLD_Y + 108))
    draw_text(screen, small_font, "В поле зрения: 60° / 10 м", (PANEL_X + 18, WORLD_Y + 145), MUTED)
    draw_text(screen, small_font, "Тревога: 1 с   Атака: 1,5 м", (PANEL_X + 18, WORLD_Y + 169), MUTED)
    draw_text(screen, small_font, "Потеря: 3 с   Поиск: 10 с", (PANEL_X + 18, WORLD_Y + 193), MUTED)
    pygame.draw.line(screen, (66, 81, 91), (PANEL_X + 16, WORLD_Y + 229), (PANEL_X + 276, WORLD_Y + 229), 1)
    draw_text(screen, small_font, "УПРАВЛЕНИЕ", (PANEL_X + 18, WORLD_Y + 246), GOLD)
    for i, line in enumerate(
        ("WASD / стрелки — двигаться", "M — переключить FSM / BT", "R — начать заново", "Esc — выйти")
    ):
        draw_text(screen, small_font, line, (PANEL_X + 18, WORLD_Y + 273 + 25 * i), MUTED)
    pygame.draw.line(screen, (66, 81, 91), (PANEL_X + 16, WORLD_Y + 385), (PANEL_X + 276, WORLD_Y + 385), 1)
    draw_text(screen, small_font, "ПОСЛЕДНИЕ ПЕРЕХОДЫ", (PANEL_X + 18, WORLD_Y + 402), GOLD)
    for i, message in enumerate(simulation.messages[-5:]):
        words = message.split()
        lines, current = [], ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if small_font.size(candidate)[0] > 254:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        for j, line in enumerate(lines):
            draw_text(screen, small_font, line, (PANEL_X + 18, WORLD_Y + 430 + i * 35 + j * 15), MUTED)


def render_frame(screen, simulation, font, small_font, fps):
    screen.fill(BG)
    draw_text(screen, font, "ЛАБОРАТОРНАЯ №1 · ПОВЕДЕНИЕ NPC", (20, 24))
    draw_text(screen, small_font, "Патруль → тревога → погоня → атака / поиск", (20, 48), MUTED)
    draw_world(screen, simulation, font, small_font, fps)


def main() -> None:
    parser = argparse.ArgumentParser(description="ЛР №1: стражник на FSM и дереве поведения")
    parser.add_argument("--record", metavar="MP4", help="безоконно записать демо в MP4 (нужен ffmpeg на PATH)")
    parser.add_argument("--seconds", type=float, default=45.0, help="секунд на каждый режим при записи")
    parser.add_argument("--fps", type=int, default=30, help="кадров в секунду при записи")
    parser.add_argument("--shots", metavar="DIR", help="папка для кадров-иллюстраций (первый кадр каждого состояния)")
    args = parser.parse_args()

    if args.record:
        from guard.recorder import record_and_encode

        pygame.init()
        font = pygame.font.SysFont("segoeui", 20, bold=True)
        small_font = pygame.font.SysFont("segoeui", 14)
        visited = record_and_encode(
            Path(args.record),
            seconds_per_mode=args.seconds,
            fps=args.fps,
            shots_dir=Path(args.shots) if args.shots else None,
            render=lambda screen, simulation, fps: render_frame(screen, simulation, font, small_font, fps),
        )
        for mode, states in visited.items():
            print(f"{mode}: {' -> '.join(states)}")
        print(f"Видео: {args.record}")
        return

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("ЛР №1 — FSM и Behavior Tree")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("segoeui", 20, bold=True)
    small_font = pygame.font.SysFont("segoeui", 14)
    simulation = GuardSimulation()
    running = True

    while running:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                simulation.set_mode("BT" if simulation.mode == "FSM" else "FSM")
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                mode = simulation.mode
                simulation.reset()
                simulation.set_mode(mode)

        keys = pygame.key.get_pressed()
        movement = (
            float(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - float(keys[pygame.K_a] or keys[pygame.K_LEFT]),
            float(keys[pygame.K_s] or keys[pygame.K_DOWN]) - float(keys[pygame.K_w] or keys[pygame.K_UP]),
        )
        simulation.update(dt, movement)
        render_frame(screen, simulation, font, small_font, clock.get_fps())
        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
