"""Khuôn mặt Fia, vẽ trực tiếp bằng code.

Mỗi thông số của khuôn mặt nối với một lò xo kéo về dáng đích. Dáng đích là
hình của cảm xúc cộng với nhịp diễn hiện tại (acting.py), nên luôn thay đổi.
"""
import math
import random

import numpy as np

from fia.emotion import Activity, Emotion
from fia.presentation.acting import Performer, drift
from fia.presentation.expressions import EYE_FIELDS, EXPRESSIONS, FIELDS, Offset
from fia.presentation.painter import Painter
from fia.presentation.props import ATTACHED, BEHIND, IN_FRONT, PROPS
from fia.presentation.shapes import HEART, STAR, eye_outline, place

STEP = 1 / 240          # Bước tính lò xo, cố định để không phụ thuộc FPS
MAX_CATCH_UP = 0.25
STIFFNESS = 14.0        # rad/s
DAMPING = 0.62          # Dưới 1: nảy nhẹ khi tới đích
CORNER = 7.0            # Độ bo góc của mắt
SHADE = 0.13            # Mắt tối nhẹ dần xuống dưới, cho có khối
OFFSET_FIELDS = tuple(Offset.__dataclass_fields__)

BLINK_SECONDS = 0.24
BLINK_INTERVAL = (1.6, 4.6)
GLANCE_INTERVAL = (0.5, 2.6)
POINTER_REACH = (30.0, 20.0)


def _stiffness_of(field):
    """Các phần không tới đích cùng lúc: miệng trễ hơn mắt, hai mắt lệch nhau chút."""
    if field.startswith("mouth"):
        return STIFFNESS * 0.8
    if field in ("tilt", "zoom", "squash", "x", "y"):
        return STIFFNESS * 0.72
    return STIFFNESS * (1.06 if field.startswith("l_") else 0.94)


class Springs:
    def __init__(self, values, stiffness, damping):
        self.value = np.array(values, dtype=float)
        self.speed = np.zeros_like(self.value)
        stiffness = np.asarray(stiffness, dtype=float)
        self._k = stiffness ** 2
        self._d = 2 * damping * stiffness

    def step(self, target, dt):
        self.speed += (self._k * (target - self.value) - self._d * self.speed) * dt
        self.value += self.speed * dt


class Reflexes:
    """Chớp mắt và đảo mắt ngẫu nhiên."""

    def __init__(self, now, rng):
        self._rng = rng
        self._blink_at = now + 1.5
        self._depth = 1.0
        self._glance_at = now + 1.0
        self.gaze = (0.0, 0.0)

    def blink_soon(self, now):
        if self._blink_at > now:
            self._blink_at = now + 0.02

    def update(self, now):
        """Trả về độ khép mắt 0-1."""
        if now >= self._glance_at:
            self._glance_at = now + self._rng.uniform(*GLANCE_INTERVAL)
            roll = self._rng.random()
            if roll < 0.3:
                self.gaze = (0.0, 0.0)
            elif roll < 0.6:    # Rung nhẹ quanh chỗ đang nhìn
                self.gaze = (self.gaze[0] + self._rng.uniform(-4, 4), self.gaze[1] + self._rng.uniform(-3, 3))
            else:
                self.gaze = (self._rng.uniform(-24, 24), self._rng.uniform(-13, 11))
        elapsed = now - self._blink_at
        if elapsed < 0:
            return 0.0
        if elapsed >= BLINK_SECONDS:
            again = self._rng.random() < 0.18
            self._blink_at = now + (0.08 if again else self._rng.uniform(*BLINK_INTERVAL))
            self._depth = 1.0 if self._rng.random() < 0.8 else 0.55     # Đôi khi chỉ chớp hờ
            return 0.0
        phase = elapsed / BLINK_SECONDS
        # Khép nhanh, mở chậm hơn
        phase = phase / 0.4 if phase < 0.4 else 1 - (phase - 0.4) / 0.6
        return self._depth * phase * phase * (3 - 2 * phase)


