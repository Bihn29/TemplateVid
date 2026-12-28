---
name: tv-illustrated-civilization-story
description: "Dùng khi yêu cầu video Minh Họa Lịch Sử Nét Tay Trên Lưới Tối hoặc Hand-Drawn Chalkboard History."
---

# Minh Họa Lịch Sử Nét Tay Trên Lưới Tối

Nền lưới cong tối #232726 vẽ nhân vật biểu cảm góc cạnh cắt bóng cứng kèm con dấu đá 3D xoay úp in xuống đất sét; khác hẳn bảng toán phấn xanh nmFZwhnmh_E.

Bảng màu gợi ý theo thứ tự nguồn #232726 #242328 #DCDCDC #171219 #F3C441 #E6C68B #BD2A3A #27728B #614B78.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Hand-Drawn Chalkboard History cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / illustrated-civilization-story

# Dark-Grid Expressive Hand-Drawn History / 深色网格手绘插画与历史幽默叙事

**Can You Read This Seal?** gives three illustrated characters a stamp and a deceptively easy assignment. They can name the bull. Can they read the signs above it?

The supplied [Odd Compass](https://www.youtube.com/@OddCompass) in-video frames guide the drawing, framing and lettering. The [reference video](https://www.youtube.com/watch?v=bBbE4iOm4cs) supplies the Indus Valley setting. The dialogue, cast, costumes and seal design are original illustrations. The date sets the scene approximately. The signs are illustrative and the exchange is fictional. For the archaeological context, see the Met’s [discussion of Indus seals and their inscriptions](https://resources.metmuseum.org/resources/metpublications/pdf/Art_of_the_Bronze_Age_Southeastern_Iran_Western_Central_Asia_and_the_Indus_Valley.pdf#page=84).

## Picture and timing

| Seconds | Action | Direction |
| --- | --- | --- |
| 0–4.6 | A man stands with folded arms next to an enlarged seal. | Open on the pose. Tip the stone toward the viewer. Draw the yellow arrow, then pop in “read it.” Hold for the raised eyebrow. |
| 4.6–9.2 | A potter and a woman join him. She offers the seal. | Pan into a shoulder-to-shoulder lineup. Wait for the wrist to lift before “You first.” The eyes pass the question back. |
| 9.2–14 | The stone turns face down and presses into clay. | Track the turn, punch in on contact at 10.8 seconds, then pull back to compare the reversed impression with the original. |
| 14–18.6 | The engraved bull becomes a living illustration on pale paper. | Enlarge the animal, flick its tail, add two red hearts and rule the caption. Cut to purple cloth for the speaker’s moment of triumph. |
| 18.6–24 | The presenter isolates the inscription. | Follow a white arrow to the enlarged signs. Reveal “Still undeciphered.” on parchment. Let her look up before “…moo?” |

## Drawing the next story

- Use near-black ink `#171219` for the contours. Draw long contours at roughly twice the weight of the eyelids, finger joints, folds and hatching. Keep faces angular, fit shadows to cheekbones and overlap the arms and costume layers. Use flat cut shadows and a few narrow highlights.
- Start with the bowed grid on `#232726`. Dim it over `#242328` behind the opening collage. Use pale fibrous stock near `#DCDCDC` for a comic aside. Carry red `#BD2A3A`, blue `#27728B` and violet `#614B78` through cloth, symbols and jewelry. Reserve yellow `#F3C441` for a command or connection.
- Set the date in heavy slab serif, underline once and tuck the place name into a black strip. Use a pointed speech balloon for a short aside. Fit every phrase through `word()` and `st.drawText`. The type stack begins with Superclarendon and Rockwell, with Georgia and generic serif fallbacks.
- Keep the same prop drawing in the hand, the close-up and the impression. Change `signs()` and `bull()` once. The clay mirrors the entire carved face. Three.js supplies the orthographic rotation basis for `stone()`. Canvas draws the inked surfaces.
- Animate the glance, brow, head tilt and wrist separately in `pose()`. Time them to the joke. Cut on changes of subject and let the viewer read the reaction. Keep texture seeds fixed so a paused frame remains stable.

## Framing and playback

The demo runs for 720 frames at 30 fps. Each shot reads local seconds from the stage chapters. The player exposes the chapter and sound-effect cues. The catalog selects `editorial_pulse`. There is no recorded narration.

Landscape uses the width for a lineup and side-by-side comparison. Portrait puts the presenter below the other two characters, sends the stone down the canvas, and places the enlarged inscription above the hand. Keep text inside `st.safe` in both formats and allow waist crops for the figures.

For six host review stills, sample **2.6**, **7.2** and **16.6 seconds** in each aspect. Check the date against the colored cutouts, the presenter’s fingers against the seal and the gap between the hearts and horns. When scrubbing, check the reversed impression at 13 seconds and the last speech balloon at 23 seconds.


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
