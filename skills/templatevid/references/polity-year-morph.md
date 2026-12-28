---
name: tv-polity-year-morph
description: "Dùng khi yêu cầu video Bản Đồ Biên Giới Chính Trị Biến Đổi Từng Năm hoặc Year-by-Year Political Atlas."
---

# Bản Đồ Biên Giới Chính Trị Biến Đổi Từng Năm

Bản đồ trực giao chính bắc nội suy đường biên giới liên tục qua 90 mốc năm kèm ô kính lúp tròn phóng đại góc nóng; khác kiểu thẻ nổi vùng của XuUJ7mJI6kE.

Bảng màu gợi ý theo thứ tự nguồn #151516 #535355 #61F345 #198DE4 #38D7F5 #F73E85 #F29A24 #E02134.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, dọc 9:16. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Year-by-Year Political Atlas cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / polity-year-morph

# 142 · Year-by-Year Political Atlas / 版图逐年变形地图

A continuous map shot in the visual language of [Ollie Bye](https://www.youtube.com/@OllieBye). The early caliphates expand from Arabia to Iberia over 90 annual ticks, from 632 to 721 CE. Keep the date and the key fixed so the viewer can follow the advancing green edge.

## Art direction

- **Camera** — Use a north-up orthographic view with a slow push toward the Mediterranean. Landscape opens across Eurasia. Portrait follows the frontier west and pairs the key with a larger inset below the map.
- **Map** — Set saturated political fills against charcoal water and mid-gray land. Use hairline boundaries, muted rivers and small outlined place names. The green stays constant when the dynasty changes in 661.
- **Detail** — Match the dot on the map to the white-rimmed circular inset. Cut between locations before each event. A single ring marks its date. Leave the lower third empty between captions.
- **Timing** — Run at 30 fps for 24 seconds. The date advances every eight frames, accompanied by a soft `data_tick` over `docu_drone`. Both maps use the same fractional year. The last eight frames hold 721 CE.

## Reusing the map

Edit `east`, `west` and `iberia` as dated rows of corresponding longitude and latitude pairs. Keep the point count and order consistent within each sequence. Set `details` for the local views and `milestones` for the captions. Each inset entry gives its first year, name, longitude, latitude, event year and width in degrees.

The embedded coastlines, lakes and rivers are simplified [Natural Earth 1:50m physical vectors](https://www.naturalearthdata.com/downloads/50m-physical-vectors/). The political outlines are illustrative and interpolated between selected dates. Gray land includes areas omitted from this account. Use a dated boundary dataset for quantitative area comparisons.

The chronology draws on [OpenStax on the early caliphates](https://openstax.org/books/world-history-volume-1/pages/11-2-the-arab-islamic-conquests-and-the-first-islamic-states), [The New Cambridge History of Islam](https://almuslih.org/wp-content/uploads/Library/Robinson%2C%20C%20%28ed%29%20-%20The%20New%20Cambridge%20History%20of%20Islam%20%E2%80%93%20Vol%201.pdf#page=230), [UNESCO on Kairouan](https://whc.unesco.org/en/list/499) and the [Historical Atlas of Islam map of the Maghreb and Spain](https://sites.la.utexas.edu/mhc/files/2009/10/14_ruthven_nanji_66-69.pdf#page=2).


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
