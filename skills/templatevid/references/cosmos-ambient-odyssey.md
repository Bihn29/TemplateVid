---
name: tv-cosmos-ambient-odyssey
description: "Dùng khi yêu cầu video Du Hành Thiên Hà Xoắn Ốc & Mạng Vũ Trụ 3D hoặc Ambient Cosmos Odyssey."
---

# Du Hành Thiên Hà Xoắn Ốc & Mạng Vũ Trụ 3D

Camera 3D trôi qua trường hạt sao lấp lánh, nhánh xoắn ốc thiên hà, sợi tơ vũ trụ quanh khoảng trống và thước đo đường kính vũ trụ; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #02040C #235796 #91DFFF #856ACD #FE948E #FFF6E9.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Ambient Cosmos Odyssey cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / cosmos-ambient-odyssey

# Ambient Cosmos Odyssey · 氛围宇宙漫游片

Use the white centre of a sphere as the pivot for a journey through scale. In the SEA reference, the blue upper rim carries most of the light. The lower hemisphere nearly disappears into black, leaving short copper glints. Keep that imbalance even as the camera moves.

| Time | Picture and movement | Type and scale |
| --- | --- | --- |
| 0–5.5 s | Drift toward a translucent shell above a warped blue grid. Rotate the near and far rows of light through one another. | Stack three heavy white lines at upper left. In portrait, move the sphere below the headline. |
| 5.5–13 s | Match the centre to a warm galactic bulge. Bank along two blue spiral arms with pink knots of star formation. | Pin one fine leader to an arm in model space. |
| 13–20 s | Fly between gold clusters along branching filaments. Let the dark space between them expand. | Identify a cluster, then the void. Fade each label before the next. |
| 20–24 s | Pull back to the whole shell. Soften the grid and let the rim settle before measuring it. | Match the endpoints of the diameter bar to the projected limb. |

**Rendering.** A seeded Three.js camera projection feeds two Canvas buffers. The full-size buffer holds sharp stars and a quarter-size layer spreads light into the surrounding gas. Recompose for the short edge of each aspect. Keep every text cue inside the stage safe area and support `?nocap=1` for a clean plate.

**Sound.** Leave room for a quiet narrator over a low mix of `editorial_pulse`. Reserve the soft sweeps for the changes of scale and the chime for the return.

**Scale.** The sphere marks the limit of observation. The flight is illustrative and changes scale between shots. See [NASA on the cosmic web](https://science.nasa.gov/universe/galaxies/large-scale-structures/) and [the University of Cincinnati astronomy handout on the approximate diameter](https://www.uc.edu/content/dam/refresh/cont-ed-62/olli/fall22/class-handouts/astrophysics%202%20big%20bang.pdf#page=20).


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
