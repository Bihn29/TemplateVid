---
name: tv-civic-infra-exploded
description: "Dùng khi yêu cầu video Tách Lớp Hạ Tầng Phố Thị & Cáp Biển 3D hoặc Civic Infrastructure Exploded."
---

# Tách Lớp Hạ Tầng Phố Thị & Cáp Biển 3D

Cảnh cắt lớp khu phố ven biển 3D nhấc mặt đường lộ cáp quang ngầm, rút lồng từng lớp vỏ cáp dọc trục và theo xung sáng xuyên Đại Tây Dương; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #041626 #126479 #73DDE8 #FF9845 #FFE0A1 #F6FAFF.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Civic Infrastructure Exploded cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / civic-infra-exploded

# Civic Infrastructure Exploded · 市政基础设施爆炸分解动画

Follow one white pulse from a city block into a submarine cable and back up through the street on the opposite shore. The visual reference is the supplied Exploded Works cable thumbnail. The signature composition pairs a distant, blue-rimmed Earth with a dark foreground cable, warm cut edges and tightly stacked white type.

| Time | Camera and action |
| --- | --- |
| 0–4 s | Push in on an angled cutaway. Light races between copper sockets against a turning globe. |
| 4–9 s | Orbit a miniature coastal district. Raise the street and lower the soil to expose a buried fiber line. |
| 9–14 s | Telescope the jacket, wire armor and copper sleeve along their common axis. Move the leader from the helical wires to the glass. |
| 14–19 s | Turn toward the North Atlantic. Trace one west-to-east crossing in white over a quieter amber network. |
| 19–24 s | Reverse the signal through the receiving district, then lower the street into place. |

Use cool highlights to separate rubber from steel. Keep the hottest bloom on the moving signal. The globe and utility paths are schematic. The exaggerated spacing shows the order of the parts.

In landscape, balance the headline against the subject. In portrait, move the type above it, steepen the cable diagonal and open the street farther. Keep one spoken thought per caption cue in the lower safe area. Time the UI ticks to signal handoffs and mechanical clicks to the ends of the slides over `editorial_pulse`.

The demo uses a local Three.js import map, generated geometry and a procedural atlas. Stage time drives every shot at 30 fps, including direct seeks and aspect changes.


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
