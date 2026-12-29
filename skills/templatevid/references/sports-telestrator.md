---
name: tv-sports-telestrator
description: "Dùng khi yêu cầu video Phân Tích Chiến Thuật Sân Cỏ 3D Đóng Băng Khung Hình hoặc 3D Sports Tactical Telestrator."
---

# Phân Tích Chiến Thuật Sân Cỏ 3D Đóng Băng Khung Hình

Chân dung minh họa mở đầu cắt vào sân bóng phối cảnh 3D có quân cờ cầu thủ di chuyển, đóng băng khung hình vẽ mũi tên chuyền bóng và vật lý sút cầu môn; khác hẳn bảng tin tỷ số 5iA270GnFz8.

Bảng màu gợi ý theo thứ tự nguồn #2BCE7D #128455 #FFDA59 #101827 #F5FF40 #ED3651 #FFFEF2.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 3D Sports Tactical Telestrator cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / sports-telestrator

# Sports telestrator · Positional Play

**24 seconds · 30 fps · 1920×1080 or 1080×1920 · minimal_pad**

Can a winger create a goal without touching the ball? Follow navy seven. The winger
pulls crimson five away from the middle, giving ten a clear pass to nine. Keep the
same shirt numbers, attacking direction and pitch landmarks throughout the move.

## Reference and artwork

The supplied cover for [What is Positional Play?](https://www.youtube.com/watch?v=dhmCwI5vAlE)
by **@Tifo** sets the opening composition. The demo redraws its illustrated coach,
mint sky, distant training ground and yellow sign in paths. The black bands outside
the thumbnail's active picture are omitted. The tactical play and camera blocking
are original to this demo. [DK FALCON](https://www.youtube.com/watch?v=nAsLa3wWypQ)
is the secondary reference for diagram-led storytelling. The supplied observations
and their collection dates live in `style.json` under `benchmarkChannel` and `darkHorses`.

- **Cover** — Shade the face with flat planes of rose, umber and mauve. Reserve
  the finest ink lines for the eyes, brows and mouth. Keep the collar in deep navy.
  Move the foreground portrait and distant skyline at different rates.
- **Type** — Print one short instruction in black on a square-edged yellow
  strip (`#FFDA59`). Cut the capitals tall and heavy with tight counters. Use
  stable pitting and broken ink rings. The display alphabet in `letters` contains
  the glyphs used by this film. Add paths for any new characters before changing copy.
- **Pitch** — Mown emerald (`#2BCE7D`) with deep green shadow (`#128455`),
  warm white chalk (`#FFFEF2`) and diagonal roof shade. The camera should still
  reveal the ball and the pressure on it when the title is covered.
- **Players** — Navy attacks, crimson (`#ED3651`) defends. Use cream rims,
  shaded sidewalls and a short cast shadow. Keep numbers upright. Give the
  black-and-white ball a separate shadow so its height reads during the finish.
- **Pen** — Dashed lime (`#F5FF40`) follows the runner. Dashed crimson follows
  the marker. Solid lime carries the pass. A translucent wedge shows the lane,
  even while five is still blocking it. The freeze darkens the grass and lights
  the relevant players one at a time.

## Shot list

| Time | Frame | Action and sound |
| --- | --- | --- |
| 0–3.2 s | Positional Play | Open on the complete illustrated cover. A stamp lands as the type settles. |
| 3.2–7.2 s | Hold the width | Track the ten players towards goal. Circle seven, then draw the blocked pass from ten towards five. |
| 7.2–11.4 s | Draw the marker | Shutter cut to a tight four-player freeze. Trace seven's run, five's response and the space behind five. |
| 11.4–15.6 s | Open the lane | Restore the wide shot. Seven leads, five follows and ten releases the ball at 14.4 s. |
| 15.6–20.4 s | The finish | Drop behind nine towards the stand. The keeper steps forward. Strike at 17.2 s, flex the net at 18.15 s and lift the crowd on the chime. |
| 20.4–24 s | The decoy run | Cut overhead and replay the same move. Leave both dashed routes visible and return the light to seven. |

The stage carries the narration, phrase cues and Foley events. The visible copy
is the cover, the shot instructions and the shirt numbers. Keep additional
scoreboards, analytics cards and chapter rails out of the picture.

## Camera and layout

The local Three.js perspective camera projects a metre-based pitch. Positive X
points at goal, Y is height and Z spans the width. The Canvas pass inks projected
geometry, including the net strands and seating. Use the same camera for the
chalk, players, pen and ball. The focus distance follows the vertical span in
`rig`. The shot clock drives motion, including crowd response and net recoil.

- **Landscape** — Set the portrait on the left, centre the title over the right
  two thirds and attack to the right. Anchor later signs to the left safe inset.
- **Portrait** — Stack the two title lines above the portrait. Rotate the board
  so play travels upfield and centre the signs across the top. Recompose the
  finishing shot behind the striker in both formats.
- **Readability** — Register each outlined word block using its actual print
  rectangle in `st.frameTexts`. Use `st.drawText` for every shirt number.
  Check the ball against nine as the pass arrives, the arrowheads near the
  touchline and the title clearance above the coach. Inspect the final pose
  as well as the cuts. The same seek must reproduce the same image.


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
