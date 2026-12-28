---
name: vidai-illustrated-paper-clean
description: "Dựng video theo mẫu Illustrated Paper Clean của VidAI. Chọn khi người dùng gọi đúng mẫu hoặc yêu cầu phong cách này. Video giáo dục, giải thích khái niệm, kể chuyện và chia sẻ kiến thức cần hình minh họa được tạo theo nội dung, chữ hiện dần dễ đọc cùng khoảng nền trắng thoáng."
---

# Illustrated Paper Clean

## Chỉ dẫn dựng

- Nhận chủ đề hoặc kịch bản, đối tượng xem, thời lượng và tư liệu. Nếu thiếu chủ đề, hỏi một câu trước khi viết. Ưu tiên yêu cầu trực tiếp về tỷ lệ và thời lượng.
- Khung mặc định 9:16. Bảng màu gợi ý từ ảnh bìa #3b3937, #fffdf7, #fadba2. Dùng màu chữ đủ tương phản.
- Hình và chuyển động. Video kể chuyện bằng minh họa AI linh hoạt trên nền giấy trắng sáng, kết hợp nét vẽ mực và chữ viết dần theo lời thoại để trình bày ý tưởng rõ ràng, gần gũi. Ảnh vẽ trong video được tự động tạo miễn phí, phù hợp với nội dung.
- Cách kể. Đọc thử một câu mở và một câu kết theo đối tượng người xem. Căn khoảng nghỉ theo cụm nghĩa. Khi có video nguồn, kiểm tra tốc độ, chỗ nhấn và độ dài khoảng nghỉ trước khi chốt giọng.
- Nhịp nội dung. Chọn một chi tiết mở đầu. Cho thấy hành động chính. Dùng một ví dụ làm rõ. Khép bằng kết quả cụ thể.
- Viết lời mới từ dữ kiện được cung cấp. Mỗi lần chuyển ý phải có một hành động hình ảnh tương ứng. Giữ tên, màu và hình dạng nhân vật xuyên suốt.
- Đo thời lượng giọng đọc thực tế trước khi khóa mốc cắt. Chia phụ đề theo cụm nghĩa, tối đa hai dòng. Đặt hiệu ứng đúng lúc hành động xảy ra và hạ âm lượng dưới lời kể.

## Thực hiện

Lập bảng cảnh gồm thời điểm đầu và cuối, lời đọc, bố cục, hành động, chuyển cảnh, phụ đề và âm thanh. Đổi số cảnh theo nội dung. Nếu công cụ đích quy định số cảnh, gộp các ý phụ thành nhịp bên trong cảnh.

Khi được yêu cầu dựng phim, dùng công cụ dựng sẵn có trên máy đích. Nếu chỉ hỗ trợ văn bản, trả về bảng cảnh và prompt riêng cho từng cảnh. Khi xuất được MP4, kiểm tra dấu tiếng Việt, đồng bộ lời với hành động và khung kết trước khi bàn giao.

## Căn cứ

Bản nháp dựa trên mô tả công khai. Cần đối chiếu hình, lời kể và chuyển động với video.

[Mẫu tham chiếu](https://www.youtube.com/watch?v=-WvLRe_6cuA)

## Dữ liệu đối chiếu ngoại tuyến

Mẫu dài 76.43 giây. Sáu màu chiếm diện tích lớn theo thứ tự giảm dần là #fafbf9 #c7c7c7 #fbfbf6 #fcfdfc #fbfbfb #f8fcfb. Dùng làm gợi ý cho nền và mảng lớn, giữ màu nhấn riêng. Các mốc biến đổi hình mạnh ở 2 khung/giây (giây) gồm không có đỉnh rõ. Khi đổi độ dài, thử nhân từng mốc với tỷ số thời lượng mới/cũ rồi căn theo lời. Đây có thể là chuyển động trong cảnh, không tự động cắt tại mọi mốc.

Mức RMS trung vị của bản trộn mono là -16.9 dBFS. Khoảng 25.8% số cửa sổ 100 ms dưới −38 dBFS. Dùng để so độ thưa của âm thanh, không suy ra tốc độ nói hay khoảng nghỉ từ mức âm tổng.
