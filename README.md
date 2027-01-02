# Fia Robot

Fia là robot để bàn nói tiếng Việt. Bản hiện tại chạy trên máy tính: một cửa sổ nhỏ hiển thị khuôn mặt, webcam phát hiện khuôn mặt, micro nghe câu hỏi và Gemini trả lời bằng giọng nói.

<img src="docs/images/fia-front.png" alt="Ảnh ý tưởng thiết kế robot Fia" width="320">

Ảnh trên là ý tưởng thiết kế. Repo chưa có mã điều khiển phần cứng.

## Tính năng

- Trò chuyện bằng tiếng Việt, tự ngừng thu âm khi người dùng nói xong
- Ngắt lời Fia bằng phím `Space`
- 148 cảm xúc và hoạt động vẽ bằng code, nét theo đúng số pixel của màn hình, kể cả Retina
- Mỗi cảm xúc có nhiều dáng và cử chỉ, đổi ngẫu nhiên nên không lặp lại y hệt
- Được vuốt ve, chọc, lắc bằng chuột; mắt nhìn theo con trỏ
- Lúc rảnh tự ăn, uống, đọc sách, chơi game, đuổi bướm; để yên 3 phút thì chán, ngáp rồi ngủ
- Khuôn mặt đổi chuyển động khi nghe, nghĩ, nói và khi có nhạc
- Phản ứng khi webcam thấy hoặc mất khuôn mặt
- Phát nhạc từ YouTube, tăng giảm âm lượng nhạc bằng giọng nói
- Tiếng kêu riêng cho từng cảm xúc, tổng hợp bằng code; nhai, hắt xì, bóng nảy khớp với hình
- Cửa sổ không viền, luôn nằm trên cùng, kéo được bằng chuột

![24 trong số 148 cảm xúc của Fia](docs/images/emotions.gif)

## Xem thử khuôn mặt

