---
name: tv-github-3d-skyline
description: "Dùng khi yêu cầu video Đô Thị Tháp Commit 3D hoặc Commit Skyline."
---

# Đô Thị Tháp Commit 3D

Bố cục lưới cột 3D isometric 16×7 mọc dần theo thời gian với chuyển động camera bay lướt tầm thấp qua các tòa tháp; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #060D14 #10B981 #34D399 #FACC15 #E2E8F0.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Commit Skyline cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / github-3d-skyline

# 04 · Three.js Commit City & Repo Launch (`github-3d-skyline`)

## Visual DNA & Medium Identity
Crafted for **open-source repository launches, CLI/SDK major version drops, and GitHub Trending announcement reels**, `github-3d-skyline` transforms the iconic contribution heatmap into a **living 16×7 Three.js cyber-architectural metropolis (`112` illuminated towers)**.

Every commit skyscraper is deterministically seeded via `createRng(20261204)` with zero random drift, crowned by a luminous neon cap plate, and staged over a midnight slate plinth (`#060D14`) with exponential depth fog. A low-altitude virtual drone threads the emerald canyon before a golden viral release monolith (`#FACC15`) erupts `4×` above the skyline as GitHub Stars rocket from `0` to `30,000 ★`.

## Color & Material Palette
- **Midnight Cyber Slate (`#060D14`)**: Deep atmospheric sky, exponential fog (`density: 0.034`), and dark terminal window chrome.
- **Commit Emerald (`#10B981`)**: Core PBR skyscraper body (`metalness: 0.48, roughness: 0.26`), grid accents, and CLI borders.
- **Neon Mint Crown (`#34D399`)**: High-activity commit spires, rooftop light plates, leader lines, and flash cut tint.
- **Viral Release Gold (`#FACC15`)**: The `v2.0` breakout monolith, expanding ground shockwave ring, and `★ 30,000` star counter readout.
- **Terminal Ice (`#E2E8F0`)**: Crisp monospace command strings, PR badges, and headline lockups.

## 4-Act Camera & Motion Choreography (20s)
1. **Act I · 16×7 Emerald Skyline Eruption (`0.0s–5.0s`)**
   - `112` commit towers spring out of the dark contribution grid in a left-to-right chronological wave (`dt = localT - (week * 0.14 + day * 0.04)`).
   - Wide isometric crane sweep establishes the growing open-source city beneath the launch headline.
2. **Act II · Low-Altitude Drone Fly-Through (`5.0s–10.0s`)**
   - Camera drops to `y = 2.65` and glides down the glowing emerald avenue (`x: -6.4 → +3.6`), banking subtly.
   - Two `three.project()` vector leader callouts track milestone skyscrapers (`PR #412 · WebGL Core` and `PR #508 · 60fps Audio Sync`).
3. **Act III · 4× Golden Monolith Surge & `30,000 ★` Counter (`10.0s–15.0s`)**
   - Tower `(13, 3)` ignites in `#FACC15` gold and surges `4×` higher (`1.65 → 6.60m`) with an expanding 3D golden ground ring and warm point-light bloom.
   - A HUD star counter climbs deterministically from `0` to `30,000 ★` alongside `#1 GITHUB TRENDING`.
4. **Act IV · `git clone` Open-Source Hero Lockup (`15.0s–20.0s`)**
   - High panoramic pull-back frames the illuminated emerald-and-gold skyline beneath a crisp `drawWindowChrome` terminal (`$ git clone ...` + `$ npx explainer render`).

## 3D Geometry & Audio/Caption Spec
- **Grid Dimensions**: `16` weeks (`x ∈ [-8.4, +8.4]`) × `7` days (`z ∈ [-3.36, +3.36]`), `0.84 × 0.84` footprint per tower.
- **Audio Mix**: `"cyber_grid"` BGM + 9 SFX cues (`sub_hit`, `whoosh`, `ping`, `riser`, `impact`, `type_tick`, `chime`).
- **Caption & Cut Presets**: `"terminal_cli"` bottom CLI log bar + `"flash"` cuts (`#34D399`) at `[5.0, 10.0, 15.0]`.

## Dual-Aspect Framing Rules (`16:9` & `9:16`)
- **Landscape (`1920×1080`)**: Drone callouts split cleanly into upper (`y <= 320`) and mid-lower (`y = 600..780`) lanes; Act IV terminal window (`960×188px`) sits in the upper frame (`y = 182..370`) leaving `y = 440..930` clear for the 3D city.
- **Vertical Shorts (`1080×1920`)**: Pull `camera.z` back (`+4.2`), separate Act II callout chips to `safe.top + 22` and `H - 420` (`1500px`), and keep all HUD cards strictly above `y = 1580` so `"terminal_cli"` (`y = 1665`) never overlaps.

## Anti-Patterns (Strictly Forbidden)
- **Never** use `Math.random()` for commit tower heights—always seed `createRng(seed)` once at setup so every render is frame-identical.
- **Never** fill `stage.canvas` with an opaque rectangle over `stage.glContainer`.
- **Never** call legacy `stage.drawCaptions` or `stage.drawChapterRail`.

## 3D Tower Matrix & Camera Coordinate Reference
- **Skyscraper Instancing (`16 × 7 = 112` Nodes)**:
  - Footprint: `0.84 × 0.84` on `1.12` center-to-center pitch (`plinth: 20.2 × 0.26 × 9.6`).
  - Intensity Levels (`0..3`): Base heights `[0.22, 0.68, 1.32, 2.15]` in `[0x064e3b, 0x047857, 0x10b981, 0x34d399]` with `0.78×0.78` rooftop light plates.
  - Viral Release Spire (`w = 13, d = 3`): Scales `4.0×` (`1.65 → 6.60`) in `#FACC15` with `PointLight(0xfacc15, 4.2, 14)` and expanding `RingGeometry` wave.
- **4-Act Camera Keyframes**:
  - Act I: Crane glide `[-10.8, 8.2, 12.6] → [-5.6, 6.2, 12.6]` (`+4.4z` in `9:16`).
  - Act II: Drone avenue sweep `x: -6.6 → +2.8`, `y: 2.65` (`3.5` in `9:16`), `z: 5.8`.
  - Act III: Orbit around `(heroTower.x, 2.6, 0)` at radius `8.8` as star counter climbs `0 → 30,000`.
  - Act IV: Panoramic pull-back `[0.4, 7.0, 14.6]` framing `drawWindowChrome` CLI card above the skyline.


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