class Face:
    def __init__(self, size, now, rng=None):
        rng = rng or random.Random()
        self._painter = Painter(size)
        self._last = now
        self._carry = 0.0
        self._time = rng.uniform(0, 50)     # đồng hồ diễn, lúc nhanh lúc chậm
        self._seed = rng.uniform(0, 50)
        self._emotion = Emotion.IDLE
        self._reflexes = Reflexes(now, rng)
        self._performer = Performer(now, rng)
        self._shape = Springs(EXPRESSIONS[Emotion.IDLE].values, [_stiffness_of(f) for f in FIELDS], DAMPING)
        self._gaze = Springs((0, 0), 26.0, 0.85)
        # Tỉ trọng chuyển động của từng cảm xúc và độ hiện của từng chi tiết phụ
        self._emotions = list(EXPRESSIONS)
        self._mix = Springs([e == Emotion.IDLE for e in self._emotions], 11.0, 1.0)
        self._prop_names = list(PROPS)
        self._props = Springs([0.0] * len(PROPS), 9.0, 1.0)
        self._activities = (Activity.LISTENING, Activity.SPEAKING)
        self._activity = Springs([0.0] * 2, 12.0, 1.0)

    @property
    def surface(self):
        return self._painter.surface

    @property
    def clock(self):
        """Đồng hồ diễn, để tiếng động khớp với chuyển động."""
        return self._time

    @property
    def values(self):
        return dict(zip(FIELDS, self._shape.value))

    def draw(self, now, emotion, activity=Activity.NONE, pointer=None):
        """pointer: vị trí chuột trong khung 240x240, hoặc None. Trả về ảnh đã vẽ."""
        if activity == Activity.THINKING:
            emotion = Emotion.THINKING
        expression = EXPRESSIONS[emotion]
        if emotion != self._emotion:
            self._emotion = emotion
            self._performer.change(now, expression.style)
            self._reflexes.blink_soon(now)
            # Nhún xuống lấy đà trước khi vào dáng mới
            self._shape.speed[FIELDS.index("squash")] += 1.7
        self._performer.update(now, expression.beats)
        closed = self._reflexes.update(now)
        self._advance(now, expression, activity, pointer)
        self._paint(now, closed)
        self._painter.finish()
        return self._painter.surface

    def _advance(self, now, expression, activity, pointer):
        shape = np.array(expression.values)
        for field, delta in self._performer.beat.items():
            shape[FIELDS.index(field)] += delta
        mix = np.array([float(e == self._emotion) for e in self._emotions])
        shown = set(expression.props)
        if activity == Activity.LISTENING:
            shown.add("listening")
        props = np.array([float(name in shown) for name in self._prop_names])
        active = np.array([float(a == activity) for a in self._activities])
        if pointer:
            gaze = np.clip((np.array(pointer) - 120) / 120, -1, 1) * POINTER_REACH
        else:
            gaze = np.array(self._reflexes.gaze) * self._performer.gaze

        elapsed = min(MAX_CATCH_UP, max(0.0, now - self._last))
        self._last = now
        self._time += elapsed * (1 + 0.28 * drift(now, self._seed))
        self._carry += elapsed
        while self._carry >= STEP:
            self._carry -= STEP
            self._shape.step(shape, STEP)
            self._mix.step(mix, STEP)
            self._props.step(props, STEP)
            self._activity.step(active, STEP)
            self._gaze.step(gaze, STEP)

    def _offset(self, now):
        t = self._time
        total = dict.fromkeys(OFFSET_FIELDS, 0.0)
        strength = 1 + 0.25 * drift(now * 1.3, self._seed + 9)
        for emotion, weight in zip(self._emotions, self._mix.value):
            if weight > 0.002:
                offset = EXPRESSIONS[emotion].motion(t)
                for name in OFFSET_FIELDS:
                    total[name] += weight * strength * getattr(offset, name)
        for name, value in self._performer.gesture(now).items():
            total[name] += value
        # Trôi nhẹ, để không bao giờ đứng yên hẳn
        total["x"] += 1.8 * drift(now, self._seed + 3)
        total["y"] += 1.4 * drift(now * 0.9, self._seed + 6)
        total["tilt"] += 0.018 * drift(now * 0.8, self._seed + 12)
        listening, speaking = self._activity.value
        total["zoom"] += 0.1 * listening
        talk = abs(math.sin(t * 9.5)) * (0.65 + 0.35 * math.sin(t * 3.7))
        total["mouth_open"] += 9 * speaking * talk
        total["y"] -= speaking * (6 + 2.5 * talk)
        total["squash"] -= 0.04 * speaking * talk
        return Offset(**total)

    def _paint(self, now, closed):
        v = self.values
        t = self._time
        offset = self._offset(now)
        color = tuple(int(max(0, min(255, v[c]))) for c in "rgb")
        painter = self._painter
        painter.clear()

        head = _Head(offset, v, *self._gaze.value)
        head.keep_inside(v)
        closed = max(closed * _unit(v["blink"]), offset.close)
        painter.eyes = tuple(self._eye_center(head, v, prefix, side)[:2] for prefix, side in (("l_", 1), ("r_", -1)))
        painter.mouth = head.place(120 + v["x"] * 0.6 + v["mouth_x"], 178 + v["y"] * 0.4)

        self._paint_props(t, BEHIND)
        for prefix, side in (("l_", 1), ("r_", -1)):
            self._paint_eye(head, prefix, v, side, closed, color, t)
        self._paint_mouth(head, v, offset, color)
        self._paint_props(t, ATTACHED, head)
        self._paint_props(t, IN_FRONT)

    def _paint_props(self, t, group, head=None):
        for name, amount in zip(self._prop_names, self._props.value):
            if amount <= 0.01 or name not in group:
                continue
            amount = min(1.0, amount)
            if head:    # Đội từ trên xuống, rồi nghiêng theo đầu
                drop = -110 * (1 - amount) ** 2
                self._painter.set_transform(head.x, head.y + drop, head.tilt, head.zoom * (0.6 + 0.4 * amount))
            group[name](self._painter, t, amount)
            if head:
                self._painter.set_transform()

    @staticmethod
    def _eye_center(head, v, prefix, side):
        x = 120 - side * v["gap"] + v["x"] + v[prefix + "dx"]
        return head.place_eye(x, 120 + v["y"] + v[prefix + "dy"], side)

    def _paint_eye(self, head, prefix, v, side, closed, color, t):
        painter = self._painter
        eye = {name: v[prefix + name] for name in EYE_FIELDS}
        x, y, depth = self._eye_center(head, v, prefix, side)
        w = max(1.0, eye["w"]) * depth * (1 + 0.12 * closed) * (2 - head.stretch)
        h = max(0.0, eye["h"]) * depth * head.stretch * (1 - closed)
        angle = eye["rot"] * side + head.tilt

        body = 1 - _unit(max(v["cross"], v["spiral"], v["ex"]))
        if body > 0.03:
            outline = eye_outline(1, 1, eye["p"], eye["top"], eye["top_s"], eye["top_c"],
                                  eye["bot"], eye["bot_s"], eye["bot_c"], side)
            for weight, shape in ((v["heart"], HEART), (v["star"], STAR)):
                outline = outline + (shape - outline) * _unit(weight)
            corner = CORNER * body
            points = place(outline, x, y, max(0.5, w * body - corner * 0.4),
                           max(0.0, h * body - corner * 0.4), angle)
            painter.blob(points, corner, color, shade=SHADE)
            # Mắt khép bớt thì đốm sáng biến mất, nếu không nó làm khuyết viền mắt
            open_part = 1 - max(0.0, eye["top"]) - max(0.0, eye["bot"] + 0.5 * eye["bot_c"])
            shine = _unit(v["shine"]) * _unit((open_part - 0.45) / 0.3) * min(1.0, h / 26)
            if shine > 0.05:
                size = w / 36 * shine
                painter.circle(x - 11 * size, y - 13 * size, 10.5 * size, (0, 0, 0))
                painter.circle(x + 11 * size, y + 12 * size, 5.5 * size, (0, 0, 0))
        for name in ("cross", "ex", "spiral"):
            s = _unit(v[name])
            if s <= 0.03:
                continue
            if name == "cross":
                chevron = np.array([(-0.7 * side, -0.8), (0.75 * side, 0.0), (-0.7 * side, 0.8)])
                painter.stroke(place(chevron, x, y, w * s, h * s, head.tilt), 13 * s, color)
            elif name == "ex":
                for sign in (-1, 1):
                    line = np.array([(-0.7, -0.7 * sign), (0.7, 0.7 * sign)])
                    painter.stroke(place(line, x, y, w * s, h * s, head.tilt), 12 * s, color)
            else:
                turns = np.linspace(0.12, 1, 90)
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
        x, y = self._painter.mouth
        self._painter.blob(place(shape, x, y, 1, 1, head.tilt), 3.1 * amount, color)


