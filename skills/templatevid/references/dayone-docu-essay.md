---
name: tv-dayone-docu-essay
description: "Dùng khi yêu cầu video Tiểu Luận Nét Xám & Điểm Đỏ Đơn Sắc hoặc Monochrome Ink & Crimson Essay."
---

# Tiểu Luận Nét Xám & Điểm Đỏ Đơn Sắc

Mặt cắt phòng nhìn ngang vẽ bằng nét xám lạnh tối giản trên nền đen mờ, bóng đen nhân vật và duy nhất ánh đỏ đồng hồ/điện thoại; khác a1_Ku9_M-8w.

Bảng màu gợi ý theo thứ tự nguồn #0C0C0C #040404 #2B2C3E #646470 #DFDECD #EEE9D5 #CF2D32.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Monochrome Ink & Crimson Essay cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / dayone-docu-essay

# Monochrome Ink & Crimson Essay / 冷灰线条与单点猩红视觉随笔

[Day One Films](https://www.youtube.com/@dayonefilmsofficial) · [YOUR BRAIN IS FRIED](https://www.youtube.com/watch?v=URwzQvDxKCQ)

In *The Night Is Yours* (夜晚属于你), a shadow takes the last of a tired viewer’s energy while his phone keeps glowing. At 2:07 he reaches across the pillow and turns it face down.

## Ink and light

Draw the room in side elevation. Run one fine floor line beneath the feet and furniture. Give the bedside drawer a single knob, the window four panes and the quilt one long, uneven fold. Let the room disappear into the wall between those marks. Keep the back of the boy’s head visible in the mirror.

| Ink | Use |
| --- | --- |
| `#0C0C0C` and `#040404` | Matte wall and the visitor’s solid silhouette |
| `#646470` and `#2B2C3E` | Fine cool-gray edges and the dark quilt |
| `#DFDECD` and `#EEE9D5` | The boy, uncoated tag stock and the recovered charge |
| `#CF2D32` | Marker ink, with lighter crimson on the eyes, digits and charge lead |

Keep the red halo close to the black figure. A much smaller pool of cool light belongs to the phone. Let it vanish halfway through the flip. At dawn, raise the value of the window and battery to ivory. The only saturated hue is crimson. A fixed, seeded grain tile gives the black a faint tooth.

The visitor has sloping bars for eyes. The boy has dot pupils, heavy brows and a tiny mouth. Move his gaze before his hand. Keep the mouth still until the phone goes dark.

## Five shots in 24 seconds

| Time | Framing and action |
| --- | --- |
| 0–5 s | Start wide. Push toward the bed as the shadow leans in. The charge drops to 7% beneath the whispered line “the night is yours.” |
| 5–10 s | Cut to the mirror. Follow five small lights up the slack lead. The shadow reaches 100% as the boy reaches zero. Hold “He wasn’t lazy.” beneath the floor. |
| 10–14.5 s | Cut close on a hanging tag. Cross out $20 and write FREE. Let the nib lift between strokes and settle near the lower corner. |
| 14.5–19.5 s | Cut back to the 2:07 clock. Follow the reach, turn the phone over and let the eyelids close. |
| 19.5–24 s | Pull back at 6:59. Reveal the bright window, restored charge and small smile. |

## Staging and playback

- Use native 1920×1080 and 1080×1920 buffers at 30 fps. In landscape, spread the action along the floor. In portrait, raise the window, tighten the bedside grouping and run the charge lead vertically. Keep the tag’s eyelet and string above the lettering.
- Draw one short caption at a time with a rounded pen and a slightly irregular baseline. The clock uses seven segments. Register transformed lettering bounds with the stage for both aspect ratios. `?nocap=1` hides the editorial lines while leaving the props legible.
- The stage supplies the camera, cut times and seek clock. Local Three.js curves align light travel and pen contact with the ink. The demo exposes `docu_drone`, Foley cues and optional English narration as metadata for the film builder.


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
