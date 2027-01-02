"""Tổng hợp tiếng kêu và tiếng động bằng numpy, không dùng file ghi âm.

Mọi hàm trả về mảng mono, biên độ khoảng -1 đến 1.
"""
import math

import numpy as np

BASE = 430.0        # Nốt 0 của giọng Fia (Hz)
HARMONICS = 14
# Hai vùng cộng hưởng (Hz, độ rộng, độ to) cho từng nguyên âm, ứng với miệng nhỏ
VOWELS = {
    "a": ((1000, 260, 1.0), (1750, 380, 0.60)),
    "e": ((680, 220, 1.0), (2450, 420, 0.45)),
    "i": ((430, 200, 1.0), (3100, 500, 0.40)),
    "o": ((620, 220, 1.0), (1080, 280, 0.45)),
    "u": ((440, 200, 1.0), (850, 260, 0.25)),
    "m": ((380, 190, 0.6), (900, 200, 0.05)),
}


def _smooth(points, count):
    """Nối các điểm bằng đường cong mềm."""
    points = np.asarray(points, float)
    if len(points) == 1:
        return np.full(count, points[0])
    at = np.linspace(0, len(points) - 1, count)
    low = np.minimum(at.astype(int), len(points) - 2)
    part = at - low
    part = part * part * (3 - 2 * part)
    return points[low] * (1 - part) + points[low + 1] * part


def envelope(count, rate, attack, release):
    shape = np.ones(count)
    a, r = (min(count // 2, max(1, int(s * rate))) for s in (attack, release))
    shape[:a] = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, a))
    shape[-r:] *= 0.5 + 0.5 * np.cos(np.linspace(0, math.pi, r))
    return shape


def band_noise(count, rate, low, high, rng):
    """Tiếng ồn chỉ giữ dải tần low-high."""
    spectrum = np.fft.rfft(rng.standard_normal(count))
    freq = np.fft.rfftfreq(count, 1 / rate)
    spectrum *= 1 / (1 + (low / np.maximum(freq, 1)) ** 4) / (1 + (freq / high) ** 4)
    noise = np.fft.irfft(spectrum, count)
    return noise / (np.abs(noise).max() + 1e-9)


def say(rate, rng, notes, seconds, vowels="u", breath=0.05, rough=0.0, vibrato=0.25, speed=6.0,
        attack=0.02, release=0.06):
    """Một âm tiết. notes: cao độ theo nửa cung, lướt từ nốt này sang nốt kia.

    vowels: miệng đổi dần theo các nguyên âm, ví dụ "iau" nghe như "meo".
    rough: giọng gằn. vibrato: độ rung theo nửa cung.
    """
    count = max(64, int(seconds * rate))
    t = np.arange(count) / rate
    # Giọng thật không bao giờ đứng đúng một cao độ
    wander = _smooth(rng.uniform(-0.22, 0.22, max(3, int(seconds * 14))), count)
    shake = vibrato * np.sin(math.tau * speed * t + rng.uniform(0, 6)) * np.minimum(1, t / 0.15)
    pitch = BASE * 2 ** ((_smooth(notes, count) + wander + shake) / 12)
    if rough:
        pitch = pitch * (1 + 0.05 * rough * np.sin(math.tau * 67 * t))
    phase = math.tau * np.cumsum(pitch) / rate

    step = 64
    coarse = pitch[::step]
    mouth = [VOWELS[v] for v in vowels]
    formants = [[_smooth([m[i][k] for m in mouth], len(coarse)) for k in range(3)] for i in range(2)]
    grid = np.arange(0, count, step)
    sound = np.zeros(count)
    for k in range(1, HARMONICS + 1):
        freq = coarse * k
        level = sum(gain * np.exp(-((freq - center) / width) ** 2 / 2) for center, width, gain in formants)
        level = (level + 0.12) / k ** 0.55 * (freq < rate * 0.45)
        if level.max() > 0.01:
            sound += np.interp(np.arange(count), grid, level) * np.sin(k * phase)
    sound /= np.abs(sound).max() + 1e-9
    if rough:
        sound = np.tanh(sound * (1 + 2.5 * rough)) * (1 - 0.45 * rough * (0.5 + 0.5 * np.sin(math.tau * 41 * t)))
    if breath:
        center = formants[1][0].mean()
        sound = sound * (1 - breath) + breath * band_noise(count, rate, center * 0.6, center * 1.8, rng)
    return sound * envelope(count, rate, attack, release)


