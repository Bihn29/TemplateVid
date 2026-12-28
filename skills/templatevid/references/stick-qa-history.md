---
name: tv-stick-qa-history
description: "Dùng khi yêu cầu video Hỏi Đáp Lịch Sử Người Que Cắt Dán Trên Nền Xám Xanh hoặc Stick-Figure History Q&A."
---

# Hỏi Đáp Lịch Sử Người Que Cắt Dán Trên Nền Xám Xanh

Nền xanh xám chia bố cục câu hỏi bên trên/trái với nhân vật cắt dán khớp nối đối thoại khô khan và bản đồ hình bóng ba màu; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #507B9D #0B2B51 #FFFCF1 #D63245 #F9C34D #17171D.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Stick-Figure History Q&A cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / stick-qa-history

# Stick-Figure History Q&A · 火柴人一问一答史

**Why did France sell Louisiana?** The American envoy brings a request small enough to fit in one hand. France replies with a map larger than he is. Hold the envoy's blank stare for a beat before his eyes widen.

## Six cuts in 24 seconds

| Time | Picture | Suggested dry read |
| --- | --- | --- |
| 0–4 s | Three little flags spring out of a tricolor France. The officer glances up. | Why did France sell Louisiana? |
| 4–8 s | A ship passes the wharf as the envoy produces a small paper. | The Americans had their eye on the port of New Orleans. |
| 8–12 s | A chain snaps against the Caribbean sunset. | The Haitian Revolution was wrecking Napoleon’s plans for an American empire. |
| 12–16 s | Lightning reveals British sails. Let the cash line land late. | War with Britain loomed. Napoleon needed money. |
| 16–20 s | The territory fills the gap between the two negotiators. A pin marks the port. | So France offered the entire territory. |
| 20–24 s | Match cut from the territory to a money bag. Coins stack under it. | In 1803, the U.S. bought it for fifteen million dollars. |

The suggested read is a guide for recording. The demo supplies on-screen lettering and timed Foley events. Leave a pause after the offer and let the coins carry the last second over `editorial_pulse`.

## Drawing and staging

Use the supplied [History Matters thumbnail](https://www.youtube.com/watch?v=rxV9Jx7fx3c) as the main reference. A slate-blue field separates the white, ink-outlined question from a flag-colored coast. Give the officer a broad rectangular face, uneven curls, gold fringe and very little expression. Let one eye movement do the work of a speech. Reserve the turquoise lettering and lightning contrast from the [OverSimplified reference](https://www.youtube.com/watch?v=1BVJzaXv3rk) for the threat of war.

- **Wide frame** — hang the question over the officer’s head on the left. Leave the right half for France. At the negotiation, seat the visual joke between two standing figures.
- **Tall frame** — stack the question, map and close-up. Raise the horizon independently of the dock. Break “THE WHOLE TERRITORY?!” after “WHOLE” and hang the territory above the negotiators.
- **Movement** — keep the camera nearly still. Slide the whole figure, pivot the head, then change the eyes. The cloth in `flag()` uses Three.js vectors to project each stripe onto the same wave. Canvas draws the silhouettes, faces and type.
- **Retiming** — `shots` and the chapter entries use four-second beats. Update both and the absolute Foley times together. Each shot gets elapsed seconds. Recompute every pose on seek and route every line through `lettering()` so the stage measures the transformed text.

## Historical scope

The port is the visual shorthand for a wider negotiation that also included West Florida. The [Office of the Historian](https://history.state.gov/milestones/1801-1829/louisiana-purchase) describes the initial instructions and the $15 million agreement. The [Library of Congress](https://www.loc.gov/collections/louisiana-european-explorations-and-the-louisiana-purchase/articles-and-essays/the-louisiana-purchase/) explains why events in Saint-Domingue mattered to France’s plans. The [National Archives](https://www.archives.gov/publications/prologue/2003/spring/louisiana-purchase.html) covers the financial pressure of renewed war with Britain.

The figures stand in for the two governments. Their reactions are invented. The colored shapes show France and the Louisiana Purchase schematically. The treaty transferred French claims over a region inhabited by many Indigenous nations. The map is unsuitable for precise border comparisons.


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
