---
name: tv-ops-room-track
description: "Dùng khi yêu cầu video Hải Đồ Phòng Tác Chiến Đêm & Đồng Hồ GMT hoặc Tactical Radar & Naval Unit Tracks."
---

# Hải Đồ Phòng Tác Chiến Đêm & Đồng Hồ GMT

Hải đồ địa hình ven biển ánh trăng #071C29 với vệt sóng tàu/máy bay chạy theo tuyến nét liền-nét đứt và mặt đồng hồ GMT quay liên tục; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #071C29 #226065 #81905A #64DBFF #FF6552 #FFCF78 #FFF9E9.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Tactical Radar & Naval Unit Tracks cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / ops-room-track

# 113 · Operations Room Unit Tracks / 作战室单位航迹动画

**Operation Watchtower: Real-Time Task Force Plot** runs for 24 seconds at 30 fps. The film follows two formations past Savo Island on a single continuous chart. The coastline, distances, clock readings and movements are illustrative. They do not reconstruct a historical movement log.

## Visual direction

- **View from above.** Borrow the overhead silhouettes, strong black keylines and warm white rounded lettering of [The Operations Room](https://www.youtube.com/@TheOperationsRoom). Keep the principal aircraft and ship large enough to read their orientation from the wings and bow.
- **Night chart.** Raking light picks out olive ridges against a deep blue sea. A seeded coastline drives the sand rim, turquoise shelf and depth contours. A thin graticule and translucent mint sweep sit beneath the route ink.
- **Reading the plot.** Warm red marks the air wing and cyan marks the ships. An arch and a circle distinguish the two even without color. Solid paths show travel to date, dashed arrows show the remaining course. Small dots are two seconds apart. Outlined fixes coincide with the four-second log entries.
- **Time and sound.** The GMT dial advances continuously. The lower-left time holds the moment of the last entry. Keep the `docu_drone` bed low under the clicks and the ping at the minute change.

## Camera score

| Seconds | Action |
| --- | --- |
| 0–4 | Open on both moving groups and the full channel. |
| 4–8 | Follow the wing past Savo as the view closes in. |
| 8–12 | Keep the fleet’s turn and curved wakes in view. |
| 12–16 | Hold both groups at the central crossing as GMT rolls to 06:00:00. |
| 16–20 | Follow the banking aircraft out of the close view. |
| 20–24 | Widen to reveal the two completed trails and the fleet approaching Savo. |

The landscape camera holds north up. Portrait turns the channel along the long axis and rotates the compass with the chart. Keep the lettering upright in screen space. Both cuts sample the same Three.js splines by distance, including the positions of the trailing units.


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
