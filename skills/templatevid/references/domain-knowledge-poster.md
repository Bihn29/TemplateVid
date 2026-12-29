---
name: tv-domain-knowledge-poster
description: "Dùng khi yêu cầu video Bản Đồ Tổng Quan Tri Thức Một Tờ Lớn hoặc Subject Map & Knowledge Poster."
---

# Bản Đồ Tổng Quan Tri Thức Một Tờ Lớn

Toàn bộ video là một tấm áp phích vẽ tay nhiều vùng màu pastel nối bằng đường chấm, camera bay phóng to từ vùng này sang vùng khác và khoanh đỏ công thức; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #FFBDA8 #A9D9EF #DAADE2 #ACD488 #FFF6DD #211B23.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Subject Map & Knowledge Poster cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / domain-knowledge-poster

# Domain Knowledge Poster · 学科全景知识海报

Follow three landmarks on a single illustrated sheet. An apple drops beside a tree, Earth rounds a dip in a coordinate grid, and a photon travels away from an atom. The camera returns to the whole sheet with three circled equations and a red line joining the branches.

The visual reference is the supplied thumbnail for [The Map of Physics](https://www.youtube.com/watch?v=ZihywtixUYo) by @DomainofScience. The demo draws its own lettering, coastlines, diagrams and paper texture. The diagrams are mnemonic illustrations. The atomic orbits and gravity well are schematic.

## Directing the 24 seconds

| Time | Camera and ink |
| --- | --- |
| 0–2.55 s | Hold the white felt-tip title on dimmed paper. Let the map enlarge slightly as the ink clears. |
| 2.55–7.90 s | Push into the peach region. Follow the falling apple and circle **F = ma** at 5.2 s. |
| 7.90–13.50 s | Trace the first dotted crossing to the blue region. Earth passes the Sun. Circle **E = mc²** at 10.6 s. |
| 13.50–19.70 s | Follow the second crossing to the violet region. Electrons pass behind and in front of the nucleus. Circle **E = hf** at 16.4 s. |
| 19.70–24 s | Pull back until all three equations and both crossings are visible. Let the last two seconds settle on the map. |

Use the `editorial_pulse` bed with the stage's paper flips and quiet whooshes at camera departures. Align marker sounds with the first stroke of each circle.

## Drawing the sheet

- Start with peach, sky blue and lilac land masses on a leaf-green ground. Use near-black coastlines, a cream cloud for philosophy and a mauve coast for open questions. Keep the grain fixed to the paper.
- Give each branch one large moving demonstration, four smaller sketches with narrow inked labels and a cream equation slip. Keep the red pencil marks after leaving a branch so the final view records the journey.
- Draw headings from the rounded capital strokes in `alphabet`. Vary baseline, angle and pen width slightly. Reserve white for the cover. The opening holds **THE MAP / OF / PHYSICS** across the wide sheet and splits **THE** and **MAP** into separate lines on a phone.
- Use the broad reference composition across 1920 × 1080. In 1080 × 1920, stagger the three regions down the page. Keep the drawings in proportion and place the spare diagrams in the outer bends.

## Adapting the demo

Edit `branches` for titles, four topic pairs, artwork and equations. Add small drawings to `diagrams` in a roughly 110 × 80 unit box. Adjust `wide`, `tall`, the land contours and the two cubic crossings together when moving a landmark. The camera reads its destinations from the same arrays. Treat the red route as reading order.

The stage supplies time, aspect and safe bounds. Three.js rotates vectors, then Canvas draws the projected curves with the same pen as the rest of the poster. Use absolute time for every pose, including the partial red marks. The fixed seed is only for the paper.

Check the cover, camera crossings and final overview in both aspects. Project the full label before fading it near the safe edge. Keep the title footprint clear while the cover is visible. Hand-drawn headings register their own screen boxes, while topic names and equations use `st.drawText`.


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
