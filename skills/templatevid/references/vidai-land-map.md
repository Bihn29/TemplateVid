---
name: vidai-land-map
description: "Dựng video theo mẫu Land Map của VidAI. Chọn khi người dùng gọi đúng mẫu hoặc yêu cầu phong cách này. Môi giới và chủ đất giới thiệu lô đất, nhà phố, căn hộ, dự án phân lô: vị trí, mặt tiền, diện tích, pháp lý, tiện ích xung quanh với khoảng cách tính theo đường thật."
---

# Land Map

## Chỉ dẫn dựng

- Nhận chủ đề hoặc kịch bản, đối tượng xem, thời lượng và tư liệu. Nếu thiếu chủ đề, hỏi một câu trước khi viết. Ưu tiên yêu cầu trực tiếp về tỷ lệ và thời lượng.
- Khung mặc định 9:16. Bảng màu gợi ý từ ảnh bìa #3b3a37, #fffdf7, #fae3a2. Dùng màu chữ đủ tương phản.
- Hình và chuyển động. Giới thiệu lô đất, nhà phố, căn hộ và dự án trên bản đồ Việt Nam: camera bay từ ảnh vệ tinh toàn quốc xuống tỉnh, phường rồi tới bản đồ đường phố có nhà nổi 3D; tô lô kèm kích thước và m², đường mặt tiền phát sáng, vòng bán kính, tiện ích thật kèm khoảng cách và lộ trình.
- Cách kể. Đọc thử một câu mở và một câu kết theo đối tượng người xem. Căn khoảng nghỉ theo cụm nghĩa. Khi có video nguồn, kiểm tra tốc độ, chỗ nhấn và độ dài khoảng nghỉ trước khi chốt giọng.
- Nhịp nội dung. Chọn một chi tiết mở đầu. Cho thấy hành động chính. Dùng một ví dụ làm rõ. Khép bằng kết quả cụ thể.
- Viết lời mới từ dữ kiện được cung cấp. Mỗi lần chuyển ý phải có một hành động hình ảnh tương ứng. Giữ tên, màu và hình dạng nhân vật xuyên suốt.
- Đo thời lượng giọng đọc thực tế trước khi khóa mốc cắt. Chia phụ đề theo cụm nghĩa, tối đa hai dòng. Đặt hiệu ứng đúng lúc hành động xảy ra và hạ âm lượng dưới lời kể.

## Thực hiện

Lập bảng cảnh gồm thời điểm đầu và cuối, lời đọc, bố cục, hành động, chuyển cảnh, phụ đề và âm thanh. Đổi số cảnh theo nội dung. Nếu công cụ đích quy định số cảnh, gộp các ý phụ thành nhịp bên trong cảnh.

Khi được yêu cầu dựng phim, dùng công cụ dựng sẵn có trên máy đích. Nếu chỉ hỗ trợ văn bản, trả về bảng cảnh và prompt riêng cho từng cảnh. Khi xuất được MP4, kiểm tra dấu tiếng Việt, đồng bộ lời với hành động và khung kết trước khi bàn giao.

## Căn cứ

Bản nháp dựa trên mô tả công khai. Cần đối chiếu hình, lời kể và chuyển động với video.

[Mẫu tham chiếu](https://www.youtube.com/watch?v=wRdPxa-q7Oc)

## Dữ liệu đối chiếu ngoại tuyến

Mẫu dài 47.21 giây. Sáu màu chiếm diện tích lớn theo thứ tự giảm dần là #bec1b8 #e4dac8 #d0c7b8 #d3d3c8 #f3edde #747976. Dùng làm gợi ý cho nền và mảng lớn, giữ màu nhấn riêng. Các mốc biến đổi hình mạnh ở 2 khung/giây (giây) gồm 2.5, 5.0, 7.5, 14.5, 18.5, 27.0, 33.0, 39.0. Khi đổi độ dài, thử nhân từng mốc với tỷ số thời lượng mới/cũ rồi căn theo lời. Đây có thể là chuyển động trong cảnh, không tự động cắt tại mọi mốc.

Mức RMS trung vị của bản trộn mono là -20.9 dBFS. Khoảng 0.8% số cửa sổ 100 ms dưới −38 dBFS. Dùng để so độ thưa của âm thanh, không suy ra tốc độ nói hay khoảng nghỉ từ mức âm tổng.
