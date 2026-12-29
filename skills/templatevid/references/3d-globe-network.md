---
name: tv-3d-globe-network
description: "Dùng khi yêu cầu video Mạng Cáp Quang Ngầm & Vệ Tinh Địa Cầu 3D hoặc 3D Subsea & Orbital Network."
---

# Mạng Cáp Quang Ngầm & Vệ Tinh Địa Cầu 3D

Địa cầu 3D đại dương GLSL chuyển vào mặt cắt cáp quang xoắn ốc dưới đáy biển và vệ tinh quỹ đạo tầm thấp; không trùng với LcxaUR-DGjk.

Bảng màu gợi ý theo thứ tự nguồn #142235 #344A61 #ECF2F6 #1761AB #65CEDD #FFAD52.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 3D Subsea & Orbital Network cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / 3d-globe-network

# Orbital & Subsea Globe

**How a Message Crosses the Atlantic** follows one message from New York to London. The camera shows the ocean crossing, opens a cable to reveal the glass, follows the light through a repeater, then lifts above Earth to show the radio route.

The demo runs for **24 seconds at 30 fps** with `docu_drone`. The stage holds the English narration, timed captions, chapter boundaries and sound cues. Both formats use the same six cuts.

## Reference and art direction

The supplied [neo thumbnail](https://www.youtube.com/watch?v=krSePO1QsDI) shows a white aircraft in profile against slate blue. Its blue stripe leads the eye into a cutaway. Pale edges, deep recesses and a few warm interior details separate the layers. Apply that treatment to the cable jacket, repeater housing and satellite bus. Keep the camera close enough to see how the parts fit together. Use [VISION’s ocean crossing](https://www.youtube.com/watch?v=yd1JhZzoS6A) as the geographic reference for the story. The supplied channel snapshots and dates live in `style.json`.

| Material | Color | Treatment |
| --- | --- | --- |
| Studio sweep | `#142235` to `#344A61` | Soft pool of light, dark corners, fine fixed grain |
| Ceramic shell | `#ECF2F6` | Broad overhead reflection and a narrow blue rim |
| Enamel stripe | `#1761AB` | Repeat on the jacket and repeater for continuity |
| Radio | `#65CEDD` | Narrow beams and traveling points between space and ground |
| Optical path | `#FFAD52` | Warm track with a bright moving core against blue water |

Use a serif for the opening lead-in and the orbital heading. Set the destination word in heavy, closely spaced sans serif. Place short labels in the open space around the model, with a hairline ending on the named part. Keep captions separate from those lines.

## Shot list

| Time | Camera and action | Host review frame |
| --- | --- | --- |
| 0–4 s | Drift east across the Atlantic. The globe fills the right side of the wide shot as the first pulse crosses. | 2 s · title and rim |
| 4–8 s | Cut closer, bank over the ocean and trace the crossing between the two city markers. | 6 s · both endpoints |
| 8–12 s | Roll toward the cable face while the white jacket and spiral armor slide back at different speeds. The copper sleeve and individual fibers remain in view. | 10 s · layer separation |
| 12–16 s | Move sideways over rippled sand. A dim pulse enters the housing, brightens at the amplifier and leaves along the cable. | 14.7 s · amplification |
| 16–20 s | Track the satellite above the limb. The view shifts across the solar cells, foil, radiator and two dishes as the signal travels up and down. | 18 s · panel highlights and link visibility |
| 20–24 s | Pull back from the same cities. The surface routes spread outward while the relay moves along its orbit. | 22 s · route and orbit separation |

## Geography and scale

The demo embeds simplified [Natural Earth 1:50m land polygons](https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-land/) as an SVG path. It uses 20 coordinate units per degree with the origin at 180° W, 90° N. The atlas packs land, coastal shading and seeded relief into separate color channels. The surface shader adds light, reflected sky and a 15° graticule. The relief is decorative.

The arcs illustrate connectivity between cities. Their height, equipment dimensions, satellite altitude and signal speed are exaggerated for visibility. The city markers identify the ends of the story. A surveyed cable route or real landing station would require its own coordinates.

## Framing and playback

- **1920 × 1080** uses a left title column, a nearly horizontal section and a low camera over the seabed. Keep the projected path clear of the title as the Earth rotates.
- **1080 × 1920** moves the title above the globe, banks the city pair, tilts the cable diagonally and widens the view of the solar wings. Place the steel and glass labels on opposite sides of the section.
- Keep all text in `st.safe`. Draw through `st.drawText` so the stage can measure each line. The portrait breaks in `verticalLines` preserve the words of each cue. These are demo timings. Align to the actual recording if adding narration.
- Import Three.js through the local import map. Keep map data and all generated materials local. Build meshes once, then set transforms, draw ranges, lights and label anchors from the requested second. Recompute the lens and principal point on aspect changes.
- For host QA, compare the six review frames, inspect the cuts on both sides of each four-second boundary and check both formats with `node core/render/readcheck.mjs 3d-globe-network --aspect both`. Run `npm test` on a browser-enabled host.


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
