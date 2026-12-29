# Nhật ký thay đổi

Mọi thay đổi đáng chú ý của [Bihn29/TemplateVid](https://github.com/Bihn29/TemplateVid) được ghi lại tại đây.

## [Unreleased]

### Thêm mới

- Skill chính `skills/templatevid/` hỗ trợ AI có khả năng đọc Skill và chạy mã tạo video từ một câu yêu cầu, hỗ trợ chọn mẫu (`--template`) và dừng duyệt kịch bản, khung mẫu (`--review`).
- Danh mục 239 hồ sơ hướng dẫn phong cách: 106 mẫu theo chủ đề (`app/catalog/danh-sach.json`, `skills/index.json`) và 133 phong cách bổ sung bao gồm ba biến thể (`skills/templatevid/catalog.json`), tra cứu chung qua `skills/templatevid/templates.json` và `references/`.
- Trình điều phối `skills/templatevid/scripts/run.py` với các lệnh `setup`, `check`, `find`, `review`, `render` kết hợp Canvas/Three.js, Playwright Core và FFmpeg để xuất MP4 vào `outputs/`.
- Kịch bản ví dụ `skills/templatevid/scripts/examples/titan.json` (hình và phụ đề, không kèm thu âm) cùng tài liệu hướng dẫn dựng `RENDER.md` và hướng dẫn đổi giọng `app/ui/Doi-giong-doc.html`.
- Thư viện giao diện cục bộ trên `127.0.0.1` (`app/library.py`, `app/Mo-TemplateVid.pyw`, `app/samples.py`, `app/packs.py`, `app/ui/`) để duyệt mẫu, nhập video tham chiếu trên máy, sao chép lệnh/Skill lẻ và đóng gói ZIP Skill theo yêu cầu.
- Trình cài cục bộ `skills/templatevid/install.py` và `Cai-TemplateVid.cmd` tạo bản Skill trong `.agents/skills` và `.claude/skills` của dự án mà không sửa cấu hình tài khoản người dùng.
- Công cụ kiểm tra tự động `skills/check.py` xác minh danh mục, tra cứu và đóng gói không cần tải thư viện dựng.
- Tài liệu dự án, kiến trúc, quy tắc cho tác nhân AI và thông báo nguồn thành phần bên thứ ba (`README.md`, `docs/ARCHITECTURE.md`, `AGENTS.md`, `THIRD_PARTY_NOTICES.md`).
