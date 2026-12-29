---
name: tv-rich-vs-broke-cashflow
description: "Dùng khi yêu cầu video Dòng Tiền Hai Ngã Đô Thị Song Song 3D hoặc Dual-Path Cashflow Diagram."
---

# Dòng Tiền Hai Ngã Đô Thị Song Song 3D

Hai chân dung đối xứng trước chân trời thành phố parallax kèm máng trượt xu 3D vào xe hơi đối lập bánh xe cổ tức nhà máy; khác mẫu so-sanh 2D.

Bảng màu gợi ý theo thứ tự nguồn #60275F #FFD51B #FFFFFF #504B92 #EB1764 #14345A #27D699.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Dual-Path Cashflow Diagram cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / rich-vs-broke-cashflow

# 63 · Paycheck Leak vs Asset Flywheel

**Two routes for one paycheck** runs for 24 seconds at 30 fps. The opening composition follows the supplied thumbnail for [Rich Dad Poor Dad by Robert Kiyosaki (Detailed Summary)](https://www.youtube.com/watch?v=eDa1U9qJKxo) from Escaping Ordinary (B.C Marx). The subsequent shots use the two characters to explain a car loan, a possible dividend and reinvestment. The channel figures in `style.json` come from the supplied December 12, 2026 snapshot.

## Art direction

Keep the suited figure facing left against violet skyscrapers. His white glasses, dark beard and yellow tie should read at thumbnail size. The other figure faces right against a rose skyline. His red knit cap, lowered brows, cup and open hand carry the pose. A narrow cream seam separates the skylines behind their shoulders.

Use a full-width plum band, heavy gold capitals for the first phrase and fine white capitals for the second. Both weights use the same geometric outlines. Leave the city visible through the open spaces between objects. Keep the financial symbols consistent across cuts. Green arrows circulate around the factory, while a red track carries money away.

## Shot map

| Seconds | Headline | Action |
| --- | --- | --- |
| 0–4 | Rich Dad / Poor Dad | Push in on the two profiles as the nearer towers drift past the distant roofs. |
| 4–7.5 | One paycheck / Two paths | An open pay envelope feeds the wheel on the left and the car on the right. |
| 7.5–11.5 | Car loan / Cash out | Cut to the rose skyline. Coins follow the descending track into the car. |
| 11.5–16 | Shares / Cash in | Cut to the violet skyline. The factory stays upright as the wheel turns and coins travel back toward the shareholder. |
| 16–20 | Dividends / Reinvested | Move in on the two directions of travel between the envelope and the factory. |
| 20–24 | Assets / Liabilities | Return to the split city. Compare the circulating coins with the payment leaving the frame. |

The loan is the liability. Dividends are conditional and the loop illustrates the choice to reinvest them. The moving coins show direction, without specifying a rate of return.

## Production notes

- Edit `shots` for cut times, title phrases and narration cues. The narration and captions are stage metadata. The headline carries the on-screen copy. The music bed is `docu_drone`.
- The artwork uses a 480-unit horizontal grid. At 1920 × 1080 the title shares a baseline and the objects spread across the frame. At 1080 × 1920 the phrases stack, the portraits move closer, and the reinvestment loop runs vertically.
- `headline` fits the outlined capitals to the stage safe area. Extend `letters` when adding a new glyph. Keep the bounds registered in `st.frameTexts` for both title groups.
- `relief` projects shallow solids through a Three.js perspective camera into the canvas. `rail` samples a cubic curve for both its ink and coin positions. Keep the wheel hub, arrow rotation and orbiting coins on the same phase.
- Evaluate poses, camera offsets and specular sweeps directly at the requested time. The city uses fixed seeds and the paper texture stays stationary during camera moves.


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
