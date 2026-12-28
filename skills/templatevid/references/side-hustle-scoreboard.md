---
name: tv-side-hustle-scoreboard
description: "Dùng khi yêu cầu video Bảng Điểm So Sánh Mô Hình ROI hoặc ROI Tier & Ranking Scoreboard."
---

# Bảng Điểm So Sánh Mô Hình ROI

Ma trận 5 hàng thanh bullet kết hợp chồng xu 3D, lịch chấm 90 ngày, vòng đồng tâm và cột titan thu gọn xếp hạng; chưa có trong danh sách mẫu.

Bảng màu gợi ý theo thứ tự nguồn #DCEAF7 #1E4E8C #FFFFFF #D4AF37 #0F172A.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc ROI Tier & Ranking Scoreboard cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / side-hustle-scoreboard

# 79 · 5 Digital Models Ranked by Real ROI

五大数字副业回报实测榜 · AI 工作流与科技横评

Five creator businesses share one 90-day worksheet and a $1,000 first-revenue target. The opening matrix keeps its input order while each metric is examined. Only the closing board changes the order, when the return calculation supplies a reason for the ranking.

| Time | Measure | Visual treatment |
| --- | --- | --- |
| 0.00–3.33 | All four measures | Five rows of miniature bullet bars with a column key. |
| 3.33–6.67 | Startup cash | Coin stacks grow beside the dollar values. |
| 6.67–10.00 | Days to the first $1K | A 90-day dot calendar exposes the milestone days. |
| 10.00–13.33 | Gross margin | Concentric rings and complementary bar segments split margin from direct cost. |
| 13.33–16.67 | Scalability | Branches replicate and five-level delivery indicators fill. |
| 16.67–20.00 | Net return | Rows resolve in descending order with a signed bar and winner spotlight. |

## Example ledger

| Model | Startup | Days | Margin | Scale / 5 | 90-day revenue | Creator hours |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Freelance edits | $180 | 12 | 89% | 2 | $5,400 | 140 |
| Paid newsletter | $120 | 60 | 84% | 4 | $1,800 | 70 |
| Video course | $320 | 45 | 87% | 5 | $4,100 | 115 |
| Affiliate site | $95 | 75 | 92% | 3 | $1,500 | 80 |
| Digital templates | $80 | 25 | 95% | 5 | $3,200 | 55 |

The demo uses illustrative inputs. Labor costs $25 per creator hour. Investment equals startup cash plus labor. Net return equals gross profit divided by investment, minus one. For templates, $3,200 at 95% margin yields $3,040 in gross profit against $1,455 invested. That produces a rounded +109% return. Scalability is an editorial rating from hands-on delivery at level one to repeatable delivery at level five. It adds context alongside the calculated return.

Replace the sample records in `MODELS` with a single cohort's measurements, set `HOUR_RATE`, then align the final spoken line with the resulting ranking. The winner headline follows the sorted ledger. Wide shots alternate the close-up and worksheet across the frame. Tall shots place the instrument directly above the five rows. The `editorial_pulse` bed and shutter cues follow the column changes.

[Demo entry point](demo/index.html) · [Catalog metadata](style.json)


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
