from __future__ import annotations

import argparse
import math
import multiprocessing
import os
import sys
import time
from collections import deque
from pathlib import Path

import numpy as np
import pygame


WIDTH, HEIGHT = 1080, 1920
VIDEO_SCALE = 4 / 3
FPS = 30
VIDEO_FOLDER = "video"
INTRO_SECONDS = 4.0
LOOP_SECONDS = 11.0
BACKGROUND = (0, 0, 0)
SEED = 7
VIEW_WIDTH = 1.0
WORKERS = max(1, min(6, (os.cpu_count() or 2) - 2))

FRAME_WIDTH = 740.0
CAMERA_CENTER = (460.0, 415.0)

OUTLINE = (
    ((400, 684), (352, 612), (292, 545), (232, 480), (178, 408), (142, 330), (136, 250), (166, 176), (228, 122), (304, 98), (378, 108), (434, 152), (462, 220), (472, 300)),
    ((436, 676), (462, 618), (530, 554), (612, 492), (690, 424), (748, 345), (768, 262), (746, 188), (690, 142), (618, 130), (548, 152), (500, 198), (478, 250), (472, 300)),
)
OUTLINE_WIDTH, OUTLINE_LIGHT = 24, 0.95
FILL_LIGHT, FILL_TIMES = 0.20, (1.8, 3.6)

STROKES = (
    (((420, 690), (375, 680), (343, 630), (358, 588), (405, 552), (475, 525), (555, 500), (630, 462), (680, 415), (694, 365)), 26, 1.00, (0.75, 1.75)),
    (((510, 520), (570, 506), (630, 476), (674, 428), (694, 370)), 46, 1.15, (1.25, 1.85)),
    (((690, 385), (650, 375), (588, 392), (540, 432), (522, 478), (540, 508), (590, 500), (650, 460)), 9, 0.80, (1.45, 2.15)),
    (((350, 560), (370, 505), (430, 470), (520, 445), (610, 410), (700, 392), (778, 345)), 26, 0.55, (0.85, 1.90)),
    (((606, 342), (600, 368), (650, 382), (710, 362), (760, 310), (780, 260), (765, 225), (735, 220)), 40, 0.85, (1.70, 2.40)),
    (((640, 375), (700, 345), (728, 285), (715, 215), (670, 182), (620, 183), (570, 215), (550, 255), (565, 285), (585, 290)), 24, 1.00, (1.80, 2.80)),
    (((700, 350), (695, 290), (680, 230), (640, 190), (580, 185), (510, 200), (470, 235), (455, 270)), 32, 0.70, (1.85, 2.85)),
    (((745, 250), (720, 185), (670, 140), (610, 132), (550, 155), (500, 200), (478, 250), (490, 305), (520, 335)), 28, 0.50, (1.95, 3.00)),
    (((658, 262), (630, 305), (590, 328), (558, 328)), 22, 0.55, (2.40, 2.95)),
    (((352, 560), (340, 490), (310, 420), (255, 365), (195, 330), (152, 285), (160, 240), (200, 205), (250, 175)), 46, 1.10, (0.80, 1.80)),
    (((350, 600), (300, 540), (255, 480), (240, 430), (180, 390), (145, 320), (145, 265), (175, 220), (235, 185)), 22, 0.80, (0.75, 1.75)),
    (((320, 480), (270, 430), (200, 395), (155, 340), (145, 280)), 14, 1.00, (1.10, 1.65)),
    (((345, 590), (290, 545), (262, 500), (245, 440)), 26, 0.45, (0.80, 1.30)),
    (((450, 262), (435, 205), (400, 155), (350, 128), (300, 130), (265, 165), (258, 205), (280, 242), (318, 258), (348, 245), (350, 222), (333, 203), (314, 210), (318, 232), (335, 232)), 36, 1.00, (2.00, 3.15)),
    (((290, 215), (305, 185), (335, 178), (358, 190), (362, 205)), 13, 1.30, (2.75, 3.15)),
    (((180, 192), (215, 160), (280, 125), (340, 92), (400, 78), (445, 100), (466, 145), (468, 200), (455, 255), (465, 310), (478, 340)), 30, 0.62, (1.60, 2.80)),
    (((375, 98), (418, 108), (440, 145), (450, 200), (452, 250), (455, 300)), 44, 0.85, (2.10, 2.80)),
    (((240, 180), (300, 140), (370, 130), (420, 160), (445, 230)), 22, 0.60, (1.75, 2.50)),
    (((456, 250), (454, 305), (432, 345), (402, 356), (384, 332), (388, 300), (410, 283), (428, 290)), 14, 0.95, (2.60, 3.20)),
    (((380, 255), (420, 262), (455, 262)), 24, 0.35, (2.60, 3.00)),
    (((470, 562), (445, 583), (412, 575)), 11, 0.70, (1.00, 1.40)),
    (((400, 688), (436, 680), (450, 645), (438, 608), (412, 594), (392, 608), (394, 632), (412, 638), (420, 622)), 15, 1.15, (0.75, 1.55)),
    (((392, 672), (362, 620), (372, 565), (415, 520)), 32, 0.60, (0.70, 1.20)),
    (OUTLINE[0], OUTLINE_WIDTH, OUTLINE_LIGHT, (0.70, 2.60)),
    (OUTLINE[1], OUTLINE_WIDTH, OUTLINE_LIGHT, (0.70, 2.60)),
)
RIBBON_LIGHT, RIBBON_WIDTH, HAIR_LIGHT = 1.10, 1.28, 1.0
HAIRS, HAIR_SPREAD = 8, 1.20
TWIST, TWIST_SLIM = 0.95, 0.42
WAVER, OPEN_SECONDS = 3.2, 0.9
FLOW_WAVES, FLOW_TURNS, FLOW_SHARE = 1.4, 3, 0.75
HEAD_LIGHT, HEAD_LENGTH = 3.2, 0.10
PULSE_TIMES, PULSE_LIGHT = ((5.6, 7.8), (11.0, 13.2)), 1.1

FIBERS, FIBER_SPREAD, FIBER_LIGHT = 54, 120, 0.50
FIBER_ROOT, FIBER_TIMES = (420.0, 1080.0), ((0.0, 0.35), (0.55, 0.85))

