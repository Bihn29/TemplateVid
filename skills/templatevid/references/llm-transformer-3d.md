---
name: tv-llm-transformer-3d
description: "Dùng khi yêu cầu video Ma Trận Thần Kinh & Toán Học 3D hoặc 3D Neural & Math Matrix."
---

# Ma Trận Thần Kinh & Toán Học 3D

Không gian đen tuyệt đối dựng ma trận trọng số 3D, ống dẫn attention và tháp xác suất softmax kiểu 3Blue1Brown; khác bảng bài giảng toán 2D (O26n-kAx8F0).

Bảng màu gợi ý theo thứ tự nguồn #080808 #FAF9F5 #58C4DD #83C167 #FC6255 #FFFF00 #FFE36A.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 3D Neural & Math Matrix cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / llm-transformer-3d

# Inside an LLM · llm-transformer-3d

**24 seconds · 30 fps · 1920×1080 and 1080×1920 · editorial_pulse**

Follow a single prompt through the model. Four words become four columns of numbers. One highlighted attention path connects “river” to “its”. The camera turns to show the repeated layers, then a distribution over possible continuations. The last shot completes the sentence.

## Reference and composition

The supplied thumbnail for [3Blue1Brown’s chapter on transformers](https://www.youtube.com/watch?v=wjZofJX0v4M) sets the opening composition. Five silver spines recede behind a dark front slab. Nine ruled panels contain red and teal coefficients, pale column vectors and a single gold row each. Five faint sheets continue into the black space behind the title. The reference’s letterbox bars are outside the artwork.

The moving arcs take their secondary cue from [Gal Lahat’s attention visualization](https://www.youtube.com/watch?v=RNF0FvRjGZk). Trace a connection from the earlier token toward the position receiving its information. Give that path enough space to read its direction. Keep quieter paths visible as context. The two channel records in `style.json` preserve the supplied research snapshot and its source fields.

| Element | Treatment |
| --- | --- |
| Background | A near-black field around `#080808`, with a subtle lift behind the geometry |
| Main type | Regular Times New Roman, Liberation Serif or Times, in `#FAF9F5`. Set “LLM” about 1.75 times as large as “Inside an” |
| Token identity | Cyan `#58C4DD` for “river”, green `#83C167` for “broke”, warm yellow `#FFE36A` for “its” and the selected word |
| Coefficients | Cool positive and coral negative values with explicit signs. Keep small entries on the printed planes and readable examples in the large brackets |
| Lighting | Warm moving key from upper left, cool rear rim and neutral hemisphere fill. Preserve black faces and bright side edges |

## Shot plan

| Seconds | Camera and action |
| --- | --- |
| 0–4 | Begin on the full cover. Drift toward a frontal view, clear the title, then push into the matrix. |
| 4–8 | Four token cubes settle. Arrows lead down into bracketed vectors. A ripple highlights successive components. |
| 8–12.5 | The same cubes move lower. Three sets of Bézier tubes trace earlier-to-later connections. Dim the secondary paths as the gold arrow arrives at “its”. |
| 12.5–17 | Cut to six separated layers. Twenty-one strands carry a moving slice of light through the printed planes. Show attention and feedforward as parts of each layer. |
| 17–21.5 | Separate the example logits, normalize them and project the percentages above the towers. Hold the final distribution long enough to compare all four words. |
| 21.5–24 | Return to the opening angle. Replace the title with “The river broke its” and reveal “banks” in gold. Draw the underline from left to right. |

## Adapting the demo

- Keep four short tokens in `words`. Update `vectors`, `inks`, the highlighted source and destination in `attentionPaths`, the closing sentence and the narration together. The vertical dots stand for omitted coordinates.
- The weights, vectors, token boundaries and attention paths illustrate an example. The demo uses a four-outcome vocabulary with invented logits. At full separation the probabilities round to 72%, 14%, 9% and 5%. Keep the winning candidate first if replacing the data. The bars and labels use the same normalized values.
- The local import map supplies Three.js. Three seeded canvas textures provide the decorative matrix print. `expose()` composites the WebGL buffer onto the stage before `st.drawText` paints the readable labels. Each seek sets the camera, transforms, draw ranges and material state from the requested time.
- Landscape places the title to the right and sends the signal across the frame. Portrait places the title below the stack, increases arc height, sends the signal upward and puts the softmax equation below its heading. Derive text widths and margins from `st.safe`. Preserve these separate compositions when editing the lens.
- The stage metadata carries the music, transition cues and optional narration. The diagrams use direct labels. Keep badges, rails and caption panels out of the composition.

## Host review

Sample 2, 6, 10.6, 14.8, 20 and 23 seconds. Check the silver spines against black, signs inside the brackets, the arrow entering “its”, separation between the six planes, the softmax indices and the gold underline. Verify both aspects with `node core/render/readcheck.mjs llm-transformer-3d --aspect both` and run `npm test` on a browser-enabled host.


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
