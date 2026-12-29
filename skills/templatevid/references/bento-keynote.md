---
name: tv-bento-keynote
description: "Dùng khi yêu cầu video Lưới Bento Keynote Ban Ngày hoặc Keynote Bento Grid."
---

# Lưới Bento Keynote Ban Ngày

Bố cục khay Bento 6 ô nổi khối sáng và chuyển động camera zoom macro 2.3× vào mô hình chip 3D; khác hẳn các mẫu showcase sản phẩm tĩnh hoặc 2D.

Bảng màu gợi ý theo thứ tự nguồn #FBF9F5 #E5E0D5 #18181B #D4AF37 #2563EB.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Keynote Bento Grid cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / bento-keynote

# 05 · Daylight Titanium Keynote Bento (`bento-keynote`)

## Visual DNA & Medium Identity
Inspired by **Apple Park daylight hardware keynotes and Swiss architectural spec boards**, `bento-keynote` rejects dark-mode clichés in favor of a **crisp daylight architectural silver stage (`#ECEFF4`)** populated by six precision satin-white Bento modules.

Instead of static slides, `stage.useCamera()` transforms the 6-tile grid into a physical miniature set: snapping tiles in with analytical springs in Act I, diving `2.3×` into a custom 16-core neural silicon die with animated PCB data pulses in Act II, executing a horizontal whip-pan across the `120 FPS` tachometer and `22×` efficiency battery bar in Act III, and pulling back to the complete flagship spec wall in Act IV.

## Color & Material Palette
- **Architectural Silver Stage (`#ECEFF4`)**: Bright daylight backdrop (`#F5F7FB → #ECEFF4 → #DFE5F0`) with subtle `1px` drafting hairlines (`rgba(15, 23, 42, 0.045)`).
- **Anodized Slate Ink (`#0F172A`)**: Razor-sharp keynote typography, neural silicon package substrate, and brutalist caption bar.
- **Keynote Cobalt (`#2563EB`)**: High-speed PCB bus traces, 120Hz dial sweep, and primary technical badges.
- **Silicon Violet (`#7C3AED`)**: Neural compute core matrix shimmer, harmonic waveform, and spectrum analyzer mid-band.
- **Titanium Orange (`#F97316`)**: Peak efficiency battery cells, shutter transition slash, and `-14 LUFS` ceiling marker.

## 4-Act Virtual Camera Choreography (20s)
1. **Act I · Architectural Bento Snap-In (`0.0s–5.0s`)**
   - Camera holds wide (`zoom = 1.0`) as all 6 satin Bento cards snap onto the `#ECEFF4` grid via `springStagger` beneath the launch headline.
2. **Act II · `2.3×` Neural Silicon Macro Dive (`5.0s–10.0s`)**
   - `stage.useCamera` dives to `zoom = 2.3` directly onto **Tile 0 (Custom Neural Core Die)**, showcasing 24 radiating circuit traces, racing light packets, and the glowing `4×4` NPU core array.
   - Non-focused tiles (`1..5`) dim cleanly (`cardAlpha = 0.24`, `textAlpha = 0`) so peripheral labels never clip viewport bounds or collide.
3. **Act III · Horizontal Telemetry Whip-Pan (`10.0s–15.0s`)**
   - Camera frames **Tile 1 (`120 FPS` Waveform Dial)** at `zoom = 1.82`, then executes a crisp `0.55s` horizontal whip-pan (`Easing.easeInOutQuart`) to **Tile 2 (`22×` Battery Efficiency Bar)** on both `16:9` and `9:16`.
4. **Act IV · Flagship 6-Tile Spec Wall Reveal (`15.0s–20.0s`)**
   - Smooth pull-back to `zoom = 1.0` reveals all 6 active modules simultaneously with a diagonal titanium sheen sweep and thesis lockup.

## 6-Tile Bento Specification Matrix
- **Tile 0 (`Neural Core`)**: `116×116` `#0F172A` die, `4×4` pulsing cores, 24 PCB traces (`48 TOPS`).
- **Tile 1 (`Frame Pacing`)**: 36-tick radial tachometer + live 120Hz oscilloscope (`120 FPS`).
- **Tile 2 (`Power Efficiency`)**: 14-segment lithium power bar + bolt icon (`22× FASTER`).
- **Tile 3 (`Zero API Cost`)**: Local GPU shield emblem + savings trajectory (`$0.00 API`).
- **Tile 4 (`Dual Aspect`)**: Interlocking `16:9` + `9:16` animated safe-zone wireframes (`16:9 + 9:16`).
- **Tile 5 (`Studio Mastering`)**: 18-band broadcast loudness spectrum analyzer (`-14 LUFS`).

## Dual-Aspect & Readcheck Safety Rules (`16:9` & `9:16`)
- **Landscape (`1920×1080`)**: `3×2` Bento matrix (`560×342px` tiles, `y = 204..912`) above `"swiss_brutal"` captions (`y = 988`).
- **Vertical Shorts (`1080×1920`)**: `2×3` Bento matrix (`456×404px` tiles, `y = 296..1556`); Tile 1 and Tile 2 sit side-by-side in Row 1 so Act III remains a true horizontal whip-pan.
- Centered intra-tile copy (`maxWidth = 370px`) stays within `±185px` of `tile.cx`, guaranteeing `100%` in-frame bounds even at `zoom = 2.3` on `1080px`-wide `9:16`.

## Anti-Patterns (Strictly Forbidden)
- **Never** leave unfocused peripheral tile text at `alpha >= 0.45` while `zoom > 1.25` (causes edge clipping).
- **Never** use dark `#070a12` backgrounds—preserve the bright `#ECEFF4` daylight keynote surface.
- **Never** call V1 `stage.drawCaptions`, `stage.drawChapterRail`, or `Math.random()`.

## Virtual Camera & Grid Coordinate Reference
- **Landscape Grid (`1920×1080`)**:
  - `x0 = 96`, `y0 = 204`, `gap = 24`, `3` columns (`560px`) × `2` rows (`342px`), bottom edge `y = 912`.
- **Vertical Shorts Grid (`1080×1920`)**:
  - `x0 = 72`, `y0 = 296`, `gap = 22`, `2` columns (`456px`) × `3` rows (`402px`), bottom edge `y = 1546`.
  - Tile 1 (`col 0, row 1`) and Tile 2 (`col 1, row 1`) sit horizontally adjacent on both aspect ratios.
- **Camera Focus Equations (`stage.useCamera`)**:
  - Act II Macro Dive (`zoom = 2.3`): `camX = tile0.cx - W * 0.5`, `camY = tile0.cy - H * 0.5 + yOffset`.
  - Act III Whip-Pan (`zoom = 1.82..1.86`): `camX = lerp(tile1.cx, tile2.cx, panP) - W * 0.5` over `0.65s`.
  - Peripheral De-Emphasis: Unfocused tiles retain `cardAlpha = 0.18..0.24` while setting `textAlpha = 0.0` during transition sweeps.
- **Audio & Cut Spec**:
  - `"editorial_pulse"` BGM, 10 SFX cues (`pop`, `shutter`, `ping`, `whoosh`, `impact`, `chime`), `"swiss_brutal"` captions, and `"shutter"` cuts (`#F97316` / `#0F172A`) at `[5.0, 10.0, 15.0]`.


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
