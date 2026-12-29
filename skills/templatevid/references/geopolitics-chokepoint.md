---
name: tv-geopolitics-chokepoint
description: "Dùng khi yêu cầu video Địa Cầu Giấy Nổi & Eo Biển Hàng Hải 3D hoặc 3D Geopolitical Map & Globe."
---

# Địa Cầu Giấy Nổi & Eo Biển Hàng Hải 3D

Địa cầu giấy màu đất son nổi khối 3D lặn xuống eo biển có 44 tàu dầu 3D, thước kẹp đo chiều rộng và mảnh giấy ghi chú; khác bản đồ vệ tinh duỗi phẳng của LcxaUR-DGjk.

Bảng màu gợi ý theo thứ tự nguồn #0B2531 #DBC39A #F4EBD4 #FFDA36 #71E9ED #FF4A32.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc 3D Geopolitical Map & Globe cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / geopolitics-chokepoint

# 29 · Maritime Chokepoint Atlas

**21 Miles Wide: The Chokepoint That Moves 20% of World Oil** runs for 24 seconds at 30 fps. The camera follows the same bend in the coast from the globe down to two shipping lanes, then pulls back to show where the oil goes.

## Shot plan

| Time | Camera and action | Reading order |
| --- | --- | --- |
| 0–5 s | Rotate the globe toward the Persian Gulf. Start the dive as the first underline clears. | Read the width, then follow the red pin to Hormuz. |
| 5–11.5 s | Bank over Musandam as two streams of tankers turn in opposite directions. | Match the arrows to the lanes. At 8.45 s the key changes from the place name to “2 miles per lane.” |
| 11.5–17.5 s | Ease the traffic into slow motion and close the calipers between passing ships. | Follow the two shore labels to the ruler. The paper slip gives the minimum width of the whole strait. |
| 17.5–24 s | Pull back and pan east. One track through the strait branches into three illustrative routes toward western India. | Read the share of global oil use, then the daily volume and year. |

## Materials and motion

The land is an embossed sheet of ochre paper (`#DBC39A`). Side lighting picks out ridges, pale coastlines and inked borders. Nested shelf bands fade into maritime slate (`#0B2531`). Latitude and longitude lines become finer as the lens approaches the water.

Gold (`#FFDA36`) marks outbound oil traffic and the brush strokes beneath key figures. Cyan (`#71E9ED`) identifies inbound traffic and the patrol sweep. Vermilion (`#FF4A32`) carries the eye from the location pin to the narrow passage and the expanding delay rings. Use cream stock (`#F4EBD4`) for the locator, traffic key, width measurement and dated source slip.

- The same Three.js mesh carries the world and the inlet. Its nonlinear texture coordinates reserve more samples for Hormuz. The embedded SVG paths use this projection, so keep their origin and scale in sync with `coordinates()`.
- `terrain()` smooths the relief and limits steep slopes near the water. The printed shoreline retains its fine detail. The map shader draws the cyan sweep and red measuring ring beneath the hulls and wakes.
- `fly()` interpolates camera distance logarithmically. `pin()` projects the two shores and other geographic anchors. The map rotates under the type. Paper edges, leaders and marker sweeps use logical canvas pixels.
- `sail()` derives the 44 tankers’ positions from elapsed time and distance along a shared spline. If the spline or vessel count changes, recheck the gaps at the ruler and the Oman leader throughout the measurement shot. Grain, paper fibers and rock folds use fixed seeds.
- The local import map and the paths inside `demo/index.html` keep the demo self-contained apart from the repository runtime and Three.js. No tile service or downloaded font is required.

## Framing and sound

**Landscape, 1920 × 1080.** Position the opening globe to the right of the numeral. Keep the width slip left of the caliper and the closing figures west of Hormuz.

**Portrait, 1080 × 1920.** Increase viewing distance and vertical field of view. Set the opening title above the globe, put paper notes above the point of interest and delay the eastward pan until the pullback clears the inlet. Keep the lower safe area for captions.

All visible text passes through `st.drawText`. The caption cues also supply the narration script. Use `?nocap=1` for a clean map with the geographic annotations intact. The `docu_drone` bed carries marker strokes, paper turns, radar pings, a caliper click and a low impact at the pullback.

## Sources and interpretation

- The [U.S. Energy Information Administration’s strait profile](https://www.eia.gov/todayinenergy/detail.php?id=4430) gives a 21-mile minimum width and two miles per directional shipping lane. The caliper illustrates the published width.
- The [EIA’s 2024 flow estimate](https://www.eia.gov/todayinenergy/detail.php?id=65504) averaged 20 million barrels per day through Hormuz, roughly 20% of global petroleum liquids consumption. The closing readout uses that historical average. The rings illustrate how delays could affect buyers in Asia.
- The embedded geography uses simplified [Natural Earth land at 1:10 million](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/) and [land boundaries at 1:50 million](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/). Small offshore islets, vertical relief, depth bands, vessel spacing, patrol arcs and shipping paths are schematic. This map is for explanation only.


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