# --- Tiếng động ------------------------------------------------------------

def _decay(rate, seconds, half_life):
    t = np.arange(int(seconds * rate)) / rate
    return t, 0.5 ** (t / half_life)


def _mix(rate, seconds, pieces):
    """pieces: các cặp (thời điểm, âm thanh)."""
    total = np.zeros(int(seconds * rate))
    for start, piece in pieces:
        begin = int(start * rate)
        piece = piece[:max(0, len(total) - begin)]
        total[begin:begin + len(piece)] += piece
    return total


def bell(rate, rng, note=12, seconds=0.9, level=0.7):
    t, fall = _decay(rate, seconds, seconds / 6)
    pitch = BASE * 2 ** (note / 12)
    sound = sum(a * np.sin(math.tau * pitch * m * t) * fall ** d
                for m, a, d in ((1, 1, 1), (2.76, 0.35, 2), (5.4, 0.12, 4)))
    return level * sound / 1.3 * envelope(len(t), rate, 0.002, 0.05)


def chime(rate, rng, notes=(12, 16, 19, 24), gap=0.08, level=0.55):
    return _mix(rate, gap * len(notes) + 0.9, [(i * gap, bell(rate, rng, n, 0.9, level)) for i, n in enumerate(notes)])


def beep(rate, rng, notes=(12, 19), length=0.07, gap=0.03, level=0.3):
    """Tiếng bíp điện tử."""
    parts = []
    for i, note in enumerate(notes):
        t = np.arange(int(length * rate)) / rate
        wave = np.tanh(2.2 * np.sin(math.tau * BASE * 2 ** (note / 12) * t))
        parts.append((i * (length + gap), level * wave * envelope(len(t), rate, 0.004, 0.015)))
    return _mix(rate, len(notes) * (length + gap) + 0.02, parts)


def puff(rate, rng, seconds=0.3, low=400, high=2500, attack=0.05, level=0.4):
    """Luồng hơi: thở, hít, gió, xịt."""
    count = int(seconds * rate)
    return level * band_noise(count, rate, low, high, rng) * envelope(count, rate, attack, seconds - attack)


def crunch(rate, rng, grains=9, seconds=0.16, level=0.5):
    """Nhiều tiếng vỡ nhỏ sát nhau."""
    pieces = []
    for _ in range(grains):
        t, fall = _decay(rate, 0.04, 0.006)
        center = rng.uniform(900, 3200)
        pieces.append((rng.uniform(0, seconds), rng.uniform(0.3, 1) * fall *
                       band_noise(len(t), rate, center * 0.6, center * 1.6, rng)))
    sound = _mix(rate, seconds + 0.06, pieces)
    return level * sound / (np.abs(sound).max() + 1e-9)


def thud(rate, rng, pitch=150, seconds=0.2, level=0.8):
    """Tiếng bịch: trống, bóng nảy, nhịp tim."""
    t, fall = _decay(rate, seconds, seconds / 5)
    sweep = pitch * (1 + 0.9 * np.exp(-t / 0.018))
    return level * np.sin(math.tau * np.cumsum(sweep) / rate) * fall * envelope(len(t), rate, 0.003, 0.03)


def heartbeat(rate, rng, level=0.7):
    return _mix(rate, 0.5, [(0, thud(rate, rng, 115, 0.2, level)), (0.24, thud(rate, rng, 95, 0.2, level * 0.7))])


def tick(rate, rng, pitch=2300, level=0.35):
    t, fall = _decay(rate, 0.05, 0.005)
    sound = (np.sin(math.tau * pitch * t) + 0.5 * rng.standard_normal(len(t))) / 1.5
    return level * fall * sound * envelope(len(t), rate, 0.001, 0.01)


def pop(rate, rng, pitch=None, level=0.5):
    """Bong bóng vỡ: cao độ vọt lên rất nhanh."""
    t, fall = _decay(rate, 0.09, 0.018)
    start = pitch or rng.uniform(500, 1100)
    return level * fall * np.sin(math.tau * np.cumsum(start * (1 + 14 * t)) / rate) * envelope(len(t), rate, 0.002, 0.02)


