---
name: tv-quiz-countdown-hook
description: "Dùng khi yêu cầu video Câu Đố Đếm Ngược 5 Giây Gấp Giấy 3D hoặc 5-Second Brain-Teaser Quiz Reel."
---

# Câu Đố Đếm Ngược 5 Giây Gấp Giấy 3D

Mô hình giấy gấp 3D đối xứng cùng máy đếm nhịp đồng thau và bình gốm chứa đáp án; chưa có mẫu đố vui tương tác nào tương tự.

Bảng màu gợi ý theo thứ tự nguồn #FBF9F5 #EAE5DC #2563EB #D97706 #14161C.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 5-Second Brain-Teaser Quiz Reel cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / quiz-countdown-hook

# 73 · 5-Second Brain-Teaser Quiz Reel

5 秒倒计时互动竞猜短片

A cream paper model stays legible against the violet timing dial. Emerald arrives when the answer seal opens. Fold and unfold use mirrored motions so the viewer can reconstruct the result.

## Demo choreography

- **0–4 s** · Fold test
- **4–8 s** · Choose an answer
- **8–12 s** · Against the clock
- **12–16 s** · Break the seal
- **16–20 s** · Unfold the proof

## Composition

The timer and answers share the width on landscape. In portrait they stack, with a separate band for the question. The countdown takes exactly five elapsed seconds across the second and third shots.

## Adapting the demo

Edit the fold count, proof and choices together. The hole is punched away from all creases. The 91% figure is a mock poll for the demo and should be replaced with measured results for publication.

The four `CAPTIONS` cues provide the narration text. The `EVENTS` list places the Foley against the cyber_grid bed.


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
