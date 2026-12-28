---
name: tv-anatomy-orbit-tutorial
description: "Dùng khi yêu cầu video Bài Giảng Giải Phẫu Cơ Vai Xoay Vòng 3D hoặc 3D Anatomy Orbit Tutorial."
---

# Bài Giảng Giải Phẫu Cơ Vai Xoay Vòng 3D

Camera trực giao 3D xoay tròn quanh khớp vai người, làm tan dần lớp cơ nông và tô vàng từng bó cơ xoay gắn xương; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #343C46 #B6C3D8 #F2E4CB #AC3929 #FFDA43 #206E6B.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 3D Anatomy Orbit Tutorial cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / anatomy-orbit-tutorial

# 3D Anatomy Orbit Tutorial · 三维解剖环绕教程

The viewer follows one left shoulder from the back to the front. Keep the arm in frame as a landmark while the surrounding layers dissolve. The opening borrows the composition of AnatomyZone’s *Rotator Cuff* thumbnail, with an original shoulder emblem and procedurally modelled anatomy.

## Look

- Blend slate `#343C46` into blue-grey `#B6C3D8`. Set the opening title in large, light geometric sans with a diffuse white halo. Reserve deep teal for the atlas signature and leader dots.
- Sweep elliptical sections along each fibre path. Flatten the red muscle bellies into pale tendons at the humerus. Use the same longitudinal grain for colour and bump relief, with a thin translucent sheath above it. Keep bone warm ivory and joint cartilage slightly cooler.
- Light the model from above and to camera left. Move the key and rim with the orbit. Gold marks the joint in the opener, then the muscle under discussion.

## 24 seconds at 30 fps

| Time | Camera and teaching beat |
| --- | --- |
| 0–3.4 s | Start posterolateral, with upper arm, ribs and trapezius visible. Dissolve the superficial layers and bony arch. |
| 3.4–7.4 s | Rise above the joint to follow supraspinatus over the humeral head. |
| 7.4–11.5 s | Level the view to show the broad fan of infraspinatus. |
| 11.5–15.6 s | Dip below the joint to separate teres minor from the fan above. |
| 15.6–20.5 s | Orbit around the arm to reveal subscapularis on the anterior face. |
| 20.5–24 s | Cut back to the posterior view. Restore the arch and show the cuff together. |

## Labels and sound

Project the attachment markers from mesh vertices through the same orthographic camera used for the anatomy. Keep text level in Canvas. In landscape, reserve the left column for the muscle name and both leaders. In portrait, place the insertion above the model and the origin below it. Reserve the bottom safe line for one spoken thought.

The demo supplies timed English narration cues and restrained sound events for a calm delivery over `editorial_pulse`. The meshes illustrate relative positions, with simplified attachment areas. See [NCBI Bookshelf’s shoulder anatomy reference](https://www.ncbi.nlm.nih.gov/books/NBK536933/) for the anatomical terminology.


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
