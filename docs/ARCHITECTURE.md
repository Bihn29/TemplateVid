# Kiến trúc TemplateVid

TemplateVid kết xuất video MP4 cục bộ (1080p, `9:16` và `16:9`) từ mã thuần (`HTML5 + Canvas 2D + Three.js`) thông qua Playwright Core và FFmpeg với **$0 chi phí API tạo video**.

## Luồng xử lý chính

```text
Yêu cầu / Chủ đề / Kịch bản / Tệp giọng đọc cục bộ
   │
   ├──► 1. Chọn mẫu & đọc cấu hình (`run.py find`, `styles/<id>.json`, `references/*.md`)
   │       └─ Thứ tự ưu tiên: Yêu cầu người dùng > Thời lượng lời thực > styles/<id>.json > Mặc định SKILL.md
   │
   ├──► 2. Storyboard & cổng duyệt 2 bước (`storyboard.py`)
   │       ├─ Khóa nhân vật xuyên cảnh (`characters[]`, `characterIds`, `visualDelta`)
   │       └─ Khi bật `--review`: khóa SHA-256 (`approve --stage script` -> `review` -> `approve --stage frames`)
   │
   ├──► 3. Cảnh HTML xác định theo `t` (`window.render(t)` / `ExplainerStage`)
   │       ├─ 12 module runtime MIT (`cinema`, `cinema-fx`, `glb-loader`, `motion`, `physical-world`,
   │       │  `player`, `primitives`, `repo-payload`, `shaders`, `sketch-fx`, `stage`, `three-helpers`)
   │       └─ `reflow.js` + `window.TV.layout` hỗ trợ reflow ngang/dọc không kéo méo tỷ lệ
   │
   ├──► 4. Âm thanh & phụ đề (`audio.py`, `subtitles.py`)
   │       ├─ Chuẩn hóa giọng đa nguồn cục bộ + căn mốc cảnh + 17 SFX thủ tục + 6 BGM thủ tục tùy chọn
   │       ├─ Sidechain ducking thật (-9 dB) dưới giọng đọc + FFmpeg `loudnorm` hai lượt có kiểm tra
   │       └─ Phụ đề từng từ (`subtitles.srt`, `subtitles.vtt`, `subtitles.json`), ghi rõ `estimated`/`mixed` nếu ước lượng
   │
   └──► 5. Kết xuất, Thumbnail & QA (`render.cjs`, `layout.cjs`, `qa.py`, `thumbnail.py`)
           ├─ Headless Chromium cô lập mạng (chỉ phục vụ `/core/runtime`, `/node_modules/three`, `/assets` cùng thư mục)
           ├─ Kiểm tra DOM (`inspectLayout`), Canvas (`checkCanvasTexts` hoặc `__EXPLAINER_READCHECK__`), chống kéo méo
           ├─ Ghép lớp WebGL `glContainer` + `#explainer-canvas` ──► FFmpeg H.264 `video.mp4`
           └─ `qa.py` kiểm tra đen hình / đứng hình / thời lượng / âm thanh + `thumbnail.jpg` & bộ ảnh bìa SVG/JPG (`thumb-pack`)
```

## Giao ước thời gian xác định (Deterministic Time Contract)

Mỗi cảnh phải là **hàm thuần của `t` (giây)** — không dùng `Math.random()` hay `Date.now()` cho vị trí/hình ảnh. Nhờ gọi `window.render(i / fps)` (hoặc `stage.seekTo(t)`) theo từng khung rời rạc trong Chromium không đầu, cả cảnh 2D lẫn 3D/GLB nặng đều xuất video ổn định, không rớt khung và không lệch tiếng.

- Với `ExplainerStage`: đăng ký chữ bằng `st.drawText(...)` và vật cản 3D bằng `model.registerBounds(...)` để `__EXPLAINER_READCHECK__` kiểm tra viền khung, chồng chữ và va chạm vật thể.
- Với `<canvas id="film">` thuần của TemplateVid: `render.cjs` tự động theo dõi chữ vẽ trên canvas qua hook `fillText`/`strokeText` và kiểm tra bằng `layout.cjs` ở đầu, giữa, cuối mỗi cảnh.

## Tạo video từ yêu cầu

Tác nhân AI đọc [SKILL.md](../skills/templatevid/SKILL.md), tra [danh mục chung](../skills/templatevid/templates.json) rồi đọc tài liệu của mẫu trong `references/`. AI soạn nội dung, cảnh và thời gian. [run.py](../skills/templatevid/scripts/run.py) điều phối trình dựng JavaScript, trình duyệt và FFmpeg. Xem [ví dụ Titan](../skills/templatevid/scripts/examples/titan.json) và [quy trình dựng](../skills/templatevid/scripts/RENDER.md).

- **Phiên bản & MCP hiện tại:** `v1.0.0` — máy chủ MCP chỉ đọc (`mcp_launcher.cjs` / `mcp_server.py`) cung cấp **4 công cụ** (`search_templates`, `get_template`, `list_demos`, `open_templatevid_studio`).
- **239 mục** là tổng số hồ sơ hướng dẫn phong cách.
- Trong đó có **135 demo độc lập sẵn sàng chạy ngay** (gồm **133 mẫu kế thừa MIT từ `explainer-video`** tại `skills/templatevid/demos/` + pilot Titan và **2 demo gốc `vidai`** của TemplateVid; kiểm tra kỹ thuật: `135` `standalone_verified`, `0` `standalone_unreviewed`; duyệt thủ công: `0` `approved`, `135` `pending_review`) cùng **104 hồ sơ `vidai` đang phát triển demo** (trên tổng **106** mẫu `vidai`). Trạng thái được theo dõi trung thực trong `skills/templatevid/demos.json` qua `demos.py`.

## Cấu trúc thư mục chính

| Đường dẫn | Vai trò |
| --- | --- |
| `skills/templatevid/` | Gói Skill chính (tự chứa khi đóng gói ZIP hoặc cài cục bộ) |
| `skills/templatevid/styles/` | 239 tệp JSON cấu hình mặc định (`aspect`, `fps`, `duration`, `palette`, `typography`, `pacing`, `audio`) |
| `skills/templatevid/references/` | 239 tài liệu Markdown hướng dẫn phong cách |
| `skills/templatevid/demos/` | 132 demo HTML gốc MIT (kèm `demos/LICENSE` và `glb-3d-showcase/assets/orbital-relay.glb`) |
| `skills/templatevid/guides/` | Hướng dẫn đạo diễn, hook tiếng Việt, chuẩn demo độc lập và kiểm kê |
| `skills/templatevid/scripts/` | `run.py`, `render.cjs`, `audio.py`, `subtitles.py`, `storyboard.py`, `thumbnail.py`, `demos.py`, `qa.py`, `layout.cjs`, `mcp_launcher.cjs`, `mcp_server.py`, `studio_app.html`, `narrate_edge.py` |
| `skills/templatevid/scripts/core/runtime/` | 12 module runtime MIT từ `explainer-video` + `reflow.js` của TemplateVid |
| `app/` | Thư viện giao diện cục bộ (`127.0.0.1`), bộ ghép danh mục và đóng gói ZIP công khai (`packs.py`) |
| `docs/` | Trang GitHub Pages song ngữ, tài liệu kiến trúc, changelog, hướng dẫn đóng góp |
| `.claude-plugin/`, `.cursor-plugin/`, `plugin.json` | Manifest tích hợp plugin cho Claude Code (kèm `marketplace.json`), Cursor và Antigravity |

## Lệnh CLI thường dùng

```sh
# Kiểm tra kho mã nguồn, test JS và test Python qua package.json gốc
npm run check
npm test

# Tra cứu & quản lý demo độc lập
python -B -X utf8 skills/templatevid/scripts/demos.py check
python -B -X utf8 skills/templatevid/scripts/demos.py inventory
python -B -X utf8 skills/templatevid/scripts/demos.py init vox-halftone --out outputs/my-vox

# Dựng phim, xem trước khung hình và kiểm tra QA
python -B -X utf8 skills/templatevid/scripts/run.py check
python -B -X utf8 skills/templatevid/scripts/run.py review skills/templatevid/scripts/examples/titan.json --aspect both --out outputs/titan-review
python -B -X utf8 skills/templatevid/scripts/run.py render skills/templatevid/scripts/examples/titan.json --out outputs/titan-final
```

## Thư viện trên máy

- [library.py](../app/library.py) mở máy chủ trên 127.0.0.1. Giao diện trong `app/ui/` dùng chung cho hai trang danh mục.
- [samples.py](../app/samples.py) ghép 106 mẫu trong `app/catalog/danh-sach.json` với `skills/index.json` và tệp người dùng nhập theo ID video.
- [packs.py](../app/packs.py) đọc 133 mục kế thừa từ `skills/templatevid/catalog.json` và tạo ZIP theo yêu cầu (allowlist nghiêm ngặt, cho phép riêng tệp `.glb` hợp lệ trong `demos/`). Bản tải đầy đủ mặc định dùng demo sạch.
- Khi thêm mẫu, cập nhật danh mục tương ứng, tài liệu tham chiếu, danh mục chung và kiểm tra số lượng trong [check.py](../skills/check.py).

## Ranh giới dữ liệu

Git giữ mã, hướng dẫn, 132 demo gốc MIT và demo HTML công khai. Thư viện ưu tiên demo cá nhân ở `work/review/demo.html` nếu có. Các tệp trong `work/`, video nhập, ảnh bìa, giọng đọc bổ sung và kết quả dựng chỉ dùng cục bộ. Trình cài tạo bản Skill trong `.agents/` và `.claude/`. Thư viện phụ thuộc nằm trong `.templatevid/`.

Xem [nguồn và giấy phép](../THIRD_PARTY_NOTICES.md) trước khi phân phối lại.
