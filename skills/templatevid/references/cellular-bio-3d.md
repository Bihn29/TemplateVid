---
name: tv-cellular-bio-3d
description: "Dùng khi yêu cầu video Thế Giới Vi Mô Tế Bào & Động Cơ ATP Phát Sáng 3D hoặc Bioluminescent Microscopic 3D Biology."
---

# Thế Giới Vi Mô Tế Bào & Động Cơ ATP Phát Sáng 3D

Bay dọc mao mạch đỏ qua màng tế bào trong suốt vào ty thể phát quang sinh học tới phức hợp enzyme quay ba nhịp 3D; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #4F0A1E #E7C1C3 #032B34 #176864 #95C9C2 #C8ECF4 #29424E #628997 #183643.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Bioluminescent Microscopic 3D Biology cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / cellular-bio-3d

# Bioluminescent Microscopic 3D Biology · 微距三维细胞与分子生命世界

[Inside a Cell • The ATP Motor](demo/index.html) follows a pale cell through a cut vessel, finds a mitochondrion inside it and moves down to a rotating enzyme. The film runs for 24 seconds at 30 fps.

The visual reference is [Cortical Studios’ 2025 showreel](https://www.youtube.com/watch?v=aoeC0XF2rW0). Its most useful cue is the change of light with scale. Pink tissue fills the frame at the vessel, a backlight reveals the transparent cell, and the membrane casts a dark line across pale blue fluid. The sequence uses original procedural geometry. Shapes, distances, colors and timing are illustrative.

## Shot plan

| Time in seconds | Camera and subject | What should remain clear |
| --- | --- | --- |
| 0–4.5 | Track a pale cell along an opened capillary. Descend toward the channel as red discs tumble past. | A wet burgundy wall separates the current from densely packed rose tissue. |
| 4.5–10 | Cut to a shallow orbit in teal fluid. Follow a gold cluster to the membrane, then pull focus inward. | Highlights trace an irregular film. A lobed nucleus stays visible through it. Distant cells soften and lose contrast. |
| 10–14.5 | Cut to a pale, transmitted-light view of the cell. Push toward one mitochondrion. | A folded, light ridge stands out against the dark center. Leave time to read the single leader. |
| 14.5–19.5 | Travel along a pair of curved membrane sections toward the rotary complex. | Small paired lipid heads establish scale beside the differently shaped proteins. |
| 19.5–24 | Cut closer to the motor, move past the shaft and tilt down with the released product. | The three-step rotation, flexing head and red ATP separate in time. The label follows the molecule. |

## Color and surface

| Sampled colors | Use |
| --- | --- |
| `#4F0A1E` · `#A85268` · `#E7C1C3` | Blood shadow, vascular tissue and foreground highlights |
| `#032B34` · `#176864` · `#95C9C2` | Fluid at depth, upper field and membrane tint |
| `#7EA6B2` · `#C8ECF4` · `#203137` | Bright field, transmitted light and nuclear shadow |
| `#29424E` · `#628997` · `#7CAABD` | Distant folds, scattered light and lower fluid |

Use broad, cool light from above and a smaller wet reflection on the lit rim. Keep warm cream on the underside of the film. Reserve gold for surface clusters, blue-white for the moving ions and vermilion for the product. Keep particles at different depths so a focus change alters the apparent grain of the fluid.

## Lens and composition

- Build silhouettes from displaced meshes. Give the lipids separate heads and paired tails. Instance repeated forms and keep the shaft and the surrounding lobes on different transforms.
- Render the cell contents and depth first. Refract that plate through a second surface pass. Derive defocus, contact shading and the soft highlight halo from the composite. Preserve the sharp edge of the focal subject against softer objects both behind and in front.
- In landscape, use the width for lateral travel and leave space to the right of each specimen. In portrait, rotate the vascular path toward the long axis, frame the cell by width and bank the membrane. Place leaders below the subject.
- Keep the opening ten seconds free of type. Use one regular serif label at a time, 33 px in landscape or 39 px in portrait, with a fine projected leader. Fit it inside `st.safe` through `st.drawText`. Keep the entire image area available to the scene, without baked-in black bars or channel branding.
- Use direct cuts for changes of scale. Let the `minimal_pad` bed carry the transition. A soft chime marks the last release.

## Reuse and checks

The local Three.js import map and `ExplainerStage` are the only runtime dependencies beyond the shared motion helpers. Seed geometry once. Derive camera travel, protein rotation, drift and focus from the requested time so a backward seek reproduces the same shot.

Serve from the repository root and open the demo with `?aspect=16:9&capture=1` or `?aspect=9:16&capture=1`. Useful inspection times are 1.6, 7.2, 12, 17, 21 and 23.2 seconds. Check the vessel walls, film highlights, folded ridge, membrane profile, shaft and departing ATP in that order.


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
