"""Tách khung hình từ video thành ảnh PNG 240x240.

Ví dụ: python tools/extract_frames.py video.mp4 assets/eyes_frames/idle --start 21 --end 28
"""
import argparse
from pathlib import Path

import cv2

SIZE = (240, 240)


def extract_frames(video, output, start, end):
    capture = cv2.VideoCapture(str(video))
    if not capture.isOpened():
        raise SystemExit(f"Không mở được video: {video}")
    output.mkdir(parents=True, exist_ok=True)
    fps = capture.get(cv2.CAP_PROP_FPS)
    index = saved = 0
    while True:
        ok, frame = capture.read()
        if not ok or index > end * fps:
            break
        if index >= start * fps:
            cv2.imwrite(str(output / f"{saved:03d}.png"), cv2.resize(frame, SIZE))
            saved += 1
        index += 1
    capture.release()
    print(f"Đã lưu {saved} ảnh vào {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--start", type=float, default=0, help="giây bắt đầu")
    parser.add_argument("--end", type=float, default=float("inf"), help="giây kết thúc")
    args = parser.parse_args()
    extract_frames(args.video, args.output, args.start, args.end)
