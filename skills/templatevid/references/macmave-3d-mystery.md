---
name: tv-macmave-3d-mystery
description: "Dùng khi yêu cầu video Cảnh Đêm Đèn Pha Trực Thăng 3D hoặc Noir 3D Night Mystery Scene."
---

# Cảnh Đêm Đèn Pha Trực Thăng 3D

Cảnh 3D hồ núi ban đêm với trực thăng quét luồng đèn pha thể tích trên mặt nước gợn sóng và góc nhìn qua vai nhân chứng; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #021627 #1F3A53 #3C5E7D #82A1B9 #062024 #46120C #CC8C48 #E5CF99.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Noir 3D Night Mystery Scene cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / macmave-3d-mystery

# The Second Light · 第二道光

A helicopter sweeps a mountain lake at 02:17. From the bank, a witness sees the water turn amber. The reverse angle reveals a second craft. When the view cuts back to the helicopter, only the search lamp is left. It goes out.

This is a fictional encounter. The visual reference is the supplied set of six in-video frames from [Mac Mave Studios](https://www.youtube.com/@MacMaveStudios), especially the moonlit flight, the warm light on the witness and the dark metal hull behind the figures.

## Shot plan

| Time | Camera and action |
| --- | --- |
| 0–5 s | Track beside the helicopter. Keep the nose below the moon and the blue ridge line just below the fuselage. The time fades in over the dark lake. |
| 5–9.5 s | Cut low and close. Move from the engine housings toward the windscreen while the aircraft banks. The gimballed lamp sweeps across the frame. |
| 9.5–14 s | Look over the witness’s shoulder. Pull focus toward the passing helicopter. The witness looks up as amber light spreads across the mist. |
| 14–19 s | Widen from the same bank. A slow inward move reveals the underside of the disc. The revolving ribs and stationary outer rim move at different rates against the rising head in the foreground. |
| 19–24 s | Cut back to cold light and pull away. The search lamp dies at 20.06 s. Hold the title over the lake as the helicopter recedes. |

## Light, surface and type

- Use the sampled night blues `#021627`, `#1F3A53`, `#3C5E7D` and `#82A1B9` from the waterline up to the lunar halo. Keep the tree line close to `#062024`. Break the sky with thin, wind-driven cloud banks.
- Save `#46120C`, `#CC8C48` and `#E5CF99` for the encounter. Let the light reach the hair, jacket and water before showing its source.
- The source frames contain no visible type. The time and title use restrained, widely spaced pale lettering. Keep the middle three shots clear. All lettering goes through `st.drawText` inside `st.safe`. Use `?nocap=1` for a clean picture.
- Keep the camera close enough to see cockpit reflections and the tail beacon. For portrait, back up the camera, open the vertical field of view and shorten the crossing. Give the witness and the disc separate heights in the frame.

## Implementation

[Demo](demo/index.html) · [Metadata](style.json) · 24 seconds at 30 fps · `docu_drone`

Serve the repository root so the import map resolves the local Three.js module. The demo uses a linear scene buffer with a depth texture. The second pass integrates the searchlight along the viewing ray up to the nearest surface. The lamp mount, shaft and water highlight share a position and direction. Keep these together when changing the flight path in `compose`.

Both aspect ratios use the same seeded geometry and timeline. For still checks, use `?capture=1&aspect=16:9` or `?capture=1&aspect=9:16` and call `window.seekTo(seconds)`. Suggested samples are 2.5, 7, 11, 13.6, 16.5 and 22 seconds.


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
