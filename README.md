# Fia Robot

Fia là robot để bàn nói tiếng Việt. Bản hiện tại chạy trên máy tính: một cửa sổ 240x240 pixel hiển thị đôi mắt, webcam phát hiện khuôn mặt, micro nghe câu hỏi và Gemini trả lời bằng giọng nói.

<img src="Gemini_Generated_Image_thxr5vthxr5vthxr.png" alt="Ảnh ý tưởng thiết kế robot Fia" width="320">

Ảnh trên là ý tưởng thiết kế. Repo chưa có mã điều khiển phần cứng.

## Tính năng

- Trò chuyện bằng tiếng Việt, tự ngừng thu âm khi người dùng nói xong
- 8 trạng thái mắt: `idle`, `happy`, `sad`, `scare`, `angry`, `disdain`, `look_left`, `look_right`
- Phản ứng khi webcam thấy hoặc mất khuôn mặt
- Phát nhạc từ YouTube, tăng giảm âm lượng nhạc bằng giọng nói
- Cửa sổ không viền, luôn nằm trên cùng, kéo được bằng chuột

## Nền tảng

| Hệ điều hành | Tình trạng |
|---|---|
| Windows | Hỗ trợ |
| macOS | Chưa chạy được, đang lên kế hoạch |

`main.py` import `pywin32` và camera dùng DirectShow, nên chương trình hiện chỉ khởi động được trên Windows.

## Yêu cầu

- Windows và Python 3.10 (64-bit)
- Micro, loa, webcam và kết nối Internet
- [Gemini API key](https://aistudio.google.com/apikey)
- [FFmpeg](https://ffmpeg.org/download.html) nếu muốn phát nhạc: thêm vào `PATH` hoặc đặt `ffmpeg.exe` cạnh `main.py`

## Cài đặt

```bash
git clone https://github.com/DiepTuHuy/fia_robot.git
cd fia_robot
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Tạo file `.env` ở thư mục gốc:

```env
GEMINI_API_KEY="key_cua_ban"
```

File `.env` đã nằm trong `.gitignore`. Không commit API key.

## Sử dụng

```bash
python main.py
```

| Thao tác | Kết quả |
|---|---|
| `Space` | Bắt đầu nghe; dừng sau 8 giây nếu không có tiếng nói |
| Kéo chuột trái | Di chuyển cửa sổ |
| `Esc` | Thoát |

Ví dụ câu lệnh: "Mở bài Lạc Trôi", "Tăng âm lượng", "Dừng nhạc".

## Kiến trúc

Ứng dụng là một tiến trình Python. Luồng chính vẽ mắt ở tối đa 60 FPS; hội thoại, camera và TTS chạy ở các luồng riêng.

```mermaid
flowchart LR
    Mic[Micro] --> VAD[voice/vad_mic.py]
    VAD --> STT[Google Speech Recognition]
    STT --> Brain[robot/brain.py]
    Brain <--> Gemini[Gemini 2.5 Flash]
    Brain -->|Lời nói| TTS[voice/text_to_speech.py]
    Brain -->|Cảm xúc| Eyes[assets/eyes.py]
    Brain -->|Lệnh nhạc| Music[actions/music_player.py]
    Webcam --> Face[face/face_detector.py]
    Face -->|Có hoặc mất khuôn mặt| Eyes
    TTS --> Speaker[Loa]
    Music --> Speaker
    Eyes --> Window[Cửa sổ pygame]
```

`main.py` nối các module trên với nhau.

### Thẻ điều khiển

Gemini trả lời theo dạng stream và chèn thẻ vào câu trả lời. `robot/brain.py` tách thẻ khỏi lời nói trước khi gửi sang TTS.

| Thẻ | Tác dụng |
|---|---|
| `[STATIC]` | Mắt `idle` |
| `[EXCITED]` | Mắt `happy` |
| `[SAD]` | Mắt `sad` |
| `[ANGER]` | Mắt `angry` |
| `[DISDAIN]` | Mắt `disdain` |
| `[PLAY_MUSIC: tên bài]` | Tìm và phát bài hát |
| `[STOP_MUSIC]` | Dừng nhạc |
| `[VOL: UP]`, `[VOL: DOWN]` | Tăng hoặc giảm âm lượng nhạc 20% |

### Animation mắt

Mỗi trạng thái có ba video trong `assets/eyes/`: `<tên>_intro.mp4`, `<tên>_loop.mp4` và `<tên>_outro.mp4`. Chương trình nạp toàn bộ khung hình vào RAM lúc khởi động (khoảng 217 MB).

## Cấu trúc thư mục

```text
fia_robot/
├── main.py              # Điểm khởi chạy, vòng lặp chính, luồng hội thoại
├── config.py            # Kích thước màn hình, FPS, đọc .env
├── actions/             # Phát nhạc
├── assets/              # Mã animation và video mắt
├── face/                # Phát hiện khuôn mặt bằng OpenCV
├── hardware/            # Chỗ dành cho phần cứng, hiện để trống
├── robot/               # Kết nối Gemini, tách thẻ
├── utils/               # Log, timer, ghim cửa sổ
├── voice/               # Thu âm, STT, TTS
├── extract_frame.py     # Tách khung hình từ video
└── test_face.py         # Kiểm tra thư viện face_recognition
```

## Dữ liệu gửi ra ngoài

- Bản ghi giọng nói được gửi tới Google Speech Recognition.
- Nội dung câu nói được gửi tới Gemini.
- Câu trả lời được gửi tới dịch vụ giọng đọc của Microsoft Edge.
- Tên bài hát được dùng để tìm trên YouTube.

Hình ảnh webcam được xử lý trên máy và không được lưu lại.

## Lộ trình

- [ ] Chạy trên macOS
- [ ] Cải thiện nhận dạng tiếng Việt có xen từ tiếng Anh
- [ ] Thêm cảm xúc và animation mắt
- [ ] Điều khiển phần cứng

## Đóng góp

Tạo nhánh từ `main`, commit thay đổi rồi mở pull request. Khi báo lỗi, hãy ghi hệ điều hành, phiên bản Python và log trong terminal.

## Giấy phép

Repo chưa có file giấy phép.
