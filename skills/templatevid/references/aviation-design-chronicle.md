---
name: tv-aviation-design-chronicle
description: "Dùng khi yêu cầu video Mặt Cắt Máy Bay Vùng Cực 3D hoặc Cinematic 3D Aviation Cutaway."
---

# Mặt Cắt Máy Bay Vùng Cực 3D

Máy bay 3D lột vỏ lộ sườn khoang giữa bầu trời vùng cực, đối chiếu bản vẽ sải cánh trực giao và biểu đồ đường bay Bắc Cực; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #141426 #144555 #77CEC7 #F6FBF3 #FFC662 #CD502B.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Cinematic 3D Aviation Cutaway cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / aviation-design-chronicle

# Aviation Design Chronicle · 航空器设计编年史（电影感 CGI）

**Aurora • Over the North Pole** is a fictional design study. The aircraft, dates, dimensions and performance figures illustrate a design story. The simplified polar chart is for screen use only.

## Art direction

Borrow the light hierarchy from Mustard’s *What Happened To The Nautilus?* thumbnail. Frame the machine against a bright break in a cold, dark landscape. Let amber light escape through one opening. Keep the matte silver nose and the cabin ribs in sharp focus against hazy ice ridges. Reserve vermilion for painted identification marks and gold for the evidence.

| Time | Camera and visual argument |
| --- | --- |
| 00–05 | Orbit below the near wing. The complete aircraft and its exposed cabin share the frame with a two-line white title and gold rule. |
| 05–10 | Track along the fuselage. A fine leader connects the fourteen-row brief to a seat above the cargo bays. |
| 10–15 | Match two top views at the same scale. Hold the fuselage fixed as the span grows from 38 to 46 metres. Gold marks the extensions. |
| 15–20 | Rotate a polar chart under the route. Retain the original 4,000 km circle as a dashed line while the proposed range reaches 5,600 km. |
| 20–24 | Return above the wing with the skin closed. Hold the last word through the final frame. |

## Production notes

- Loft the hull and airfoils in Three.js. Paint windows, seams, rivets and propeller blur on local Canvas textures. Use seeded noise for relief, cloud cover and grain.
- Set large white capitals flush left inside the stage safe area. In portrait, bank the aircraft diagonally, track a shorter cabin section and stack the plans. Keep labels horizontal.
- Use the stage narration and caption cues for the documentary read. Keep the screen clear for the chapter titles and measurements. Mix the requested `docu_drone` bed under the voice, with short whooshes on cuts and a chime at arrival.
- The demo runs for 24 seconds at 30 fps. Camera position, lens shift, propeller phase, chart progress and film grain derive from the requested time.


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
