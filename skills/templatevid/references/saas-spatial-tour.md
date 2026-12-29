---
name: tv-saas-spatial-tour
description: "Dùng khi yêu cầu video Tham Quan Giao Diện Kính Mờ 3D hoặc Spatial Glass Walkthrough."
---

# Tham Quan Giao Diện Kính Mờ 3D

Bố cục cửa sổ SaaS kính mờ nghiêng góc 3D kèm con trỏ bấm sóng xung kích, hộp lệnh ⌘K nổi trục Z và cắt cảnh flash; không bay xuyên không gian liên tục như jrm2kktPfdk.

Bảng màu gợi ý theo thứ tự nguồn #FBF9F5 #EAE5DC #2563EB #93C5FD #14161C.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Spatial Glass Walkthrough cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / saas-spatial-tour

# 02 · Linear-Grade 3D Spatial SaaS Tour (`saas-spatial-tour`)

## Visual DNA & Storytelling Premise
`saas-spatial-tour` transforms B2B SaaS product launches, AI workflow platforms, and developer workspace demos into a flagship $15,000 keynote film.
Built natively inside `stage.domLayer` with genuine CSS3 `perspective: 1300px` 3D transforms, `backdrop-filter: blur(24px)` frosted glass surfaces,
multi-stop neon rim gradients, and crisp inline `<svg>` telemetry, every single act fills 80%–88% of the viewport with multi-layered spatial depth.

## Assigned Palette & Lighting Architecture
- **Cosmic Indigo Void (`#0B0720`)**:
  Deep obsidian-violet studio backdrop illuminated by three drifting volumetric mesh orbs and a subtle architectural grid.
- **Electric Indigo (`#6366F1`)**:
  Primary workspace border accents, active navigation highlights, workflow progress rails, and area-chart midtones.
- **Spatial Cyan (`#38BDF8`)**:
  Specular glass rim glow, `⌘K` command focus ring, live cursor aura, and high-frequency velocity sparklines.
- **Hyper Magenta (`#EC4899`)**:
  Auto-Ship CTA energy gradients, click shockwave accents, signup badges, and peak MRR growth bars.
- **Keynote Alabaster (`#F8FAFC`)**:
  High-contrast display headlines (`56px–64px`), tabular revenue readouts, and crisp glass UI typography.

## Typography, Captions & Audio Direction
- **Display Headlines**:
  Bold geometric sans (`weight: 900`, tight `-0.03em` tracking) crowned by a glowing status eyebrow pill inside `stage.safe`.
- **Caption Treatment**:
  `"glass_spatial"` frosted capsule rendered cleanly on `stage.ctx` above the 3D DOM stage.
- **Cut Transitions**:
  `"flash"` luminous cyan-violet optical flash at `[5.0, 10.0, 15.0]`.
- **Audio Bed & Foley**:
  `"cyber_grid"` synth pulse paired with `"sub_hit"`, `"whoosh"`, `"pop"`, `"ping"`, `"riser"`, and `"impact"`.

## 4-Act Spatial Choreography (20 Seconds)
1. **Act 0 · 3D Frosted-Glass SaaS Workspace (`0.0s–5.0s`)**
   - Giant gradient headline crowns a massive `1360×740` (`920×1180` in `9:16`) frosted-glass SaaS window tilted at `rotateX(14deg) rotateY(-16deg)`.
   - Packed with sidebar navigation, 3 AI workflow cards, colorful status pills, and animated SVG sparklines settled before `t = 1.6s`.
2. **Act 1 · Cursor Glide, Shockwave & `translateZ(90px)` `⌘K` Modal (`5.0s–10.0s`)**
   - A sleek glowing `<svg>` cursor glides across the 3D workspace and clicks `"⚡ Auto-Ship Campaign"` at `t = 5.8s`, firing a concentric shockwave ring.
   - An elevated `⌘K` glass command palette springs forward in true 3D space (`translateZ(90px)`) with 4 autonomous launch actions fully open at `t = 7.2s`.
3. **Act 2 · Revenue Wing Tilt, MRR Rocket & `translateZ(120px)` Signup Toasts (`10.0s–15.0s`)**
   - Camera zooms and tilts toward the analytics wing (`rotateY(13deg)`) as the MRR counter rockets `$12,400 -> $94,800 (+664%)` above 12 glowing gradient bars.
   - Three live customer signup toast notifications float in elevated foreground 3D space (`translateZ(120px)`).
4. **Act 3 · Front-Facing 3D Glass Triptych & Launch CTA (`15.0s–20.0s`)**
   - Three layered spatial product cards fan out symmetrically around an elevated center hero card above the `"Start Free · Ship 10x Faster"` launch CTA pill.

## Dual-Aspect Layout Rules (`16:9` & `9:16`)
- **Landscape (`1920×1080`)**:
  Wide `1360×740` workspace with full left sidebar, 3-column workflow cards, right-floating `translateZ(120px)` signup toasts, and 3-card horizontal triptych.
- **Portrait (`1080×1920`)**:
  Native `920×1180` vertical spatial workspace, stacked workflow modules, foreground signup toasts, and tiered 3D triptych framed strictly above `y = 1580`.
- Keep inactive act containers `display: none` so `readcheck` inspects only active `[data-rc]` leaf headlines without phantom overlap.

## Anti-Patterns (Strict Prohibitions)
- **NEVER** draw an opaque `ctx.fillRect(0, 0, W, H)` on `stage.ctx`—keep the 2D canvas transparent so `stage.domLayer` shines underneath.
- **NEVER** nest `data-rc` attributes on both parent containers and child nodes.
- **NEVER** use `Math.random()` or `Date.now()`—all motion, bars, and ambient particles must be 100% deterministic functions of `t`.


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
