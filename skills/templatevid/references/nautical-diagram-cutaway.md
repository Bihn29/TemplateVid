---
name: tv-nautical-diagram-cutaway
description: "Dùng khi yêu cầu video Mặt Cắt Tàu Ba Thân & Lực Đẩy Ác-si-mét 3D hoặc Nautical Engineering Cutaways."
---

# Mặt Cắt Tàu Ba Thân & Lực Đẩy Ác-si-mét 3D

Trên nền lưới biển xanh đậm, tàu ba thân chiếu trực giao cắt mặt cắt ngang khoang máy nghiêng mạn so sánh vector lực nổi và trọng lực; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #04224A #007ACE #67E5FF #F6FBFF #FF9827 #FF303A #B5FF32.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Nautical Engineering Cutaways cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / nautical-diagram-cutaway

# Nautical Engineering Cutaways · 航海工程矢量剖视图解

A trimaran heels to one side. The water stays level, so the viewer can see the low float displace more water. Two equal arrows then show why the position of that force matters.

## Art direction

- **Opening frame** — Use the supplied Casual Navigation thumbnail as a composition reference. Set heavy italic orange and white type against a deep blue sea grid. Group a tug and a ferry under red slashes and pick out the trimaran in lime. The marks identify the three-hull design in the opening question.
- **Vessels** — Loft hulls from stations along the keel. Use white deck caps, blue-grey plating, red underwater paint, dark wraparound glazing, railings, radar and twin vents. Reserve the silhouette glow for the opening.
- **Camera** — Project with a Three.js orthographic matrix onto Canvas. Cut from a high bow view to plan, broadside and transverse sections. Let the camera drift gently. Hold the waterline horizontal as the ship rotates.
- **Diagram language** — Keep labels upright with short leaders. Orange tracks the main hull and weight. Lime tracks the floats, upward force and horizontal lever arm. The cutaways and force comparison are schematic. Arrow lengths in the comparison are held equal to isolate distance.
- **Portrait** — Put the hero above the two smaller vessels. Rotate the plan bow-down, pair the profile with its transverse section and stack the leverage comparison vertically. Keep captions in the lower safe area.

## 24 seconds at 30 fps

| Time (s) | Picture |
| --- | --- |
| 0–4 | Pick the three-hulled vessel from the fleet. |
| 4–8 | Trace the center hull and two side floats through the deck. |
| 8–12 | Peel back the shell, expose the engine room and mark the cut. |
| 12–16 | Follow the immersed float and the increase in buoyancy. |
| 16–20.5 | Move the same upward force farther from the roll axis. |
| 20.5–24 | Return to the trimaran under way with three foam trails. |

Use a calm explanatory read over `editorial_pulse`. Time the soft clicks, sonar ping and chimes to the drawing changes. The HTML supplies caption cues and procedural sound events. A recorded voice track can be aligned separately.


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