def bubbles(rate, rng, seconds=0.7, count=6, level=0.4):
    return _mix(rate, seconds + 0.1, [(rng.uniform(0, seconds), pop(rate, rng, rng.uniform(250, 900), level * rng.uniform(0.5, 1)))
                                      for _ in range(count)])


def purr(rate, rng, seconds=2.4, level=0.5):
    """Tiếng gừ gừ: hơi trầm ngắt quãng khoảng 25 lần mỗi giây."""
    count = int(seconds * rate)
    t = np.arange(count) / rate
    speed = 24 + 3 * np.sin(math.tau * 0.45 * t)
    pulse = (0.5 + 0.5 * np.sin(math.tau * np.cumsum(speed) / rate)) ** 3
    body = 0.7 * band_noise(count, rate, 120, 520, rng) + 0.5 * np.sin(math.tau * 155 * t)
    return level * body * (0.12 + pulse) * envelope(count, rate, 0.4, 0.6)


def rain(rate, rng, seconds=3.4, drops=70, level=0.3):
    count = int(seconds * rate)
    bed = 0.35 * band_noise(count, rate, 900, 7000, rng)
    patter = _mix(rate, seconds, [(rng.uniform(0, seconds - 0.1), tick(rate, rng, rng.uniform(1400, 4200), rng.uniform(0.1, 0.7)))
                                  for _ in range(drops)])
    return level * (bed + patter) * envelope(count, rate, 0.7, 0.9)


def wind(rate, rng, seconds=3.4, low=250, high=900, level=0.35):
    count = int(seconds * rate)
    gust = 0.55 + 0.45 * _smooth(rng.uniform(-1, 1, 6), count)
    return level * band_noise(count, rate, low, high, rng) * gust * envelope(count, rate, 0.8, 1.0)


def fire(rate, rng, seconds=3.0, level=0.5):
    count = int(seconds * rate)
    roar = 0.5 * band_noise(count, rate, 90, 420, rng)
    snaps = _mix(rate, seconds, [(rng.uniform(0, seconds - 0.1), rng.uniform(0.2, 0.9) * crunch(rate, rng, 2, 0.02, 1))
                                 for _ in range(16)])
    return level * (roar + snaps) * envelope(count, rate, 0.5, 0.8)


def thunder(rate, rng, seconds=1.4, level=0.8):
    t, fall = _decay(rate, seconds, 0.28)
    crack = band_noise(len(t), rate, 60, 480, rng) * fall + 0.5 * band_noise(len(t), rate, 800, 5000, rng) * fall ** 9
    return level * crack / 1.3 * envelope(len(t), rate, 0.004, 0.3)


def zap(rate, rng, seconds=0.35, level=0.35):
    """Nhiễu sóng: các mẩu cao độ ngẫu nhiên nối nhau."""
    steps = max(3, int(seconds * 28))
    pitch = np.repeat(rng.uniform(150, 2600, steps), int(seconds * rate) // steps)
    wave = np.sign(np.sin(math.tau * np.cumsum(pitch) / rate)) * 0.6 + 0.4 * rng.uniform(-1, 1, len(pitch))
    gate = np.repeat(rng.random(steps) > 0.25, len(pitch) // steps)
    return level * wave * gate * envelope(len(pitch), rate, 0.005, 0.02)


def slide(rate, rng, start=0, end=24, seconds=0.4, level=0.4):
    """Còi trượt lên hoặc xuống."""
    t = np.arange(int(seconds * rate)) / rate
    pitch = BASE * 2 ** ((start + (end - start) * t / seconds) / 12)
    wave = np.sin(math.tau * np.cumsum(pitch) / rate)
    return level * wave * envelope(len(t), rate, 0.02, 0.06)


def whistle(rate, rng, notes=(24, 28, 26), seconds=0.7, level=0.35):
    count = int(seconds * rate)
    t = np.arange(count) / rate
    pitch = BASE * 2 ** ((_smooth(notes, count) + 0.2 * np.sin(math.tau * 5.5 * t)) / 12)
    wave = np.sin(math.tau * np.cumsum(pitch) / rate) + 0.08 * band_noise(count, rate, 1500, 4000, rng)
    return level * wave * envelope(count, rate, 0.04, 0.09)
