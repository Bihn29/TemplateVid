---
name: tv-algorithm-manim-canvas
description: "Dùng khi yêu cầu video Trực Quan Hóa Sóng Tìm Đường Thuật Toán hoặc Animated Algorithm Visualizer."
---

# Trực Quan Hóa Sóng Tìm Đường Thuật Toán

Bản đồ đường phố nền tím phát sóng lan truyền đồng mức (marching squares) cho Dijkstra/A* cùng công thức toán; khác mẫu dạy toán SVG O26n-kAx8F0.

Bảng màu gợi ý theo thứ tự nguồn #100D25 #361080 #7B32E3 #D9C6FF #A7C5FF #FFF568 #FFFBFF.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Animated Algorithm Visualizer cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / algorithm-manim-canvas

# Algorithm Waves on Canvas · 算法形态渐变画布

[Dijkstra vs A*: Watching Search Waves Collide](demo/index.html) · 24 seconds · 30 fps · `minimal_pad`

## Art direction

The [@Reducible](https://www.youtube.com/@Reducible) references pair fine road lines and luminous yellow marks with large serif type. Draw the city in lavender over a grainy violet wash that falls into deep slate. Leave a dark channel between the banks. Keep the camera overhead so the two bridges stay easy to compare.

## Reading the map

- **S** marks the start and **G** the goal. Numbers on roads give traversal costs. Show selected costs during the race and every cost on the winning route in the closing shot.
- **Periwinkle** follows Dijkstra. **Lemon yellow** follows A*. A bright hollow ring marks a queued node. A filled point counts as visited when it leaves the priority queue. Both counters include S and G.
- The moving contours follow the settled nodes. The dashed line to G represents the straight-line estimate. Dijkstra ranks by accumulated cost *g*. A* ranks by *g + h*, with *h* equal to straight-line distance in map units divided by 18. Each edge costs at least its length divided by 18.

## Choreography

| Seconds | Picture |
| --- | --- |
| 0–3.7 | A golden route crosses the lower bridge. It splits into two traces, then retracts to S. |
| 3.7–10.0 | Each search settles one node every five frames. Dijkstra spreads across the near bank while A* reaches toward G. |
| 10.0–16.9 | A* stops at 39 visits. Its route lights up as Dijkstra continues to 80. |
| 16.9–24 | The city recedes. The two paths coincide, the streets return, and the 12 edge costs appear in sequence. Both paths cost 72. A* visited 41 fewer nodes on this map. |

Keep identical logical coordinates and edge weights in both formats. Place the maps side by side in landscape. Stack them in portrait, moving each formula alongside its heading. Use the same expansion cadence in both views so viewers can compare visit counts directly. The clock illustrates work per visit and does not measure processor time.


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
