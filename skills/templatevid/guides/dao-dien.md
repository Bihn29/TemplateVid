# Hướng dẫn Đạo diễn Video (TemplateVid)

Tài liệu này quy định khung đạo diễn thực thi cho mọi video dựng bằng TemplateVid. Mục tiêu: mở đầu giữ người xem ngay từ 3 giây đầu, mỗi cảnh có thay đổi thị giác rõ ràng, nhân vật và phong cách nhất quán xuyên suốt, âm thanh rõ và không cắt âm cuối, bố cục hoạt động chuẩn trên cả `9:16` và `16:9`.

---

## 1. Cấu trúc 5 hồi chuẩn

### Video ngắn (15–60 giây)
| Hồi | Tỷ lệ thời lượng | Mục tiêu | Yêu cầu hình ảnh & nhịp |
| --- | --- | --- | --- |
| **Hồi 1 — Hook** | 0–3 giây (tối đa 12%) | Giữ chân và nêu câu hỏi/mâu thuẫn cốt lõi | Có chuyển động thị giác ngay khung `t = 0.0–0.4s`; cấm màn hình đen hoặc chỉ hiện chữ đứng yên. Xem `guides/hook-tieng-viet.md`. |
| **Hồi 2 — Bối cảnh / Xung đột** | 3–25% | Đặt vấn đề cụ thể, nhân vật hoặc vật thể trung tâm | Giới thiệu nhân vật theo đúng khóa trong `storyboard.characters`; tạo khoảng cách/tương phản giữa kỳ vọng và thực tế. |
| **Hồi 3 — Phát triển / Cơ chế** | 25–75% | Giải thích nguyên nhân, các bước, bằng chứng trực quan | **Mỗi 3–5 giây phải có `visualDelta` nhìn thấy được** (đổi lớp, đổi góc máy, bật chi tiết mới, di chuyển đối tượng, hiện số liệu). |
| **Hồi 4 — Cao trào / Bằng chứng** | 75–90% | Đúc kết nút thắt hoặc khoảnh khắc "ồ ra là vậy" | Nhấn tương phản màu `accent`, thu gọn chi tiết phụ để người xem tập trung vào 1 điểm nhìn duy nhất. |
| **Hồi 5 — Kết / Dư âm / CTA tự nhiên** | 90–100% | Khép lại trọn ý và gợi hành động vừa phải | Giữ khoảng thở cuối `0.25–0.40s` sau tiếng cuối cùng của lời dẫn để không bao giờ bị cắt âm cuối. |

### Video giải thích (60–180 giây)
Áp dụng cùng cấu trúc 5 hồi, trong đó **Hồi 3** được chia thành 2–4 tiểu cảnh (mỗi tiểu cảnh 10–25 giây, có tiêu đề ngắn 2–5 từ và 1 điểm nhấn thị giác duy nhất). Sau mỗi 20–30 giây cần một nhịp "tái neo" (đặt lại câu hỏi phụ hoặc đổi bố cục `stack` / `split` / cận cảnh) để tránh nhàm chán.

---

## 2. Dàn cảnh, máy quay và chống trình chiếu tĩnh

1. **Chuyển động xác định theo `t`**: mọi vị trí, góc xoay, độ mờ phải là hàm thuần của `t` (dùng `smoothstep`, `smootherstep`, `Easing`, `spring` trong `/core/runtime/motion.js`). Cấm `Math.random()` không hạt giống và cấm `Date.now()`.
2. **Parallax 2–3 lớp**: tách rõ hậu cảnh (tốc độ chậm 0.2–0.4×), trung cảnh/nhân vật (1.0×), tiền cảnh/hạt nhẹ (1.2–1.5×). Không để toàn bộ khung trượt phẳng như slide PowerPoint.
3. **Quy tắc màu 60–30–10 theo `styles/<id>.json`**:
   - **60%** nền chính (`palette.background`).
   - **30%** mặt phẳng, thẻ, rèm, bệ đỡ (`palette.surface`).
   - **10%** điểm nhấn chủ đạo (`palette.accent`) và từ khóa phụ đề đang đọc.
   - Giữ độ tương phản chữ/nền cao, không dùng màu tối lên nền tối.
