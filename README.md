# Fia Robot

Fia là robot để bàn nói tiếng Việt. Bản hiện tại chạy trên máy tính: một cửa sổ 240x240 pixel hiển thị đôi mắt, webcam phát hiện khuôn mặt, micro nghe câu hỏi và Gemini trả lời bằng giọng nói.

<img src="docs/images/fia-front.png" alt="Ảnh ý tưởng thiết kế robot Fia" width="320">

Ảnh trên là ý tưởng thiết kế. Repo chưa có mã điều khiển phần cứng.

## Tính năng

- Trò chuyện bằng tiếng Việt, tự ngừng thu âm khi người dùng nói xong
- Ngắt lời Fia bằng phím `Space`
- 6 cảm xúc: `idle`, `happy`, `sad`, `scare`, `angry`, `disdain`
- Mắt chớp và liếc ngẫu nhiên, đổi chuyển động khi nghe, nghĩ và nói
- Phản ứng khi webcam thấy hoặc mất khuôn mặt
- Phát nhạc từ YouTube, tăng giảm âm lượng nhạc bằng giọng nói
- Cửa sổ không viền, luôn nằm trên cùng, kéo được bằng chuột

## Yêu cầu

- Windows, hoặc macOS 13 trở lên (chip Apple và Intel)
- Python 3.10 đến 3.13
- Micro, loa, webcam và kết nối Internet
- [Gemini API key](https://aistudio.google.com/apikey)
- [FFmpeg](https://ffmpeg.org/download.html) nếu muốn phát nhạc

## Cài đặt

### macOS

```bash
brew install python@3.12 ffmpeg flac
git clone https://github.com/DiepTuHuy/fia_robot.git
cd fia_robot
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e apps/desktop
```

Lần chạy đầu, macOS hỏi quyền dùng micro và camera cho ứng dụng terminal. Nếu lỡ từ chối, bật lại trong System Settings > Privacy & Security, rồi mở lại terminal.

### Windows

```bash
git clone https://github.com/DiepTuHuy/fia_robot.git
cd fia_robot
python -m venv .venv
.venv\Scripts\activate
pip install -e apps/desktop
```

Để phát nhạc, thêm FFmpeg vào `PATH` hoặc đặt `ffmpeg.exe` ở thư mục gốc của repo.

### Cấu hình

Tạo file `.env` ở thư mục gốc của repo:

```env
GEMINI_API_KEY="key_cua_ban"
```

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `GEMINI_API_KEY` | (bắt buộc) | Key của Gemini |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Model dùng để trò chuyện |
| `FIA_STT` | `google` | Bộ nhận dạng giọng nói: `google` hoặc `gemini`. Thử `gemini` nếu hay nói xen tiếng Anh |

File `.env` đã nằm trong `.gitignore`. Không commit API key.

## Sử dụng

```bash
python -m fia
```

| Thao tác | Kết quả |
|---|---|
| `Space` | Bắt đầu nghe, hoặc ngắt lời khi Fia đang nói. Dừng sau 8 giây nếu không có tiếng nói |
| Kéo chuột trái | Di chuyển cửa sổ |
| `Esc` | Thoát |

Ví dụ câu lệnh: "Mở bài Lạc Trôi", "Tăng âm lượng", "Dừng nhạc".

## Kiến trúc

Repo là monorepo: ứng dụng nằm trong `apps/`, tài nguyên dùng chung nằm trong `assets/`. Mã của `apps/desktop` chia thành bốn tầng. Tầng trên được gọi tầng dưới, tầng dưới không gọi ngược lên; `tests/test_architecture.py` kiểm tra quy tắc này.

```mermaid
flowchart TD
    subgraph P[presentation: giao diện]
        App[app.py] --> Eyes[eyes.py]
        App --> Window[window.py]
    end
    subgraph A[application: xử lý]
        Conversation[conversation.py] --> Parser[reply_parser.py]
        Conversation --> Sentences[sentences.py]
        Conversation --> Mood[mood.py]
    end
    subgraph S[services: dịch vụ]
        Chat[chat.py]
        STT[speech_to_text.py]
        TTS[text_to_speech.py]
        Music[music_player.py]
    end
    subgraph D[devices: thiết bị]
        Mic[microphone.py]
        Camera[camera.py]
    end
    P --> A
    A --> S
    A --> D
```

`__main__.py` tạo các đối tượng của từng tầng và nối chúng với nhau.

### Một lượt hội thoại

1. `microphone.py` thu âm và dừng khi người dùng im lặng 0,75 giây.
2. `speech_to_text.py` chuyển bản ghi thành chữ.
3. `chat.py` gửi câu hỏi tới Gemini và nhận câu trả lời theo từng đoạn.
4. `reply_parser.py` tách lời nói, cảm xúc và lệnh.
5. `text_to_speech.py` đọc từng câu, đồng thời chuẩn bị câu kế tiếp.

### Thẻ điều khiển

Gemini chèn thẻ vào câu trả lời. Fia không đọc các thẻ này thành tiếng.

| Thẻ | Tác dụng |
|---|---|
| `[STATIC]` | Cảm xúc `idle` |
| `[EXCITED]` | Cảm xúc `happy` |
| `[SAD]` | Cảm xúc `sad` |
| `[ANGER]` | Cảm xúc `angry` |
| `[DISDAIN]` | Cảm xúc `disdain` |
| `[PLAY_MUSIC: tên bài]` | Tìm và phát bài hát |
| `[STOP_MUSIC]` | Dừng nhạc |
| `[VOL: UP]`, `[VOL: DOWN]` | Tăng hoặc giảm âm lượng nhạc 20% |

### Animation mắt

Mỗi cảm xúc có ba video 60 FPS trong `assets/eyes/`: `<tên>_intro.mp4`, `<tên>_loop.mp4` và `<tên>_outro.mp4`. Để thêm cảm xúc mới:

1. Tạo ba video. Intro bắt đầu và outro kết thúc ở mắt mở bình thường; outro bắt đầu từ khung đầu của loop.
2. Thêm tên vào `emotion.py`.
3. Thêm thẻ vào `reply_parser.py` và `SYSTEM_INSTRUCTION` trong `chat.py`.

## Cấu trúc thư mục

```text
fia_robot/
├── apps/
│   └── desktop/             # Ứng dụng cho Windows và macOS
│       ├── pyproject.toml
│       ├── src/fia/
│       │   ├── __main__.py  # Điểm khởi chạy
│       │   ├── config.py
│       │   ├── emotion.py
│       │   ├── log.py
│       │   ├── presentation/
│       │   ├── application/
│       │   ├── services/
│       │   └── devices/
│       └── tests/
├── assets/
│   ├── eyes/                # Video animation đang dùng
│   └── eyes_frames/         # Ảnh PNG của bản cũ, ứng dụng không dùng
├── docs/
└── tools/                   # Script phụ, không thuộc ứng dụng
```

## Chạy test

```bash
pip install -e "apps/desktop[dev]"
python -m pytest apps/desktop
```

GitHub Actions chạy bộ test này trên macOS, Windows và Ubuntu mỗi khi push.

## Dữ liệu gửi ra ngoài

- Bản ghi giọng nói được gửi tới Google Speech Recognition, hoặc tới Gemini nếu đặt `FIA_STT="gemini"`.
- Nội dung câu nói được gửi tới Gemini.
- Câu trả lời được gửi tới dịch vụ giọng đọc của Microsoft Edge.
- Tên bài hát được dùng để tìm trên YouTube.

Hình ảnh webcam được xử lý trên máy và không được lưu lại.

## Lộ trình

- [ ] Thêm cảm xúc và animation mắt
- [ ] Nhận diện từng người
- [ ] Điều khiển phần cứng

## Đóng góp

Tạo nhánh từ `main`, commit thay đổi rồi mở pull request. Khi báo lỗi, hãy ghi hệ điều hành, phiên bản Python và log trong terminal.

## Giấy phép

Repo chưa có file giấy phép.
