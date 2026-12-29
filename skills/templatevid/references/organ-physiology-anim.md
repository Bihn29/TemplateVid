---
name: tv-organ-physiology-anim
description: "Dùng khi yêu cầu video Mạch Máu, Ống Nghiệm & Van Tĩnh Mạch 3D hoặc Clean Clinical Anatomy & Bloodflow."
---

# Mạch Máu, Ống Nghiệm & Van Tĩnh Mạch 3D

Trang trắng lồng mặt cắt mạch máu 3D có hồng cầu lõm hai mặt trôi qua, chuyển sang cốc thủy tinh tách lớp máu và van tĩnh mạch đóng mở ở chân; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #FFFFFF #0D0306 #AA060D #D9B078 #101010 #213EB2 #FEAA9C #783B91 #4D767A.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Clean Clinical Anatomy & Bloodflow cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / organ-physiology-anim

# Clean Clinical Anatomy & Bloodflow / 清晰解剖结构与生理过程演示

Follow one red cell from a vessel cross-section to a separated blood sample. Locate a superficial vein on the lower leg, then cut through its wall to see how two leaflets prevent backflow.

The visual reference is the supplied in-video montage from [AniMedical Animations](https://www.youtube.com/@AniMedical-Animations). Use the white teaching plate for a single specimen, the charcoal-to-cobalt field for quantitative diagrams and the gridded studio for anatomical orientation. Match the softly lit, early medical CGI of the [blood animation](https://www.youtube.com/watch?v=6h7WEaOeuZ8). Keep the surrounding space quiet.

## Shot plan

The demo runs for 24 seconds at 30 fps. Cut directly between scales. Let the viewer read the label while the object moves.

| Time | Camera and action | Teaching cue |
| --- | --- | --- |
| 0–6 s | Look into a dark vessel set into a white page. Ease toward the cut face. Discs drift out of depth and roll past the fibrous rim. | Track the highlighted disc with a black arrow edged in white. Fade in a short bullet about oxygen transport. |
| 6–12 s | Cut to a clear cylindrical beaker. Lower the viewing angle slightly, then hold the glass still. | Place “Contents of Blood” high in pale cyan. Identify the straw layer first, packed cells second and the thin pale band last. |
| 12–18 s | Frame the legs in profile above a muted teal floor. Trace the blue vessel from the medial ankle toward the knee. | Hold “Saphenous vein” on a straight white leader. Fade the label before moving closer. |
| 18–24 s | Cut along the vein. A pair of curved leaflets opens as the cells ascend. The stream slows and the two free edges meet. | Pin the pointer to the moving leaflet. Change the explanation from forward flow to closure. |

## Art direction

- **Vessel.** Use a pure white surround, an almost black recess `#0D0306`, rose-brown fibres near `#81413E` and saturated reds around `#AA060D`. Model both faces of each red cell with a recessed centre and a rolled perimeter. Keep the upper-left highlight narrow enough to see the dimple.
- **Sample.** Grade the background vertically from `#101010` through `#0F1C50` and `#142B80` to `#213EB2`. Give the glass a thin raised rim, soft vertical reflections and elliptical liquid surfaces. Use `#D9B078` for plasma and `#BE2443` for the packed cells.
- **Leg.** Light peach skin `#FEAA9C` from above and to the left. Keep the blue vein attached to the curved skin. Let the purple grid `#783B91` disappear into black just above the floor `#4D767A`. A separate contact shadow anchors each foot.
- **Type.** Use mixed-case Arial or Helvetica. Set the white-page explanation in regular black type and reserve heavier white letters with a dark shadow for labels crossing the body. Route all text through `st.drawText`. Project leaders from the same 3D transforms used for the current frame.
- **Timing.** Use the `minimal_pad` bed. Keep the change-of-scale sounds quiet. Derive cell positions, rotation, vessel reveal and leaflet deformation from absolute time so seeking preserves the frame.

## Native framing

| 1920 × 1080 | 1080 × 1920 |
| --- | --- |
| Place the vessel on the left and the pointer and bullet on the white right margin. | Enlarge the vessel across the upper page. Bend the pointer down to the label and keep the explanatory phrase below. |
| Flank the beaker with the two lower labels. | Place the lower labels beneath the glass at separate heights. Run their leaders down opposite sides. |
| Show both legs. Run the leader right from the far calf. | Centre the medial calf and place its label on the left. |
| Put the valve left of centre with its explanation on the right. | Use the height of the frame for the flow path. Keep the label and short lines of text in the right-hand safe area. |

## Anatomical conventions

The sample uses rounded values of about 55% plasma, 45% red cells and less than 1% white cells and platelets. Enlarge the thin middle layer for readability. Cell sizes, vessel widths and transit times are illustrative. See [OpenStax on blood composition](https://openstax.org/books/anatomy-and-physiology/pages/18-1-an-overview-of-blood).

The blue trace follows the great saphenous vein on the inner leg. The blood within it remains red. The final cutaway illustrates a one-way valve along that route. See [Cleveland Clinic on saphenous veins](https://my.clevelandclinic.org/health/body/23946-saphenous-vein).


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
