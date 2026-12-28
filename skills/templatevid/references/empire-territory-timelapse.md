---
name: tv-empire-territory-timelapse
description: "Dùng khi yêu cầu video Bản Đồ Mở Rộng Mạng Lưới Kho Vận 3D hoặc Market Conquest Map Timelapse."
---

# Bản Đồ Mở Rộng Mạng Lưới Kho Vận 3D

Bãi tàu hỏa liên vận 3D trên nền tối #070707 kết hợp bản đồ địa hình mở rộng vùng phủ sóng màu cam và các cung đường sắt theo năm; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #070707 #FF8A00 #FFFFFF #FFEA19 #C99865 #176575.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Market Conquest Map Timelapse cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / empire-territory-timelapse

# 70 · Market Conquest Map Timelapse / 商业版图扩张延时地图

**How 1 Depot Could Win 74% of U.S. Parcels** follows Parcel West, a fictional carrier. Six four-second shots cover 2012–2026. The demo runs for 24 seconds at 30 fps with the `docu_drone` bed.

## Visual direction

The supplied [RealLifeLore ship thumbnail](https://www.youtube.com/watch?v=1S3Ca9v6pyo) pairs a white headline on black with a second line in black on orange. A white lens connects a single point on the relief map to the machinery behind it. Here the corner mark is a parcel, the water is teal, and a locomotive and transfer crane play out inside the lens. [Map Pack](https://www.youtube.com/watch?v=C_mZ6lM55dQ) is the secondary reference for staged territorial fills. The supplied channel snapshots live in `style.json`.

## Shot list

| Time | New depot | Camera and action |
| --- | --- | --- |
| 0–4 s | Portland · 2012 | A train leaves the yard as the first service points light up along the Pacific coast. |
| 4–8 s | Denver · 2016 | An oblique view reveals the first route over the Rockies. |
| 8–12 s | Dallas · 2019 | The camera turns south as the Denver branch reaches Texas. |
| 12–16 s | Chicago · 2022 | Two arcs converge. The crane lifts one container, traverses the tracks and lowers it onto the second chassis. |
| 16–20 s | Atlanta · 2024 | Dallas and Chicago both feed the southeastern junction. |
| 20–24 s | Newark · 2026 | The camera pulls back to show six depots and eight links. The portrait composition brings the train back below the map. |

## What the map measures

The year and share interpolate between the fictional milestones in `hubs`. The final 74% refers to parcel volume. Orange shows an illustrative service radius, yellow dots mark local destinations, and large white rings identify the depots. Neither land area nor the dot count determines the share. The coast, borders, rivers and mountain belts are drawn for this schematic. Use verified data before adapting it to a factual story.

## Adapting the demo

- Edit `hubs` and `links` together. Each link uses two depot indices and draws into the later opening. Keep the final share and year in the headline consistent with the scenario.
- Tune both sets of `mapView` coordinates when moving a depot. The destination anchor is a fraction of the frame. Scale, heading and pitch follow it. The vertical cut places labels below incoming routes and reserves space under the map for the yard.
- `bakeAtlas` builds the relief once from seeded elevation and northwest light. `rig` projects the map, raised paths and solid yard geometry with Three.js orthographic camera matrices. Canvas draws the projected faces, shadows and type. Everything is local and every moving element uses the stage time.
- Use `st.drawText` through `type` for all visible copy. Test both native sizes, including the instant before and after each cut. The optional narration is in stage metadata. The headline, moving year, share and city names carry the story on screen.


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