4. **Cảnh tĩnh chủ động**: chỉ khi thật sự cần thẻ nghỉ hoặc bảng tóm tắt cố định mới được gắn `"static": true` trên phần tử `scenes[]` tương ứng để bộ QA FFmpeg không báo nhầm đứng hình. Các cảnh kể chuyện bình thường phải có chuyển động nhìn thấy được xuyên suốt.
5. **Chuyển cảnh có chủ đích**: ưu tiên chuyển cảnh phù hợp với `pacing.transition` trong `styles/<id>.json` (`smooth`, `morph`, `fade`, `cut`), tránh nhấp nháy khung đen kéo dài trên 0.2s.

---

## 3. Vùng an toàn (Safe Zones) & Reflow ngang / dọc thật

Mọi phần tử chữ quan trọng, nhân vật chính và phụ đề phải nằm gọn bên trong vùng an toàn:

| Tỷ lệ khung hình | Độ phân giải chuẩn | Lề trái / phải (`safeX`) | Lề đỉnh (`safeTop`) | Lề đáy (`safeBottom`) | Kiểu bố cục Reflow thật |
| --- | --- | --- | --- | --- | --- |
| **9:16 (Dọc)** | `1080×1920` | `72px` | `140px` | `220px` | `stack` — xếp dọc: tựa trên, hình chính giữa, chi tiết/phụ đề dưới |
| **16:9 (Ngang)** | `1920×1080` | `96px` | `72px` | `92px` | `split` — chia ngang: hình chính bên trái, luận điểm/chi tiết bên phải, phụ đề gọn đáy |

- Khi xuất ở độ phân giải nhỏ hơn (ví dụ `360×640` hoặc `640×360`), dùng `window.TV.layout` hoặc `/core/runtime/reflow.js` để co giãn tỷ lệ lề an toàn và bố cục tự động.
- **Cấm kéo méo tỷ lệ**: luôn đặt `canvas.width = width; canvas.height = height` đúng với `window.TV.project`. Dùng `fitContain(srcW, srcH, box)` để giữ nguyên tỷ lệ đối tượng (`scaleX === scaleY`). Trình dựng sẽ chặn ngay nếu phát hiện tỷ lệ canvas hoặc CSS bị kéo giãn.
- Từ cùng một `project.json`, có thể xuất cả dọc lẫn ngang bằng `--aspect 9:16`, `--aspect 16:9` hoặc `--aspect both`.

---

## 4. Khóa nhân vật xuyên cảnh (`storyboard`)

Mỗi video có nhân vật hoặc đối tượng dẫn chuyện lặp lại qua nhiều cảnh **phải** khai báo danh sách `storyboard.characters[]`:

- `id`: mã slug viết thường không dấu (`a-z0-9-`), duy nhất.
- `name`: tên gọi nhất quán.
- `role`: vai trò trong câu chuyện (nhân vật chính, đối trọng, vật dẫn...).
- `silhouette`: mô tả hình khối, tỷ lệ đầu/thân/tay chân hoặc dáng nhận diện cốt lõi.
- `palette`: tối thiểu 2 mã màu `#rrggbb` cố định.
- `outfit`: trang phục/vật liệu cố định.
- `props`: danh sách đạo cụ gắn liền.
- `facing`: hướng nhìn mặc định (`left`, `right`, `front`).
- `forbiddenDrift`: các sai lệch bị cấm (ví dụ: `"đổi màu áo"`, `"thay đổi tỷ lệ đầu"`).

Mỗi cảnh trong `storyboard.scenes[]` khai báo `characterIds`, `action`, `camera`, `lighting`, `visualDelta`.
- Cấm tự ý đổi `palette` hoặc `silhouette` của nhân vật giữa các cảnh.
- Nếu cốt truyện thật sự cần biến hình hoặc thay trang phục có chủ đích, phải khai báo trong `characterOverrides` kèm `"intentionalChange": true` và `"changeReason"` rõ ràng.
- Chạy `run.py storyboard project.json --out <dir>` để kiểm tra khóa nhân vật và xuất `storyboard.md` / `storyboard.json`.

