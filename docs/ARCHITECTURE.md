# Kiến trúc TemplateVid

## Tạo video từ yêu cầu

Tác nhân AI đọc [SKILL.md](../skills/templatevid/SKILL.md), tra [danh mục chung](../skills/templatevid/templates.json) rồi đọc tài liệu của mẫu trong `references/`. AI soạn nội dung, cảnh và thời gian. [run.py](../skills/templatevid/scripts/run.py) điều phối trình dựng JavaScript, trình duyệt và FFmpeg. Xem [ví dụ Titan](../skills/templatevid/scripts/examples/titan.json) và [quy trình dựng](../skills/templatevid/scripts/RENDER.md).

239 mục là hướng dẫn phong cách. Số này không biểu thị số video dựng sẵn hoặc số trình dựng độc lập.

## Thư viện trên máy

- [library.py](../app/library.py) mở máy chủ trên 127.0.0.1. Giao diện trong `app/ui/` dùng chung cho hai trang danh mục.
- [samples.py](../app/samples.py) ghép 106 mẫu trong `app/catalog/danh-sach.json` với `skills/index.json` và tệp người dùng nhập theo ID video.
- [packs.py](../app/packs.py) đọc 133 mục bổ sung từ `skills/templatevid/catalog.json` và tạo ZIP theo yêu cầu. Bản tải đầy đủ mặc định dùng demo sạch.
- Khi thêm mẫu, cập nhật danh mục tương ứng, tài liệu tham chiếu, danh mục chung và kiểm tra số lượng trong [check.py](../skills/check.py).

## Ranh giới dữ liệu

Git giữ mã, hướng dẫn và demo HTML công khai. Thư viện ưu tiên demo cá nhân ở `work/review/demo.html` nếu có. Các tệp trong `work/`, video nhập, ảnh bìa, giọng đọc bổ sung và kết quả dựng chỉ dùng cục bộ. Trình cài tạo bản Skill trong `.agents/` và `.claude/`. Thư viện phụ thuộc nằm trong `.templatevid/`.

Xem [nguồn và giấy phép](../THIRD_PARTY_NOTICES.md) trước khi phân phối lại.
