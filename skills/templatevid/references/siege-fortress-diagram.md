---
name: tv-siege-fortress-diagram
description: "Dùng khi yêu cầu video Bản Đồ Vây Thành Nghiêng Khối & Mặt Cắt Pháo Đài hoặc Siege Fortress Diagram."
---

# Bản Đồ Vây Thành Nghiêng Khối & Mặt Cắt Pháo Đài

Bản đồ khắc cổ nghiêng góc 3D dựng nổi mái nhà và mặt cắt pháo đài đá kèm vạch kiểm đếm 21 năm; chưa có trong danh sách mẫu.

Bảng màu gợi ý theo thứ tự nguồn #209FE4 #699342 #F5E3BD #91232B #201A1C.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Siege Fortress Diagram cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / siege-fortress-diagram

# Siege Fortress Diagram · 要塞攻城剖面图解

[24-second demo](demo/index.html) · [Portrait](demo/index.html?aspect=9:16) · [Metadata](style.json)

A plumed figure and a black-and-white cat stand beside a map of Candia. As the camera turns, the roofs rise above the streets. A slice through the southern bastion reveals stone and ochre earth. The map then counts the years from 1648 to 1669.

## Shot plan

| Seconds | Picture | Cue |
| --- | --- | --- |
| 0–4 | Open on **21 YEARS / UNDER SIEGE** over the blue sea. Frame the figure against the green coast. | Low impact, then a page turn |
| 4–9 | Rise to a plan view. Locate the Venetians and Ottomans, then mark the seven bastions in sequence. | Pen stroke |
| 9–14 | Lower the camera, orbit toward Martinengo and advance the section through its tip. Follow the cut with the label leader. | Sweep and stamp |
| 14–20 | Pull back. Four ticks per second fill 21 tally marks as the year changes. | One tick per elapsed year |
| 20–24 | Change the city standards and bring the opening illustration back under **1669 / CANDIA FALLS**. | Low impact and page turn |

The stage exposes timed Foley events. The film builder uses the `docu_drone` music preset in [style.json](style.json).

## Drawing the plate

- Set black Georgia capitals over azure water. Keep a narrow ivory keyline and soft white halo. Reserve parchment ribbons for names and the tally legend.
- Use the darkest values on the coat, eyes, lettering and nearest masonry. Let terracotta roofs, buff stone and red flags stand out against olive ground. Keep the paper grain still as the coast turns.
- In landscape the figure occupies the left third. In portrait the title, port and figure stack vertically, with a compass rose opposite the cat. In both formats `typeLayer` positions live text from `st.safe` and registers it through `st.drawText`.
- `survey(t)` derives one orthographic basis from the local Three.js camera. Canvas draws the projected faces, engraving and lettering. `wall` and `tips` define the plan. `sectionZ` locates the earth edge, cut stone and label anchor together. If the apex moves, update the adjacent vertex indices in `cutStone` as well.
- Use `?capture=1&aspect=16:9` or `?capture=1&aspect=9:16` on the repository server. Useful proof times are 1.5, 6.8, 12, 17.5 and 22.5 seconds. Seek directly to 12 seconds to see the cut at full depth.

## Reference and interpretation

The supplied [SandRhoman History thumbnail](https://www.youtube.com/watch?v=XQQy5V0jOkQ) informs the composition. The portrait, cat, buildings, ships and terrain are original procedural drawings. The supplied channel snapshot is preserved in `benchmarkChannel`.

The [Municipality of Heraklion](https://www.heraklion.gr/en/visitor/history/tour-of-the-city.html) records the siege dates and Ottoman capture. [UNESCO’s description of the Venetian walls](https://whc.unesco.org/fr/listesindicatives/5855) identifies the triangular plan, seven bastions and Martinengo at the inland apex. The blue perimeter, streets, camp, section materials and heraldry are illustrative. The tally measures elapsed years only.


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
