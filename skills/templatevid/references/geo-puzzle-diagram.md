---
name: tv-geo-puzzle-diagram
description: "Dùng khi yêu cầu video Bản Đồ Đố So Sánh Hai Thời Kỳ & Mặt Cắt Bồi Tụ hoặc Geography Puzzles."
---

# Bản Đồ Đố So Sánh Hai Thời Kỳ & Mặt Cắt Bồi Tụ

Đặt hai bản đồ cùng tỷ lệ cạnh nhau tìm điểm khác biệt đường bờ biển rồi chuyển vào mặt cắt 3D trầm tích sông bồi tụ; chưa có trong danh sách.

Bảng màu gợi ý theo thứ tự nguồn #E4CBA9 #4866A4 #548479 #FFDA16 #151419 #DA4328.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Geography Puzzles cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / geo-puzzle-diagram

# Geography Puzzles · 地理冷知识图解

**146 · Business, Money & Global Maps**
Benchmark [KhAnubis](https://www.youtube.com/@KhAnubis) · 24 seconds at 30 fps

## Art direction

Start with two north-up maps at the same scale. Hold one red temple pin at Ur and let the viewer find the changed shoreline. Use a single black rule between the maps, oversized yellow Impact dates with ink outlines, and a small compass on a folded yellow corner. Stack the maps for vertical video. Keep both dates upright and reserve space above the first pin for the question.

Build the desert from warm sand, directional hill shading and irregular ridges. Cut a blue Gulf into the terrain with a narrow turquoise shelf. Keep the rivers green at the edges. Use white dashes for travel and yellow dots for moving sediment. Attach labels to the geography, with short white captions in the safe area.

## Shot rhythm

| Seconds | Picture and sound |
| --- | --- |
| 0–4.5 | Compare 3000 BC and today. The pins pulse together as the question lands. |
| 4.5–10 | Follow the sailboat toward Ur. The wake becomes a dashed route. Chime on arrival. |
| 10–13.5 | Pan down the Tigris and Euphrates. Grains travel along both channels. |
| 13.5–19.5 | Orbit a shallow orthographic cutaway. Let the grains settle and the sediment layers advance into the water. |
| 19.5–24 | Return to the matched pair. Trace the earlier shore on the modern map and point to the delta. Chime on “Ur stayed put.” |

The stage supplies narration cues and audio events over `docu_drone`. Use `?nocap=1` for clean maps with place names and dates. The terrain uses fixed seeds. Three.js projects the cutaway onto Canvas without a WebGL dependency.

## Map accuracy

The early coast, marsh channels and sailing route are illustrative. The port is documented, but the precise ancient shoreline is uncertain. Retain the reconstruction label. See [Hammer and Di Michele on Ur’s harbors](https://doi.org/10.1086/725907) and [the regional shoreline reconstruction](https://www.sciencedirect.com/science/article/pii/S1464343X18303807).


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
