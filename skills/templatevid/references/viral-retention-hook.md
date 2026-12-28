---
name: tv-viral-retention-hook
description: "Dùng khi yêu cầu video Giọt Nước Tua Ngược & Biểu Đồ Giữ Chân hoặc 3-Second Pattern-Interrupt Hook."
---

# Giọt Nước Tua Ngược & Biểu Đồ Giữ Chân

Cảnh mô phỏng ống nhỏ giọt tua ngược 3D trên mặt cắt đá kết hợp đồng hồ tò mò và đường cong giữ chân khán giả; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #FBF9F5 #EAE5DC #E11D48 #2563EB #14161C.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 3-Second Pattern-Interrupt Hook cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / viral-retention-hook

# 90 · 3-Second Pattern-Interrupt Hook

黄金 3 秒完播钩子解剖

A pipette is the subject of the entire edit. It gives the reverse-motion hook a visible setup, a precise surprise and a forward-play payoff. The analytics section uses a constructed retention trace.

## The 20-second cut

| Time | On screen |
| --- | --- |
| 0–3.33 s | Film exposures race through the gate. Before the third second, the feed brakes and the drop reverses. |
| 3.33–6.67 s | A punched-in replay makes the upward trajectory unmistakable. |
| 6.67–10 s | A gap opens in the curiosity dial while the drop hangs at its center. |
| 10–13.33 s | The forward take releases the drop into the tank and answers the question. |
| 13.33–16.67 s | The pictured audience-retention curve draws across the full clip. Its shaded area gives the average percentage viewed. |
| 16.67–20 s | The plot compresses above a twenty-second ruler, filled to 16.8 seconds. |

## Adapting the story

`RETENTION` contains normalized time and audience-share pairs. Trapezoidal integration gives exactly 84% for this example. Multiplying by 20 seconds gives 16.8 seconds of average view duration. If changing the trace, update the on-screen figures, both metadata titles if applicable, and the last caption.

## Framing and sound

The first shockwave fires at 2.88 seconds, before the first scene cut. The open dial and tape-direction chevrons keep the held question and the playback reveal distinct. Portrait moves the editing notes above the gate. The music preset is `cyber_grid`.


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
