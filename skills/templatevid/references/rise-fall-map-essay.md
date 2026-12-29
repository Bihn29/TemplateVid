---
name: tv-rise-fall-map-essay
description: "Dùng khi yêu cầu video Nhân Vật Nét Đậm & Bản Đồ Đổi Màu Lãnh Thổ hoặc Bold Flat History Character & Map."
---

# Nhân Vật Nét Đậm & Bản Đồ Đổi Màu Lãnh Thổ

Nhân vật 2D viền đen tròn dày diễn xuất trước nền màu đổi cắt gắt xen kẽ cảnh cảng trục đo và bản đồ đổi màu gắn cờ; khác Atlas Hoạt Hình hP3iQxbT3GM.

Bảng màu gợi ý theo thứ tự nguồn #F57783 #067447 #F5CD4B #010026 #3CD96C #F3B351 #181419 #FFF6D9 #679FA4.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Bold Flat History Character & Map cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / rise-fall-map-essay

# Bold Flat History Character & Map / 粗线扁平历史人物与版图叙事

[History Scope](https://www.youtube.com/@HistoryScope) · [Why Is Russia Like This?](https://www.youtube.com/watch?v=hJrYfw5dLVI)

The Alaska Purchase follows a single shape. First it appears on a sheet of paper between two envoys. At the end it fills the frame, changes color and gains a new flag. Keep the paper and the territory tied to the same outline when changing the subject.

## Drawing the cast

Draw the figures facing the audience. Start with short boots, one continuous coat silhouette and a broad face. Use a rounded near-black contour (`#181419`), a single peach skin tone and two oval eyes with pinprick highlights. The fur brim, beard and double row of buttons identify the Russian envoy. The American wears a top hat and a red bow tie. Let the eyes move first, then tilt the head or swing an arm from the shoulder. Hold the feet still.

The six supplied stills suggest a distinct background for each idea. Use a soft dark edge on the pink two-shot (`#F57783`) and the green money field (`#067447`). Keep faces and costumes flat. For the port, build the walls, roofs, firs and pier from solid planes on midnight blue (`#010026`). The diagonal split uses mint, green and amber. Reserve red for small interruptions like the wax seal and the question marks.

## The 24-second cut

| Seconds | Action | Camera and composition |
| --- | --- | --- |
| 0–4.4 | The envoys turn toward a deed bearing Alaska’s outline. | Pull back to make room for the paper. Push in as the seal lands. |
| 4.4–9 | A schooner sails up to the trading post as the company flag rises. | Cut to a high parallel view. Widen to reveal the pier. |
| 9–13.4 | The buyer raises his hand. Red questions appear among gold notes. | Cut to one figure and close in on his reaction. |
| 13.4–18.4 | The seal hits the agreement. The price appears a beat later. | Separate the two envoys with a diagonal green field. Briefly punch in on impact. |
| 18.4–24 | The year lands, the flag changes and gold fills Alaska. | Pull back across the Bering Strait. Keep the year fixed while the map moves. |

Use hard cuts. The stills supply the visual vocabulary. The timing and heavy outlined numerals are choices for this demo. Only the price, year and place name need screen text. Place them through `st.drawText` within `st.safe`. The event list pairs the paper, questions, seal and handover with short cues over `docu_drone`.

## Native layouts and playback

At 1920×1080 the paper fits between the figures. At 1080×1920 it drops below them. The tall port uses a steeper projection and a mountain backdrop. Stack the three negotiation fields vertically, then leave space below the Aleutians for the departing schooner. Recompute the layout on every seek so changing aspect never depends on the previous frame.

The stage runs at 30 fps. All poses, flag waves, camera moves and the Three.js Bézier sailing path are functions of the requested time. The local import map supplies Three.js. All artwork and geometry are inline. Useful stills for review are 0.4, 2.9, 6.8, 12.4, 16.1 and 23.5 seconds.

## Historical scope

The [US National Archives treaty and payment record](https://www.archives.gov/milestone-documents/check-for-the-purchase-of-alaska) documents the $7.2 million agreement in 1867 and the payment in 1868. The price in the film refers to the agreement. The envoys and trading post are fictional illustrations. The flags and boundary summarize a change of administration.

The map uses simplified [Natural Earth land](https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-land/) and [boundary lines](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/50m-admin-0-boundary-lines/) in an equidistant conic projection centered on 153° W and tangent at 63° N. The modern eastern border is a visual approximation for this historical scene.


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
