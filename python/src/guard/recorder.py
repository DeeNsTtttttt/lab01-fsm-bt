"""Безоконная запись демо: автопилот игрока, PNG-кадры, сборка MP4 через ffmpeg.

Демо в окне требует клавиатуры, а для отчёта нужна воспроизводимая запись, в которой
стражник проходит все состояния одинаково в режимах FSM и BT. Здесь игрок управляется
политикой `autopilot_movement`, а не человеком: она подходит к патрульному маршруту,
подпускает стражника близко и убегает за ближайший блок, разрывая линию взгляда.
"""

from __future__ import annotations

import math
import os
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from pathlib import Path

import pygame

from guard.fsm import State
from guard.navigation import circle_hits_rect
from guard.simulation import OBSTACLES, WORLD_SIZE, GuardSimulation

# Точка, в которой автопилот поджидает стражника: у линии патруля, но не на самой линии.
ENGAGE_POINT = (10.0, 1.2)
# Ниже этого расстояния автопилот убегает: стражник должен успеть зафиксировать атаку (1,5 м).
FLEE_AT = 1.1


def _unit(from_pos: tuple[float, float], to_pos: tuple[float, float]) -> tuple[float, float]:
    dx, dy = to_pos[0] - from_pos[0], to_pos[1] - from_pos[1]
    length = math.hypot(dx, dy)
    return (0.0, 0.0) if length < 1e-9 else (dx / length, dy / length)


def _rotate(vector: tuple[float, float], angle: float) -> tuple[float, float]:
    cos, sin = math.cos(angle), math.sin(angle)
    return (vector[0] * cos - vector[1] * sin, vector[0] * sin + vector[1] * cos)


def _standable(position: tuple[float, float], radius: float) -> bool:
    return (
        radius <= position[0] <= WORLD_SIZE - radius
        and radius <= position[1] <= WORLD_SIZE - radius
        and not any(circle_hits_rect(position, radius, obstacle) for obstacle in OBSTACLES)
    )


def _escape_direction(simulation: GuardSimulation) -> tuple[float, float]:
    """Убегать от стражника, при необходимости скользя вдоль блока.

    Прямой «цель за укрытием» тут не выходит: игрок упирается в ближайший блок, за которым
    стена, и стражник вечно держит его в радиусе атаки. Поэтому direction берётся от
    стражника, а если впереди блок — направление ротируется вбок до первой свободной точки.
    """
    away = _unit(simulation.guard, simulation.player)
    for step in (0, 1, -1, 2, -2, 3, -3, 4, -4):
        candidate = _rotate(away, math.radians(20 * step))
        probe = (simulation.player[0] + candidate[0] * 1.4, simulation.player[1] + candidate[1] * 1.4)
        if _standable(probe, simulation.player_radius):
            return candidate
    return (0.0, 0.0)


class PlayerAutopilot:
    """Игрок без клавиатуры: подпустить стражника до атаки, затем убегать, пока тот не вернётся в патруль."""

    def __init__(self, simulation: GuardSimulation) -> None:
        self.simulation = simulation
        self.evading = False

    def movement(self) -> tuple[float, float]:
        simulation = self.simulation
        if simulation.state is State.PATROL:
            self.evading = False
        if simulation.state is State.ATTACK or math.dist(simulation.guard, simulation.player) <= FLEE_AT:
            self.evading = True

        if self.evading:
            if simulation.state in {State.CHASE, State.ATTACK, State.SEARCH}:
                return _escape_direction(simulation)
            return (0.0, 0.0)

        if math.dist(simulation.player, ENGAGE_POINT) < 0.2:
            return (0.0, 0.0)
        return _unit(simulation.player, ENGAGE_POINT)


def autopilot_movement(simulation: GuardSimulation) -> tuple[float, float]:
    """Обёртка без памяти для набросков: каждый вызов начинает поведение заново."""
    return PlayerAutopilot(simulation).movement()


def record_and_encode(
    video_path: Path,
    *,
    seconds_per_mode: float = 45.0,
    fps: int = 30,
    shots_dir: Path | None = None,
    render: Callable[[pygame.Surface, GuardSimulation, float], None] | None = None,
) -> dict[str, list[str]]:
    """Записывает по сегменту на каждый режим в один MP4; возвращает посещённые состояния."""
    if render is None:
        raise ValueError("Recorder needs a render(screen, simulation, fps) callback.")

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise RuntimeError("ffmpeg not found on PATH; frames are not recorded either way.")

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    pygame.init()
    screen = pygame.display.set_mode((960, 720))

    frames_dir = Path(tempfile.mkdtemp(prefix="lab01-frames-"))
    visited: dict[str, list[str]] = {}
    frame_index = 0
    try:
        for mode in ("FSM", "BT"):
            simulation = GuardSimulation()
            simulation.set_mode(mode)
            autopilot = PlayerAutopilot(simulation)
            visited[mode] = [simulation.state.name]
            for _ in range(round(seconds_per_mode * fps)):
                movement = autopilot.movement()
                simulation.update(1.0 / fps, movement)
                render(screen, simulation, float(fps))
                pygame.display.flip()
                if simulation.state.name not in visited[mode]:
                    visited[mode].append(simulation.state.name)
                    if shots_dir is not None:
                        shots_dir.mkdir(parents=True, exist_ok=True)
                        # Кадр сохраняем сразу после отрисовки, чтобы на подписи было видно новое состояние.
                        pygame.image.save(screen, shots_dir / f"{mode.lower()}_{simulation.state.name.lower()}.png")
                pygame.image.save(screen, frames_dir / f"frame_{frame_index:05d}.png")
                frame_index += 1
        _encode(ffmpeg, frames_dir, fps, video_path)
    finally:
        shutil.rmtree(frames_dir, ignore_errors=True)
        pygame.quit()
    return visited


def _encode(ffmpeg: str, frames_dir: Path, fps: int, video_path: Path) -> None:
    video_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            str(fps),
            "-i",
            str(frames_dir / "frame_%05d.png"),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "23",
            str(video_path),
        ],
        check=True,
    )
