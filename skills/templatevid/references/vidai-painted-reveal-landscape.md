---
name: vidai-painted-reveal-landscape
description: "Dựng video theo mẫu Painted Reveal Landscape của VidAI. Chọn khi người dùng gọi đúng mẫu hoặc yêu cầu phong cách này. Video ngang kể chuyện lịch sử, bài học cuộc sống và nội dung giáo dục cần tranh minh họa màu giàu chi tiết xuất hiện dần theo lời kể."
---

# Painted Reveal Landscape

## Chỉ dẫn dựng

- Nhận chủ đề hoặc kịch bản, đối tượng xem, thời lượng và tư liệu. Nếu thiếu chủ đề, hỏi một câu trước khi viết. Ưu tiên yêu cầu trực tiếp về tỷ lệ và thời lượng.
- Khung mặc định 16:9. Bảng màu gợi ý từ ảnh bìa #3b3935, #fffdf7, #fadfa2. Dùng màu chữ đủ tương phản.
- Hình và chuyển động. Tranh minh họa màu toàn khung ngang dần hiện ra theo chuyển động của bàn tay, kết hợp lời kể và phụ đề theo từng từ. Ảnh vẽ trong video được tự động tạo miễn phí, phù hợp với nội dung.
- Cách kể. Đọc thử một câu mở và một câu kết theo đối tượng người xem. Căn khoảng nghỉ theo cụm nghĩa. Khi có video nguồn, kiểm tra tốc độ, chỗ nhấn và độ dài khoảng nghỉ trước khi chốt giọng.
- Nhịp nội dung. Chọn một chi tiết mở đầu. Cho thấy hành động chính. Dùng một ví dụ làm rõ. Khép bằng kết quả cụ thể.
- Viết lời mới từ dữ kiện được cung cấp. Mỗi lần chuyển ý phải có một hành động hình ảnh tương ứng. Giữ tên, màu và hình dạng nhân vật xuyên suốt.
- Đo thời lượng giọng đọc thực tế trước khi khóa mốc cắt. Chia phụ đề theo cụm nghĩa, tối đa hai dòng. Đặt hiệu ứng đúng lúc hành động xảy ra và hạ âm lượng dưới lời kể.

## Thực hiện

Lập bảng cảnh gồm thời điểm đầu và cuối, lời đọc, bố cục, hành động, chuyển cảnh, phụ đề và âm thanh. Đổi số cảnh theo nội dung. Nếu công cụ đích quy định số cảnh, gộp các ý phụ thành nhịp bên trong cảnh.

Khi được yêu cầu dựng phim, dùng công cụ dựng sẵn có trên máy đích. Nếu chỉ hỗ trợ văn bản, trả về bảng cảnh và prompt riêng cho từng cảnh. Khi xuất được MP4, kiểm tra dấu tiếng Việt, đồng bộ lời với hành động và khung kết trước khi bàn giao.

## Căn cứ

Bản nháp dựa trên mô tả công khai. Cần đối chiếu hình, lời kể và chuyển động với video.

[Mẫu tham chiếu](https://www.youtube.com/watch?v=t5ShRnx9B78)

## Dữ liệu đối chiếu ngoại tuyến

Mẫu dài 54.25 giây. Sáu màu chiếm diện tích lớn theo thứ tự giảm dần là #e9ddc8 #726857 #b9ae96 #e0d5be #f1e9d6 #e2ddcb. Dùng làm gợi ý cho nền và mảng lớn, giữ màu nhấn riêng. Các mốc biến đổi hình mạnh ở 2 khung/giây (giây) gồm 5.0, 15.5, 26.5, 35.0, 45.5. Khi đổi độ dài, thử nhân từng mốc với tỷ số thời lượng mới/cũ rồi căn theo lời. Đây có thể là chuyển động trong cảnh, không tự động cắt tại mọi mốc.

Mức RMS trung vị của bản trộn mono là -17.3 dBFS. Khoảng 28.2% số cửa sổ 100 ms dưới −38 dBFS. Dùng để so độ thưa của âm thanh, không suy ra tốc độ nói hay khoảng nghỉ từ mức âm tổng.
