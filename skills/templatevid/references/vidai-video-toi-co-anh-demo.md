---
name: vidai-video-toi-co-anh-demo
description: "Dựng video theo mẫu Video tối có ảnh demo của VidAI. Chọn khi người dùng gọi đúng mẫu hoặc yêu cầu phong cách này. Video điều tra nhẹ, phân tích xã hội, công nghệ hoặc storytelling có nhiều ảnh nguồn."
---

# Video tối có ảnh demo

## Chỉ dẫn dựng

- Nhận chủ đề hoặc kịch bản, đối tượng xem, thời lượng và tư liệu. Nếu thiếu chủ đề, hỏi một câu trước khi viết. Ưu tiên yêu cầu trực tiếp về tỷ lệ và thời lượng.
- Khung mặc định 9:16. Bảng màu gợi ý từ ảnh bìa #3b3531, #fffdf7, #fac6a2. Dùng màu chữ đủ tương phản.
- Hình và chuyển động. Source-led nền tối với nhạc nền và SFX, lấy ảnh, video từ bài viết, phù hợp video cần bầu không khí mạnh và giàu nhịp.
- Cách kể. Đọc thử một câu mở và một câu kết theo đối tượng người xem. Căn khoảng nghỉ theo cụm nghĩa. Khi có video nguồn, kiểm tra tốc độ, chỗ nhấn và độ dài khoảng nghỉ trước khi chốt giọng.
- Nhịp nội dung. Chọn một chi tiết mở đầu. Cho thấy hành động chính. Dùng một ví dụ làm rõ. Khép bằng kết quả cụ thể.
- Viết lời mới từ dữ kiện được cung cấp. Mỗi lần chuyển ý phải có một hành động hình ảnh tương ứng. Giữ tên, màu và hình dạng nhân vật xuyên suốt.
- Đo thời lượng giọng đọc thực tế trước khi khóa mốc cắt. Chia phụ đề theo cụm nghĩa, tối đa hai dòng. Đặt hiệu ứng đúng lúc hành động xảy ra và hạ âm lượng dưới lời kể.

## Thực hiện

Lập bảng cảnh gồm thời điểm đầu và cuối, lời đọc, bố cục, hành động, chuyển cảnh, phụ đề và âm thanh. Đổi số cảnh theo nội dung. Nếu công cụ đích quy định số cảnh, gộp các ý phụ thành nhịp bên trong cảnh.

Khi được yêu cầu dựng phim, dùng công cụ dựng sẵn có trên máy đích. Nếu chỉ hỗ trợ văn bản, trả về bảng cảnh và prompt riêng cho từng cảnh. Khi xuất được MP4, kiểm tra dấu tiếng Việt, đồng bộ lời với hành động và khung kết trước khi bàn giao.

## Căn cứ

Bản nháp dựa trên mô tả công khai. Cần đối chiếu hình, lời kể và chuyển động với video.

[Mẫu tham chiếu](https://www.youtube.com/watch?v=8fDlWTh1Aps)

## Dữ liệu đối chiếu ngoại tuyến

Mẫu dài 48.45 giây. Sáu màu chiếm diện tích lớn theo thứ tự giảm dần là #0a101f #060810 #0a0a17 #202a36 #03050d #09070a. Dùng làm gợi ý cho nền và mảng lớn, giữ màu nhấn riêng. Các mốc biến đổi hình mạnh ở 2 khung/giây (giây) gồm 23.0. Khi đổi độ dài, thử nhân từng mốc với tỷ số thời lượng mới/cũ rồi căn theo lời. Đây có thể là chuyển động trong cảnh, không tự động cắt tại mọi mốc.

Mức RMS trung vị của bản trộn mono là -16.1 dBFS. Khoảng 22.3% số cửa sổ 100 ms dưới −38 dBFS. Dùng để so độ thưa của âm thanh, không suy ra tốc độ nói hay khoảng nghỉ từ mức âm tổng.