SHARDS, SHARD_SIZE, SHARD_LIGHT = 38, (5.0, 11.0), 1.0
SPARKLES, SPARKLE_LIGHT, SPARKLE_SIZE = 64, 2.2, (9.0, 25.0)
SPARKLE_WIDTH = 1.15
SPARKLE_TIMES = (2.9, 3.7)

SMOKE_TIMES = (0.3, 1.4, 1.2)
SMOKE_LIGHT, SMOKE_LINES, SMOKE_SHARPNESS = 1.05, (3, 7), 5
SMOKE_VEIL, SMOKE_EDGE, SMOKE_WISP, SMOKE_HAZE = 0.48, 0.34, 0.50, 0.06
SMOKE_COVER, SMOKE_REACH = (0.18, 0.62), 0.115
HALO_LIGHT = 0.55

LIGHT_STEPS = (0.0, 0.20, 0.55, 1.05, 1.80, 3.00)
LIGHT_COLORS = ((0, 0, 0), (104, 10, 52), (214, 28, 116), (250, 92, 172), (255, 178, 222), (255, 240, 250))
SMOKE_ROSE, SMOKE_WINE, SMOKE_CREST = (206, 74, 136), (150, 34, 70), (255, 176, 214)
HALO_COLOR, SPARKLE_COLOR = (150, 22, 70), (255, 240, 250)

CHAR_SIZE = 6.75
LINE_HEIGHT = 0.90
BOLD = True
CELL_SAMPLES = (3, 5)
CELL_FILL = 0.50
BRIGHTNESS = 1.20
SHARPNESS = 0.70
GLOW_TINT = 0.22
EDGE_CONTRAST, EDGE_SHARE = 0.09, 0.32
EDGE_FILL = 0.35
EDGE_LIGHT = 1.10
DARKEST_LETTER = 0.030
FONT_NAMES = "consolas,jetbrainsmono,couriernew,dejavusansmono,menlo,monospace"
HUD_SIZE, HUD_MARGIN = 26, 56
USERNAME = "diamondart.dev"
HUD_COLOR = (225, 225, 230)
HUD_DIM = (140, 104, 122)

GLOW_BREATH = 0.30
BLOOM_SCALE = 4
BLOOM_RADII = (2, 7, 20)
BLOOM_GAINS = (0.22, 0.20, 0.20)
BLOOM_THRESHOLD = 0.34
BLOOM_CEILING = 1.1
BLOOM_TINT = (0.92, 0.50, 1.0)

NONE_M, SMOKE_M, FIBER_M, RIBBON_M, SPARK_M = range(5)
WORDS = {
    SMOKE_M: "smoke",
    FIBER_M: "light",
    RIBBON_M: "love",
    SPARK_M: "*+\u00b7",
}
EDGE_CHARS = "/\\|_-=()[]<>^v~'`\",.:;+*LJTYV7rjilcoxzbdpq"
LUMA = np.array([0.30, 0.59, 0.11], np.float32)
TAU = 2 * math.pi


def tone(color) -> np.ndarray:
    return np.array(color, np.float32) / 255.0


def smoothstep(low, high, value):
    t = np.clip((value - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(first, second, amount) -> np.ndarray:
    amount = np.asarray(amount, np.float32)
    return first + (second - first) * amount[..., None]


def spline(points, t: np.ndarray) -> np.ndarray:
    points = np.asarray(points, np.float32)
    padded = np.concatenate([2 * points[:1] - points[1:2], points, 2 * points[-1:] - points[-2:-1]])
    place = np.clip(t, 0.0, 1.0) * (len(points) - 1)
    index = np.minimum(place.astype(np.int64), len(points) - 2)
    f = (place - index).astype(np.float32)[..., None]
    a, b, c, d = (padded[index + k] for k in range(4))
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def even_path(points, step: float) -> np.ndarray:
    fine = spline(points, np.linspace(0, 1, 600))
    for _ in range(12):
        fine[1:-1] = 0.25 * fine[:-2] + 0.5 * fine[1:-1] + 0.25 * fine[2:]
    length = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(fine, axis=0).T))])
    place = np.linspace(0, length[-1], max(8, math.ceil(length[-1] / step)))
    return np.stack([np.interp(place, length, fine[:, 0]), np.interp(place, length, fine[:, 1])], -1).astype(np.float32)


def normals(path: np.ndarray) -> np.ndarray:
    along = np.gradient(path, axis=0)
    along = along / np.maximum(np.linalg.norm(along, axis=1, keepdims=True), 1e-6)
    return np.stack([-along[:, 1], along[:, 0]], -1)


def value_noise(x, y, seed: int) -> np.ndarray:
    table = np.random.default_rng(seed).random((64, 64)).astype(np.float32)
    column, row = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - column, y - row
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    corner = lambda i, j: table[(row + j) % 64, (column + i) % 64]
    return (corner(0, 0) * (1 - fx) + corner(1, 0) * fx) * (1 - fy) + (corner(0, 1) * (1 - fx) + corner(1, 1) * fx) * fy


def fbm(x, y, octaves: int, seed: int) -> np.ndarray:
    total = sum(value_noise(x * 2 ** i, y * 2 ** i, seed + i) * 0.5 ** i for i in range(octaves))
    return total / sum(0.5 ** i for i in range(octaves))


def box_blur(image: np.ndarray, radius: int, axis: int) -> np.ndarray:
    pad = [(0, 0)] * image.ndim
    pad[axis] = (radius + 1, radius)
    total = np.cumsum(np.pad(image, pad), axis=axis, dtype=np.float32)
    size, width = image.shape[axis], 2 * radius + 1
    high = np.take(total, np.arange(width, width + size), axis=axis)
    return ((high - np.take(total, np.arange(size), axis=axis)) / width).astype(np.float32)


def soft_blur(image: np.ndarray, radius: int) -> np.ndarray:
    for _ in range(3):
        image = box_blur(box_blur(image, radius, 0), radius, 1)
    return image


