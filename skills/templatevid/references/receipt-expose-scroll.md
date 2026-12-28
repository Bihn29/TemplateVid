---
name: tv-receipt-expose-scroll
description: "Dùng khi yêu cầu video Cuộn Hóa Đơn Tính Tiền Khoanh Đỏ hoặc Itemized Cost Receipt Unroll."
---

# Cuộn Hóa Đơn Tính Tiền Khoanh Đỏ

Cuộn giấy nhiệt chạy qua máy cộng theo góc phối cảnh kèm nét bút đỏ khoanh từng khoản phí và thước cộng dồn; chưa có trong danh sách mẫu.

Bảng màu gợi ý theo thứ tự nguồn #211D22 #FF5C68 #EABB84 #FFF0CE #75696C.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Itemized Cost Receipt Unroll cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / receipt-expose-scroll

# 74 · Itemized Cost Receipt Unroll

长账单逐项暴击揭秘

Keep the warm roll bright against the adding-machine body. A single red marker supplies the running commentary. Its oval is retraced imperfectly like a physical felt tip.

## Demo choreography

- **0–4 s** · The quote
- **4–8 s** · Booking fee
- **8–12 s** · Linen fee
- **12–16 s** · Cleaning fee
- **16–20 s** · The markup

## Composition

On landscape the receipt feeds beside the current amount. On portrait the receipt hangs above it. The active item travels into the middle of the aperture before the marker completes its circle.

## Adapting the demo

Change the base price and `FEES` to adapt the receipt. Each marked charge contributes to the running total and percentage markup. The cabin quote is an illustrative example.

The four `CAPTIONS` cues provide the narration text. The `EVENTS` list places the Foley against the editorial_pulse bed.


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
