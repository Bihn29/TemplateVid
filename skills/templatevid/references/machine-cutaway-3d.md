---
name: tv-machine-cutaway-3d
description: "Dùng khi yêu cầu video Mặt Cắt Máy Ủi & Xi-Lanh Thủy Lực 3D hoặc 3D Engineering Cutaway."
---

# Mặt Cắt Máy Ủi & Xi-Lanh Thủy Lực 3D

Mô hình máy ủi 3D làm mờ nửa vỏ xi-lanh thủy lực, tách rời pít-tông và đổi chiều dòng dầu đỏ-xanh đẩy lưỡi ben; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #090A0C #F4B633 #C6CDD2 #40C363 #169BFF #FF5627.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 3D Engineering Cutaway cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / machine-cutaway-3d

# 3D Machine Cutaway · 机械剖视三维拆解

**Reference** — Jared Owen’s three-quarter machine views, neutral metal, black horizon, green ground markings and plain part names. The original model here is a crawler bulldozer. Its blade gives the viewer a visible reason to look inside a hydraulic cylinder.

## Shot plan

| Time | Picture | Teaching beat |
| --- | --- | --- |
| 0–3.9 s | Orbit from the curved cutting edge toward the tracks. Replace the condensed white title and green lead-in with two pinned names. | Find the cylinders behind the blade. |
| 3.9–6.55 s | Follow the near cylinder as the chassis drops away. Turn its front half transparent. | Keep the blade end of the rod in view. |
| 6.55–10.85 s | Separate the rod and piston, guide, barrel and end cap along the bore. Lift the translucent shell clear, then reassemble. | The piston and rod move together. |
| 10.85–18.75 s | Shift pressure from one chamber to the other. Swap the inlet and outlet labels as the arrow reverses. | Red shows incoming oil, blue shows the return side. Compare retraction and extension. |
| 18.75–24 s | Return to the same pin, close the housing and pull both rods together. Hold the ground reference. | The push arms swing the blade upward. |

## Production rules

- Give the enamel broad highlights, the steel a cooler reflection and the track shoes a dark edge. Use green for motion and orientation. Keep the cut face opaque beside the ghosted shell.
- Project each leader from the part’s local coordinates. Reserve the safe edges for names. In portrait, stack the title, raise the camera and turn the isolated assembly diagonally.
- Recompute rod length from the two pivots at every seek. Fit the camera to the full stroke so the fixed end stays readable. Keep the exploded offsets separate from the working stroke.
- At 30 fps, use short whooshes for travel and clicks for seating. Narration and sound cues live in the stage metadata. On screen, use part names and short action phrases.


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
