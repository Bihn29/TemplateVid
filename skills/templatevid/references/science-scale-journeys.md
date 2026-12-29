---
name: tv-science-scale-journeys
description: "Dùng khi yêu cầu video Hành Trình Tỷ Lệ Từ Máy Bay Đến Vũ Trụ 3D hoặc 3D Aerospace & Cosmic Scale."
---

# Hành Trình Tỷ Lệ Từ Máy Bay Đến Vũ Trụ 3D

Chuyển tỷ lệ liên tục qua vệt lóe sáng từ máy bay nghiên cứu trên biển mây ra vòng plasma Mặt Trời, đĩa thiên hà và vũ trụ khả kiến; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #CFD4C4 #525E69 #F9F6E8 #B1110C #E87F36 #483C6C #3D84B2 #112732 #000000.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 3D Aerospace & Cosmic Scale cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / science-scale-journeys

# Science Time 3D Tech & Cosmic Scale

前沿科学飞跃与星际尺度三维演进 · [Beyond the Cloud Tops](demo/index.html) / 云海之上

A polished research aircraft catches the sun above a cloud bank. A change of scale turns that glint into a solar prominence, then into the luminous center of a galaxy. A small Earth gives the audience a familiar measure before the camera leaves the Sun.

The visual reference is [Science Time](https://www.youtube.com/@ScienceTime24), including the [benchmark video](https://www.youtube.com/watch?v=YiHrDjFKM5s) listed in the metadata. The demo uses original geometry and procedural textures. The aviation sequence is fictional.

## Shot score

| Seconds | Camera and action | Lighting cue |
| --- | --- | --- |
| 0–4.4 | Track the aircraft from the forward quarter toward broadside. Let the near wing sweep across the cloud tops. | Cool sky on the upper skin, warm ground reflection under the cabin. |
| 4.4–8.8 | Cut to the opposite side. Orbit toward the nose as a narrow cyan section passes over the airframe. | Backlight the propellers and carry the wing glint into a warm wipe. |
| 8.8–14 | Pull back from rising loops of plasma. Bring in Earth and its label together. | Black sky, deep red limb and yellow-white filament cores. |
| 14–19.4 | Pull through the tilted stellar disk until both enclosing shells come into view. | A white core scatters light into violet dust and cyan knots. |
| 19.4–24 | Cut to a dim blue horizon and ease the camera to a near hold. | Leave the center dark for the final comparison. |

Use the `docu_drone` bed. The chapter and Foley times live in the stage constructor. Keep the first cut sharp and save the two light wipes for changes of scale.

## Color and type

- Pair cloud grey `#525E69` with high haze `#CFD4C4` and sunlit silver `#F9F6E8`. Reflect the horizon along the curved fuselage. Keep the moving schematic attached to its surface.
- Build the solar limb from `#B1110C` and `#E87F36` against black. Retain dark gaps between strands even at peak brightness.
- Carry `#483C6C` and `#3D84B2` into the wide field. Reduce the last shell to a faint `#112732` rim.
- Use a light, tracked sans serif beside Earth and a heavy condensed white face for the closing line. Keep both on the image, free of backing panels or persistent titles. All text goes through `st.drawText`.

## Camera and scale controls

- The local Three.js camera projects the aircraft meshes. The demo shades their visible surfaces into a software depth buffer. Station coordinates drive the seams and scan, and the projected rotor axes drive the shutter arcs.
- Change `span`, `az` and `el` together when replacing the aircraft. Portrait uses a higher viewpoint and rolls the camera so the wings run diagonally through the tall frame.
- The Sun and the Earth share a zoom factor and a radius ratio of approximately 109 to 1. The Earth marker compares sizes only. Its placement does not represent orbital distance. The later shells are conceptual illustrations.
- In portrait, place Earth above the plasma and split the conclusion before the comparison sign. In landscape, place Earth to the upper right and keep the conclusion on one line. Fit type to `st.safe` in either orientation.
- Keep the seeds and camera functions independent of playback history. Test a backward seek through each cut as well as normal playback. The demo runs for 720 frames at 30 fps in either 1920×1080 or 1080×1920.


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
