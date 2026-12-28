---
name: tv-crash-physics-3d
description: "Dùng khi yêu cầu video Mô Phỏng Quỹ Đạo & Va Chạm Xe Trong Hầm 3D hoặc 3D Vehicle Trajectory & Impact Physics."
---

# Mô Phỏng Quỹ Đạo & Va Chạm Xe Trong Hầm 3D

Camera bám sát gầm xe coupe vàng lao vào đường hầm va chạm vách tường kèm dải quỹ đạo 3D và vector phản lực tiếp xúc; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #D8E233 #A8D3EA #C4BDB7 #24272B #5A181F #FBF3B7 #A0E9CF.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 3D Vehicle Trajectory & Impact Physics cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / crash-physics-3d

# 3D Vehicle Trajectory & Impact Physics

三维车辆动力学与碰撞仿真演练 · 06-science-3d

A yellow coupe clips the tunnel wall. Its front corner folds, the nose swings back across the lane, and loose cones continue down the road. Two replays show how the direction of the blow differs from the direction of travel.

## Look and framing

Use the in-video chase photography from [Need1228](https://www.youtube.com/@need1228) as the reference for the low lens, glossy paint and changing visibility. The cars and road in **Glancing Blow** are original procedural Three.js models. Keep the picture full bleed. The black bands in the reference sheet belong to its framing.

| Element | Colour reference | Treatment |
| --- | --- | --- |
| Coupe | `#D8E233` | Sulfur yellow, clear coat, dark glass, split lamps, polished wheel faces |
| Open road | `#A8D3EA` · `#C4BDB7` | Blue sky, warm concrete, wire fence, grain in the paving and hard shadows |
| Tunnel | `#24272B` · `#5A181F` | Charcoal asphalt, fluorescent ceiling strips and red pools around the brake lamps |
| Contact | `#FBF3B7` · `#A0E9CF` | Hot spark cores against a cool mint force arrow |

Keep the capture free of titles, telemetry and subtitles, as in the supplied stills. The direction signs use arrow symbols. If adding a label in a derivative, use a single short sans-serif line registered through `st.drawText` inside `st.safe`.

## Shot list · 24 seconds at 30 fps

| Time (s) | Lens position and action |
| --- | --- |
| 0–4.4 | Track beside the front wheel on a bank of chevrons. Swing ahead as the bend opens. |
| 4.4–8.4 | Cut to a low head-on view. The nearest patrol car pulls alongside, with another between the two in depth. |
| 8.4–12.4 | Follow the spoiler into the tunnel. Lift off the throttle, strike the barrier at 11.1 s and slow the outgoing motion. |
| 12.4–18.4 | Look down from below the tunnel lights. Twin gold ribbons trace the path. At 14.4 s the mint arrow grows away from the contact point. |
| 18.4–24 | Replay the strike at 19.6 s from road level. Follow the damaged corner as the car turns away and the patrol lamps reappear. |

## Motion and reuse

- In `demo/index.html`, `simulationTime(t)` maps each edit to seconds from contact. All three contact frames share `u = 0`. The models travel along positive Z with Y up.
- `path(u)` supplies lateral displacement, forward motion and yaw. Change the path and the contact point together. The ribbon mesh samples the same function. The arrow shows the direction of the wall reaction. Its length has no force scale.
- The deflection, suspension and panel damage are art-directed approximations. Debris uses seeded launch conditions and ballistic arcs. This demo is illustrative and supplies no measured crash data.
- `direct()` changes lens distance, field of view and aim for portrait. It uses the optical centre of the stage safe area. Keep the replay camera below the ceiling and check the outgoing rear corner after changing the path.
- Preview through the repository server at `/styles/crash-physics-3d/demo/index.html?capture=1&aspect=16:9` or `?capture=1&aspect=9:16`. Use `window.seekTo(seconds)` for frame inspection. Three.js comes from the local import map. No model, texture or font downloads are required.

Suggested host stills at 30 fps are frames **30, 201, 332, 360, 450 and 612**. They cover the bend, pursuit, brake lights, separation, contact vector and low replay.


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
