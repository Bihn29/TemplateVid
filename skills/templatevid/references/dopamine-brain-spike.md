---
name: tv-dopamine-brain-spike
description: "Dùng khi yêu cầu video Khớp Thần Kinh Dopamine & Đường Cong Phản Ứng 3D hoặc Neural Pathway Medical Diagram."
---

# Khớp Thần Kinh Dopamine & Đường Cong Phản Ứng 3D

Mặt cắt synapse 3D trong suốt mô phỏng túi phóng thích phân tử qua khe thần kinh kết hợp hai đường cong phản ứng đối chiếu; chưa có trong danh sách.

Bảng màu gợi ý theo thứ tự nguồn #000000 #081478 #244BFF #FFF576 #48C474 #FFA36D #81E6CA #FFFFFF.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Neural Pathway Medical Diagram cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / dopamine-brain-spike

# Dopamine Reward Pathway

多巴胺奖赏通路 · 24 seconds · 30 fps · `editorial_pulse`

The opening follows the supplied thumbnail for Alila Medical Media’s [Neuroscience Basics: Dopamine Reward Pathway, Animation.](https://www.youtube.com/watch?v=6J73tzP2zFg). Use a black field, a translucent cobalt nerve terminal and a bright blue receiving membrane. Yellow dots identify dopamine. Green proteins on the sending cell mark the return route. Keep the white title in two lines, with **DOPAMINE** above **Reward Pathway**. The smaller labels follow the anatomy with thin white leaders.

The close-ups take one step at a time, drawing on the concise diagrams in [2-Minute Neuroscience: Dopamine](https://www.youtube.com/watch?v=Wa8_nLwQIpg). The channel records and their observation dates live in `style.json`.

## Shot list

| Seconds | Camera and action | Reading cue |
| --- | --- | --- |
| 0–4 | A shallow orbit reveals the axon terminal, vesicles, mitochondria and two facing membranes. | Match the yellow key to the particles in the gap. Find the green transporter. |
| 4–8 | Push in on one vesicle, then follow the released molecules down toward the receiving cell. | The leader moves from the vesicle to the opening as the label changes to **Fusion pore**. |
| 8–12 | Cut low across the blue membrane. A closer view separates the rows of receptors. | A molecule settles into a pocket and the protein brightens. |
| 12–16 | Reverse the viewing angle toward the underside of the sending cell. | Follow the yellow molecules back through the green transporters. |
| 16–20 | Pull back to the whole synapse. Draw a peach reward response along a time axis. | The trace spikes, dips below the dashed baseline and recovers. |
| 20–24 | Keep the chart fixed while the camera moves around the synapse. | A second, mint trace rises more gradually and stays elevated longer. |

## Direction and timing

- Keep the anatomy schematic. The sequence shows vesicle fusion, receptor binding and transporter-mediated reuptake. See [NIDA’s neurotransmission illustration](https://nida.nih.gov/sites/default/files/1922-the-neurobiology-of-drug-addiction.pdf#page=9) and the [NCBI Bookshelf overview of dopamine](https://www.ncbi.nlm.nih.gov/books/NBK535451/).
- Preserve **Illustrative model** on both chart shots. The shapes in `reward` and `effort` are hypothetical. They carry no measured dopamine levels, clinical thresholds or real-time units. Keep both traces on the same axes.
- Use `cameraCut` for framing. The Three.js perspective camera projects the terminal profile, filaments, attachment sites and particle paths. Canvas draws translucent layers and shades the proteins in depth order. Geometry is generated once from a fixed seed. Motion comes from the requested stage time.
- In 1920 × 1080, reserve the left side for the headline during the close-ups. In 1080 × 1920, place the headline above the target and the comparison graph below the synapse. Keep the caption area clear in both formats.
- Each four-second entry in `shots` supplies one narration cue. Its two phrases form the portrait lines. Use `?nocap=1` to suppress the caption overlay while retaining diagram labels. Check the release callout around 6.02 seconds when changing camera or font settings.

## Color roles

| Element | Color |
| --- | --- |
| Field and type | `#000000` and `#FFFFFF` |
| Nerve terminal and receiving membrane | `#081478` and `#244BFF` |
| Dopamine and transporter | `#FFF576` and `#48C474` |
| Reward and effort | `#FFA36D` and `#81E6CA` |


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
