---
name: tv-finance-diorama-3d
description: "Dùng khi yêu cầu video Tiểu Cảnh Tài Chính Nhiều Lớp & Chứng Khoán Cổ hoặc Stylized Finance History Diorama."
---

# Tiểu Cảnh Tài Chính Nhiều Lớp & Chứng Khoán Cổ

Hoạt hình cel đa lớp trong bối cảnh phòng họp và phố đêm 3D với ánh đèn bàn ấm, bảng giá cổ phiếu và chứng từ đóng dấu đỏ; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #19191F #1C2335 #614136 #AB7954 #F9F2D9 #45635D #C95356.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Stylized Finance History Diorama cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / finance-diorama-3d

# Stylized Finance History Diorama
财经历史立体微缩场景与股市叙事 · Bombay, 1992 · 一张银行回执

A crowd watches a price climb. Two bankers exchange a sheet of paper after hours. When a red seal invalidates the receipt, the chairman asks where the securities went.

The visual reference is the in-video animation of [DOK.io](https://www.youtube.com/watch?v=zay8CuiBUQ8). The characters, document and market curve are fictional illustrations. The chart conveys direction only. The film makes no claim about a particular trade, price or named individual.

## Art direction

Use fine umber contours, angular shadows on suit lapels, reflected light on skin and visible fibers in the paper. Keep depth legible through overlap and relative motion. The city sits behind the metal window jambs. The actors stand between the glass and the near edge of the desk. Leave a gap between their faces for the pendant light.

| Element | Color | Application |
| --- | --- | --- |
| Ink and night | `#19191F` · `#1C2335` | Silhouettes against lit windows |
| Teak and brass | `#614136` · `#AB7954` | Tables, station hardware and lamp spill |
| Ivory and green | `#F9F2D9` · `#45635D` | Projection screen, market line and engraving |
| Milestone | `#FFFEFA` · `#C95356` | White numerals with a red final digit and a short cast shadow |

Reserve heavy sans serif type for the date and closing question. Set the bank heading in an engraved serif. Keep the ticker inside the cornice. Each quote lamp is an arrow, leaving the market board clear of incidental figures.

## Cut sheet

| Time | Shot | Motion and sound |
| --- | --- | --- |
| 0–4 s | Railway platform | Push through steam. Reveal the four digits in sequence, landing on the last digit at 1.2 s. |
| 4–9 s | Exchange floor | Track past the cheering traders. Trace the green curve toward the raised hand and hold the peak after the chime at 7.3 s. |
| 9–14 s | Private deal | Cut from daylight to indigo. Dolly from the hanging light toward the handshake and the paper beneath it. |
| 14–18.5 s | Receipt insert | Match the ivory sheet to a top-down desk. Bring the stamp in from the right. Strike at 16 s, then lift to expose the ink. |
| 18.5–24 s | Board meeting | Pull back in morning light. Follow the chairman’s gesture to the broker in brown. Hold the question through the last frame. |

The 24-second stage runs at 30 fps. The renderer receives the `editorial_pulse` bed and timed Foley events through stage metadata.

## Framing and adaptation

- **1920 × 1080** — Compose across a broad cinema aperture with a 112 px matte at each horizontal edge. Keep the faces, handshake, date and seal inside the live area.
- **1080 × 1920** — Open the aperture to full height. Raise the skyline and light, bring the two speakers into the center, and build the lower foreground from the desk, ledger and pen. Place the date above the couple and the question inside the bottom safe area.
- **Projection** — Three.js projects each parallel plane through one perspective camera. Canvas draws the cels and the shaded faces of the solid stamp. Set the camera from local shot time on every seek. Keep the stamp pivot and impression in the same paper coordinates.
- **Artwork** — The five original WebP sources are embedded at the end of `demo/index.html`. The first three have transparent backgrounds. The fourth pairs night and day views vertically. The fifth is the railway backdrop. Preserve those layouts when replacing artwork.
- **Timing** — Edit the chapter boundaries and Foley events together. Keep all readable text in `st.drawText` so the stage can report transformed bounds. Check the first and last frames of each cut, the 16 s contact frame and the released seal at 17.7 s.


## Ghi công

MIT License

Copyright (c) 2026 Crazy Mei (@CrazyKaomei / github.com/kaomei)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
