"""Khuôn mặt Fia, vẽ trực tiếp bằng code.

Mỗi thông số của khuôn mặt nối với một lò xo kéo về giá trị của cảm xúc hiện
tại. Nhờ vậy đổi giữa hai cảm xúc bất kỳ, vào bất kỳ lúc nào, đều liền mạch.
"""
import math
import random

import numpy as np

from fia.emotion import Activity, Emotion
from fia.presentation.expressions import EYE_FIELDS, EXPRESSIONS, FACE_FIELDS, FIELDS, Offset
from fia.presentation.painter import Painter
from fia.presentation.props import BEHIND_EYES, PROPS
from fia.presentation.shapes import HEART, STAR, eye_outline, place

STEP = 1 / 240          # Bước tính lò xo, cố định để không phụ thuộc FPS
MAX_CATCH_UP = 0.25
STIFFNESS = 15.0        # rad/s
DAMPING = 0.68          # Dưới 1: nảy nhẹ khi tới đích
CORNER = 7.0            # Độ bo góc của mắt
OFFSET_FIELDS = tuple(Offset.__dataclass_fields__)

BLINK_SECONDS = 0.24
BLINK_INTERVAL = (1.8, 5.0)
GLANCE_INTERVAL = (1.2, 3.8)


class Springs:
    def __init__(self, values, stiffness, damping):
        self.value = np.array(values, dtype=float)
        self._speed = np.zeros_like(self.value)
        self._k = stiffness ** 2
        self._d = 2 * damping * stiffness

    def step(self, target, dt):
        self._speed += (self._k * (target - self.value) - self._d * self._speed) * dt
        self.value += self._speed * dt


class IdleLife:
    """Chớp mắt và liếc ngẫu nhiên."""

    def __init__(self, now, rng):
        self._rng = rng
        self._blink_at = now + 1.5
        self._glance_at = now + 1.0
        self.gaze = (0.0, 0.0)

    def update(self, now):
        """Trả về độ khép mắt 0-1."""
        if now >= self._glance_at:
            self._glance_at = now + self._rng.uniform(*GLANCE_INTERVAL)
            centered = self._rng.random() < 0.45
            self.gaze = (0.0, 0.0) if centered else (
                self._rng.uniform(-24, 24), self._rng.uniform(-13, 11))
        elapsed = now - self._blink_at
        if elapsed < 0:
            return 0.0
        if elapsed >= BLINK_SECONDS:
            again = self._rng.random() < 0.18
            self._blink_at = now + (0.08 if again else self._rng.uniform(*BLINK_INTERVAL))
            return 0.0
        phase = elapsed / BLINK_SECONDS
        # Khép nhanh, mở chậm hơn
        phase = phase / 0.4 if phase < 0.4 else 1 - (phase - 0.4) / 0.6
        return phase * phase * (3 - 2 * phase)


