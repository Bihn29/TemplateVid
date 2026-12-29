# Chính sách Bảo mật (Security Policy)

## Báo cáo lỗ hổng bảo mật

Nếu bạn phát hiện lỗ hổng bảo mật trong **TemplateVid**, vui lòng **không mở Issue công khai**. Hãy báo cáo riêng qua tính năng **[Private Vulnerability Reporting](https://github.com/Bihn29/TemplateVid/security/advisories/new)** trên GitHub của kho mã này.

Vui lòng cung cấp:
- Thành phần bị ảnh hưởng (`install.py`, `mcp_server.py`, `app/library.py`, `app/packs.py`, `run.py` / `render.cjs`...).
- Các bước tái hiện tối thiểu (PoC) và tác động thực tế.

## Phạm vi bảo mật được ưu tiên

1. **Ranh giới đường dẫn & tệp cục bộ**: Path traversal hoặc ghi đè ngoài dự án trong trình cài `skills/templatevid/install.py` và MCP server chỉ đọc `skills/templatevid/scripts/mcp_server.py`.
2. **Bảo vệ máy chủ thư viện cục bộ (`app/library.py`)**: Ràng buộc chỉ lắng nghe trên `127.0.0.1`, kiểm tra header `Origin` + `X-Studio` cho các yêu cầu ghi (`POST`).
3. **Đóng gói không rò rỉ dữ liệu cá nhân (`app/packs.py` & `skills/build_site.py`)**: Đảm bảo gói ZIP công khai và bản dựng GitHub Pages không bao giờ chứa tệp từ `work/`, `outputs/`, `video-mau/` cá nhân, khóa bí mật hay đường dẫn máy người dùng.
4. **An toàn dependency dựng phim**: Cài đặt gói cục bộ trong `.templatevid/` từ `package-lock.json` với `--ignore-scripts`.
