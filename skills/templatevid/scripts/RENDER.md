# Dựng bằng TemplateVid

Chạy từ thư mục dự án đang làm. Thay S bằng đường dẫn thư mục Skill và dùng cùng Python 3.10+ trong suốt phiên. Cần Node.js 18+, npm, FFmpeg và FFprobe trên PATH. Dùng Chrome, Edge hoặc Chromium. Môi trường không có các thành phần này cần được chuẩn bị trước hoặc chuyển sang một công cụ dựng tương đương. Không tự chạy trình cài hệ thống.

    python -B "S/scripts/run.py" check
    python -B "S/scripts/run.py" setup

Nếu check đã thành công thì bỏ qua setup. Setup có thể tải gói npm đã khóa phiên bản và Chromium khi thiếu trình duyệt. Chỉ dùng khi được phép truy cập mạng. Gói nằm trong .templatevid của dự án. Không yêu cầu khóa API. Tạo một thư mục công việc mới cho mỗi nội dung, ví dụ outputs/cau-chuyen/source.

## Đầu vào

Viết project.json bằng UTF-8 trong thư mục công việc. Mốc tính bằng giây. Cảnh đầu bắt đầu tại 0. Mỗi thời điểm là duy nhất. Không cần đúng bốn cảnh.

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

Tùy chọn `audio` là đường dẫn đến tệp tiếng hoàn chỉnh đi cùng phim, tương đối với `project.json`. Nếu không có `audio`, `voice` từng cảnh hay hiệu ứng `sfx`/`autoSfx`, MP4 chỉ có hình. Tệp `audio` gốc phải vừa trong `seconds` ban đầu ngay cả khi trộn cùng `voice` hoặc hiệu ứng; nếu bị từ chối vì dài hơn phim, hãy tăng `seconds` trước. Không thêm `audio` khi người dùng muốn phim im lặng. Khi có giọng đọc từng cảnh, đặt trường `voice` trong từng phần tử của `scenes` (`"voice": "scene1.wav"`); các tệp `voice` riêng có thể mở rộng thời lượng phim (`seconds`), `run.py` mặc định tự đo thời lượng giọng thực tế (giữ nguyên âm cuối), căn lại mốc `start` và trộn ra `audio-mix.m4a` (nếu trùng đường dẫn nguồn với `audio-mix.m4a` sẽ tự chọn tệp có hậu tố như `audio-mix-1.m4a`); khi đặt `"syncVoice": false`, trình dựng giữ nguyên vị trí mốc cảnh và tính thời lượng theo đoạn giọng kết thúc muộn nhất. Có thể thêm hiệu ứng âm thanh tổng hợp ngoại tuyến bằng `"autoSfx": true` hoặc mảng `"sfx": [{"at": 4.0, "type": "whoosh", "gain": 0.35}]` (hỗ trợ `whoosh`, `soft-whoosh`, `pop`, `click`, `tick`, `chime`, `rise`, `paper`; mặc định hạ âm lượng dưới lời kể và không chèn nhạc nền). Đặt `width` và `height` theo đúng tỷ lệ nếu cần độ phân giải khác. Hỗ trợ 9:16 và 16:9. Khi thiết kế phụ đề riêng trong HTML, bỏ `caption` để không có hai lớp chữ. Có thể chia cảnh thành nhiều mốc phụ đề, dùng `t` tuyệt đối để hoạt ảnh không bị gián đoạn.

## Tạo hình theo mẫu

Tự viết film.html. Chỉ chạy nguồn đã đọc và tin cậy. Trình dựng nạp trang cục bộ cô lập kết nối mạng, cung cấp window.TV.project và gọi window.render(t) lần lượt. Trả khung qua canvas id film hoặc explainer-canvas. Mỗi lần gọi phải vẽ lại toàn bộ, không dùng thời gian thực hoặc số ngẫu nhiên không cố định. Nhúng tài sản được phép trong HTML bằng data URL. Dùng phông có dấu tiếng Việt. Bố trí vùng tựa phía trên, phụ đề ở dưới. Tỉ lệ và vị trí phụ thuộc khung hình. Đây là giao diện lập trình tối thiểu, hãy viết phần dàn cảnh thực sự trước khi xuất.

```html
<canvas id="film"></canvas>
<script type="module">
import {smoothstep, lerp} from '/core/runtime/motion.js';
const {width:w,height:h,seconds}=window.TV.project;
const canvas=document.getElementById('film');
canvas.width=w; canvas.height=h;
const ctx=canvas.getContext('2d');
window.render=t=>{
  const p=smoothstep(0,seconds,t);
  ctx.clearRect(0,0,w,h);
  // Vẽ phông, đối tượng, vật liệu, ánh sáng và chuyển động theo hồ sơ đã chọn.
};
</script>
```

Với Three.js, khai báo import map cho three trỏ tới /node_modules/three/build/three.module.js. Dùng mô hình có chiều sâu, camera và ánh sáng thật. Xem examples/titan.html để học cách nối runtime. Nếu dùng hoạt cảnh Titan cho chính mẫu macbook-3d-showcase, sao chép HTML và JSON ví dụ vào thư mục công việc, sửa brand, lời, phụ đề, thời lượng và hình theo nội dung. Không ghi đè bản mẫu.

## Kiểm thử và xuất

    python -B "S/scripts/run.py" review outputs/cau-chuyen/source/project.json --out outputs/cau-chuyen
    python -B "S/scripts/run.py" render outputs/cau-chuyen/source/project.json --out outputs/cau-chuyen

- `run.py` tự nạp `styles/<id>.json` an toàn và hợp nhất theo thứ tự ưu tiên: **dữ liệu dự án của người dùng > `styles/<id>.json` > mặc định `SKILL.md`** (không dùng `referenceDuration` ghi đè `seconds`), đồng thời phơi ra `window.TV.project`, `window.TV.style`, `window.TV.palette`, `window.TV.typography`, `window.TV.pacing` và `window.TV.audio`.
- `review` kiểm tra tự động chữ DOM và chữ Canvas ở các mốc **đầu / giữa / cuối** mỗi cảnh rồi tạo `scene-N.jpg` ở giữa mỗi cảnh để kiểm tra bằng mắt trước khi xuất. Chế độ duyệt (`--review`) dừng đúng 2 bước trong `SKILL.md`.
- `render` dựng `video.mp4` rồi chạy `scripts/qa.py` kiểm tra giải mã, kích thước, thời lượng, màn hình đen, đứng hình và đường âm thanh/im lặng khi có lời. Với cảnh tĩnh chủ động (thẻ nghỉ, bảng tóm tắt cố định), đặt `"static": true` trên phần tử `scenes[]` tương ứng hoặc `"allowStatic": true` ở cấp dự án để tránh báo nhầm đứng hình.
- **Vòng tự sửa QA hữu hạn (tối đa 3 vòng):** khi `review` hoặc `render` báo lỗi QA, sửa đúng nguyên nhân (bố cục chữ, chuyển động, thời lượng hoặc đường tiếng) rồi kiểm tra lại, **tối đa 3 vòng**. Nếu sau 3 vòng vẫn thất bại, dừng lại báo rõ log lỗi.
- **Không ghi đè:** nếu `video.mp4` đã tồn tại trong thư mục đích, `run.py` sẽ từ chối — luôn chọn `--out` mới để giữ nguyên bản đã duyệt.
