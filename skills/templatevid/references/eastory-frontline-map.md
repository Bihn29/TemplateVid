---
name: tv-eastory-frontline-map
description: "Dùng khi yêu cầu video Bản Đồ Chiến Tuyến Di Chuyển Theo Ngày hoặc Animated Frontline War Map."
---

# Bản Đồ Chiến Tuyến Di Chuyển Theo Ngày

Bản đồ chiến trường in màu ô-liu/nâu nung có đường chiến tuyến biến dạng từng ngày, mũi tên cong và quân hiệu nổi khối; chi tiết hơn NTcgg_5owFk.

Bảng màu gợi ý theo thứ tự nguồn #736E5B #B56548 #E9EDED #557093 #D3675E #E8B598 #742F28 #F3DF69.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Animated Frontline War Map cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / eastory-frontline-map

# Eastory Animated Frontline War Map · Eastory 动态战线与兵团推进地图

A red salient moves west across a printed atlas. At river scale the ink symbols become raised counters. On the return to the atlas, the original front is still visible behind the advance.

The visual reference is Eastory’s [Eastern front losses mapped](https://www.youtube.com/watch?v=cD2XpNWjjyo) and the supplied in-video frames. The demo follows a simplified June–July 1944 sequence through Belarus. It uses an original map and animation. The front positions, pocket, unit IDs and arrows illustrate motion design. They are unsuitable for measuring historical positions, force strengths or losses.

## Map and type

| Layer | Treatment |
| --- | --- |
| Theatre | Olive grey `#736E5B` and burnt sienna `#B56548` against pale water `#E9EDED`. Let the coastal silhouette, roads and drainage remain visible. |
| Regional map | Warm grey under a vermilion wash `#D3675E`. Switch the western field to slate blue `#557093` for the Minsk pocket. Draw a dark keyline and a finer red stroke on the shared edge. |
| Table | Peach `#E8B598` and grey `#C5B8B0` paper with muted rivers. Use oxide red faces, deep red edges, blue counters, short cast shadows and gold numerals. |
| Date | Upper left in heavy yellow serif on the wide map. Use outlined pale yellow Courier for the week and the daily date. Keep both locked to the screen. Week 1 begins on 22 June. |
| Places | Serif town names, small double-ring pins and a larger cream sans-serif focus name with a wine outline. Drop secondary names as space closes. |
| Movement | Grow red arrows along a curved path. Keep the point aligned with its tangent and draw the opening line in dashes. Preserve the same map coordinates across cuts. |

## 24 seconds at 30 fps

| Time | Camera and action |
| --- | --- |
| 0–4.6 s | Push from the Baltic and Black Sea into the centre of the front. Three arrows extend in sequence. |
| 4.6–9.4 s | Cut to Orsha. Crossed formation symbols follow the irregular contour as the newly occupied strip widens. |
| 9.4–14 s | Cut down to the Berezina region. Turn and lower an orthographic camera over the advancing counters. |
| 14–19.6 s | Return overhead at Minsk. An isolated blue pocket contracts while the camera moves toward Vilnius. |
| 19.6–24 s | Pull back along the path of the advance. Compare the red front with the original dashed line on 13 July. |

Use the `docu_drone` bed. Leave space around the daily counter. Keep the map full bleed without title cards, decorative panels or a progress rail.

## Reuse and verification

- Edit `rows` and `days` together. Each row begins with a north-to-south coordinate followed by one easting for each key date. The same function supplies both the boundary and the adjacent unit positions. Set `routes` to match the revised movement.
- `atlasPaths()` contains simplified [Natural Earth physical vectors](https://www.naturalearthdata.com/downloads/10m-physical-vectors/) and [cultural vectors](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/). Map units use `x = 60 × (longitude − 28)` and `y = 100 × (54 − latitude)`. Roads provide modern cartographic context. Minor settlement marks, contours and hill shading are procedural. The [campaign chronology](https://ww2theatres.com/eastern-front/bagration/) informs the major transitions.
- In `atlasShot`, each camera key stores two centre coordinates and separate landscape and portrait scales. Portrait follows the north–south front. The table uses its own counter spacing and projection for portrait. Place all text through `st.drawText` inside `st.safe`.
- Seek directly with `window.seekTo(t)` in capture mode. Check the first frame, the four cuts and the final hold in both aspects. Verify the date rolls from 30 June to 1 July, all four numbers stay on their pieces, and returning to the same time restores the same image.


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