class _Head:
    """Biến đổi chung cho cả khuôn mặt."""

    def __init__(self, offset, v, gaze_x, gaze_y):
        self._gaze_x, self._gaze_y = gaze_x, gaze_y
        self.x, self.y = offset.x + 0.5 * gaze_x, offset.y + 0.5 * gaze_y
        self._offset = offset
        self._shift_x = self._shift_y = 0.0
        self.tilt = offset.tilt + v["tilt"]
        self.stretch = max(0.5, min(1.5, 1 - offset.squash - v["squash"]))
        self.zoom = max(0.5, 1 + offset.zoom + v["zoom"])
        self._cos, self._sin = math.cos(self.tilt), math.sin(self.tilt)

    def keep_inside(self, v):
        """Đẩy mặt vào trong nếu mắt sắp ra khỏi khung."""
        for prefix, side in (("l_", 1), ("r_", -1)):
            x, y, depth = self.place_eye(120 - side * v["gap"] + v["x"] + v[prefix + "dx"], 120 + v["y"], side)
            room_x, room_y = v[prefix + "w"] * depth + 5, v[prefix + "h"] * depth + 5
            self._shift_x += max(0.0, room_x - x) - max(0.0, x + room_x - 240)
            self._shift_y += max(0.0, room_y - y) - max(0.0, y + room_y - 240)
        self.x += self._shift_x
        self.y += self._shift_y

    def place(self, x, y, follow=0.6):
        dx, dy = (x - 120) * self.zoom, (y - 120) * self.zoom
        return (120 + dx * self._cos - dy * self._sin + self._offset.x + self._shift_x + self._gaze_x * follow,
                120 + dx * self._sin + dy * self._cos + self._offset.y + self._shift_y + self._gaze_y * follow)

    def place_eye(self, x, y, side):
        # Liếc sang bên nào thì mắt bên đó xa hơn nên nhỏ lại, như đầu quay thật
        depth = self.zoom * (1 + 0.005 * self._gaze_x * side)
        return (*self.place(x, y, follow=1.0), depth)


def _unit(value):
    return max(0.0, min(1.0, float(value)))
