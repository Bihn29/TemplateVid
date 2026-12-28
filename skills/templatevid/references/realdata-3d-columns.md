---
name: tv-realdata-3d-columns
description: "Dùng khi yêu cầu video So Sánh Chiều Cao Tượng Đài & Tháp Kính 3D hoặc 3D Monument Scale Comparison."
---

# So Sánh Chiều Cao Tượng Đài & Tháp Kính 3D

Camera phối cảnh 3D chạy dọc hàng tượng đài ven sông có xe cộ qua lại rồi bay lên tầng mây lướt qua các tháp kính cắm cờ; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #DDF9FA #899FB2 #384F77 #10151D #FFFFFF #F9D525 #DD8D32 #68A997.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 3D Monument Scale Comparison cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / realdata-3d-columns

# 3D Monument Data Column Showcase · 三维雕像群与数据柱状对比大秀

A human figure establishes scale on a tiled plaza. The camera travels along six statues beside a road, then follows the same ranking up a line of blue glass towers. Passing vehicles, changing sightlines and small flags show the size of the subjects before the numbers register.

The visual reference is [Real Data Comparison’s statue comparison](https://www.youtube.com/watch?v=YEPJDkZRdJU) and the supplied in-video frames from [@RealDatacomparison](https://www.youtube.com/@RealDatacomparison). The tower sequence adapts the channel’s portrait treatment to the same six monuments.

## Shot list

| Time at 30 fps | Frames | Direction |
| --- | --- | --- |
| 0–3.6 s | 0–107 | Pull away from the 176 cm figure. Set white type on a floating black placard and bring deep yellow lettering across the foreground. |
| 3.6–9.2 s | 108–275 | Cut to the road. Track past the 42 m Amitabha Buddha, 67 m Confucius and 93 m Statue of Liberty as the lens rises. |
| 9.2–15.2 s | 276–455 | Cut back to a wider view. Continue past bronze Ushiku, the gold halo of Guanyin and the gilded Laykyun Sekkya. Let moving traffic cross the lower edge. |
| 15.2–20.4 s | 456–611 | Cut above the clouds. Revisit the ranking on tiled towers with sculpted portraits, national flags and gold-edged numerals. |
| 20.4–24 s | 612–719 | Reverse the viewing angle and push toward the 115 m leader. Let the camera settle while the flags keep moving. |

## Art direction

- Light the front left of the figures with a warm directional key. Use a cool sky fill and rear rim to separate the dark bronze, pale stone, oxidized copper and gold. Preserve contact shadows and the receding square grid.
- Start with a pale cyan horizon `#DDF9FA`, cool paving near `#899FB2` and a black-blue plaque near `#10151D`. Pair white figures and names with yellow title faces near `#F9D525`. Give the foreground type a dark extruded edge.
- Use an orange-to-red backdrop behind each tower portrait. Keep the blue country tab inside the portrait, the name on the black lintel and the number over the glass. Render the unit in yellow. The flags and the number travel with each building.
- Use the `editorial_pulse` bed. The stage event list marks the title impact, cuts and closing chime.

## Data and geometry

The `entries` array in [demo/index.html](demo/index.html) pairs each sculpt with its country, flag, displayed metres and plaza position. The numbers reproduce the supplied frames for visual comparison. They can include different pedestal conventions. For a factual ranking, verify heights against a common measurement convention before replacing the data.

The plaza uses one scene unit per ten metres, measured from the bottom of the model to its highest point. The opening figure has its own camera scale. The towers share a 16-unit shaft below the visible comparison and gain 0.077 units per metre. Compare roof elevations and printed numbers. The cloud layer hides the base.

Build each portrait from the finished geometry with an orthographic camera. The demo caches these six views at startup. Tiled glass, flags, surface grain and clouds are generated locally. Camera poses, traffic and cloth displacement depend on the requested stage time.

## Framing and review

Landscape tracks multiple figures across the plaza. Portrait travels farther along the row, slows over each tower and stacks the title in three lines. Placards project from the models and fade at the safe boundaries. Keep every text face in the stage readcheck registry.

Serve from the repository root. Append `?aspect=16:9&capture=1` or `?aspect=9:16&capture=1` to the demo URL. Add `&safe=1` for guides. For a six-still review, sample 1.5, 5.2, 10.5, 14.6, 17.8 and 23.2 seconds. Inspect the crown and torch silhouettes, road visibility, text clearance, flag attachment and final number contrast.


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
