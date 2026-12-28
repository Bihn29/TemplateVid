---
name: tv-bazbattles-war-parchment
description: "Dùng khi yêu cầu video Bản Đồ Giấy Da Đỏ Tía & Tượng Bán Thân Chiến Trận hoặc Parchment Heraldry Battle Map."
---

# Bản Đồ Giấy Da Đỏ Tía & Tượng Bán Thân Chiến Trận

Bản đồ địa hình đỏ tía-xám chiếu thẳng đứng kết hợp tượng bán thân ngà voi trên khối năm cạnh, cờ hiệu mạ vàng và các khối quân giao chiến; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #681B20 #44151B #485D5B #181509 #375328 #C8B8A9 #FFFCD7.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Parchment Heraldry Battle Map cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / bazbattles-war-parchment

# BazBattles Illuminated Battle Map · 古地图兵推与纹章动画

[The Battle of the Drava](demo/index.html) · [Metadata](style.json) · [BazBattles reference](https://www.youtube.com/watch?v=x2hZxIvX59M)

A gold arrow crosses the pale northern frontier. A cut to the Adriatic reveals two armies on the move. Their standards stay visible as the camera closes in on the river. The final pullback shows which force holds the crossing.

The five shots form an illustrative campaign map. The coastline, engraved likenesses, troop counts and routes are original schematic artwork. The six supplied in-video frames guide the color, icon sizes and hierarchy. The timing is an interpretation of those stills.

## Shot plan

| Time | Camera and action |
| --- | --- |
| 0–4.6 s | Pan north from Tiberius toward three staggered gold arrows. The date strip reads 5 AD. |
| 4.6–9.4 s | Cut back to the Adriatic in 6 AD. Caecina enters on the right as two columns approach the Drava. |
| 9.4–14.2 s | Push toward the two standards. Bato and Caecina frame the formations. |
| 14.2–19.4 s | Cut into the river bend. A second rank appears at this scale. The gap closes, a glint marks contact and the green ranks separate. |
| 19.4–24 s | Pull back from the red standard to reveal the river name, Sirmium and the retreating column. |

## Drawing the map

Keep the camera directly overhead. The atlas uses oxblood land `#681B20`, blue-grey water `#485D5B` and dark umber beyond the border `#181509`. Seeded height fields cast pale ridges across the Alps. Break the washes with short paper fibres and scattered dark flecks. The black vignette belongs to the lens. The relief, ink and islands move with the terrain.

Place an ivory bust on a five-sided die and overlap its shoulders with a narrow enameled nameplate. Use warm gilt for the place names, Palatino or a classical serif fallback, and a dark keyline for lettering over red. Reserve the torn vellum strip for the year. The battle name appears only at the closest cut.

## Adapting the demo

- Edit `shots` in [the scene](demo/index.html). Each camera array stores the starting and ending atlas positions and zoom as `[x0, y0, z0, x1, y1, z1]`. Choose a separate focus for portrait.
- Change the coast, river, town anchors and formation paths together. The formations scale with the map. The commander dies and town labels compensate for zoom to keep the type legible.
- In landscape the commanders flank the river. In portrait they sit above and below the action. Choose the towns visible throughout each move and check the full extent of the die behind each name.
- Use the local import map for Three.js spline sampling. The static atlas and engraving plates are built once. Every seek reconstructs the moving layers from stage time at 30 fps. The stage supplies the `docu_drone` cue and timed Foley events for the audio pipeline.

[Landscape demo](demo/index.html?aspect=16x9&hud=0) · [Portrait demo](demo/index.html?aspect=9x16&hud=0)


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
