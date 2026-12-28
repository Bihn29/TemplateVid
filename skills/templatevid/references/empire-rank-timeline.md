---
name: tv-empire-rank-timeline
description: "Dùng khi yêu cầu video Bản Đồ Kết Hợp Thanh Xếp Hạng Diện Tích Đế Quốc hoặc Empire Rank Timeline."
---

# Bản Đồ Kết Hợp Thanh Xếp Hạng Diện Tích Đế Quốc

Chia khung bản đồ trực giao song song bảng thanh ngang xếp hạng diện tích cực đại và thanh trượt mốc năm phía dưới; chưa có mẫu kết hợp này.

Bảng màu gợi ý theo thứ tự nguồn #393E41 #5CABCB #EBEBEB #FF8083 #F5B840 #389672 #9369BA #E94C58.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Empire Rank Timeline cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / empire-rank-timeline

# Empire Rank Timeline · 帝国排行时间轴

A 24-second, 30 fps comparison of five selected empires. The visual reference is Cottereau’s [100 Largest Empires in History](https://www.youtube.com/watch?v=sPeRba-dZj4).

## Picture and motion

- Open on heavy white capitals across charcoal, an uninterrupted blue ocean, pale coastlines and the Umayyad territories in coral. Omit the thumbnail’s black player margins.
- At 2.0, 5.8, 10.2, 14.6 and 19.2 seconds, land on a new peak year. A front-facing Three.js orthographic camera pans and pushes across the Canvas map. Each local place name anchors the viewer geographically.
- Match the map fill to its bar. Rank only the entries revealed so far, on one fixed scale in millions of km². Open a slot, stamp the name and lifespan beside the value, then extend the bar. The rail advances by observation, with equal space for each milestone.
- In landscape, place the standings to the right. In portrait, stack the map above them and shorten it as the list grows. Keep the year rail below both.
- Use the renderer’s `docu_drone` bed. A whoosh leads each change, an impact marks the year and a short stamp lands as the bar settles.

## Map and data

The demo embeds simplified public-domain [Natural Earth land and lake outlines at 1:50m](https://www.naturalearthdata.com/downloads/50m-physical-vectors/). The historical masks are hand-drawn approximations clipped to land. The bars use [published peak-area estimates](https://en.wikipedia.org/wiki/List_of_largest_empires#Empires_at_their_greatest_extent) independently of the projection. The 1309 snapshot groups the [Mongol successor khanates](https://thewheeleratlas.com/topics/mongol-empire). The British span follows the [1583–1997 Oxford timeline](https://moodle2.units.it/pluginfile.php/445225/mod_resource/content/1/British%20empire%201583%20-%201997%20-%20Oxford%20Reference.pdf).

Edit `peaks` in chronological order. Each record holds a cue in seconds, a lifespan, a peak year and area, a fill, camera framing, a city and SVG path commands in longitude and latitude. The stage derives rank order, chapter boundaries, label cues and percussion from these records.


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
