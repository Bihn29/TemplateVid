---
name: tv-fern-3d-crime-room
description: "Dùng khi yêu cầu video Hiện Trường Vụ Án Isometric Tối 3D hoặc 3D Isometric Crime Scene."
---

# Hiện Trường Vụ Án Isometric Tối 3D

Phòng két sắt 3D noir-maquette với cửa thép mở quay, tia sáng thể tích, nhân vật IK bước đi kèm thước đo mét và bản vẽ mặt bằng; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #0A1420 #90A4AF #72E6FF #FFAA42 #FF3752 #F4F4EC.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 3D Isometric Crime Scene cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / fern-3d-crime-room

# Seven Seconds in Room B (Director's Cut)

A fictional reconstruction of a 6.60 m walk through a vault corridor. The first step, the interruption of a crimson beam and the final footprint give the viewer three points in time to compare. The closing plan shows the route from above.

**24 seconds · 30 fps · 720 frames · `docu_drone`**

| Film time | Camera | Action |
| --- | --- | --- |
| 0–6 s | Orbit, then push toward the wheel | The lamp picks out the ledger. The three evidence cards fold away as the title fades. |
| 6–11.5 s | Follow the wheel, then pull back through the doorway | The door swings inward to reveal the figure against a frosted wall. The near wall lowers from 9.93 to 11.06 s as the walk begins. |
| 11.5–17.5 s | Track alongside the figure | The lens moves closest at 14 s, when a red reflection flares on the lead leg. The camera eases back as the figure slows. |
| 17.5–24 s | Rise into a measured plan | The cards return. The door arc and survey ticks appear around the footprints. The last frame holds the seven-second finding and the frame count. |

## Time and distance

The top clock shows fictional scene time in hours, minutes, seconds and frames. The lower ruler follows the figure's centre. Its 44 divisions are 15 cm each. The leading foot reaches the beam 30 cm ahead of the body at the midpoint.

| Event | Film frame, starting at zero | Scene time | Distance |
| --- | --- | --- | --- |
| First stride | 315 | 02:18:00:00 | 0.00 m |
| Beam interruption | 420 | 02:18:03:15 | 3.30 m |
| Final stance | 525 | 02:18:07:00 | 6.60 m |

## Art direction and reuse

- Keep a cool steel and concrete base. Reserve amber for the desk, cyan for the camera sweep and crimson for the crossing. A single shadow-casting key defines the cut edges.
- Build repeated details through `part` before `assemble()`. Instances share geometry and finish within each moving parent. Keep the hinge, wheel and sliding bolts on separate pivots.
- The walk uses twelve landings and two-link leg IK. Change `X0`, `X1`, `Z` and the timing constants together with the floor marks, event cues and captions. Keep the printed soles and feet on the same landing coordinates.
- `wide` fits the projected section into the area reserved for the model. Portrait turns toward the long axis and stacks the title above the room. The plan projects through the same camera. Update its cut edges and `bounds` together when moving walls.
- `blendShot` eases the camera between compositions over 4.07–6.49 s, 10.48–12.55 s and 17.5–22.58 s. It interpolates distance logarithmically to keep the final approach smooth. Preserve those overlaps across chapter boundaries.
- Keep the cards in the wide views and the caption band clear of the beam. In portrait, leave a separate row below the caption for the distance ruler. The closing timer sits beside the room in landscape and above it in portrait.
- All geometry, maps, particles and light volumes are local. Seek directly with `window.seekTo(t)`. Use `?capture=1&aspect=9:16` for the vertical frame or `?nocap=1` to hide the narrative captions.

[Demo](demo/index.html) · [Style metadata](style.json)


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
