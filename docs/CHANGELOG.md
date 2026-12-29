# Nhật ký thay đổi

Mọi thay đổi đáng chú ý của [Bihn29/TemplateVid](https://github.com/Bihn29/TemplateVid) được ghi lại tại đây.

## [Unreleased]

## [1.0.0] - 2026-12-29

### Thêm mới

- Skill chính `skills/templatevid/` hỗ trợ AI có khả năng đọc Skill và chạy mã tạo video từ một câu yêu cầu, hỗ trợ chọn mẫu (`--template`) và dừng duyệt kịch bản, khung mẫu (`--review`).
- Danh mục 239 hồ sơ hướng dẫn phong cách: 106 mẫu theo chủ đề (`app/catalog/danh-sach.json`, `skills/index.json`) và 133 phong cách bổ sung bao gồm ba biến thể (`skills/templatevid/catalog.json`), tra cứu chung qua `skills/templatevid/templates.json`, `references/` và 239 cấu hình JSON trong `styles/`.
- Trình điều phối `skills/templatevid/scripts/run.py` với các lệnh `setup`, `check`, `find`, `review`, `render` kết hợp Canvas/Three.js, Playwright Core và FFmpeg để xuất MP4 vào `outputs/`.
- Bộ xử lý giọng đọc & SFX thủ tục `skills/templatevid/scripts/audio.py` (tự căn mốc cảnh, ducking dưới giọng đọc, kiểm thử trong `skills/test_audio.py`) và bộ kiểm tra bố cục `skills/templatevid/scripts/layout.cjs` (`layout.test.cjs`).
- Máy chủ MCP chỉ đọc `skills/templatevid/scripts/mcp_server.py` (thuần Python stdlib, tìm kiếm tiếng Việt có/không dấu gồm `đ/Đ`, kiểm thử trong `skills/test_mcp.py`).
- Kịch bản ví dụ `skills/templatevid/scripts/examples/titan.json` (hình và phụ đề, không kèm thu âm) cùng tài liệu hướng dẫn dựng `RENDER.md` và hướng dẫn đổi giọng `app/ui/Doi-giong-doc.html`.
- Thư viện giao diện cục bộ trên `127.0.0.1` (`app/library.py`, `app/Mo-TemplateVid.pyw`, `app/samples.py`, `app/packs.py`, `app/ui/`) để duyệt mẫu, nhập video tham chiếu trên máy, sao chép lệnh/Skill lẻ và đóng gói ZIP Skill sạch (`validate_public_zip`).
- Trình cài cục bộ `skills/templatevid/install.py` và `Cai-TemplateVid.cmd` tạo bản Skill trong `.agents/skills` và `.claude/skills` với manifest SHA-256 v2, bảo toàn tệp tùy chỉnh, giao dịch đa nền tảng và rollback an toàn (`skills/test_install.py`).
- Trang GitHub Pages song ngữ VI/EN (`docs/`), ảnh bìa Open Graph `docs/og-cover.png`, SEO/AI discovery (`robots.txt`, `sitemap.xml`, `llms.txt`), khung xem thử Canvas 2D trực tiếp, chuyển đổi cú pháp 4 nền tảng AI (Codex / Claude Code / Antigravity / Cursor) và 4 ảnh động WebP showcase sạch trong `docs/readme/`.
- Workflow GitHub Actions đa nền tảng (`CI` trên Ubuntu & Windows), tự động xuất bản `Publish gallery`, tự động đóng gói `Release Skill Pack` (`templatevid-full.zip` + `SHA256SUMS.txt`), biểu mẫu Issue/PR và `SECURITY.md`.
- Công cụ kiểm tra tự động `skills/check.py` xác minh danh mục, tra cứu và đóng gói ZIP công khai không cần tải thư viện dựng.
- Cấu trúc kho gọn 16 mục gốc, tài liệu kiến trúc, quy tắc cho tác nhân AI, `README.md` / `docs/README.en.md` song ngữ và thông báo nguồn thành phần bên thứ ba (`docs/ARCHITECTURE.md`, `AGENTS.md`, `THIRD_PARTY_NOTICES.md`).
