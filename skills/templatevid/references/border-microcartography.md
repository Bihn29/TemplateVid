---
name: tv-border-microcartography
description: "Dùng khi yêu cầu video Kính Lúp Vi Địa Lý & So Sánh Hình Dáng Quốc Gia hoặc Border Microcartography."
---

# Kính Lúp Vi Địa Lý & So Sánh Hình Dáng Quốc Gia

Bản đồ thế giới có điểm định vị nhấp nháy nối mũi tên sang ô tròn phóng đại đường biên và đặt cạnh nhau hai hình bóng quốc gia chuẩn hóa diện tích; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #0D304E #768445 #DFCB96 #D00D30 #050507 #FFFFFF.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Border Microcartography cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / border-microcartography

# Border Microcartography · 边界微地理图解

**Visual reference** — WonderWhy’s *Fun Fact About Every Country in the World – Part 1* thumbnail. Set heavy white type on alternating crimson and black strips. Bleed each strip to the left edge and cut its right edge just past the last letter. Keep the ocean deep blue and let green, sand and snow describe the land.

## Shot plan · 24 seconds at 30 fps

| Time | Picture and motion |
| --- | --- |
| 0–3.6 s | Open on the world. Two pulsing locators mark the regions that contain three countries. Push toward the map on the last beat. |
| 3.6–8.4 s | Hold Lesotho in red within South Africa. A curved arrow links the country to a circular enlargement. Trace its perimeter in white. |
| 8.4–13.2 s | Cut to Italy. Keep the Adriatic visible as San Marino expands in the lens. |
| 13.2–18.4 s | Move down the peninsula to Rome. Switch from hillshade to an illustrative street pattern around Vatican City. |
| 18.4–24 s | Dim the world and compare Lesotho with San Marino at one area scale. Show the division, then reveal the rounded ratio. |

## Production notes

- A Three.js orthographic camera projects both the Canvas paths and their anchors. Use a separate local projection for each region. Place the lens to the right in landscape and below the pin in portrait. Measure every text line with the stage and keep it inside the safe bounds.
- The lens uses an independent zoom for each country. In the comparison, normalize each silhouette by polygon area before scaling it to the UN surface areas for [Lesotho](https://unstats.un.org/UNSDWebsite/publications/pocketbook/world-stats-pocketbook-2025.pdf#page=160) and [San Marino](https://unstats.un.org/UNSDWebsite/publications/pocketbook/world-stats-pocketbook-2025.pdf#page=223).
- Use a dry voice over a low `docu_drone` bed. Lead each focus cut with a short whoosh, then a marker cue as the outline draws. Narration, captions and sound events are stage metadata.
- Coastlines and regional boundaries use simplified [Natural Earth land](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/) and [country vectors](https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-countries/). The two small outlines follow public-domain maps of [San Marino](https://commons.wikimedia.org/wiki/File:San_Marino_CIA_map.gif) and [Vatican City](https://commons.wikimedia.org/wiki/File:Map_of_Vatican_City.jpg). Relief and city blocks are procedural illustrations. All geometry is inline.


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
