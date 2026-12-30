# Nhật ký thay đổi

Mọi thay đổi đáng chú ý của [Bihn29/TemplateVid](https://github.com/Bihn29/TemplateVid) được ghi lại tại đây.

## [Unreleased]

> Trạng thái đồng bộ hiện tại (tự động từ `package.json`, `demos.json`, `mcp_server.py`): phiên bản `1.0.1` · **239** hồ sơ phong cách (**135** demo độc lập sẵn sàng: **133** mẫu kế thừa MIT từ `explainer-video` + **2** demo gốc `vidai`; kiểm tra kỹ thuật: `135` `standalone_verified`, `0` `standalone_unreviewed`; duyệt thủ công: `0` `approved`, `135` `pending_review`; **104** mẫu đang phát triển) · MCP **4** công cụ chỉ đọc (`search_templates`, `get_template`, `list_demos`, `open_templatevid_studio`).

## [1.0.1] - 2026-12-30

### Nâng cấp & Hoàn thiện nền tảng (Phần A: A01–A09 & Đợt 1–4)

- **A01–A02 (Đóng gói & Skill tự chứa):** chuẩn hóa kiểm tra đường dẫn tương đối trong `app/packs.py`, đồng bộ đầy đủ `LICENSE-TemplateVid.txt`, `THIRD_PARTY_NOTICES.md`, `demos/LICENSE`, `scripts/core/LICENSE` trong Skill, ZIP tổng và `demos.py init`; xác nhận cài thực tế bằng `npx skills add Bihn29/TemplateVid`.
- **A03–A06 (MCP đa nền tảng, nguồn chuẩn, CI & Pages thống nhất):** bổ sung `scripts/mcp_launcher.cjs`, `skills/sync_metadata.py` (`--check`, `--verify-tag`), `skills/verify_suite.py`, workflow `_verify.yml` / `mcp-matrix.yml` / `pages.yml` / `release.yml` (có `release-manifest.json`, `SHA256SUMS.txt`, smoke-test giải nén ZIP và chống ghi đè tag đã phát hành).
- **A08 (Cài đặt, chẩn đoán & gỡ an toàn cho người mới):** bổ sung `run.py doctor` (chỉ đọc: Python, Node, npm, FFmpeg, FFprobe, Chromium, thư viện dựng, phông Unicode, quyền ghi, dung lượng, bản cài), `run.py setup --offline [--cache-dir]`, `install.py --diff` / `--update` / `--uninstall` (chỉ xóa tệp quản lý theo SHA-256, bảo vệ tệp tùy chỉnh và Skill khác), dọn thư mục tạm cài dở và xử lý lỗi UTF-8 `cp1252`/thiếu quyền không traceback.
- **A09 (Ma trận máy & ứng dụng AI):** cập nhật cột trạng thái kiểm chứng thực tế trung thực trong `README.md` / `docs/README.en.md`, bổ sung mô tả marketplace trong `.claude-plugin/marketplace.json` đạt `claude plugin validate .` (`0` cảnh báo manifest).
- **Đợt 1–3 (Tìm kiếm ngoại tuyến, giọng đọc & phụ đề):** bộ tìm kiếm ngoại tuyến `scripts/template_search.py` dùng chung cho CLI & MCP, khôi phục dấu câu `narrate_edge.py`, ngắt cụm phụ đề `subtitles.py` và rút gọn Quick Start song ngữ.
- Chuyển đủ 132 demo gốc MIT từ `explainer-video` vào `skills/templatevid/demos/` (kèm `demos/LICENSE` và mô hình `orbital-relay.glb`) cùng 6 module runtime còn thiếu (`cinema.js`, `cinema-fx.js`, `glb-loader.js`, `primitives.js`, `shaders.js`, `sketch-fx.js`).
- Hoàn thiện quản lý demo độc lập (`demos.json`, `scripts/demos.py`), nâng cấp `render.cjs` hỗ trợ tài nguyên `/assets`, Draco, `__EXPLAINER_READCHECK__` và ghép lớp WebGL `glContainer`.
- Đồng bộ phiên bản `1.0.0` trên `plugin.json`, `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json`, bổ sung `.claude-plugin/marketplace.json` và `package.json` gốc.
- Mở rộng `scripts/audio.py` lên **17 SFX thủ tục** (kèm alias tương thích), **6 BGM thủ tục tùy chọn** (mặc định tắt) và **sidechain ducking thật** (`-9 dB` dưới giọng đọc, tích hợp fingerprint duyệt & `render-report.json`).
- Bổ sung lệnh `run.py thumb-pack` tạo **5 câu hook + 3 bố cục ảnh bìa SVG chỉnh sửa được** (`A/B/C.svg`, `preview.html`, `choices.txt`, `thumbnail-pack.json`) cho cả `16:9` và `9:16`, hỗ trợ nền vector/ảnh/video và tùy chọn `--jpg` qua Chromium cục bộ (`render.cjs svg2jpg`).
- Mở rộng `mcp_server.py` (thuần Python stdlib, chỉ đọc) lên **4 công cụ** (`search_templates`, `get_template`, `list_demos`, `open_templatevid_studio`), gắn metadata `demo` vào `get_template` và tích hợp giao diện **TemplateVid Studio** (`scripts/studio_app.html`, SEP-1865 `ui://templatevid/studio.html`).
- Nâng cấp Gallery web (`skills/build_site.py`, `docs/index.html`, `docs/site.js`, `docs/site.css`, `pages.yml`): xuất bản 135 demo chạy thật kèm `runtime/` và `demos.json`, lọc theo trạng thái demo, gắn huy hiệu trên thẻ và chạy thử trực tiếp `16:9` / `9:16` ngay trong hộp thoại chi tiết.
- Bắt đầu dựng demo độc lập gốc TemplateVid cho nhóm `vidai` (`Kể Chuyện Như Phim`): nâng `san-khau-giay` (Canvas 2D, `9:16` & `16:9`) từ `shared_preview` lên `standalone_verified` và dựng mới `sach-giay-bat-3d` (Three.js 3D sách bật, `16:9` & `9:16`), cả hai hỗ trợ đổi chủ đề qua JSON và giữ `approvalStatus: "pending_review"`.

## [1.0.0] - 2026-12-29

### Thêm mới

- Skill chính `skills/templatevid/` hỗ trợ AI có khả năng đọc Skill và chạy mã tạo video từ một câu yêu cầu, hỗ trợ chọn mẫu (`--template`) và dừng duyệt kịch bản, khung mẫu (`--review`).
- Danh mục 239 hồ sơ hướng dẫn phong cách: 106 mẫu theo chủ đề (`app/catalog/danh-sach.json`, `skills/index.json`) và 133 phong cách bổ sung bao gồm ba biến thể (`skills/templatevid/catalog.json`), tra cứu chung qua `skills/templatevid/templates.json`, `references/` và 239 cấu hình JSON trong `styles/`.
- Trình điều phối `skills/templatevid/scripts/run.py` với các lệnh `setup`, `check`, `find`, `review`, `render` kết hợp Canvas/Three.js, Playwright Core và FFmpeg để xuất MP4 vào `outputs/`.
- Bộ xử lý giọng đọc & SFX thủ tục `skills/templatevid/scripts/audio.py` (tự căn mốc cảnh, hạ mức SFX dưới giọng đọc, kiểm thử trong `skills/test_audio.py`) và bộ kiểm tra bố cục `skills/templatevid/scripts/layout.cjs` (`layout.test.cjs`).
- Máy chủ MCP chỉ đọc `skills/templatevid/scripts/mcp_server.py` (thuần Python stdlib, tìm kiếm tiếng Việt có/không dấu gồm `đ/Đ`, kiểm thử trong `skills/test_mcp.py`).
- Kịch bản ví dụ `skills/templatevid/scripts/examples/titan.json` (hình và phụ đề, không kèm thu âm) cùng tài liệu hướng dẫn dựng `RENDER.md`.
- Thư viện giao diện cục bộ trên `127.0.0.1` (`app/library.py`, `app/Mo-TemplateVid.pyw`, `app/samples.py`, `app/packs.py`, `app/ui/`) để duyệt mẫu, nhập video tham chiếu trên máy, sao chép lệnh/Skill lẻ và đóng gói ZIP Skill sạch (`validate_public_zip`).
- Trình cài cục bộ `skills/templatevid/install.py` và `Cai-TemplateVid.cmd` tạo bản Skill trong `.agents/skills` và `.claude/skills` với manifest SHA-256 v2, bảo toàn tệp tùy chỉnh, giao dịch đa nền tảng và rollback an toàn (`skills/test_install.py`).
- Trang GitHub Pages song ngữ VI/EN (`docs/`), ảnh bìa Open Graph `docs/og-cover.png`, SEO/AI discovery (`robots.txt`, `sitemap.xml`, `llms.txt`), khung xem thử Canvas 2D trực tiếp, chuyển đổi cú pháp 4 nền tảng AI (Codex / Claude Code / Antigravity / Cursor) và 4 ảnh động WebP showcase sạch trong `docs/readme/`.
- Workflow GitHub Actions đa nền tảng (`CI` trên Ubuntu & Windows), tự động xuất bản `Publish gallery`, tự động đóng gói `Release Skill Pack` (`templatevid-full.zip` + `SHA256SUMS.txt`), biểu mẫu Issue/PR và `SECURITY.md`.
- Công cụ kiểm tra tự động `skills/check.py` xác minh danh mục, tra cứu và đóng gói ZIP công khai không cần tải thư viện dựng.
- Cấu trúc kho gọn 16 mục gốc, tài liệu kiến trúc, quy tắc cho tác nhân AI, `README.md` / `docs/README.en.md` song ngữ và thông báo nguồn thành phần bên thứ ba (`docs/ARCHITECTURE.md`, `AGENTS.md`, `THIRD_PARTY_NOTICES.md`).
