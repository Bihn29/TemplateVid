---
name: tv-heritage-architecture-walk
description: "Dùng khi yêu cầu video Dạo Bước Quần Thể Kiến Trúc La Mã 3D hoặc Heritage Architecture Walk."
---

# Dạo Bước Quần Thể Kiến Trúc La Mã 3D

Camera bay từ mái ngói xuống hàng cột đá cẩm thạch, xuyên qua vòm trần và dựng từng vì kèo mái gỗ theo nhịp 3D; khác các mẫu ảnh BĐS.

Bảng màu gợi ý theo thứ tự nguồn #F0E3CB #CBB494 #AA5032 #762F2B #C99C51 #394638 #342924.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Heritage Architecture Walk cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / heritage-architecture-walk

# 111 · Heritage Architecture Walk · 古迹建筑三维漫游

[Forum & Colonnade: Rebuilding Stone by Stone](demo/index.html) runs 24 seconds at 30 fps. Five camera moves follow the 4.8-second bars of `docu_drone`.

## Art direction

Borrow the oblique aerial view, dense terracotta roofscape and dark-edged white serif titles of [History in 3D](https://www.youtube.com/@historyin3d). Keep the temple pediment, red standards and patterned court visible as landmarks. A low western sun picks out the flutes and throws long shadows across the paving. Cooler skylight preserves the carving inside the arcade.

The forum is an original Roman architectural study. The dimensions describe this model. A site-specific reconstruction would need survey data.

## Shot plan

| Seconds | Camera and structure |
| --- | --- |
| 0–4.8 | Descend over the tiled streets toward the six-column temple and the inlaid court. |
| 4.8–9.6 | Track along the limestone portico. Mark 4 m between column axes. |
| 9.6–14.4 | Measure the 3 m clear opening, then move beneath the marble arch and its coffered barrel vault. |
| 14.4–19.2 | Cut above the east portico. Ten timber trusses pivot upright in sequence. Trace the 8 m between supports as the tile courses return. |
| 19.2–24 | Approach the fifteen steps on the temple axis. Clear the lettering for the final view. |

## Framing and reuse

Use the separate `wide` and `tall` camera keys to retain the principal structure in each aspect. Keep headings and short explanations in the lower safe area. Project each metre mark from the model so the divisions compress with distance. When changing a bay, update its geometry and ruler endpoints together.

Seeded surface maps, instanced stonework and moving roof assemblies share one Three.js scene. The stage supplies time for every camera, construction cue and label. All scenery is generated locally.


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
