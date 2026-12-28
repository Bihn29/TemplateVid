---
name: tv-satire-punch-explainer
description: "Dùng khi yêu cầu video Hài Châm Biếm Người Que & Domino 3D hoặc Satire Punch Explainer."
---

# Hài Châm Biếm Người Que & Domino 3D

Khung đen viền nét cyan kết hợp nhân vật vẽ nét 2D, hàng domino 3D đổ liên hoàn, đồng hồ nhiệt vỡ kính và 4 ô truyện tranh; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #020202 #5DDDE5 #F8F8F4 #FF3D41 #4DE983 #62A6FF #FF863D #FFD454.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Satire Punch Explainer cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / satire-punch-explainer

# 108 · Satire Punch Explainer 高能吐槽硬核科普

**Why Every 'Simple' Fix Breaks Three Things** · 24 seconds · 30 fps · `editorial_pulse`

## Art direction

Borrow the staging of [@theangryexplainer](https://www.youtube.com/@theangryexplainer). A cyan marker line encloses a black page. A blue student in a backwards cap supplies the bad idea. The orange teacher gets the reaction shot. Keep the heads huge, the limbs spare and the props legible in silhouette. Warm light gathers just behind the action.

Letter the setup in chalk white and save the largest colored words for the joke. Green signals the student's confidence. Red interrupts it. Draw the letters with round-ended paths, including the uneven baseline and single-storey lowercase forms. Keep the speech bubble small and give the count a torn paper tab.

## Cut sheet

| Seconds | Picture and timing |
| --- | --- |
| 0–2.4 | The rattling laptop splits the two faces. The student clamps his ears. |
| 2.4–5.6 | Punch in on the switch. The finger lands at 3.2 and the fan coasts to a stop. |
| 5.6–8.8 | A moving orthographic view follows six dominoes from green to red. Each impact falls 12 frames after the previous one. |
| 8.8–18.4 | Give each consequence one musical bar. The chip sweats, becomes a snail's shell, then gives way to a dead laptop. The heat gauge climbs until the glass cracks. |
| 18.4–20.8 | Four comic panels surround the verdict. Hit “Hot.”, “Slow.” and “Dead.” two pulses apart. |
| 20.8–24 | Return to the opening composition. Hold the teacher's stare until the student gives the silent laptop a thumbs-up. |

## Framing and playback

In landscape, put the actors on opposite sides of the desk and reverse the gauge position on the middle cut. In portrait, put the desk in the foreground, tilt the domino run up the page and stack the gauge above the gag. Size the lettering against `st.safe` and register each line's transformed bounds with the stage.

Three.js projects the hinged solids and their pip planes. Canvas draws the ink, so the dominoes belong on the same page as the cast. Every pose and camera move is a function of the requested time. The stage supplies the music preset and timed sound cues to the film builder.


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
