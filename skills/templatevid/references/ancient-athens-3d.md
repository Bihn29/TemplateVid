---
name: tv-ancient-athens-3d
description: "Dùng khi yêu cầu video Tái Dựng Đền Parthenon Cổ Đại 3D hoặc 3D Classical Temple Reconstruction."
---

# Tái Dựng Đền Parthenon Cổ Đại 3D

Kiến trúc đền đài Hy Lạp 3D thuần túy lướt qua mái đá cẩm thạch, trán tường sơn màu, đại sảnh tối và cổng thành ngoài trời; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #EEF2F5 #C4DBF2 #9094C0 #9D8F75 #312429 #3E2512 #483B46.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 3D Classical Temple Reconstruction cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / ancient-athens-3d

# Ancient Monument Full 3D Reconstruction · 古雅典与经典神庙纯 3D 建筑漫游

[Demo](demo/index.html) · 24 seconds · 30 fps · 16:9 and 9:16 · `minimal_pad`

## Direction

Follow the architecture from the scale of a roof tile to the scale of the city. The aerial establishes the length of the colonnade. A cut to eye level turns its far end into a full façade. In the hall, the near shafts slide out of view much faster than the bronze figure beyond the doors. Keep that figure on the optical axis.

The six supplied in-video views from [Ancient Athens 3D](https://www.youtube.com/@AncientAthens3D) guide the light, color and framing. The primary reference is [The Parthenon - 3D reconstruction](https://www.youtube.com/watch?v=PWPCZ1UjYmI). The buildings, sculptures, landscape and camera paths are original procedural interpretations. The layout and polychromy are illustrative, with no claim to archaeological precision.

## Shot plan

| Seconds | Frames, inclusive | View | Camera cue |
| --- | --- | --- | --- |
| 0–5 | 0–149 | Parthenon | Descend past the long flank. Keep the roof ridge, steps and eight-column end visible together. |
| 5–9.5 | 150–284 | East pediment | Push in from just off axis and lower the eye. Let the painted relief and closed doors settle into symmetry. |
| 9.5–14.5 | 285–434 | Hall | Cut into cool shade. Travel toward the opposite doorway. Use the two bronze-studded leaves to frame daylight and the distant statue. |
| 14.5–19 | 435–569 | Erechtheion | Slide past the olive tree toward the six figures supporting the porch. Keep the main roof and porch at different heights. |
| 19–24 | 570–719 | Kerameikos | Descend obliquely toward the gate court. Follow the pale road between four square towers. |

Cut directly between views. Within each shot the camera interpolates eye position, aim and field of view with a blend of linear motion and smoothstep. Leave the architecture still. The music bed should stay quiet across the cuts.

## Light and surface

These are approximate **screen colors** sampled from the supplied JPEG. Mesh colors compensate for directional light, sky fill and shade.

| Frame detail | Target | Construction |
| --- | --- | --- |
| Marble in daylight | `#EEF2F5` | Tapered shafts with 20 concave flutes, ringed capitals, individual roof laps and subtle mineral veins |
| Low sky and hills | `#C4DBF2` · `#9094C0` | Pale cloud bands on a sky sphere and two layers of ridges softened by distance fog |
| Terrace | `#9D8F75` | Mottled ochre soil, light road dust and small contact shadows under the column feet |
| Painted frieze | `#312429` | Alternate deep blue triglyphs with red metopes. Reserve the strongest gold and vermilion for relief details. |
| Open doors and shaded stone | `#3E2512` · `#483B46` | Vertical wood grain, inset panels, bronze bosses and muted violet-grey inner shafts |

Use one warm directional sun and a cool hemisphere fill. Preserve detail under the cornice and along the steps. The buildings share instanced geometry by material. The sun shadow map is refreshed when the active site changes. Rebuild it on each changed pose if moving objects are introduced.

## Framing and typography

- **1920 × 1080** uses the long side of the temple and a low, nearly centered frontal camera.
- **1080 × 1920** looks along the long axis from higher up, backs away for the complete façade and follows the road vertically at the gate. Tune the `tall` rail independently of `wide`.
- Each camera endpoint in `shots` stores eye XYZ, target XYZ and vertical field of view in degrees. The cut times are in seconds. Update the stage chapters alongside timing changes.
- On site introductions, set Greek above English in white, bold Arial with a small dark shadow. Anchor both baselines to the lower left of `st.safe`. Leave the façade and hall free of text.
- Fill the frame with the world. Keep channel branding, black bars, title cards and interface elements out of the capture.

## Host review

Serve from the repository root. Use `?capture=1&aspect=16:9` or `?capture=1&aspect=9:16` on the demo URL. Seek to 1.0, 7.5, 10.2, 13.8, 16.6 and 21.8 seconds to compare the aerial, façade, two stages of the interior move, porch and gate. Check the roof for shimmer, the door silhouette for contrast and both lines of every location name against the safe area.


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
