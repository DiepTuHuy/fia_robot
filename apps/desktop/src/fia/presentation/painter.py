"""Vẽ hình bo tròn, khử răng cưa, ở đúng độ phân giải của màn hình.

Mọi tọa độ theo khung 240x240, gốc ở góc trên trái. Mỗi hình được vẽ to gấp
hai, ba lần trên một mặt nạ vừa khít, thu lại để có viền mịn, rồi tô màu vào ảnh.
"""
import math

import cv2
import numpy as np
import pygame

UNITS = 240
GLOW = 0.32


def fade(color, amount):
    """Mờ dần về nền đen."""
    amount = max(0.0, min(1.0, amount))
    return tuple(int(c * amount) for c in color)


class Painter:
    def __init__(self, size):
        """size: cạnh ảnh, tính bằng pixel."""
        self.size = size
        self._scale = size / UNITS
        self._oversample = 2 if size > 600 else 3     # Pixel Retina nhỏ, gấp đôi là đủ mịn
        self._pixels = np.zeros((size, size, 4), np.uint8)
        self._pixels[:, :, 3] = 255
        self.surface = pygame.image.frombuffer(self._pixels, (size, size), "BGRA")
        # Vị trí mắt và miệng ở khung hình hiện tại, để chi tiết phụ bám theo
        self.eyes = ((73.0, 120.0), (167.0, 120.0))
        self.mouth = (120.0, 178.0)
        self.set_transform()

    def set_transform(self, x=0.0, y=0.0, angle=0.0, zoom=1.0):
        """Dời, xoay, phóng quanh tâm mặt cho các hình vẽ sau đó."""
        c, s = math.cos(angle) * zoom, math.sin(angle) * zoom
        self._matrix = np.array([[c, s], [-s, c]]) * self._scale
        self._origin = np.array([120 + x, 120 + y]) * self._scale
        self._zoom = zoom * self._scale

    def clear(self):
        self._pixels.view(np.uint32).fill(0xFF000000)     # đen, alpha 255

    def finish(self):
        """Thêm quầng sáng nhẹ quanh các hình."""
        small = cv2.resize(self._pixels, (60, 60), interpolation=cv2.INTER_AREA)
        small = cv2.GaussianBlur(small, (0, 0), 2.2)
        small = cv2.convertScaleAbs(small, alpha=GLOW)
        glow = cv2.resize(small, (self.size, self.size), interpolation=cv2.INTER_LINEAR)
        cv2.max(self._pixels, glow, dst=self._pixels)

    def circle(self, x, y, radius, color):
        if radius > 0.1:
            self._shape([(x, y)], radius, color, fill=False)

    def blob(self, points, radius, color, shade=0.0):
        """Đa giác kín, nở ra radius nên mọi góc đều tròn. shade: tối dần xuống dưới."""
        self._shape(points, radius, color, fill=True, shade=shade)

    def stroke(self, points, width, color, closed=False):
        """Nét vẽ đầu tròn."""
        if width > 0.1:
            self._shape(points, width / 2, color, fill=False, closed=closed)

    def ellipse(self, x, y, w, h, color, angle=0.0):
        if w > 0.1 and h > 0.1:
            a = np.linspace(0, math.tau, 36, endpoint=False)
            px, py = w * np.cos(a), h * np.sin(a)
            c, s = math.cos(angle), math.sin(angle)
            self._shape(np.column_stack([x + px * c - py * s, y + px * s + py * c]), 0, color, True)

    def text(self, x, y, text, height, color, weight=0.16):
        """Chữ và số đơn giản, căn giữa tại (x, y)."""
        if height < 1:
            return
        center = (np.array([x, y], float) - 120) @ self._matrix + self._origin
        font, k = cv2.FONT_HERSHEY_DUPLEX, self._oversample
        tall = height * self._zoom * k
        scale = tall / 21.0
        thick = max(1, int(tall * weight))
        (w, h), _ = cv2.getTextSize(text, font, scale, thick)
        pad = thick + k
        x0, y0 = int(center[0] - (w / 2 + pad) / k), int(center[1] - (h / 2 + pad) / k)
        cols, rows = (w + 2 * pad) // k + 2, (h + 2 * pad) // k + 2
        mask = np.zeros((rows * k, cols * k), np.uint8)
        cv2.putText(mask, text, (pad, pad + h), font, scale, 255, thick, cv2.LINE_8)
        self._blend(mask, x0, y0, cols, rows, color, 0.0)

    def _shape(self, points, radius, color, fill, closed=False, shade=0.0):
        points = (np.asarray(points, float) - 120) @ self._matrix + self._origin
        radius *= self._zoom
        x0, y0 = np.floor(points.min(axis=0) - radius - 1).astype(int)
        x1, y1 = np.ceil(points.max(axis=0) + radius + 1).astype(int)
        # Cắt phần ngoài màn hình
        x0, y0 = max(x0, -4), max(y0, -4)
        x1, y1 = min(x1, self.size + 4), min(y1, self.size + 4)
        if x1 <= x0 or y1 <= y0:
            return
        cols, rows = int(x1 - x0), int(y1 - y0)
        if not fill and len(points) > 1 and cols * rows > 0.05 * self.size ** 2:
            # Nét mảnh trải rộng: mặt nạ gần như trống, vẽ thẳng lên ảnh nhanh hơn
            cv2.polylines(self._pixels, [np.round((points - 0.5) * 16).astype(np.int32)], closed,
                          (*color[::-1], 255), max(1, round(2 * radius)), cv2.LINE_AA, 4)
            return
        k = self._oversample
        mask = np.zeros((rows * k, cols * k), np.uint8)
        # Tọa độ lẻ tới 1/16 pixel để chuyển động chậm không bị giật
        local = np.round(((points - (x0, y0)) * k - 0.5) * 16).astype(np.int32)
        if len(local) == 1:
            center = tuple(int(c) for c in local[0])
            cv2.circle(mask, center, max(1, round(radius * k * 16)), 255, -1, cv2.LINE_8, 4)
        else:
            if fill:
                cv2.fillPoly(mask, [local], 255, cv2.LINE_8, 4)
            thickness = round(2 * radius * k)
            if thickness > 1:
                cv2.polylines(mask, [local], fill or closed, 255, thickness, cv2.LINE_8, 4)
        self._blend(mask, int(x0), int(y0), cols, rows, color, shade)

    def _blend(self, mask, x0, y0, cols, rows, color, shade):
        cover = cv2.resize(mask, (cols, rows), interpolation=cv2.INTER_AREA)
        left, top = max(0, -x0), max(0, -y0)
        right, bottom = min(cols, self.size - x0), min(rows, self.size - y0)
        if right <= left or bottom <= top:
            return
        cover = cover[top:bottom, left:right]
        area = self._pixels[y0 + top:y0 + bottom, x0 + left:x0 + right]
        if shade:
            tone = 1 - shade * np.linspace(0, 1, len(area)) ** 1.6
            rows_color = np.empty((len(area), 1, 4), np.uint8)
            rows_color[:, 0, :3] = tone[:, None] * color[::-1]
            rows_color[:, 0, 3] = 255
            paint = cv2.resize(rows_color, (area.shape[1], area.shape[0]), interpolation=cv2.INTER_NEAREST)
        else:
            paint = np.full(area.shape, (*color[::-1], 255), np.uint8)
        alpha = cv2.merge([cover] * 4)
        area[:] = cv2.add(cv2.multiply(paint, alpha, scale=1 / 255),
                          cv2.multiply(area, cv2.bitwise_not(alpha), scale=1 / 255))