Không cần API key, micro hay camera. Làm phần [Cài đặt](#cài-đặt) (bỏ qua mục Cấu hình), rồi chạy:

```bash
python -m fia.demo
```

Tên cảm xúc hiện trong terminal. Để nuôi Fia như thú cưng thay vì xem lần lượt:

```bash
python -m fia.demo --pet
```

| Phím | Kết quả |
|---|---|
| `Trái`, `Phải` | Đổi cảm xúc |
| `Lên`, `Xuống` | Nhảy 10 cảm xúc |
| `P` | Bật hoặc tắt chế độ nuôi |
| `Space` | Bật hoặc tắt tự chuyển |
| `M` | Tắt hoặc bật tiếng kêu |
| `V` | Nghe thử giọng nói (cần Internet, không cần API key) |
| `L`, `T`, `S` | Thử trạng thái nghe, nghĩ, nói |
| `Esc` | Thoát |

Trong chế độ nuôi, và cả khi chạy ứng dụng chính:

| Chuột | Fia |
|---|---|
| Rê qua lại trên mặt | Thích được vuốt, vuốt càng lâu càng thích |
| Bấm | Bị chọc: ngạc nhiên, cười, rồi bực dần. Vuốt ve thì hết giận |
| Giữ và lắc cửa sổ | Chóng mặt |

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

Lấy API key:

1. Đăng nhập [Google AI Studio](https://aistudio.google.com/apikey) bằng tài khoản Google.
2. Bấm nút tạo API key và sao chép key.

Tạo file `.env` ở thư mục gốc của repo:

```env
GEMINI_API_KEY="key_cua_ban"
```

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `GEMINI_API_KEY` | (bắt buộc) | Key của Gemini |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Model dùng để trò chuyện |
| `FIA_STT` | `google` | Bộ nhận dạng giọng nói: `google` hoặc `gemini`. Thử `gemini` nếu hay nói xen tiếng Anh |
| `FIA_SOUND_VOLUME` | `60` | Độ to của tiếng kêu, từ 0 đến 100; `0` là tắt |
| `FIA_WINDOW_SIZE` | `240` | Cạnh cửa sổ, tính bằng pixel |

File `.env` đã nằm trong `.gitignore`. Không commit API key.

## Sử dụng

```bash
python -m fia
```

| Thao tác | Kết quả |
|---|---|
| `Space` | Bắt đầu nghe, hoặc ngắt lời khi Fia đang nói. Dừng sau 8 giây nếu không có tiếng nói |
| `M` | Tắt hoặc bật tiếng kêu |
| Kéo chuột trái | Di chuyển cửa sổ |
| `Esc` | Thoát |

Ví dụ câu lệnh: "Mở bài Lạc Trôi", "Tăng âm lượng", "Dừng nhạc".

## Kiến trúc

Repo là monorepo: ứng dụng nằm trong `apps/`, tài nguyên hình ảnh nằm trong `assets/` và `docs/`. Mã của `apps/desktop` chia thành bốn tầng. Tầng trên được gọi tầng dưới, tầng dưới không gọi ngược lên; `tests/test_architecture.py` kiểm tra quy tắc này.

```mermaid
flowchart TD
    subgraph P[presentation: giao diện]
        App[app.py] --> Face[face.py]
        Face --> Expressions[expressions.py]
        Face --> Acting[acting.py]
        Face --> Props[props.py]
        App --> Touch[touch.py]
        App --> Window[window.py]
    end
    subgraph A[application: xử lý]
        Conversation[conversation.py] --> Parser[reply_parser.py]
        Conversation --> Sentences[sentences.py]
        Conversation --> Mood[mood.py]
        Vocalizer[vocalizer.py]
    end
    subgraph S[services: dịch vụ]
        Chat[chat.py]
        STT[speech_to_text.py]
        TTS[text_to_speech.py]
        Music[music_player.py]
        Sounds[sound_effects.py] --> Bank[sound_bank.py]
        Bank --> Synth[synth.py]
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
| `[HAPPY]`, `[LOVE]`, `[ANGRY]`... | Đổi cảm xúc; tên thẻ là tên cảm xúc viết hoa |
| `[PLAY_MUSIC: tên bài]` | Tìm và phát bài hát |
| `[STOP_MUSIC]` | Dừng nhạc |
| `[VOL: UP]`, `[VOL: DOWN]` | Tăng hoặc giảm âm lượng nhạc 20% |

### Khuôn mặt

Khuôn mặt được vẽ trực tiếp, không dùng video hay ảnh. Mỗi cảm xúc trong `expressions.py` gồm:

- Hình dáng: 46 thông số như độ rộng mắt, độ khép và độ nghiêng của mí, màu, miệng.
- Chuyển động: một hàm theo thời gian, ví dụ nhún khi vui hoặc run khi sợ.
- Phong cách: vui, buồn, giận, sợ... quyết định Fia hay làm dáng và cử chỉ nào. Các phong cách nằm trong `acting.py`.
- Dáng riêng: các biến tấu chỉ cảm xúc đó có, ví dụ mắt trái tim khép lại thành mắt cười.
- Chi tiết phụ: tim bay, nước mắt, mũ, tai mèo, đồ ăn... vẽ trong `props.py`.

`face.py` nối mỗi thông số với một lò xo kéo về giá trị của cảm xúc hiện tại. Khi cảm xúc đổi giữa chừng, khuôn mặt đi tiếp từ hình dáng đang có.

### Tiếng kêu

Fia không dùng file ghi âm. `synth.py` tạo giọng kêu và tiếng động bằng numpy. `sound_bank.py` mô tả mỗi cảm xúc kêu thế nào; mỗi lần kêu, cao độ và nhịp thay đổi một chút. `vocalizer.py` chọn lúc kêu, và giữ im lặng khi Fia đang nghe, đang nói hoặc đang phát nhạc.

### Thêm cảm xúc mới

1. Thêm tên và nghĩa tiếng Việt vào `CATALOG` trong `emotion.py`. Thẻ cho Gemini được tạo từ danh sách này.
2. Mô tả bằng `_add(...)` trong `expressions.py`.
3. Thêm tiếng kêu vào `VOICES` hoặc `CUES` trong `sound_bank.py`.
4. Xem kết quả bằng `python -m fia.demo`.

## Cấu trúc thư mục

```text
fia_robot/
├── apps/
│   └── desktop/             # Ứng dụng cho Windows và macOS
│       ├── pyproject.toml
│       ├── src/fia/
│       │   ├── __main__.py  # Điểm khởi chạy
│       │   ├── demo.py      # Xem thử khuôn mặt
│       │   ├── config.py
│       │   ├── emotion.py
│       │   ├── log.py
│       │   ├── presentation/
│       │   ├── application/
│       │   ├── services/
│       │   └── devices/
│       └── tests/
├── assets/
│   ├── eyes/                # Video mắt của bản cũ, ứng dụng không dùng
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

- [ ] Nhận diện từng người
- [ ] Điều khiển phần cứng

## Đóng góp

Tạo nhánh từ `main`, commit thay đổi rồi mở pull request. Khi báo lỗi, hãy ghi hệ điều hành, phiên bản Python và log trong terminal.

## Giấy phép

Repo chưa có file giấy phép.
