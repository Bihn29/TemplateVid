---
name: tv-nation-animated-chronicle
description: "Dùng khi yêu cầu video Sân Khấu Rèm Nhung & Bản Đồ Lịch Sử Nghiêng 3D hoặc Nation Animated Chronicle."
---

# Sân Khấu Rèm Nhung & Bản Đồ Lịch Sử Nghiêng 3D

Các nhân vật triều đình cắt giấy đứng hai bên tấm bản đồ nghiêng 3D giữa rèm nhung với biên giới chia cắt đổi màu; khác sân khấu rối có khán giả Y9O-YpKYCRE.

Bảng màu gợi ý theo thứ tự nguồn #A32140 #E6B15B #36567B #428575 #EED4A1 #20151E.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Nation Animated Chronicle cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / nation-animated-chronicle

# Nation Animated Chronicle · 国家动画编年史

A court comedy turns into a moving historical atlas. The staging takes its cue from the supplied [Suibhne Poland thumbnail](https://www.youtube.com/watch?v=bcYvYyQN29c). Draw the cast, costumes, scenery and map from paths. The courtiers are fictional personifications.

## Picture and movement

- **0–4.5 s** — Frame the map between deeply folded velvet curtains. A powdered wig, cocked hats and a feathered cap give the four figures distinct silhouettes. A glance precedes each reach. Project the atlas through a Three.js perspective camera and tilt the sheet towards the viewer.
- **4.5–19.2 s** — Step through 1772, 1793 and 1795. Keep Warsaw anchored as Prussian blue, Russian green and Austrian ochre spread into the crimson Commonwealth. A bright moving edge shows each transfer. A dashed line preserves the earlier outline. The ruler marks chapters at equal intervals.
- **19.2–24 s** — A sweep of white and red carries the eye to a flag rising over Warsaw. Separate the roofs, clock tower and sky with parallax. Finish on the date and the return of independence.

## Type and sound

Use heavy ivory lettering with a dark ink keyline. In landscape, keep the speaker beside the atlas. In portrait, put the speaker in a gilt miniature above the map and set captions in two meaning-based lines. Keep all lettering in the stage text registry. Use the `docu_drone` bed with paper turns, stamp accents and a closing chime.

## Reuse

The 24-second demo runs at 30 fps. Change the chapter dates, paired caption lines and frontier arcs together. Adjacent polygons reuse the same edges in reverse order. Time, seeded grain and analytic poses determine each frame.

The borders are schematic. For chronology, see the Polish education platform’s [partition overview](https://zpe.gov.pl/a/odrodzenie-w-upadku---powtorzenie/Dys9YKzhb) and the Polish foreign ministry’s [account of independence](https://www.gov.pl/web/diplomacy/national-independence-day).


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
