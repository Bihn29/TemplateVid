---
name: tv-vox-halftone
description: "Dùng khi yêu cầu video Bản Đồ Địa Hình Báo Chí & Phóng Đại Halftone hoặc Editorial Halftone & Relief Map."
---

# Bản Đồ Địa Hình Báo Chí & Phóng Đại Halftone

Kết hợp địa hình vệ tinh nâng khối, bản đồ in lưới điểm halftone, kính lúp phóng to ảnh báo, tòa nhà 3D và địa cầu đêm; đa chất liệu hơn LcxaUR-DGjk.

Bảng màu gợi ý theo thứ tự nguồn #FFDB26 #FFFDF7 #131313 #E9DBBE #8FB4B4 #183953 #231425.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Editorial Halftone & Relief Map cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / vox-halftone

# Vox Documentary Editorial & Relief Map
## Vox 深度新闻地形图与批注画风

**Why Vancouver Builds Up** follows a single idea across five scales. A mountain range and an inlet constrain the city. The camera finds a peninsula, a waterfront tower, its street frontage and finally an architectural connection across the Pacific. The reference channel is [Vox](https://www.youtube.com/@Vox) and the editorial benchmark is [Vancouverism, explained](https://www.youtube.com/watch?v=tFHOzuW8Fio).

## Shot design

| Seconds | Camera and subject | Graphic treatment |
| --- | --- | --- |
| 0–4.6 | Pitch up from an oblique view over the Strait of Georgia toward a plan view. Push into the downtown shoreline. | Elevation displaces the satellite image. A thin white leader connects the italic city name to a yellow locator. The print starts to dissolve in at 4.2 s. |
| 4.6–9 | Settle over Stanley Park and the adjoining downtown grid. | Deepen the green park, then sweep yellow across the built-up area. Two black place tags point to the land. Set the water name in muted blue italic. |
| 9–13.5 | Cut to a white-bordered waterfront photograph. Push toward the glass towers. | Lift a circular enlargement off the same image. A translucent stroke follows the tower, then a solid yellow strip carries “Vancouverism.” |
| 13.5–18.7 | Cut to the corresponding building form. Lower the camera and turn toward the shopfronts as the tower rises. | Warm windows, cool glass, terrace planting and passing cars give the model scale. Trace the slim tower first and the wider podium second. Both leaders follow projected 3D anchors. |
| 18.7–24 | Pull the comparison out to the night side of Earth. Follow the arc from Hong Kong to Vancouver. | Hold the italic header above the route. Two finer arcs echo the main stroke. The lines represent design influence, with no traffic volumes implied. |

The stage runs **24 seconds at 30 fps**. Its chapter boundaries, English narration text, sound cues and `editorial_pulse` music selection are render metadata. The five scenes also read silently.

## Color, light and type

| Color | Use |
| --- | --- |
| `#183953` | Coastal water and cool shadows beneath the relief. Keep detail in the snow and the cloud-free forest canopy. |
| `#E9DBBE` and `#8FB4B4` | Warm paper and sea ink. Coast bands, small parcels, fine hatching and a pair of soft fold shadows give the plate depth. |
| `#231425` | Plum center tone in the studio gradient. Let the white photographic edge cast a broad shadow across it. |
| `#FFDB26` | Locator, keyword strips and the leading Pacific arc. Reserve solid yellow for the current point of attention. |
| `#131313` and `#FFFDF7` | High-contrast ink and paper for labels, leader outlines and inset borders. |

Use Georgia italic with Times New Roman as fallback for the place name, water label and closing header. Set annotations in bold Helvetica Neue or Arial. Measure each term before painting its square-ended strip. Allow the strip to lead the word by several frames. Reserve rounded black tags for geographic names. Draw every line of type through `st.drawText` or `st.drawChip` to retain projected text bounds.

## Camera and framing

- In **1920 × 1080**, keep text within x 96–1824 and y 72–988. Offset the opening label to the left, lift the magnifier over the bridge and let the building labels flank the model.
- In **1080 × 1920**, keep text within x 72–1008 and y 140–1700. Put the city name below its pin, reframe the photograph around the right bank of towers, stack the callouts above and below the building, and roll the globe to fit the whole arc.
- The terrain renderer resolves occlusion along north–south scanlines. The architectural inset uses a Three.js orthographic camera. The night map and great-circle paths share a spherical projection. All cameras and reveals evaluate directly from stage time. Seed the paper and facade details once.
- The gallery copies only the demo HTML. Four embedded JPEGs decode before the stage starts. The import map and runtime modules resolve locally. Keep the original credits with any exports.

## Sources and interpretation

- **Coast** · [EOxCloudless](https://cloudless.eox.at) by [EOX IT Services GmbH](https://eox.at) (Contains modified Copernicus Sentinel data 2016), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The regional mosaic is color graded, shaded and vertically exaggerated. The comparison map simplifies the shoreline and illustrates the street pattern. Its building footprints and district edges are schematic.
- **Elevation** · [Mapzen Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), accessed 2026-12-12. The local height field is resampled from Terrarium tiles. See [terrain data credits](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
- **Photograph** · [Vancouver Skyline](https://commons.wikimedia.org/wiki/File:Vancouver_Skyline.jpg) by Rob Holland, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). Resized, cropped and annotated for the inset.
- **Night lights** · [NASA Earth Observatory, Black Marble 2016](https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps/). The flat color map is resampled, reprojected and tinted for the globe.
- **Urban design** · The [City of Vancouver’s downtown public space history](https://council.vancouver.ca/20200609/documents/p1appA.pdf#page=12) describes the street-level podium and slim residential tower. [Metropolitics](https://metropolitics.org/Vancouverism-hybridisation-and.html) discusses Hong Kong’s influence among several sources. The model illustrates that building type without claiming to reconstruct a particular property.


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
