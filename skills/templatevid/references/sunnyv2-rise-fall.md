---
name: tv-sunnyv2-rise-fall
description: "Dùng khi yêu cầu video Tài Liệu Thăng Trầm & Nút Vàng Vỡ 3D hoặc Creator Rise & Fall Documentary."
---

# Tài Liệu Thăng Trầm & Nút Vàng Vỡ 3D

Chân dung vẽ nét mực kèm gạch chân bút chì đỏ, biểu đồ người theo dõi đồng bộ thời gian và nút Play vàng 3D nứt vỡ thành 8 mảnh; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #000000 #FFFFFF #CC0714 #F8BE58 #E9A28A.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Creator Rise & Fall Documentary cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / sunnyv2-rise-fall

# Four Years in Gold

A fictional skater reaches 14.2 million subscribers. Three minutes later, ten million remain. This 24-second demo runs at 30 fps with the `docu_drone` score.

The visual reference is [SunnyV2](https://www.youtube.com/@SunnyV2) and the supplied thumbnail for [How Scientology Destroyed A Popular Skateboarding Channel](https://www.youtube.com/watch?v=uEk_pc0xVYc). The channel and video statistics in [style.json](style.json) come from the supplied December 12, 2026 snapshot. The portrait, skate sequence and audience history are original illustrations of a fictional story.

## Shot plan

| Time | Picture | Motion |
| --- | --- | --- |
| 0–3.5 s | **WEIRDEST / DOWNFALL / EVER.** beside the ink portrait | Open on the full headline. A red pencil line catches up with the last word as the camera pushes in. |
| 3.5–7.5 s | A skater clears a concrete bank at sunset | Track the deck past the fence and skyline. The gold curve and subscriber counter climb together. |
| 7.5–11 s | **14.2M** beside a cast gold play award | Orbit past two reflected strip lights. Hold the number steady as the lens moves closer. |
| 11–15.5 s | A reverse close-up looks into the play cutout | At 12 s the casting breaks into eight pieces. Cut wide at 12.6 s to show the exposed red edges and the three-minute interval. |
| 15.5–20 s | A crimson loss curve crosses the fragments | Advance the clock from 00:00 to 03:00. The negative count reaches −4,200,000 and holds. |
| 20–24 s | **4.2M / GONE IN / 3 MINUTES.** | Match the opening crop. The gaze drops and a jagged red boundary travels across the monochrome face. |

## Composition and editing

- **Thumbnail.** Use the active 16:9 image inside the reference. Let the hair and shoulders bleed into the frame. Keep the black field clear around the lettering. In 9:16 the portrait fills the upper frame and the shoulders fade into the headline below.
- **Type.** The display alphabet in `glyphs` uses a 100-unit cap height. Add outlines for any new characters before changing a headline. The `headline` helper registers the ink bounds in `st.frameTexts`. Counters and axis labels use `st.drawText`.
- **Data.** The `growth` and `losses` arrays are in millions. Each line tip and counter share one interpolated value. When replacing the story, update the chart ranges, peak and closing text, and narration together.
- **Metal.** Keep adjacent pieces on the same seam samples. The grain uses the original casting coordinates. Each shard turns about its own pivot. The elapsed time since the fracture controls separation, rim light, sparks and camera recoil.
- **Layout.** In 16:9 the award sits right of the number. In 9:16 it sits below the title. The macro shot alone intentionally crops through the casting without text. All motion can be evaluated directly at any time.

[Landscape demo](demo/index.html?aspect=16%3A9) · [Portrait demo](demo/index.html?aspect=9%3A16)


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