class Ribbons:
    def __init__(self, k: float):
        self.k, self.parts = k, []
        rng = np.random.default_rng(SEED)
        for points, width, light, times in STROKES:
            self._stroke(rng, points, width, light, times)
        (self.place, self.side, self.offset, self.weight, self.share, self.drawn, self.phase, self.twist, self.waver) = (
            np.concatenate(part).astype(np.float32) for part in zip(*self.parts))
        self.parts = []

    def _stroke(self, rng, points, width: float, light: float, times) -> None:
        step, width = 0.62 / self.k, width * RIBBON_WIDTH
        path = even_path(points, step)
        side, count = normals(path), len(path)
        u = np.linspace(0, 1, count, dtype=np.float32)
        profile = np.clip(np.sin(math.pi * u), 0, 1) ** 0.62
        twist, phase, lean = rng.uniform(0, TAU), rng.uniform(0, TAU), rng.choice((-1, 1))
        seed, grain = int(rng.integers(1000)), rng.uniform(0, 50)
        columns = max(3, math.ceil(width * self.k / 0.62))
        v = np.linspace(-1, 1, columns, dtype=np.float32)
        across, along = np.meshgrid(v, u)
        length = count * step
        streak = value_noise(across * width * 0.16 + grain, along * length / 90 + grain, seed)
        fine = value_noise(across * width * 0.50 + grain, along * length / 160, seed + 1)
        edge = np.exp(-((across * lean - 0.90) / 0.10) ** 2) + 0.45 * np.exp(-((across * lean + 0.93) / 0.08) ** 2)
        paint = 0.22 + 0.95 * streak ** 2 + 0.55 * smoothstep(0.55, 0.9, fine) + 1.10 * edge
        paint = paint * (0.30 + 0.70 * smoothstep(-1.1, 0.9, across * lean)) * smoothstep(0, 0.06, along) * smoothstep(1, 0.92, along)
        area = (step * self.k) * (width * self.k / columns)
        self._add(path, side, across * 0.5 * width * profile[:, None], RIBBON_LIGHT * light * paint * area, along, times, phase, twist + TWIST * TAU * along, 0.0)
        for number in range(HAIRS):
            spot = rng.uniform(-HAIR_SPREAD, HAIR_SPREAD)
            wander = 0.32 * np.sin(TAU * rng.uniform(0.4, 1.3) * u + rng.uniform(0, TAU))
            begin, end = np.sort(rng.uniform(-0.15, 1.15, 2))
            begin, end = min(begin, 0.45), max(end, 0.60)
            fade = smoothstep(begin, begin + 0.15, u) * smoothstep(end, end - 0.15, u)
            hair = (0.5 * width + 5) * (spot + wander) * (0.25 + 0.75 * profile)
            strength = HAIR_LIGHT * light * rng.uniform(0.25, 1.0) ** 1.5 * fade * step * self.k
            self._add(path, side, hair[:, None], strength[:, None], u[:, None], times, phase + spot, twist + TWIST * TAU * u[:, None], rng.uniform(0.4, 1.0))

    def _add(self, path, side, offset, weight, share, times, phase, twist, waver) -> None:
        shape = np.broadcast_shapes(offset.shape, weight.shape)
        spread = lambda value: np.broadcast_to(value, shape).ravel()
        drawn = times[0] + (times[1] - times[0]) * share
        self.parts.append((np.repeat(path, shape[1], 0), np.repeat(side, shape[1], 0), spread(offset), spread(weight), spread(share),
                           spread(drawn), spread(phase), spread(twist), spread(waver)))

    def light(self, seconds: float, turn: float) -> tuple[np.ndarray, np.ndarray]:
        age = seconds - self.drawn
        pick = slice(None) if seconds >= INTRO_SECONDS else np.flatnonzero(age > 0)
        age, share, phase = age[pick], self.share[pick], self.phase[pick]
        swing = TAU * turn
        slim = TWIST_SLIM + (1 - TWIST_SLIM) * np.abs(np.cos(0.5 * self.twist[pick] + 0.55 * np.sin(swing + phase)))
        opened = 0.10 + 0.90 * smoothstep(0, OPEN_SECONDS, age) if seconds < INTRO_SECONDS else 1.0
        waver = WAVER * (0.35 + self.waver[pick]) * np.sin(TAU * 1.1 * share + phase - swing)
        place = self.place[pick] + self.side[pick] * (self.offset[pick] * slim * opened + waver)[:, None]
        flow = (0.5 + 0.5 * np.cos(TAU * (FLOW_WAVES * share - FLOW_TURNS * turn) + phase)) ** 3
        light = 1 - FLOW_SHARE * 0.5 + FLOW_SHARE * 1.3 * flow
        if seconds < INTRO_SECONDS:
            light = light * (0.55 + 0.45 * opened) + HEAD_LIGHT * np.exp(-age / HEAD_LENGTH)
        for begin, end in PULSE_TIMES:
            if begin - 0.5 < seconds < end + 0.5:
                front = 0.4 + 3.1 * (seconds - begin) / (end - begin)
                light = light + PULSE_LIGHT * np.exp(-((self.drawn[pick] - front) / 0.16) ** 2)
        return place, self.weight[pick] * light


class Fibers:
    def __init__(self, k: float):
        rng, parts = np.random.default_rng((SEED, 2)), []
        ends = np.concatenate([even_path(STROKES[i][0], 9.0)[:14] for i in (0, 9, 10, 22)])
        ends = ends[rng.integers(0, len(ends), FIBERS)]
        ends = ends[np.argsort(ends[:, 0])]
        for number, end in enumerate(ends):
            lean = 2 * (number + 0.5) / FIBERS - 1
            root = np.array(FIBER_ROOT) + (FIBER_SPREAD * lean, rng.uniform(0, 40))
            waist = ends.mean(0) + (30 * lean, 0)
            path = even_path((root, root + 0.36 * (waist - root) + (30 * lean + rng.normal(0, 7), 0), root + 0.70 * (waist - root) + (rng.normal(0, 6), 0), end + 0.12 * (root - end) * (0.3, 1), end), 0.7 / k)
            u = np.linspace(0, 1, len(path))
            start, length = rng.uniform(*FIBER_TIMES[0]), rng.uniform(*FIBER_TIMES[1])
            strength = FIBER_LIGHT * rng.uniform(0.2, 1.0) ** 1.5 * 0.7 * smoothstep(0.0, 0.35, u)
            parts.append((path, strength, start + length * u, u, np.full(len(u), rng.random())))
        self.place, self.weight, self.drawn, self.share, self.phase = (np.concatenate(part).astype(np.float32) for part in zip(*parts))

    def light(self, seconds: float, turn: float) -> tuple[np.ndarray, np.ndarray]:
        age = seconds - self.drawn
        pick = np.flatnonzero(age > 0)
        share, phase = self.share[pick], self.phase[pick]
        rise = (0.5 + 0.5 * np.cos(TAU * (1.5 * share - 4 * turn + phase))) ** 6
        calm = 1 - 0.55 * smoothstep(1.5, 3.2, seconds)
        light = calm * (0.55 + 1.5 * rise) + 3.0 * np.exp(-age[pick] / 0.07)
        sway = 5.0 * np.sin(TAU * (share - turn + phase)) * share * (1 - share) * 4
        return self.place[pick] + np.stack([sway, 0 * sway], -1), self.weight[pick] * light


