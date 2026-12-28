---
name: tv-metro-line-growth
description: "Dùng khi yêu cầu video Bản Đồ Mạng Lưới Tàu Điện Phát Triển Theo Năm hoặc Metro Line Growth."
---

# Bản Đồ Mạng Lưới Tàu Điện Phát Triển Theo Năm

Bản đồ đường phố 2D nhìn thẳng từ trên xuống vẽ các tuyến spline tàu điện mọc dài nối trạm và nhảy số km theo năm; khác bản đồ bất động sản wRdPxa-q7Oc.

Bảng màu gợi ý theo thứ tự nguồn #ACCCDF #DEDEDC #EC1625 #1244C7 #008949 #E7AA00 #101216.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Metro Line Growth cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / metro-line-growth

# 109 · Metro Line Growth / 地铁线路年代生长图

**1900 to 2026: How One Rail Grid Rewired a Megacity** follows the fictional Bay City Metro. The coastline, opening dates and distances illustrate a possible network history. The geographic map and typography take their cues from [@MetroLiner](https://www.youtube.com/@MetroLiner).

## The map

Keep the camera overhead. Give each district its own street bearing and block size. White avenues, pale grey courtyards, muted parkland and blue water make the saturated routes easy to follow. The piers, bridges and twin runways help viewers recognise the same places as the map gets smaller.

Use small white stops edged in the line colour. A second service turns the stop into a larger black ring and sends two pulses across the junction. Reserve the heaviest black type for the year. Set the city name, calendar scale and running totals directly over the bay.

## The 24-second shot

| Time | What changes |
| --- | --- |
| 0–4.6 s | Start on 12 working stations. The blue line crosses the red line at Central. |
| 4.6–9 s | Follow the red tunnel to Eastport as the gold loop closes on the west bank. |
| 9–13.6 s | Violet connects the east bank. The last station label fades as the map widens. |
| 13.6–18 s | Pink crosses the inner loop and orange heads towards the airport. |
| 18–24 s | The outer branches finish at 22.6 s. Hold 2026 on 10 lines, 298 stations and 367.7 km. |

## Adapting the demo

- Edit `SECTIONS` in the HTML. Each row gives a line colour, start and end in seconds, then the control points. Repeat a coordinate to create a shared stop. Multiple sections of one colour can grow in opposite directions.
- Three.js splines supply the measured path for both the moving tip and the distance total. `KM_PER_UNIT` sets the survey scale. A transfer counts once in the station total.
- Landscape places the year at lower left. Portrait turns the survey clockwise and places the year at upper left. Station names have independent screen offsets for each view.
- Use the `editorial_pulse` bed at 30 fps. Keep the opening clicks sparse and let the final chime mark the completed network.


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
