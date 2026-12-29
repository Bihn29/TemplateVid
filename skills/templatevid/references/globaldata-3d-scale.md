---
name: tv-globaldata-3d-scale
description: "Dùng khi yêu cầu video Sân Khấu Đen Phản Chiếu So Sánh Thiên Thể 3D hoặc Dark Studio 3D Scale Arena."
---

# Sân Khấu Đen Phản Chiếu So Sánh Thiên Thể 3D

Phòng tối nền đen #000000 sàn xám phản chiếu phẳng, camera chạy ngang hàng mặt trăng và hành tinh 3D xếp tăng dần kích thước kèm số đường kính lơ lửng; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #000000 #545454 #343434 #C0B9B3 #BABDC4 #C3B09C #F4F4F4.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Dark Studio 3D Scale Arena cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / globaldata-3d-scale

# Dark Studio 3D Scale Arena · 纯黑摄影棚级 3D 尺度排队对比

A camera travels right along a row of moons and dwarf planets. Each world rests on the same charcoal floor, with the next larger body entering from the right. The first frame puts tiny, irregular Hyperion beside Mimas, Enceladus and Ceres.

The visual reference is the **lower row of the supplied Global Data in-video frames**. Use its black backdrop, floor horizon, soft contact shadows and three lines of unboxed text. The channel metadata in [style.json](style.json) identifies the [benchmark video](https://www.youtube.com/watch?v=SjZUiYOjSCg). The [demo](demo/index.html) uses original procedural surfaces.

## Stage and light

| Element | Direction |
| --- | --- |
| Backdrop | Pure `#000000`. Keep the space above the horizon empty except for labels. |
| Floor | Neutral gray, about `#545454` at the far edge and `#343434` near the lens. Add fine grain, a broad shadow falling back to the right and a smaller dark core at contact. |
| Reflection | Mirror the camera below the floor. Soften the reflected render with mip levels and let the color disappear toward the viewer. |
| Surfaces | Use matte rock near `#C0B9B3`, blue ice near `#BABDC4` and warm mineral deposits near `#C3B09C`. Let individual bodies supply the color. |
| Lighting | Put a warm key high on the left, cool fill to the right and a soft rear light along the upper limb. Keep the underside dark enough to read as a volume. |

Generate the terrain once from each body's seed. Stamp crater basins, walls and ejecta into spherical maps. Use distinct landmarks to tell close sizes apart, such as Pluto's pale heart, the Moon's dark plains and Io's sulfur-colored patches. These are illustrative surfaces.

## Camera and timing

The demo runs **24 seconds at 30 fps**. Keep every center on the same depth line and set the radius to the displayed diameter in kilometers divided by 2,000. A cut changes camera distance while the last subject stays in view as a scale reference. Within each shot, track at a constant speed. The cuts carry quiet whoosh cues over the `docu_drone` bed.

| Seconds | Frames | Left to right | Comparison |
| --- | --- | --- | --- |
| 0–4.8 | 0–143 | Hyperion, Mimas, Enceladus, Ceres | The outline rounds out as diameter more than triples. |
| 4.8–9.6 | 144–287 | Ceres, Tethys, Dione, Rhea | The first three nearly match before Rhea fills the right side. |
| 9.6–14.4 | 288–431 | Rhea, Titania, Eris, Pluto | Eris and Pluto differ by only 51 km in the displayed figures. |
| 14.4–19.2 | 432–575 | Pluto, Europa, the Moon, Io | Earth's Moon sits between two moons of Jupiter. |
| 19.2–24 | 576–719 | Io, Callisto, Titan, Ganymede | Titan's smooth haze crosses the frame before the final cratered surface. |

Moon diameters use twice the mean radii in [JPL's satellite table](https://ssd.jpl.nasa.gov/sats/phys_par/), rounded to kilometers. Hyperion uses a mean diameter for its irregular shape. Ceres uses the [JPL mean radius](https://ssd.jpl.nasa.gov/planets/phys_par.html). Pluto and Eris use [NASA's approximate diameters](https://science.nasa.gov/solar-system/planets/planet-sizes-and-locations-in-our-solar-system/). These choices account for small differences from older on-screen figures.

## Floating labels and aspect ratios

Center **name**, classification and **diameter with unit** over each projected crown. Use Helvetica Neue Bold with Arial fallback, near-white `#F4F4F4` for the name and value, and `#DADADA` for the smaller middle line. Register each line with `st.drawText`. Keep the three lines together as the plate fades near an edge.

- **1920 × 1080** uses a 26° vertical field of view, a horizon at 30–36% of frame height and contact near 86%. Start at 57 / 29 / 47 px for the three lines. Leave room for two to four plates.
- **1080 × 1920** uses a 35° lens, a horizon near 38% and contact near 78%. Recalculate the camera travel for a closer pass over one or two subjects. Start at 69 / 36 / 57 px. A label can move inward while its sphere crosses the edge if the adjacent column is clear.

For a different lineup, sort by diameter, keep the objects grounded, and set each shot's first index to its predecessor's last index. Check both aspects at each cut and halfway between neighboring centers, where the space for labels is smallest.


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