class Smoke:
    def __init__(self, x: np.ndarray, y: np.ndarray, aura: np.ndarray, fill: np.ndarray):
        first, second = fbm(x * 1.6, y * 1.6, 4, 21), fbm(x * 1.6 + 5.2, y * 1.6 + 1.3, 4, 23)
        self.wide = fbm(x * 1.8 + 1.4 * first, y * 0.9 + 1.2 * second, 5, 25)
        self.thin = fbm(x * 2.4 + 1.6 * second, y * 0.8 - 0.8 * first, 4, 29)
        self.drift = fbm(x * 2.0, y * 2.0, 3, 31) - 0.5, fbm(x * 2.0 + 3.3, y * 2.0, 3, 37) - 0.5
        self.gates = fbm(x * 3.0 + 2.0 * second, y * 2.4, 3, 45), fbm(x * 3.6, y * 3.0 + 2.0 * first, 3, 47)
        self.strength = SMOKE_LIGHT * smoothstep(*SMOKE_COVER, fbm(x * 1.1 + 0.6 * first, y * 0.9, 4, 41)) * np.clip(aura, 0, 1) ** 0.7
        self.color = mix(tone(SMOKE_WINE), tone(SMOKE_ROSE), smoothstep(0.35, 0.65, fbm(x * 2.0 + 9.0, y * 2.0, 3, 43)))
        self.halo = HALO_LIGHT * np.clip(aura, 0, 1)[..., None] * tone(HALO_COLOR)
        self.fill = FILL_LIGHT * fill[..., None] * tone(HALO_COLOR)
        self.delay = SMOKE_TIMES[1] * np.clip(1.3 - y, 0, 1)

    def light(self, seconds: float, turn: float) -> np.ndarray:
        phase = TAU * turn
        c, s = math.cos(phase), math.sin(phase)
        (along, across), (gate_a, gate_b) = self.drift, self.gates
        first = TAU * SMOKE_LINES[0] * self.wide + 1.6 * (along * c + across * s) - phase
        second = TAU * SMOKE_LINES[1] * self.thin + 1.2 * (across * c - along * s) - 2 * phase
        gate_a = smoothstep(0.25, 0.95, 0.5 + 0.5 * np.cos(TAU * 2 * gate_a + phase))
        gate_b = smoothstep(0.25, 0.95, 0.5 + 0.5 * np.cos(TAU * 2 * gate_b - phase))
        wave = 0.5 + 0.5 * np.cos(first)
        veil = (0.5 + 0.5 * gate_a) * smoothstep(0.50, 0.95, wave)
        edge = (0.3 + 0.7 * gate_a) * np.exp(-((wave - 0.55) / 0.20) ** 2)
        wisp = (0.2 + 0.8 * veil) * gate_b * (0.5 + 0.5 * np.cos(second)) ** SMOKE_SHARPNESS
        grown = smoothstep(0.0, SMOKE_TIMES[2], seconds - SMOKE_TIMES[0] - self.delay)
        strength = self.strength * grown * (SMOKE_VEIL * veil + SMOKE_EDGE * edge + SMOKE_WISP * wisp + SMOKE_HAZE)
        color = mix(self.color, tone(SMOKE_CREST), np.minimum(0.6 * (edge + wisp), 0.5))
        return (color * strength[..., None] + self.halo * smoothstep(0.6, 3.2, seconds) + self.fill * smoothstep(*FILL_TIMES, seconds)).astype(np.float32)


