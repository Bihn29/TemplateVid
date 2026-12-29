---
name: tv-spatial-command-k
description: "Dùng khi yêu cầu video Thanh Tìm Kiếm Lệnh ⌘K Phát Sáng hoặc Command-K Spotlight."
---

# Thanh Tìm Kiếm Lệnh ⌘K Phát Sáng

Kết hợp shader cực quang, thanh tìm kiếm kính mờ gõ phím thời gian thực và phím bấm gốm 3D; không trùng bố cục với các mẫu demo màn hình hiện có.

Bảng màu gợi ý theo thứ tự nguồn #F2EFE9 #DDD7CC #18181B #D97706 #2563EB.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Command-K Spotlight cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / spatial-command-k

# 03 · Spatial Command-K & Aurora Glass (`spatial-command-k`)

## Visual DNA & Medium Identity
Built for **modern developer tools, AI command palettes, cloud edge platforms, and Raycast / Linear-inspired SaaS launches**, `spatial-command-k` fuses a **live GPU WebGL1 GLSL aurora mesh-gradient shader** beneath razor-sharp **2D spatial frosted-glass UI surfaces**.

Rather than static dark rectangles, the background breathes continuously with domain-warped silk ribbons of cyan (`#38BDF8`), orchid violet (`#C084FC`), and rose (`#F43F5E`) over deep obsidian plum (`#120826`). Translucent glass panels float above `stage.glContainer` with top-edge specular rim highlights, tactile keyboard keycaps, spring-staggered search results, and a physical shockwave ripple coupled directly into the fragment shader uniforms.

## Color & Material Palette
- **Obsidian Plum Base (`#120826`)**: Deep nocturnal canvas anchoring the WebGL1 aurora ribbons without crushing shadow detail.
- **Aurora Cyan (`#38BDF8`)**: Active command cursor, `⌘K` keycap aura, primary shockwave ring, and global edge route arcs.
- **Orchid Violet (`#C084FC`)**: Secondary silk shader harmonic, glass specular border tint, and keyboard selection glow.
- **Hyper Rose (`#F43F5E`)**: High-energy deploy trigger highlight and outer shockwave pulse.
- **Frost White (`#F8FAFC`)**: High-contrast UI typography and crisp vector iconography (`alpha >= 0.92` for primary labels).

## 4-Act Camera & Motion Choreography (20s)
1. **Act I · Spotlight `⌘K` Cold Open (`0.0s–5.0s`)**
   - A frosted-glass `⌘K` search bar springs onto center stage (`spring(localT * 1.55)`) over flowing GPU aurora waves.
   - Live deterministic keystrokes type `"Deploy global edge cluster..."` with synced keycap pulse rings and blinking caret.
2. **Act II · Spatial Result Fan-Out & Keyboard Navigation (`5.0s–10.0s`)**
   - The command bar docks upward while 4 rich spatial action rows fan out beneath under `springStagger`.
   - The glowing keyboard highlight bar traverses the list (`0 → 1 → 2 → 3`) before snapping onto `"⚡ Ship in 80ms"`.
3. **Act III · Cursor Click, Aurora Shockwave & Global Edge Map (`10.0s–15.0s`)**
   - An animated vector pointer glides onto `"⚡ Ship in 80ms"` and executes a tactile click (`t = 10.72s`), firing concentric shockwave rings across both the 2D HUD and GPU shader (`u_params.x`).
   - A frosted-glass `drawWorldMap` panel reveals 6 live `drawRouteArc` trajectories radiating from San Francisco to global PoPs alongside `80 ms` / `310 PoPs` / `1.4M req/s` counters.
4. **Act IV · Spatial Glass Bento Lockup (`15.0s–20.0s`)**
   - Three Raycast/Linear-grade glass Bento cards lock into formation beneath the `"Ship At The Speed Of ⌘K."` thesis headline.

## GPU Shader & Frosted-Glass Architecture
- **Shader Layer (`createShaderBackdrop`)**: Renders into `stage.glContainer` using `fbm()` domain warping + `u_params = [shockRadius, shockAmp, actEnergy, isPortrait]`.
- **2D Glass Layer (`stage.ctx`)**: Never fills an opaque background over `stage.canvas`; uses translucent linear gradients (`rgba(255,255,255,0.14)` → `rgba(18,8,38,0.68)`) with `1.5px` specular top rims.
- **Audio & Captions**: `"cyber_grid"` BGM, 9 SFX cues (`pop`, `type_tick`, `click`, `sub_hit`, `ping`, `chime`), `"glass_spatial"` captions, and `"flash"` cuts at `[5.0, 10.0, 15.0]`.

## Dual-Aspect Framing Rules (`16:9` & `9:16`)
- **Landscape (`1920×1080`)**: Wide `980px` command palette in Acts I–II; wide `1608×480` world map + 3-column metric strip in Act III; 3-column glass Bento lockup (`y = 265..785`) in Act IV.
- **Vertical Shorts (`1080×1920`)**: Full-safe-width (`904px`) command palette; stacked world map + 3-column compact telemetry cards in Act III; 3 vertical glass Bento cards (`y = 335..1355`) in Act IV, strictly above the `glass_spatial` caption (`y = 1665`).
- All `stage.drawText` calls enforce `maxWidth` and `>= 1.55×` vertical spacing.

## Anti-Patterns (Strictly Forbidden)
- **Never** paint an opaque 2D `ctx.fillRect(0, 0, W, H)` on `stage.canvas`—that completely occludes the WebGL aurora shader.
- **Never** use `Math.random()` or `Date.now()` in typing jitter, route arcs, or particle accents.
- **Never** invoke V1 `stage.drawCaptions` or `stage.drawChapterRail`.

## Shader Uniforms & Spatial Layout Reference
- **GLSL Uniform Vector (`u_params`)**:
  - `u_params.x`: Radial shockwave radius (`0.0 → 1.45` after `t = 10.72s`).
  - `u_params.y`: Shockwave ring luminescence decay (`(1 - p)^1.6`).
  - `u_params.z`: Scene aurora energy boost (`1.0` during Act III edge deployment, `0.4` baseline).
  - `u_params.w`: Aspect mode flag (`1.0` vertical `9:16`, `0.0` landscape `16:9`).
- **Command-K Typography Metrics**:
  - Act I Search Bar: `height = 114px`, `radius = 30px`, `⌘K` keycap `94×68px`, query text `33px` (`28px` portrait).
  - Act II Result Rows: `4` rows of `122px` (`136px` portrait) with `16px` vertical gutter and `42px+` internal baseline separation.
  - Act III Edge Telemetry: `6` intercontinental `drawRouteArc` trajectories from `[-122.4, 37.7]` + `3` live glass stat counters.
  - Act IV Bento Cards: `3` equal frosted-glass cards (`450px` tall in `16:9`, `286px` stacked in `9:16`) above `glass_spatial` captions.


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
