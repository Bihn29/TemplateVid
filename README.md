# TemplateVid

Tạo video bằng một câu trong AI có khả năng đọc Skill và chạy mã. Thư viện gồm 106 mẫu theo chủ đề và 133 phong cách bổ sung, bao gồm ba biến thể.

## Bắt đầu

1. Clone kho Git hoặc giải nén gói mã nguồn. Mở thư mục chứa README này. Trên Windows có Python 3.10 trở lên, nhấp đúp **Cai-TemplateVid.cmd**. Trên hệ điều hành khác, chạy `python3 skills/templatevid/install.py` tại thư mục gốc. Trình cài tạo hai bản cục bộ trong .agents/skills và .claude/skills của dự án. Không sửa tài khoản người dùng.
2. Mở lại đúng thư mục trong Codex, Claude Code hoặc Antigravity. Mở phiên mới rồi gửi một câu.

```text
$templatevid Làm video 30 giây giải thích cách hoạt động của đồng hồ cát.
```

```text
$templatevid --template san-khau-giay --review Kể truyện Quạ và bình nước trong 20 giây.
```

Trong Claude Code dùng /templatevid. Với Antigravity hãy yêu cầu “Dùng Skill templatevid” kèm nội dung. Khi không chỉ định mẫu, AI tự chọn. Mặc định AI dựng đến khi xuất phim. Thêm --review để duyệt kịch bản và các khung mẫu. AI đọc các cờ này trong lời nhắc.

## Chọn mẫu bằng hình ảnh

Mở **Mo-TemplateVid.pyw** trên Windows hoặc chạy `python3 library.py`. Chọn mẫu, nhập chủ đề, chọn nền tảng rồi bấm **Sao chép lệnh**. Nút **Toàn bộ Skill** sao chép chỉ dẫn của mẫu riêng để dán vào AI chưa cài đặt. Nút **Tải Skill tổng** tải gói có công cụ dựng và trình cài. Nếu lấy gói này, giải nén thư mục templatevid ngay bên trong dự án cần dùng rồi mở Cai-TemplateVid.cmd trong thư mục vừa giải nén.

Kho GitHub chỉ kèm mã nguồn và tài liệu. Bạn có thể nhập video của mình trong thư viện. Các tệp được lưu cục bộ và không đưa lên Git. Khi chưa có video, ảnh màu chỉ minh họa bảng màu.

## Yêu cầu để xuất MP4

Cần AI có quyền tạo tệp và chạy mã. Câu lệnh là yêu cầu cho AI, không phải lệnh shell. 239 hồ sơ chỉ dẫn cho AI cách viết cảnh. Ví dụ laptop có sẵn mã 3D, các chủ đề khác cần AI tạo hình và chuyển động riêng. Không có API AI bắt buộc. Chat chỉ nhận văn bản không tự xuất phim.

Công cụ tích hợp cần Python 3.10+, Node.js 18+ có npm, FFmpeg và FFprobe trên PATH. Trên Windows có thể dùng Python từ python.org, Node.js bản LTS và FFmpeg từ ffmpeg.org. Ảnh động dùng Canvas hoặc Three.js. Không cần cài HyperFrames. Lần đầu, AI có thể chạy setup trong dự án để chuẩn bị Three.js, Playwright Core và Chromium nếu thiếu Chrome hoặc Edge. Cần mạng và quyền tải gói. Các lần sau dùng lại .templatevid. Không có quyền cài thì AI báo thành phần còn thiếu.

```sh
python -B skills/templatevid/scripts/run.py setup
python -B skills/templatevid/scripts/run.py check
python -B skills/templatevid/scripts/run.py find "san khau giay"
python -B skills/templatevid/scripts/run.py review skills/templatevid/scripts/examples/titan.json
python -B skills/templatevid/scripts/run.py render skills/templatevid/scripts/examples/titan.json
```

Ví dụ Titan có hình và phụ đề, không kèm thu âm. MP4 xuất trong outputs/titan. Khi chạy lại dùng --out với thư mục mới để bảo toàn bản cũ. Đọc [hướng dẫn dựng](skills/templatevid/scripts/RENDER.md) và [hướng dẫn đổi giọng](ui/Doi-giong-doc.html). Nếu thiếu giọng đọc, dùng bản thu sẵn có hoặc công cụ của AI. Nếu muốn dùng VieNeu, hãy tạo lời đọc riêng rồi đính kèm WAV hoặc MP3 để AI căn cảnh theo giọng đọc.

## Mã nguồn và dữ liệu cá nhân

Đọc [kiến trúc](ARCHITECTURE.md) để tìm mã thư viện, danh mục mẫu và công cụ dựng. Xem [hướng dẫn cho AI](AGENTS.md) khi dùng tác nhân lập trình.

Các video tham chiếu do người dùng nhập chỉ lưu trên máy. Khi chia sẻ dự án, dùng các tệp do Git quản lý. Nút tải Skill đầy đủ trong thư viện có thể kèm demo riêng của máy đang chạy.

## Kiểm tra

Chạy `python -B skills/check.py` để kiểm tra danh mục, đóng gói và tra cứu mà không cần tải thư viện dựng. Sau khi thay đổi Skill, chạy lại trình cài để cập nhật bản cục bộ. Cấu hình và bản sao lưu nằm trong .templatevid.

Xem [nguồn và giấy phép thành phần](THIRD_PARTY_NOTICES.md).
