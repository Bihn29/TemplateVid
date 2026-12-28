# TemplateVid cho tác nhân AI

Khi người dùng yêu cầu tạo video, đọc [Skill chính](skills/templatevid/SKILL.md). Tra tên mẫu bằng `python -B -X utf8 skills/templatevid/scripts/run.py find "từ khóa"`. Chỉ đọc tài liệu của mẫu đã chọn trong `skills/templatevid/references/`.

- Với `--review`, dừng sau bản duyệt và đợi phản hồi trước khi dựng tiếp.
- Kiểm tra công cụ bằng `python -B skills/templatevid/scripts/run.py check`. Xem [hướng dẫn dựng](skills/templatevid/scripts/RENDER.md) nếu thiếu môi trường.
- Dùng giọng có sẵn hoặc bản thu người dùng cung cấp. Hỏi trước khi gửi nội dung cho dịch vụ có phí.
- Giữ đầu ra trong `outputs/`. Tránh ghi đè bản đã duyệt. Kiểm tra hình, tiếng, phụ đề và thời lượng trước khi báo hoàn thành.

Khi sửa mã, sửa bản nguồn trong `skills/templatevid/`. Chạy `python -B -X utf8 skills/check.py` từ gốc dự án. Giữ dữ liệu cá nhân ngoài Git và giữ thông báo bản quyền của các thành phần đã dùng.