---

## 5. Đạo diễn lời đọc, phụ đề và âm thanh tiếng Việt

1. **Tốc độ lời đọc tự nhiên**: trung bình **2,6–3,4 âm tiết/giây** (khoảng **10–14 tiếng mỗi 4 giây**). Không nhồi quá dày khiến phụ đề nhảy liên tục hoặc người xem không kịp đọc.
2. **Nhịp nghỉ giữa câu/cảnh**: đặt `voiceGap` trong khoảng **`0.25–0.45s`** và `voiceLeadIn` khoảng `0.15–0.30s`.
3. **Nguồn giọng đọc**: chỉ ưu tiên **giọng có sẵn của AI** hoặc **tệp âm thanh bên ngoài người dùng cung cấp** (`WAV`, `MP3`, `M4A`, `AAC`, `OGG`, `OPUS`, `FLAC`, `WEBM`). Không tự gọi dịch vụ ngoài, không chèn hướng dẫn cài đặt giọng bên ngoài.
4. **Chuẩn hóa âm lượng hai lượt LUFS**: đường âm thanh được chuẩn hóa bằng FFmpeg `loudnorm` hai lượt về mức mục tiêu **`-16 LUFS`**, trần True Peak **`-1.5 dBTP`**, bảo toàn thời lượng và độ đồng bộ timeline, tuyệt đối **không ghi đè tệp âm thanh gốc**.
5. **Mặc định không nhạc nền**: chỉ dùng lời dẫn và hiệu ứng âm thanh tổng hợp nhẹ (`autoSfx` / `sfx`) khi phù hợp; hạ trần hiệu ứng dưới lời kể để giữ tiếng nói rõ nét.
6. **Phụ đề từng từ**: ưu tiên `timestamps` thật; nếu không có `timestamps` thật thì dùng ước lượng theo độ dài từ và dấu câu, **phải ghi rõ trạng thái ước lượng** (`timingMode: "estimated"` hoặc `"mixed"`). Luôn xuất đồng thời `subtitles.srt` và `subtitles.vtt` mã hóa UTF-8.

---

## 6. Checklist đạo diễn trước khi dựng & trước khi giao

### Trước khi dựng (`review`)
- [ ] Câu Hook 0–3s dài 8–14 tiếng, không sáo rỗng, khớp hình mở đầu chuyển động.
- [ ] Đủ 5 hồi (hoặc rút gọn hợp lý với video dưới 15s) và mỗi cảnh có `visualDelta`.
- [ ] Mọi nhân vật lặp lại đều đã khóa trong `storyboard.characters[]`, không có drift ngoài ý muốn.
- [ ] Bố cục HTML đọc `window.TV.layout` / `/core/runtime/reflow.js`, không kéo méo khi chuyển `9:16` ↔ `16:9`.
- [ ] Nguồn âm thanh hợp lệ (AI có sẵn hoặc tệp người dùng), đủ chỗ không xung đột `seconds` bị khóa.

### Trước khi giao (`render`)
- [ ] Khi bật `--review`, đã hoàn tất đủ 2 bước duyệt (`script_approved` → `frames_approved`).
- [ ] `video.mp4` qua `qa.py` (không đen hình, không đứng hình ngoài cảnh `static`, đúng độ phân giải/thời lượng, có tiếng rõ khi có lời).
- [ ] `loudnormReport` đã kiểm tra đạt (thời lượng không trôi, True Peak trong ngưỡng, tệp nguồn không đổi).
- [ ] Có `subtitles.srt` và `subtitles.vtt` UTF-8 khi video có lời; không chồng mốc, không tràn dòng, khớp thời lượng phim; đã ghi rõ nếu dùng ước lượng.
- [ ] Đã xuất `thumbnail.jpg` rõ nét, không phải khung đen, đúng kích thước khung hình.
- [ ] Không ghi đè bản `video.mp4` đã duyệt trước đó.