class Face:
    def __init__(self, size, now, rng=None):
        self._painter = Painter(size)
        self._start = self._last = now
        self._carry = 0.0
        self._life = IdleLife(now, rng or random.Random())
        self._shape = Springs(EXPRESSIONS[Emotion.IDLE].values, STIFFNESS, DAMPING)
        self._gaze = Springs((0, 0), 26.0, 0.85)
        # Tỉ trọng chuyển động của từng cảm xúc và độ hiện của từng chi tiết phụ
        self._emotions = list(EXPRESSIONS)
        self._mix = Springs([e == Emotion.IDLE for e in self._emotions], 11.0, 1.0)
        self._prop_names = list(PROPS)
        self._props = Springs([0.0] * len(PROPS), 9.0, 1.0)
        self._activities = (Activity.LISTENING, Activity.SPEAKING)
        self._activity = Springs([0.0] * 2, 12.0, 1.0)

    @property
    def values(self):
        return dict(zip(FIELDS, self._shape.value))

    def draw(self, target, now, emotion, activity):
        if activity == Activity.THINKING:
            emotion = Emotion.THINKING
        closed = self._life.update(now)
        self._advance(now, emotion, activity)
        self._paint(now - self._start, closed)
        self._painter.finish(target)

    def _advance(self, now, emotion, activity):
        expression = EXPRESSIONS[emotion]
        shape = np.array(expression.values)
        mix = np.array([float(e == emotion) for e in self._emotions])
        shown = set(expression.props)
        if activity == Activity.LISTENING:
            shown.add("listening")
        props = np.array([float(name in shown) for name in self._prop_names])
        active = np.array([float(a == activity) for a in self._activities])
        # Chỉ liếc khi bình thường; cảm xúc khác đã có chuyển động riêng
        glancing = emotion == Emotion.IDLE and activity == Activity.NONE
        gaze = np.array(self._life.gaze if glancing else (0.0, 0.0))

        self._carry += min(MAX_CATCH_UP, max(0.0, now - self._last))
        self._last = now
        while self._carry >= STEP:
            self._carry -= STEP
            self._shape.step(shape, STEP)
            self._mix.step(mix, STEP)
            self._props.step(props, STEP)
            self._activity.step(active, STEP)
            self._gaze.step(gaze, STEP)

    def _offset(self, t):
        total = dict.fromkeys(OFFSET_FIELDS, 0.0)
        for emotion, weight in zip(self._emotions, self._mix.value):
            if weight > 0.002:
                offset = EXPRESSIONS[emotion].motion(t)
                for name in OFFSET_FIELDS:
                    total[name] += weight * getattr(offset, name)
        listening, speaking = self._activity.value
        total["zoom"] += 0.1 * listening
        talk = abs(math.sin(t * 9.5)) * (0.65 + 0.35 * math.sin(t * 3.7))
        total["mouth_open"] += 9 * speaking * talk
        total["y"] -= speaking * (6 + 2.5 * talk)
        total["squash"] -= 0.04 * speaking * talk
        return Offset(**total)

    def _paint(self, t, closed):
        v = self.values
        offset = self._offset(t)
        color = tuple(int(max(0, min(255, v[c]))) for c in "rgb")
        painter = self._painter
        painter.clear()
        self._paint_props(t, behind=True)

        head = _Head(offset, *self._gaze.value)
        closed = max(closed * max(0.0, min(1.0, v["blink"])), offset.close)
        for prefix, side in (("l_", 1), ("r_", -1)):
            eye = {name: v[prefix + name] for name in EYE_FIELDS}
            self._paint_eye(head, eye, v, side, closed, color, t)
        self._paint_mouth(head, v, offset, color)
        self._paint_props(t, behind=False)

    def _paint_props(self, t, behind):
        for name, amount in zip(self._prop_names, self._props.value):
            if amount > 0.01 and (name in BEHIND_EYES) == behind:
                PROPS[name](self._painter, t, min(1.0, amount))

    def _paint_eye(self, head, eye, v, side, closed, color, t):
        painter = self._painter
        x = 120 - side * v["gap"] + v["x"] + eye["dx"]
        y = 120 + v["y"] + eye["dy"]
        x, y, depth = head.place_eye(x, y, side)
        w = max(1.0, eye["w"]) * depth * (1 + 0.12 * closed)
        h = max(0.0, eye["h"]) * depth * head.stretch * (1 - closed)
        angle = eye["rot"] * side + head.tilt

        special = _unit(max(v["cross"], v["spiral"]))
        body = 1 - special
        if body > 0.03:
            outline = eye_outline(1, 1, eye["p"], eye["top"], eye["top_s"], eye["top_c"],
                                  eye["bot"], eye["bot_s"], eye["bot_c"], side)
            for weight, shape in ((v["heart"], HEART), (v["star"], STAR)):
                outline = outline + (shape - outline) * _unit(weight)
            corner = CORNER * body
            points = place(outline, x, y, max(0.5, w * body - corner * 0.4),
                           max(0.0, h * body - corner * 0.4), angle)
            painter.blob(points, corner, color)
            shine = _unit(v["shine"]) * (1 - closed)
            if shine > 0.02:
                painter.circle(x - 11, y - 14 * shine, 10.5 * shine, (0, 0, 0))
                painter.circle(x + 11, y + 13 * shine, 5.5 * shine, (0, 0, 0))
        if v["cross"] > 0.03:
            s = _unit(v["cross"])
            chevron = np.array([(-0.7 * side, -0.8), (0.75 * side, 0.0), (-0.7 * side, 0.8)])
            painter.stroke(place(chevron, x, y, w * s, h * s, head.tilt), 13 * s, color)
        if v["spiral"] > 0.03:
            s = _unit(v["spiral"])
            turns = np.linspace(0.3, 1, 70)
            theta = turns * math.tau * 2.6 - t * 6 * side
            curve = np.column_stack([turns * np.cos(theta), turns * np.sin(theta)])
            painter.stroke(place(curve, x, y, w * s, h * s), 6.5 * s, color)

    def _paint_mouth(self, head, v, offset, color):
        # Khi nói, miệng hiện ra kể cả ở cảm xúc không có miệng
        speaking = _unit(self._activity.value[1])
        amount = max(_unit(v["mouth"]), speaking)
        if amount < 0.03:
            return
        u = -np.cos(np.linspace(0, math.pi, 40))
        arch = np.sqrt(np.maximum(0, 1 - u * u))
        width = max(1.0, v["mouth_w"]) * amount
        line = v["mouth_c"] * (1 - u * u) + v["mouth_wave"] * np.sin(1.75 * math.pi * u)
        line = line - v["mouth_c"] / 2
        lower = line + max(0.0, v["mouth_open"] + offset.mouth_open) * arch
        shape = np.column_stack([
            np.concatenate([u, u[::-1]]) * width,
            np.concatenate([line, lower[::-1]]) * amount,
        ])
        x, y = head.place(120 + v["x"] * 0.6 + v["mouth_x"], 178 + v["y"] * 0.4)
        self._painter.blob(place(shape, x, y, 1, 1, head.tilt), 3.1 * amount, color)


class _Head:
    """Biến đổi chung cho cả khuôn mặt."""

    def __init__(self, offset, gaze_x, gaze_y):
        self._offset = offset
        self._gaze_x, self._gaze_y = gaze_x, gaze_y
        self.tilt = offset.tilt
        self.stretch = 1 - offset.squash
        self._zoom = 1 + offset.zoom
        self._cos, self._sin = math.cos(offset.tilt), math.sin(offset.tilt)

    def place(self, x, y, follow=0.6):
        dx, dy = (x - 120) * self._zoom, (y - 120) * self._zoom
        return (120 + dx * self._cos - dy * self._sin + self._offset.x + self._gaze_x * follow,
                120 + dx * self._sin + dy * self._cos + self._offset.y + self._gaze_y * follow)

    def place_eye(self, x, y, side):
        # Liếc sang bên nào thì mắt bên đó xa hơn nên nhỏ lại, như đầu quay thật
        depth = self._zoom * (1 + 0.005 * self._gaze_x * side)
        return (*self.place(x, y, follow=1.0), depth)


def _unit(value):
    return max(0.0, min(1.0, float(value)))
