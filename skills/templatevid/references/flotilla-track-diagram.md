---
name: tv-flotilla-track-diagram
description: "Dùng khi yêu cầu video Hải Đồ Hải Chiến Nền Xanh Đậm & Vệt Tàu hoặc Flotilla Track Diagram."
---

# Hải Đồ Hải Chiến Nền Xanh Đậm & Vệt Tàu

Một hải đồ xanh thẫm viền xanh cỏ duy nhất theo dõi đường đi của các tàu và mặt cắt bóng hạm đội hai tỷ lệ kèm đồng hồ đảo ngược thời gian; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #041524 #FFD21B #33CFFA #FAFBEE #F76410 #56BC2C.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Flotilla Track Diagram cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / flotilla-track-diagram

# Flotilla Track Diagram · 舰队航迹作战图解

Keep the whole story on one deep-blue chart. Follow the Historigraph reference with a grass-green keyline, heavy yellow headline, full-colour ensigns and two distinct scales of silhouette. Use pale foam to separate gold decks and cyan hulls from the water. Keep the brightest white for the broken tracks. Each orange flash settles into a smaller ember.

| Screen time | Direction |
| --- | --- |
| 0–3 s | Show both encounters together. Wind the clock back to morning. |
| 3–8 s | Move closer to Taiho. A single mark remains on the deck. |
| 8–14 s | Shift attention to Shokaku. Four tracks open into a fan. |
| 14–20 s | Shokaku fades first. A second flash brings the eye back to Taiho. |
| 20–24 s | Count the second loss. Return to the opening illustration to compare the two histories. |

The Three.js orthographic camera projects raised silhouettes onto Canvas. The date, headline, captions and time rail stay screen-level. Landscape leaves the upper right open for the headline. Portrait stacks the encounters below it. Read the clock and the loss count together. Only a sinking advances the count.

The [19 June account in *The Campaigns of the Pacific War*](https://navgunschl2.sakura.ne.jp/tenji/USSBS_Pac/CampaignsOfPacificWar_USSBS.pdf#page=266) supplies the clock times. The [Naval History and Heritage Command](https://www.history.navy.mil/content/history/nhhc/today-in-history/june-19.html) records the two losses. Positions, rings, track lengths and spacing are illustrative. The opening and closing views combine events from different hours.

[Demo](demo/index.html) · [Metadata](style.json)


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