class Scene:
    def __init__(self, width: int, height: int):
        self.width, self.height = width, height
        self.k = width / (FRAME_WIDTH * VIEW_WIDTH)
        self.ribbons, self.fibers = Ribbons(self.k), Fibers(self.k)
        rows, columns = math.ceil(height / CELL_SAMPLES[1]), math.ceil(width / CELL_SAMPLES[0])
        x = ((np.arange(columns) + 0.5) * CELL_SAMPLES[0] - width / 2) / width * VIEW_WIDTH + 0.5
        y = ((np.arange(rows) + 0.5) * CELL_SAMPLES[1] - height / 2) / width * VIEW_WIDTH + 0.89
        x, y = np.meshgrid(x.astype(np.float32), y.astype(np.float32))
        self.smoke = Smoke(x, y, self._aura(x, y), self._fill(x, y))
        rng = np.random.default_rng((SEED, 5))
        paths = [even_path(stroke[0], 6.0) for stroke in STROKES]
        path, drawn = np.concatenate(paths), np.concatenate([np.linspace(*stroke[3], len(p)) for stroke, p in zip(STROKES, paths)])
        pick = rng.integers(0, len(path), SPARKLES)
        self.sparkle_place = path[pick] + rng.normal(0, 1, (SPARKLES, 2)) * np.where(rng.random(SPARKLES) < 0.6, 7, 42)[:, None]
        self.sparkle_phase, self.sparkle_rate = rng.random(SPARKLES), rng.integers(3, 7, SPARKLES)
        self.sparkle_size, self.sparkle_start = rng.uniform(*SPARKLE_SIZE, SPARKLES), rng.uniform(*SPARKLE_TIMES, SPARKLES)
        pick = rng.integers(0, len(path), SHARDS)
        self.shard_place = path[pick] + rng.normal(0, 34, (SHARDS, 2))
        self.shard_start, self.shard_phase = drawn[pick] + 0.3, rng.uniform(0, TAU, SHARDS)
        self.shard_size, self.shard_spin = rng.uniform(*SHARD_SIZE, SHARDS), rng.choice((-1, 1), SHARDS)
        grain = np.linspace(0, 1, math.ceil(2.6 * SHARD_SIZE[1] * self.k) + 2)
        a, b = (part.ravel() for part in np.meshgrid(grain, grain))
        inside = a + b <= 1
        self.shard_grain = np.stack([a[inside] - 1 / 3, b[inside] - 1 / 3], -1)

    def _aura(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        place = np.concatenate([even_path(stroke[0], 4.0) for stroke in STROKES])
        place = (place - CAMERA_CENTER) / FRAME_WIDTH + (0.5, 0.89)
        aura = np.zeros(x.shape, np.float32)
        for spot in place[::3]:
            aura += np.exp(-((x - spot[0]) ** 2 + (y - spot[1]) ** 2) / (2 * SMOKE_REACH ** 2))
        return aura / np.quantile(aura, 0.97)

    def _fill(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        border = np.concatenate([even_path(OUTLINE[0], 8.0), even_path(OUTLINE[1], 8.0)[::-1]])
        border = (border - CAMERA_CENTER) / FRAME_WIDTH + (0.5, 0.89)
        inside = np.zeros(x.shape, bool)
        for (ax, ay), (bx, by) in zip(border, np.roll(border, -1, 0)):
            if ay != by:
                inside ^= ((ay > y) != (by > y)) & (x < ax + (bx - ax) * (y - ay) / (by - ay))
        return soft_blur(inside.astype(np.float32), max(1, round(0.008 / (x[0, 1] - x[0, 0]))))

    def project(self, place: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        return ((place[:, 0] - CAMERA_CENTER[0]) * self.k + self.width / 2, (place[:, 1] - CAMERA_CENTER[1]) * self.k + self.height / 2)

    def _gather(self, place: np.ndarray, weight: np.ndarray) -> np.ndarray:
        x, y = self.project(place)
        x, y = x - 0.5, y - 0.5
        column, row = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
        fx, fy = x - column, y - row
        total = np.zeros(self.width * self.height, np.float64)
        for right, down in ((0, 0), (1, 0), (0, 1), (1, 1)):
            col, line = column + right, row + down
            inside = (col >= 0) & (col < self.width) & (line >= 0) & (line < self.height)
            part = weight * (fx if right else 1 - fx) * (fy if down else 1 - fy)
            total += np.bincount((line * self.width + col)[inside], part[inside], self.width * self.height)
        return total.astype(np.float32)

    def render(self, seconds: float) -> tuple[np.ndarray, np.ndarray, float, float]:
        turn = ((seconds - INTRO_SECONDS) / LOOP_SECONDS) % 1.0
        if seconds > INTRO_SECONDS:
            seconds = INTRO_SECONDS + turn * LOOP_SECONDS
        smoke = self.smoke.light(seconds, turn)
        smoke = np.repeat(np.repeat(smoke, CELL_SAMPLES[1], 0)[:self.height], CELL_SAMPLES[0], 1)[:, :self.width]
        ribbon = self._gather(*self.ribbons.light(seconds, turn))
        fiber = self._gather(*self.fibers.light(seconds, turn))
        ribbon = ribbon + self._shards(seconds, turn)
        light = ribbon + fiber
        color = np.stack([np.interp(light, LIGHT_STEPS, [tone(step)[i] for step in LIGHT_COLORS]) for i in range(3)], -1).astype(np.float32)
        self.image = smoke.reshape(-1, 3) * np.clip(1 - 0.8 * light, 0, 1)[:, None] + color
        self.kind = np.where(ribbon > 0.10, RIBBON_M, np.where(fiber > 0.06, FIBER_M, SMOKE_M)).astype(np.uint8)
        self._sparkle(seconds, turn)
        drawn = np.mean([np.clip((seconds - start) / (end - start), 0, 1) for _, _, _, (start, end) in STROKES])
        shown = ribbon[ribbon > 0.10]
        glow = float(np.clip(shown.mean() / 1.15, 0, 1)) if len(shown) else 0.0
        return self.image.reshape(self.height, self.width, 3), self.kind.reshape(self.height, self.width), float(drawn), glow

    def _shards(self, seconds: float, turn: float) -> np.ndarray:
        age = smoothstep(0, 0.5, seconds - self.shard_start)
        phase = TAU * turn + self.shard_phase
        place = self.shard_place + np.stack([9 * np.sin(phase), 12 * np.cos(phase)], -1)
        angle = self.shard_spin * TAU * turn + self.shard_phase
        size = self.shard_size * age
        c, s = np.cos(angle)[:, None], np.sin(angle)[:, None]
        a, b = self.shard_grain[:, 0], self.shard_grain[:, 1]
        x = place[:, 0, None] + size[:, None] * 1.6 * (c * a - s * b)
        y = place[:, 1, None] + size[:, None] * 1.6 * (s * a + c * b)
        area = 0.5 * (1.6 * self.shard_size * self.k) ** 2 / len(a)
        light = SHARD_LIGHT * (0.55 + 0.75 * (0.5 + 0.5 * np.sin(3 * TAU * turn + 2 * self.shard_phase)) ** 2) * area * age
        return self._gather(np.stack([x.ravel(), y.ravel()], -1), np.repeat(light, len(a)))

    def _star(self, x: float, y: float, size: float, light: float, color: np.ndarray) -> None:
        arm = size * self.k
        reach = math.ceil(1.5 * arm)
        left, right = max(0, int(x) - reach), min(self.width, int(x) + reach + 1)
        top, bottom = max(0, int(y) - reach), min(self.height, int(y) + reach + 1)
        if left >= right or top >= bottom or light < 0.03:
            return
        dx = np.abs(np.arange(left, right) + 0.5 - x)[None]
        dy = np.abs(np.arange(top, bottom) + 0.5 - y)[:, None]
        thin = max(0.6, SPARKLE_WIDTH * self.k)
        star = np.exp(-(dy / thin) ** 2 - (dx / (0.55 * arm)) ** 2) + np.exp(-(dx / thin) ** 2 - (dy / (0.55 * arm)) ** 2)
        star = (light * (star + 0.9 * np.exp(-(dx ** 2 + dy ** 2) / (2.8 * self.k) ** 2))).ravel().astype(np.float32)
        target = (np.arange(top, bottom)[:, None] * self.width + np.arange(left, right)).ravel()
        self.image[target] += star[:, None] * color
        self.kind[target[star > 0.35]] = SPARK_M

    def _sparkle(self, seconds: float, turn: float) -> None:
        x, y = self.project(self.sparkle_place)
        pulse = (0.5 + 0.5 * np.cos(TAU * (self.sparkle_rate * turn + self.sparkle_phase))) ** 7
        pulse = pulse * smoothstep(self.sparkle_start, self.sparkle_start + 0.3, seconds)
        for i in np.flatnonzero(pulse > 0.03):
            self._star(x[i], y[i], self.sparkle_size[i] * (0.45 + 0.55 * pulse[i]), SPARKLE_LIGHT * float(pulse[i]), tone(SPARKLE_COLOR))


def load_font(size: int, bold: bool = False) -> pygame.font.Font:
    return pygame.font.Font(pygame.font.match_font(FONT_NAMES, bold=bold), size)


class Painter:
    def __init__(self, width: int, height: int):
        self.size = (width, height)
        self.k = width / WIDTH
        self.canvas = pygame.Surface(self.size, 0, 32)
        size = max(5, round(CHAR_SIZE * self.k))
        font = load_font(size, BOLD)
        self.cell_w = font.size("0")[0]
        self.cell_h = max(1, round(size * LINE_HEIGHT))
        self.cols, self.rows = width // self.cell_w, height // self.cell_h
        self.grid_size = (self.cols * self.cell_w, self.rows * self.cell_h)
        self.hud_font = load_font(max(11, round(HUD_SIZE * self.k)))
        self.sample = (self.cols * CELL_SAMPLES[0], self.rows * CELL_SAMPLES[1])
        self.scene = Scene(self.sample[0], round(self.sample[0] * self.grid_size[1] / self.grid_size[0]))
        self._build_atlas(font)
        self._build_letters()
        self._build_bloom()

    def _build_atlas(self, font: pygame.font.Font) -> None:
        self.chars = sorted(set(" " + "".join(WORDS.values()) + EDGE_CHARS))
        self.blank = self.chars.index(" ")
        self.atlas = np.zeros((len(self.chars), self.cell_w, self.cell_h), np.uint32)
        shapes = np.zeros((len(self.chars), CELL_SAMPLES[0] * CELL_SAMPLES[1]), np.float32)
        for i, char in enumerate(self.chars):
            cell = pygame.Surface((self.cell_w, self.cell_h), 0, 32)
            glyph = font.render(char, True, (255, 255, 255))
            cell.blit(glyph, (0, (self.cell_h - glyph.get_height()) // 2))
            self.atlas[i] = pygame.surfarray.array3d(cell)[:, :, 0].astype(np.uint32) * 0x010101
            small = pygame.transform.smoothscale(cell, CELL_SAMPLES)
            shapes[i] = pygame.surfarray.array3d(small)[:, :, 0].T.ravel() / 255.0
        self.edge_codes = np.array([self.chars.index(char) for char in dict.fromkeys(EDGE_CHARS)])
        shapes = shapes[self.edge_codes]
        shapes = shapes - shapes.mean(axis=1, keepdims=True)
        self.edge_shapes = (shapes / np.maximum(np.linalg.norm(shapes, axis=1, keepdims=True), 1e-6)).T

    def _build_letters(self) -> None:
        row, col = np.mgrid[0:self.rows, 0:self.cols]
        self.letters = np.full((SPARK_M + 1, self.rows, self.cols), self.blank, np.int64)
        for kind, word in WORDS.items():
            codes = np.array([self.chars.index(char) for char in word])
            self.letters[kind] = codes[(col + 5 * row) % len(word)]

    def _build_bloom(self) -> None:
        self.shrink = max(1, round(BLOOM_SCALE * self.scene.width / WIDTH))
        self.small = tuple(math.ceil(side / self.shrink) for side in (self.scene.height, self.scene.width))
        self.lerp = []
        for full, small in zip((self.scene.height, self.scene.width), self.small):
            place = np.clip((np.arange(full) + 0.5) / self.shrink - 0.5, 0, small - 1)
            low = np.minimum(place.astype(np.int64), small - 2)
            self.lerp.append((low, (place - low).astype(np.float32)))

    def _bloom(self, image: np.ndarray, breath: float) -> np.ndarray:
        rows, cols = self.small
        padded = np.zeros((rows * self.shrink, cols * self.shrink, 3), np.float32)
        padded[:image.shape[0], :image.shape[1]] = np.minimum(image, BLOOM_CEILING)
        small = padded.reshape(rows, self.shrink, cols, self.shrink, 3).mean(axis=(1, 3))
        peak = small.max(axis=2, keepdims=True)
        bright = small * np.clip((peak - BLOOM_THRESHOLD) / (1 - BLOOM_THRESHOLD), 0, 1)
        glow = sum(gain * soft_blur(bright, max(1, round(radius * self.scene.width / WIDTH * BLOOM_SCALE / self.shrink))) for radius, gain in zip(BLOOM_RADII, BLOOM_GAINS))
        glow = np.maximum(glow * np.array(BLOOM_TINT, np.float32) * breath - 0.003, 0)
        (low, part), (left, share) = self.lerp
        glow = glow[low] * (1 - part)[:, None, None] + glow[low + 1] * part[:, None, None]
        return glow[:, left] * (1 - share)[None, :, None] + glow[:, left + 1] * share[None, :, None]

    def _cells(self, image: np.ndarray, kind: np.ndarray):
        across, down = CELL_SAMPLES
        if image.shape[:2] != self.sample[::-1]:
            surface = pygame.surfarray.make_surface((np.clip(image, 0, 1) * 255).astype(np.uint8).transpose(1, 0, 2))
            surface = pygame.transform.smoothscale(surface, self.sample)
            image = pygame.surfarray.array3d(surface).transpose(1, 0, 2).astype(np.float32) / 255.0
        blocks = image.reshape(self.rows, down, self.cols, across, 3).transpose(0, 2, 1, 3, 4)
        row = ((np.arange(self.sample[1]) + 0.5) * kind.shape[0] / self.sample[1]).astype(np.int64)
        col = ((np.arange(self.sample[0]) + 0.5) * kind.shape[1] / self.sample[0]).astype(np.int64)
        kind = kind[row[:, None], col].reshape(self.rows, down, self.cols, across).max(axis=(1, 3))
        return blocks.reshape(self.rows, self.cols, down * across, 3), kind

    def _characters(self, blocks: np.ndarray, kind: np.ndarray):
        color = blocks.mean(axis=2)
        char = np.take_along_axis(self.letters, kind[None].astype(np.int64), axis=0)[0]
        char[color.max(axis=2) < DARKEST_LETTER] = self.blank
        level = np.maximum(color @ LUMA, 1e-4)
        around = box_blur(box_blur(level, 1, 0), 1, 1)
        color = color * np.clip(1 + SHARPNESS * (1 - around / level), 0.65, 1.5)[..., None]
        front = self._expose(color)
        back = front * CELL_FILL
        light = blocks @ LUMA
        low, high = light.min(axis=2), light.max(axis=2)
        edge = np.flatnonzero(((high - low) > np.maximum(EDGE_CONTRAST, EDGE_SHARE * high)).ravel())
        block, light = blocks.reshape(-1, *blocks.shape[2:])[edge], light.reshape(-1, light.shape[2])[edge]
        low, high = low.ravel()[edge, None], high.ravel()[edge, None]
        share = (light - low) / (high - low)
        match = (share - share.mean(axis=1, keepdims=True)) @ self.edge_shapes
        star = kind.ravel()[edge] == SPARK_M
        char.reshape(-1)[edge] = np.where(star, char.ravel()[edge], self.edge_codes[np.argmax(match, axis=1)])
        bright = (block * (share ** 2)[..., None]).sum(axis=1) / (share ** 2).sum(axis=1, keepdims=True)
        dark = (block * ((1 - share) ** 2)[..., None]).sum(axis=1) / ((1 - share) ** 2).sum(axis=1, keepdims=True)
        front.reshape(-1, 3)[edge] = self._expose(bright * EDGE_LIGHT)
        back.reshape(-1, 3)[edge] = self._expose(dark + (block.mean(axis=1) - dark) * EDGE_FILL) * CELL_FILL
        return char, front, back

    @staticmethod
    def _expose(color: np.ndarray) -> np.ndarray:
        color = color * BRIGHTNESS
        peak = np.maximum(color.max(axis=-1, keepdims=True), 1e-6)
        shown = np.where(peak > 0.75, 1 - 0.25 * np.exp(-(np.maximum(peak, 0.75) - 0.75) / 0.25), peak)
        soft = np.where(color > 0.75, 1 - 0.25 * np.exp(-(np.maximum(color, 0.75) - 0.75) / 0.25), color)
        return 0.5 * (color * (shown / peak) + soft)

    def _layer(self, color: np.ndarray) -> pygame.Surface:
        pixels = (np.clip(color, 0, 1) * 255 + 0.5).astype(np.uint8).transpose(1, 0, 2)
        return pygame.transform.scale(pygame.surfarray.make_surface(pixels), self.grid_size).convert(self.canvas)

    def draw(self, seconds: float) -> pygame.Surface:
        image, kind, drawn, glow_share = self.scene.render(seconds)
        glow = self._bloom(image, 1 + 0.5 * GLOW_BREATH * math.sin(TAU * (seconds - INTRO_SECONDS) / LOOP_SECONDS))
        char, front, back = self._characters(*self._cells(image + GLOW_TINT * glow, kind))
        ink = self.atlas[char.T].transpose(0, 2, 1, 3).reshape(self.grid_size)
        mask = pygame.Surface(self.grid_size, 0, 32)
        pygame.surfarray.blit_array(mask, ink)
        letters = self._layer(front)
        letters.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        pygame.surfarray.blit_array(mask, 0xFFFFFF - ink)
        ground = self._layer(back)
        ground.blit(mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        letters.blit(ground, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        light = pygame.surfarray.make_surface((np.clip(glow, 0, 1) * 255 + 0.5).astype(np.uint8).transpose(1, 0, 2))
        self.canvas.fill(BACKGROUND)
        self.canvas.blit(pygame.transform.smoothscale(light, self.grid_size), (0, 0))
        self.canvas.blit(letters, (0, 0), special_flags=pygame.BLEND_RGB_MAX)
        self._draw_hud(drawn, glow_share, int((char != self.blank).sum()))
        return self.canvas

    def _draw_hud(self, drawn: float, glow: float, letters: int) -> None:
        font, margin = self.hud_font, round(HUD_MARGIN * self.k)
        line = round(font.get_linesize() * 1.25)
        lines = ((USERNAME, HUD_COLOR),
                 (f"heart {drawn:4.0%}   glow {glow:4.0%}", HUD_DIM),
                 (f"letters {letters:,}", HUD_DIM))
        top = self.size[1] - margin - line * len(lines)
        for i, (text, color) in enumerate(lines):
            self.canvas.blit(font.render(text, True, color), (margin, top + i * line))


_worker: dict[str, Painter] = {}


def start_worker(width: int, height: int) -> None:
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    pygame.display.set_mode((1, 1), pygame.HIDDEN)
    _worker["painter"] = Painter(width, height)


def draw_frame(index: int, size: tuple[int, int] | None = None) -> bytes:
    frame = _worker["painter"].draw(index / FPS)
    if size:
        frame = pygame.transform.smoothscale(frame, size)
    return pygame.image.tobytes(frame, "RGB")


def open_pool(width: int, height: int):
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[name] = "1"
    return multiprocessing.get_context("spawn").Pool(WORKERS, start_worker, (width, height))


class Exporter:
    MODES = {
        "lossless": ("libx264rgb", "rgb24", ["-qp", "0", "-preset", "veryfast"]),
        "social": ("libx264", "yuv420p",
                   ["-crf", "18", "-preset", "medium", "-movflags", "+faststart"]),
    }

    def __init__(self, mode: str):
        import imageio.v2 as imageio
        codec, pixfmt, params = self.MODES[mode]
        script = Path(__file__).resolve()
        suffix = "" if mode == "social" else f"_{mode}"
        folder = script.parents[1] / VIDEO_FOLDER
        folder.mkdir(exist_ok=True)
        self.path = folder / f"{script.stem}{suffix}.mp4"
        self.temp = self.path.with_suffix(".part.mp4")
        self.writer = imageio.get_writer(str(self.temp), fps=FPS, codec=codec, quality=None,
                                         pixelformat=pixfmt, macro_block_size=2,
                                         ffmpeg_params=params)

    def add(self, frame: np.ndarray) -> None:
        self.writer.append_data(frame)

    def finish(self) -> None:
        self.writer.close()
        self.temp.replace(self.path)

    def cancel(self) -> None:
        self.writer.close()
        self.temp.unlink(missing_ok=True)


class Recorder:
    def __init__(self, pool, width: int, height: int, mode: str):
        self.pool, self.shape = pool, (height, width, 3)
        self.exporter = Exporter(mode)
        self.path = self.exporter.path
        self.total = round((INTRO_SECONDS + LOOP_SECONDS) * FPS)
        self.sent, self.done = 0, 0
        self.jobs = deque()

    def step(self, wait: bool) -> bool:
        while self.sent < self.total and len(self.jobs) < 3 * WORKERS:
            self.jobs.append(self.pool.apply_async(draw_frame, (self.sent,)))
            self.sent += 1
        if self.jobs and (wait or self.jobs[0].ready()):
            self.exporter.add(np.frombuffer(self.jobs.popleft().get(), np.uint8).reshape(self.shape))
            self.done += 1
        if self.done < self.total:
            return False
        self.exporter.finish()
        return True


def start_recorder(*values) -> Recorder:
    try:
        return Recorder(*values)
    except ImportError:
        raise SystemExit('Video kaydı için: py -m pip install "imageio[ffmpeg]"')
    except (OSError, RuntimeError) as err:
        raise SystemExit(f"Kayıt başlatılamadı: {err}")


def run_export(width: int, height: int, mode: str) -> None:
    print("Sahne hazırlanıyor. İlk kare 15-30 saniye sonra gelir, pencere açılmaz; kapatmayın.", flush=True)
    with open_pool(width, height) as pool:
        recorder = start_recorder(pool, width, height, mode)
        try:
            began, finished = 0.0, False
            while not finished:
                finished = recorder.step(wait=True)
                began = began or time.monotonic()
                left = (time.monotonic() - began) / recorder.done * (recorder.total - recorder.done)
                print(f"\rkare {recorder.done}/{recorder.total}, kalan yaklaşık {left:.0f} sn   ", end="", flush=True)
        except BaseException:
            recorder.exporter.cancel()
            raise
    print(f"\nKaydedildi: {recorder.path}")


def run_interactive(width: int, height: int) -> None:
    desk_w, desk_h = pygame.display.get_desktop_sizes()[0]
    fit = min(1.0, desk_w * 0.95 / width, desk_h * 0.88 / height)
    size = (round(width * fit), round(height * fit))
    window = pygame.display.set_mode(size)
    title = Path(__file__).name
    total = round((INTRO_SECONDS + LOOP_SECONDS) * FPS)
    frames: list[pygame.Surface] = []
    clock = pygame.time.Clock()
    index, paused, playing, note = 0, False, False, "Shift+S: kaydet"
    recorder: Recorder | None = None
    print("Kareler hazırlanıyor; hazır olunca video akıcı oynar. Shift+S: kaydet, SPACE: duraklat, R: başa dön, ESC: çık.")
    with open_pool(width, height) as pool:
        jobs = [pool.apply_async(draw_frame, (i, size)) for i in range(total)]
        began = 0.0
        try:
            while True:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            return
                        if event.key == pygame.K_SPACE:
                            paused = not paused
                        elif event.key == pygame.K_r:
                            index = 0
                        elif event.key == pygame.K_s and recorder is None:
                            recorder = start_recorder(pool, width, height, "social" if event.mod & pygame.KMOD_SHIFT else "lossless")
                while len(frames) < total and jobs[len(frames)].ready():
                    frames.append(pygame.image.frombytes(jobs[len(frames)].get(), size, "RGB"))
                    began = began or time.monotonic()
                ready = len(frames)
                if not playing and ready > 1:
                    left = (time.monotonic() - began) / (ready - 1) * (total - ready)
                    playing = ready == total or (ready > total // 4 and left * 1.3 < ready / FPS)
                if recorder:
                    note = f"kaydediliyor %{100 * recorder.done // total}"
                    if recorder.step(wait=False):
                        note = f"kaydedildi: {recorder.path.name}"
                        print(f"Kaydedildi: {recorder.path}")
                        recorder = None
                state = note if ready == total else f"hazırlanıyor %{100 * ready // total}"
                pygame.display.set_caption(f"{title} - {state}")
                if frames:
                    shown = min(index, ready - 1) if playing else 0
                    window.blit(frames[shown], (0, 0))
                    if playing and not paused:
                        index = (shown + 1) % total
                if not playing:
                    window.fill(HUD_COLOR, (0, 0, size[0] * ready // total, 4))
                pygame.display.flip()
                clock.tick(FPS)
        finally:
            if recorder:
                recorder.exporter.cancel()
                print("Kayıt bitmeden pencere kapatıldı, video kaydedilmedi.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Duman içinde ışıkla çizilen, kıvrılan neon kurdelelerden bir kalp")
    parser.add_argument("--scale", type=float, default=VIDEO_SCALE, help="tuval ölçeği (2 = 4K)")
    parser.add_argument("--export", choices=tuple(Exporter.MODES), help="tam döngüyü kaydet ve çık")
    args = parser.parse_args()
    if not 0.2 <= args.scale <= 4.0:
        parser.error("--scale 0.2 ile 4 arasında olmalı")
    width, height = (2 * round(v * args.scale / 2) for v in (WIDTH, HEIGHT))

    os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
    sys.dont_write_bytecode = True
    if args.export:
        run_export(width, height, args.export)
        return
    pygame.init()
    try:
        run_interactive(width, height)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
