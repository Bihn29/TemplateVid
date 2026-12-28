---
name: tv-engineering-force-diagram
description: "Dùng khi yêu cầu video Biểu Đồ Lực & Phương Trình Dòng Chảy Ống 3D hoặc Engineering Force Diagram."
---

# Biểu Đồ Lực & Phương Trình Dòng Chảy Ống 3D

Nền xanh dương đậm với ống thắt cổ chai chiếu trực giao 3D, mũi tên áp suất mặt cắt và phương trình Bernoulli; khác bài giảng 2D của _60iZXV4yEk.

Bảng màu gợi ý theo thứ tự nguồn #073782 #080F28 #900037 #49DEFF #FFD458 #FAFCFF.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Engineering Force Diagram cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / engineering-force-diagram

# Engineering Force Diagram · 工程受力图解

The Efficient Engineer’s Bernoulli thumbnail sets the visual hierarchy. A white streamline crosses a luminous blue pipe between two numbered stations. Brushed silver couplings carry the pipe out of frame. A mottled cobalt and wine background leaves deep shadows behind the equation.

- Lock the orthographic view. Straighten the pipe for the level comparison, then move closer to expose both section faces. Keep the inlet on the left throughout.
- Set a small yellow lead-in above heavy white sans-serif type. Use italic serif variables, upright units and thin extension lines. Tie each measurement to the physical point it describes.
- Use cyan for water and velocity, gold for pressure and coral for elevation. On each cut face, draw pressure arrows into the enclosed fluid. Arrow length shows pressure. The force on a uniform section is pressure times area.
- Compose the vertical shot independently. Steepen the bend, move the equation below it and reserve a separate lower band for the plot or conclusion. Keep the narration calm and the sound cues sparse.

## 24-second example

| Seconds | Diagram |
| --- | --- |
| 0–4 | Trace one streamline between stations 1 and 2. |
| 4–9 | Level the pipe. Halving the area doubles the speed from 2 to 4 m/s. |
| 9–14.5 | Show the end forces and trace the static pressure through the contraction. |
| 14.5–19.5 | Raise the outlet one metre and dimension the rise. |
| 19.5–24 | Combine the velocity and elevation terms to recover the pressure drop. |

The comparison uses steady, incompressible water flow with uniform section velocities, negligible losses and no shaft work. With ρ = 1,000 kg/m³ and g = 9.81 m/s², the two contributions are 6.00 and 9.81 kPa. Intermediate pipe positions illustrate a change of example geometry. They do not model a transient.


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
