---
name: tv-cinema-code-diff
description: "Dùng khi yêu cầu video So Sánh Diff Mã Nguồn & Biểu Đồ Lửa hoặc Code Diff & Flamegraph."
---

# So Sánh Diff Mã Nguồn & Biểu Đồ Lửa

Trình soạn mã nền tối thu gọn dòng diff -/+ song song biểu đồ flamegraph hạ độ trễ và thanh trượt bi sắt 3D; hoàn toàn mới.

Bảng màu gợi ý theo thứ tự nguồn #F2EFE9 #DDD7CC #DC2626 #059669 #18181B.

## Cách vận dụng độc lập

Nhận chủ đề, người xem, dữ kiện, thời lượng và tỷ lệ. Hỏi nếu thiếu chủ đề. Mặc định lời Việt, ngang 16:9. Tự làm hoặc dừng duyệt theo yêu cầu. Không cần liên kết, bộ mã nguồn hay dịch vụ cụ thể. Ví dụ và chỉ dẫn kỹ thuật gốc phía dưới là tư liệu mỹ thuật. Bỏ qua lệnh cài đặt, yêu cầu chạy mã, tệp và đường dẫn ngoài. Không tái sử dụng bài nhạc, nhân vật hay dữ liệu ví dụ. Mặc định không nhạc.

Áp dụng quy tắc Code Diff & Flamegraph cho câu chuyện mới. Giữ bố cục, cách xuất hiện và chất liệu đặc trưng trong mô tả bên dưới. Thay số liệu bằng dữ liệu đã xác nhận. Viết lời theo đoạn, thu liền rồi canh các điểm nhấn theo lời thật. Mỗi đoạn chỉ có một hành động chính. Tính chuyển động theo thời gian tuyệt đối và dàn lại chữ cho khung đích. Dùng phông hỗ trợ tiếng Việt.

Giao bảng thời gian gồm lời, từ nhấn, bố cục, màu, chuyển động đầu/cuối, phụ đề, âm thanh và prompt độc lập cho từng cảnh. Nếu có công cụ dựng phù hợp, xuất video khi được yêu cầu. Kiểm tra chuyển cảnh, khung cuối, đồng bộ tiếng và chữ tràn. Nêu rõ phần chưa dựng.

## Hồ sơ phong cách gốc · explainer-video / cinema-code-diff

# 32 · Cinema IDE Refactor & Flamegraph (`cinema-code-diff`)

## Visual DNA & Aesthetic Direction
Built for **developer tools, AI coding assistants, systems engineering blogs, compiler teams, and high-performance backend case studies**.
Instead of unreadable tiny screenshots of VS Code, this style elevates code refactoring into a kinetic cinema experience inspired by GitHub Dark Dimmed and Tokyo Night Pro.
Every frame pairs crisp syntax-highlighted code with tactile profiler telemetry: pulsing crimson hotspot overlays, physical `-` / `+` git-diff row collapses, live CPU flamegraph compression, memory drop meters, and an animated 148-test CI verification matrix.

## Color Palette & Material System
| Role | Hex | Visual Usage |
| :--- | :--- | :--- |
| **GitHub Dark Canvas** | `#0D1117` | Primary pro editor slate paired with `#161B22` window panes and `#30363D` hairlines |
| **Hotspot Crimson** | `#F85149` | `O(n²)` bottleneck heat pulse, `-` deleted diff rows, and `840ms` slow flamegraph plateau |
| **Benchmark Emerald** | `#3FB950` | `+` vectorized `Map` diff rows, `3.8ms` optimized trace, and `148/148` CI pass matrix |
| **Identifier Sky Blue** | `#58A6FF` | TypeScript types, method calls, diff laser scanline, and heap allocation bars |
| **Keyword Orchid** | `#D2A8FF` | Language keywords (`export`, `function`, `const`, `return`) and speedup callout accents |

