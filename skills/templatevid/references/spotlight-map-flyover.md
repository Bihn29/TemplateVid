---
name: tv-spotlight-map-flyover
description: "Dùng khi yêu cầu video Bản Đồ Địa Hình Đèn Pha Đảo Hải Đảo 3D hoặc Dark Topographic Spotlight Map."
---

# Bản Đồ Địa Hình Đèn Pha Đảo Hải Đảo 3D

Tàu container và cần trục cảng 3D chuyển sang địa hình núi lửa tối được chiếu rọi bằng quầng đèn pha di chuyển theo tàu kéo; chưa có trong danh sách.

Bảng màu gợi ý theo thứ tự nguồn #061827 #137384 #55DDD3 #FFC134 #FA4939 #FFFDF6 #050506.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Dark Topographic Spotlight Map cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / spotlight-map-flyover

# Hawaii’s Logistics Problem

A gold container is bound for Hilo. Why does its ship stop in Honolulu? The camera follows the box across the pier, then pulls back to show the second voyage.

[Landscape demo](demo/index.html?aspect=16%3A9) · [Portrait demo](demo/index.html?aspect=9%3A16) · [Style metadata](style.json)

## Direction

Use the [Wendover Productions reference](https://www.youtube.com/watch?v=JrO_tvMjqjo) for the opening composition. A freighter cuts diagonally across turquoise water below a volcanic headland. Set three tight lines of heavy white type on stepped black rectangles. Balance the sun and mountain motif at upper left with yellow, orange and red stripes at lower right. Keep the picture full bleed.

On the chart, trade daylight for deep blue water, illuminated shelves and a warm moving light. Use [Map Pack](https://www.youtube.com/watch?v=VHulM3SCuXU) as the reference for selective illumination. Keep one illuminated course in motion at a time. Reserve black plates for the story beats and ports. Track the smaller island names directly over the relief.

| Time | Camera and action |
| --- | --- |
| 0–4.2 s | Push in as the bow turns across the title. Sunlight catches the bridge, ribbed containers and foam. |
| 4.2–8.4 s | Cut to Oʻahu. Descend toward Honolulu as the inbound line rounds the coast. |
| 8.4–13 s | Pick up the gold container. Cut beneath the gantry for the crossing, then reverse to the receiving barge for the drop. |
| 13–18.6 s | Follow the tug past Lānaʻi and Maui. The pool of light travels with the tow. |
| 18.6–24 s | Rise above both ports as the tug reaches Hilo. Hold the complete route under “ONE BOX. TWO VOYAGES.” |

## Adapting the scene

- **Geography** — `geo` takes degrees west and north. Edit the shoreline vertices and volcanic peaks in `islands` together. The signed shoreline distance drives the shelf bands and the raised coast. The Honolulu–Hilo service appears in [Young Brothers’ port listing](https://htbyb.com/tariff-5a/). Shorelines, heights, courses, vessel scales and the crane transfer are illustrative.
- **Movement** — Update `inbound` and `onward` together with the port coordinates. Check the interpolated curves against every shoreline. The route, spotlight and tug use the same arc-length fraction. Keep the separate gold box aligned with the vacant stack position at pickup and the barge deck load at release.
- **Framing** — `coastalShot` and `atlasShot` use separate lens positions for each aspect. Landscape holds the bow to the right of the title. Portrait places it above the title and rotates the island chain along the long axis. Keep text in `st.safe` and register every line with `st.drawText`.
- **Playback** — The demo runs for 24 seconds at 30 fps with `docu_drone`. Geometry uses seeded noise. Every move is evaluated from stage time, including the wake, hoist, trail and pulses. The demo uses local Three.js and runtime modules with no remote assets.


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
