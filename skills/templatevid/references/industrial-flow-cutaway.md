---
name: tv-industrial-flow-cutaway
description: "Dùng khi yêu cầu video Tháp Chưng Cất & Dòng Chảy Công Nghiệp 3D hoặc Industrial Flow Cutaway."
---

# Tháp Chưng Cất & Dòng Chảy Công Nghiệp 3D

Mặt cắt CAD 3D tháp lọc dầu phản chiếu ánh sáng studio giữa hai ly mẫu dầu thô-hổ phách với bọt khí và dòng lỏng chuyển động qua khay sàng; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #030608 #94DFE9 #D7DFE6 #FF941B #FFF126.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Industrial Flow Cutaway cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / industrial-flow-cutaway

# Industrial Flow Cutaway · 工业流程剖视动画

Follow one stream through a machine. The opening pairs a glass of black crude with a glass of amber distillate. Between them, a section through the tower reveals how the two are related. Keep the cut face, pipe connections and flow direction visible as the camera moves.

## Visual direction

- **Camera** — Begin above the feed line, looking down into the samples. Push in to the nozzle, crane up the sieve trays, follow the side pipe and pull back. The portrait camera backs away and stacks the two samples diagonally. Both formats use the same model.
- **Materials** — Reflect long white studio lights in brushed steel, polished flanges and glass. Keep the upper background nearly black above a cyan floor. Slightly defocus the distant pipe racks. Use warm amber highlights inside the cut to separate the trays from the shell.
- **Flow** — Move bright bands along bent pipes. Let vapor rise through the perforations and liquid fall beside alternating downcomers. Keep the sample rims still relative to the glass while the liquid surface ripples.
- **Graphics** — Use yellow italic capitals, white curved arrows and one tracked leader per close-up. Attach operating values to the feed line. Use white sentence-case captions over a lower-edge fade and break portrait lines at spoken phrases.

## Demo timing

| Seconds | Camera subject | Visible action |
| --- | --- | --- |
| 0–3.6 | Tower and samples | Arrows connect crude to the inlet and a side draw to the amber sample. |
| 3.6–7.6 | Feed nozzle | Hot liquid and vapor enter the lower section. |
| 7.6–11.6 | Sieve tray | Bubbles rise through the holes. |
| 11.6–15.8 | Upper trays | Cooling vapor condenses and liquid returns down the sides. |
| 15.8–19.9 | Side draw | An amber pulse turns into the outlet pipe. |
| 19.9–24 | Full section | The two samples return with the tower between them. |

The five trays compress a full column for teaching. Sample colors and particle sizes are illustrative. The [EIA overview of separation](https://www.eia.gov/energyexplained/oil-and-petroleum-products/refining-crude-oil-the-refining-process.php) describes the order of fractions. The sample feed conditions of 360 °C and 3 bar gauge fall within the ranges in [Valmet’s crude distillation note](https://www.valmet.com/globalassets/sharepoint/imported/2721_01_01en.pdf).

The demo runs for 720 frames at 30 fps. The six English cues double as a narration script. The stage exposes sound events for the mixer. No recorded voice is embedded. Use `?nocap=1` for a clean narration pass.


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