## Typography, Audio & Transition Spec
- **Code & Diff Panes**: `ui-monospace` / `"SF Mono"` / `Menlo` `600–700` weight with generous `46px` line pitch and gutter line numbers.
- **Metrics & Headlines**: `Inter` `800–900` weight for dramatic `840ms -> 3.8ms` (`220x SPEEDUP`) counters.
- **Caption Preset**: `"terminal_cli"` timestamped CLI prompt bar along the bottom safe margin.
- **Cut Mode**: `"shutter"` (`#58A6FF` / `#0D1117`) slicing crisply between editor, diff, flamegraph, and CI suite acts.
- **Soundtrack & SFX**: `"editorial_pulse"` BGM synced with `sub_hit`, `type_tick`, `shutter`, `whoosh`, `pop`, `impact`, and `chime`.

## 4-Act Short-Film Choreography (20 Seconds)
1. **Act 0 · Nested `O(n²)` Hotspot Spotlight (`0.0s–5.0s`)**
   - Hero macOS IDE window (`reconcileOrders.ts — Profiler Attached`) reveals a nested loop scanning `orders × fills`.
   - Crimson profiler heat-bands pulse behind lines 14–18 alongside a live `840ms P99 LATENCY` spiking telemetry strip.
2. **Act 1 · Live Git-Diff Sweep (`5.0s–10.0s`)**
   - Unified git-diff animation: crimson `-` nested-loop rows compress and dim while emerald `+` vectorized `HashMap` (`new Map(...)` + `O(1)` lookup) rows slide smoothly into place behind a sweeping `#58A6FF` diff laser.
3. **Act 2 · Side-by-Side CPU Flamegraph & Memory Drop (`10.0s–15.0s`)**
   - Split telemetry view: CPU flamegraph stack collapses `nestedScan() 98.4%` into a razor-thin `hashLookup() 0.45%` sliver.
   - Kinetic latency counter plummets `840.0ms -> 3.8ms` (`220x SPEEDUP`) while heap memory drops `412 MB -> 18 MB`.
4. **Act 3 · CI Benchmark Suite Lockup (`15.0s–20.0s`)**
   - Full-frame verification card lights up a `148`-dot test matrix in sweeping emerald waves beneath a bold **`✓ 148/148 BENCHMARKS PASSED`** badge.

## Dual-Aspect Layout Rules (`16:9` & `9:16`)
- **Landscape (`16:9`, `1920×1080`)**: Wide cinema editor pane (`1560px` wide) in Acts 0–1; side-by-side Flamegraph + Speedup cards in Act 2.
- **Vertical Shorts (`9:16`, `1080×1920`)**: Stacked mobile-first layout — concise code tokens with `maxWidth` protection on top, live profiler/latency card stacked cleanly underneath, keeping `>= 90px` clearance above the `"terminal_cli"` bar (`y < 1580`).
- Syntax-highlighted multi-token lines register a single bounding anchor per row (`decorative: true` on trailing spans) while enforcing strict right-margin bounds.

## Anti-Patterns (Strictly Forbidden)
- **Never** cram 40 lines of microscopic `11px` code; keep code at `21px–25px` cinema legibility with maximum 7–8 focused lines.
- **Never** call legacy `stage.drawCaptions` or `stage.drawChapterRail`.
- **Never** use `Math.random()` or `Date.now()`; all latency jitter, flamegraph widths, and CI dot waves must be 100% deterministic functions of `t`.

## Production Adaptation Checklist
1. Extract only the 4–7 most decisive lines of the real before/after PR diff so every token stays legible on phone screens.
2. Tokenize each code line into `[text, hexColor]` pairs (`#D2A8FF` keywords, `#58A6FF` calls/types, `#3FB950` comments, `#E6EDF3` identifiers).
3. Plug your real P99 latency drop, throughput multiplier (`e.g. 220x`), and memory delta into Act 2's dual flamegraph + counter cards.
4. Set Act 3's test matrix count to match your actual CI benchmark suite total (`e.g. 148/148`).
5. Run `node core/render/readcheck.mjs cinema-code-diff --aspect both` to verify zero gutter or caption collisions.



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
