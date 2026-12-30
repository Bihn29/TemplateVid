# Dựng bằng TemplateVid

Chạy từ thư mục dự án đang làm. Thay S bằng đường dẫn thư mục Skill và dùng cùng Python 3.10+ trong suốt phiên. Cần Node.js 18+, npm, FFmpeg và FFprobe trên PATH. Dùng Chrome, Edge hoặc Chromium. Môi trường không có các thành phần này cần được chuẩn bị trước hoặc chuyển sang một công cụ dựng tương đương. Không tự chạy trình cài hệ thống.

    python -B -X utf8 "S/scripts/run.py" doctor
    python -B -X utf8 "S/scripts/run.py" check
    python -B -X utf8 "S/scripts/run.py" setup
    python -B -X utf8 "S/scripts/run.py" setup --offline --cache-dir <thu-muc-cache>

`doctor` chỉ chẩn đoán môi trường (Python, Node, npm, FFmpeg, FFprobe, trình duyệt/Chromium, phông chữ, quyền ghi, dung lượng ổ đĩa, bản cài) mà không tạo tệp hay tải gói. Nếu `check` đã thành công thì bỏ qua `setup`. `setup` có thể tải gói npm đã khóa phiên bản và Chromium khi thiếu trình duyệt; dùng `--offline` (kèm `--cache-dir` hoặc `npm_config_cache`/`PLAYWRIGHT_BROWSERS_PATH`) để cài hoàn toàn ngoại tuyến mà không tải mạng. Chỉ dùng mạng khi được phép. Gói nằm trong `.templatevid` của dự án. Không yêu cầu khóa API. Tạo một thư mục công việc mới cho mỗi nội dung, ví dụ `outputs/cau-chuyen/source`.

## Đầu vào

Viết `project.json` bằng UTF-8 trong thư mục công việc. Mốc tính bằng giây. Cảnh đầu bắt đầu tại 0. Mỗi thời điểm là duy nhất. Không cần đúng bốn cảnh.

```json
{
  "template": "san-khau-giay",
  "seconds": 12,
  "aspect": "9:16",
  "fps": 30,
  "html": "film.html",
  "scenes": [
    {"start": 0, "title": "Chiếc lá", "caption": "Một chiếc lá rời cành."},
    {"start": 6, "caption": "Gió đưa nó qua dòng suối."}
  ]
}
```

### Âm thanh đa nguồn & chuẩn hóa LUFS hai lượt

