---
name: tv-tool-stack-blueprint
description: "Dùng khi yêu cầu video Bản Vẽ Tách Lớp 4 Tấm Kính Axonometric hoặc Solo Creator Tech Stack Layers."
---

# Bản Vẽ Tách Lớp 4 Tấm Kính Axonometric

Bố cục 4 tấm kính chiếu trục đo tách tầng trượt ngang từng lớp kết nối bằng tia sáng xuyên tầng; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #0B1832 #7DE7FF #C8FF7A #EFF7FC #AC9FFF.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Solo Creator Tech Stack Layers cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / tool-stack-blueprint

# 82 · Solo Creator Tech Stack Layers

An exploded assembly drawing for a studio that fits on one desk. The same three source slips become writing, frames, and two delivered formats.

## Twenty-second cut

Open the packed assembly, then isolate Research, Writing, Pure-Code Motion, and Distribution in four successive lens positions. The active plate slides forward while packets bridge the exposed terminals.

| Time | Shot | On-screen readout |
| --- | --- | --- |
| 0–4 s | One studio. | ASSEMBLY   /   FOUR-LAYER STACK |
| 4–8 s | Research | INPUT   /   SOURCE NOTES |
| 8–12 s | Writing | HANDOFF   /   SCRIPT |
| 12–16 s | Pure-Code Motion | BUILD   /   FRAME SEQUENCE |
| 16–20 s | Distribution | OUTPUT   /   WIDE + VERTICAL |

## Adapting the film

`LAYERS` defines the physical order from top to bottom. Each entry has a corresponding engraving function in `engraving`. `platePose` positions the slab and supplies its endpoints to `interconnect`, so a beam stays attached throughout the move.

For another workflow, match the four engravings to the actual artifacts passed between tools. Keep the same diamond projection for every face.

Landscape places the title beside the drawing. Portrait moves the title above it. Keep essential type on the stage text layer and preserve the lower caption lane when changing the figure. The four caption cues also supply the narration text. The Foley timeline is in `EVENTS`, with `cyber_grid` as the music bed.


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