- Mặc định dùng **giọng có sẵn của AI** hoặc **tệp âm thanh bên ngoài người dùng cung cấp** (`.wav`, `.mp3`, `.m4a`, `.aac`, `.ogg`, `.opus`, `.flac`, `.webm`). Trình dựng chỉ đọc âm thanh cục bộ và mặc định không thêm nhạc. Nếu người dùng chọn Edge TTS và cho phép gửi lời đọc đến Microsoft, thực hiện bước tạo bản thu riêng theo [hướng dẫn giọng đọc](../SKILL.md#giọng-đọc-dùng-trong-video) trước khi dựng.
- `audio`: chuỗi đường dẫn hoặc đối tượng `{"path": "voice.wav", "source": "user"|"ai", "trimStart": 0, "trimEnd": 8.5, "gain": 1.0}`. Tệp `audio` gốc phải vừa trong `seconds` ban đầu.
- `scenes[].voice`: chuỗi đường dẫn, đối tượng mô tả, hoặc mảng nhiều đoạn (tự nối tuần tự theo `voiceClipGap`). `run.py` mặc định tự đo thời lượng giọng thực tế (giữ nguyên âm cuối), căn lại mốc `start` và trộn ra `audio-mix.m4a` (nếu trùng đường dẫn nguồn sẽ tự thêm hậu tố như `audio-mix-1.m4a`); khi `"syncVoice": false`, giữ nguyên mốc cảnh và tính thời lượng theo đoạn kết thúc muộn nhất.
- `voiceSegments`: mảng đoạn giọng cấp dự án `[{"path": "...", "start": 0.5, "scene": 0, "source": "user"|"ai", "words": [...]}]`.
- `autoSfx` / `sfx`: **17 hiệu ứng âm thanh thủ tục ngoại tuyến** (`whoosh`, `soft-whoosh`, `pop`, `click`, `tick`, `chime`, `rise`, `paper`, `keystroke`, `marker`, `riser`, `sub_drop`, `radar_ping`, `data_tick`, `glitch`, `shutter`, `stamp`; hỗ trợ alias `paper_flip`, `ui_click`, `typewriter`, `highlighter`, `impact`, `stomp`), tự hạ mức trần dưới lời kể.
- `bgm` (**tùy chọn, mặc định tắt**): chọn 1 trong **6 nền nhạc thủ tục** (`editorial_pulse`, `minimal_pad`, `cyber_grid`, `docu_drone`, `bento_warm`, `finance_drive`) hoặc tệp âm thanh cục bộ (`{"path": "music.mp3", "gain": 0.25, "duckDb": -9.0}`). Khi có lời đọc, bộ trộn chạy **sidechain ducking thật** (mặc định `-9 dB`, attack `40ms`, release `280ms`) và ghi báo cáo vào `bgmReport` trong `render-report.json`.
- **FFmpeg `loudnorm` hai lượt có kiểm tra:** mặc định bật (`targetI: -16.0`, `targetTP: -1.5`, `targetLRA: 11.0`), tự khóa số mẫu PCM sau lượt 2 để giữ nguyên thời lượng và độ đồng bộ timeline, sau đó đo kiểm lại LUFS/True Peak trên tệp đích. Chỉ có `audio` gốc cũng được chuẩn hóa sang `audio-norm.m4a` trong thư mục đích, **không sửa hoặc ghi đè tệp nguồn**. Có thể tùy chỉnh bằng `"loudnorm": {"targetI": -16, "targetTP": -1.5, "targetLRA": 11}` hoặc `"loudnorm": false`.

### Phụ đề từng từ & xuất SRT / VTT UTF-8 tự động

- Khi có lời (`caption`, `subtitle`, `narration`) hoặc `words`/`wordTimestamps`, `run.py` tự động tạo `subtitles.srt`, `subtitles.vtt` và `subtitles.json` UTF-8 và kiểm tra nghiêm ngặt (không chồng mốc, không tràn dòng/ký tự, khớp thời lượng video).
- Ưu tiên **timestamps thật** qua `scenes[].words`, `job.words` / `job.wordTimestamps` (mảng trực tiếp hoặc tệp JSON/JSONL/Whisper segments). Khi tệp giọng đi kèm mốc từ, hệ thống **không tự cắt khoảng lặng (`trimSilence`)** để tránh lệch timestamps (đặt tường minh `trimSilence: true` cùng `words` sẽ bị từ chối). Khi dùng `trimStart`/`trimEnd` cùng mốc từ, mốc từ được tự động dịch theo `-trimStart` hoặc bị từ chối nếu có từ nằm ngoài đoạn cắt. Khi thiếu timestamps thật, tự chuyển sang **fallback ước lượng** theo độ dài từ và dấu câu tiếng Việt, và **ghi rõ `timingMode: "estimated"` hoặc `"mixed"`** trong log, `WEBVTT NOTE`, `subtitles.json` và `render-report.json`.
- `render.cjs` tự động highlight từng từ đang đọc trên khung phụ đề khớp với thời điểm âm thanh. Giới hạn mặc định: `36` ký tự/dòng (`9:16`) và `52` ký tự/dòng (`16:9`), tối đa `2` dòng/cụm.

### Storyboard khóa nhân vật & duyệt 2 bước

- Khai báo `storyboard` (đối tượng hoặc đường dẫn JSON) gồm `characters[]` (`id`, `name`, `silhouette`, `palette`, `outfit`, `props`, `facing`, `forbiddenDrift`) và `scenes[]` (`characterIds`, `action`, `camera`, `lighting`, `visualDelta`).
- Kiểm tra và xuất `storyboard.md` + `storyboard.json` bằng:

      python -B "S/scripts/run.py" storyboard outputs/cau-chuyen/source/project.json --out outputs/cau-chuyen

- Hệ thống tự từ chối nếu cảnh tham chiếu nhân vật chưa khóa hoặc tự ý đổi `palette`/`silhouette` (trừ khi khai báo `intentionalChange: true` kèm `changeReason`).
- Khi bật `--review` (hoặc `storyboard.approval.requireApproval: true`), bắt buộc đi qua 2 bước duyệt gắn mã băm SHA-256 của storyboard, tệp nguồn và toàn bộ ảnh `scene-N.jpg`:
  1. `run.py review ... --review` dừng chờ duyệt kịch bản & khóa nhân vật (`approval.json`). Duyệt bằng `run.py approve <out> --stage script` (bắt buộc đã có `storyboard.json` và `storyboard.md` hợp lệ).
  2. Chạy lại `run.py review ... --review` để xuất đủ `scene-N.jpg`, sau đó mới được duyệt `run.py approve <out> --stage frames` rồi `run.py render ... --review`.
  - Mọi thay đổi ở kịch bản, `film.html`, âm thanh, mốc từ, tỷ lệ hoặc ảnh xem trước đều tự làm hết hiệu lực bản duyệt cũ. Một khi thư mục đầu ra đã ghi `reviewRequired: true`, bỏ cờ `--review` cũng không bỏ qua được cổng duyệt.

## Tạo hình theo mẫu & Reflow ngang / dọc thật

Tự viết `film.html`. Chỉ chạy nguồn đã đọc và tin cậy. Trình dựng nạp trang cục bộ cô lập kết nối mạng, cung cấp:
- `window.TV.project`, `window.TV.style`, `window.TV.palette`, `window.TV.typography`, `window.TV.pacing`, `window.TV.audio`
- `window.TV.layout` (`aspect`, `orientation`, `arrangement`: `"stack"` cho `9:16` / `"split"` cho `16:9`, `safe`, `titleBox`, `heroBox`, `detailBox`, `captionBox`)
- `window.TV.storyboard`, `window.TV.characters` (`list`, `map`), `window.TV.subtitles`

Dùng `/core/runtime/reflow.js` (`computeReflowLayout`, `fitContain`, `layoutGrid`, `resolveAspectDimensions`) để bố cục tự chuyển thật giữa dọc và ngang mà **không kéo méo tỷ lệ** (trình dựng sẽ chặn nếu tỷ lệ buffer canvas hoặc CSS lệch quá `0.02`). Trả khung qua `<canvas id="film">` hoặc `explainer-canvas`. Mỗi lần gọi `window.render(t)` phải vẽ lại toàn bộ xác định theo `t`.

```html
<canvas id="film"></canvas>
<script type="module">
import {smoothstep} from '/core/runtime/motion.js';
import {fitContain} from '/core/runtime/reflow.js';
const {width: w, height: h, seconds} = window.TV.project;
const layout = window.TV.layout;
const canvas = document.getElementById('film');
canvas.width = w; canvas.height = h;
const ctx = canvas.getContext('2d');
window.render = t => {
  const p = smoothstep(0, seconds, t);
  ctx.clearRect(0, 0, w, h);
  // Dàn cảnh theo layout.arrangement ('stack' dọc / 'split' ngang) và layout.heroBox / layout.detailBox.
};
</script>
```

Có thể xuất cả dọc lẫn ngang từ một `project.json`:
- `--aspect 9:16` hoặc `--aspect 16:9`: xuất vào `<out>/`.
- `--aspect both`: xuất đồng thời `<out>/9x16/` và `<out>/16x9/`, dùng chung một đường âm thanh đã chuẩn hóa.

## Kiểm thử, thumbnail và xuất

    python -B "S/scripts/run.py" review outputs/cau-chuyen/source/project.json --out outputs/cau-chuyen
    python -B "S/scripts/run.py" render outputs/cau-chuyen/source/project.json --out outputs/cau-chuyen
    python -B "S/scripts/run.py" render outputs/cau-chuyen/source/project.json --out outputs/cau-chuyen-both --aspect both
    python -B "S/scripts/run.py" thumbnail outputs/cau-chuyen/video.mp4 --out outputs/cau-chuyen/thumbnail-custom.jpg
    python -B "S/scripts/run.py" thumb-pack --topic "Chủ đề video" --template vox-halftone --badge "1080P" --out outputs/cau-chuyen-thumb --jpg

- `review` kiểm tra tự động chữ DOM, chữ Canvas và chống kéo méo ở các mốc **đầu / giữa / cuối** mỗi cảnh rồi tạo `scene-N.jpg` ở giữa mỗi cảnh để kiểm tra bằng mắt trước khi xuất.
- `render` dựng `video.mp4`, chạy `scripts/qa.py` kiểm tra giải mã, kích thước, thời lượng, màn hình đen, đứng hình và đường âm thanh/im lặng khi có lời, tự động xuất `thumbnail.jpg` + `thumbnail.json` từ khung phù hợp không đen, và ghi tổng hợp vào `render-report.json`.
- Với cảnh tĩnh chủ động (thẻ nghỉ, bảng tóm tắt cố định), đặt `"static": true` trên phần tử `scenes[]` tương ứng hoặc `"allowStatic": true` ở cấp dự án để tránh báo nhầm đứng hình.
- **Vòng tự sửa QA hữu hạn (tối đa 3 vòng):** khi `review` hoặc `render` báo lỗi QA, sửa đúng nguyên nhân (bố cục chữ, chuyển động, thời lượng, đường tiếng hoặc tỷ lệ khung) rồi kiểm tra lại, **tối đa 3 vòng**. Nếu sau 3 vòng vẫn thất bại, dừng lại báo rõ log lỗi.
- **Không ghi đè & khóa đường dẫn thumbnail:** nếu `video.mp4` hoặc tệp ảnh bìa đã tồn tại trong thư mục đích (hoặc trong thư mục `9x16/` / `16x9/` khi dùng `--aspect both`), `run.py` sẽ từ chối. Tên tệp `thumbnail.file` phải nằm trực tiếp trong thư mục đầu ra (không đường dẫn con/`..`/symlink) và không được trùng các tệp được bảo vệ (`scene-*.jpg`, `video.mp4`, `thumbnail.json`, `storyboard.*`, `subtitles.*`, `approval.json`, `render-report.json`, `audio-*`).
