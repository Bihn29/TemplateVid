---
name: vidai-fullscreen-geopolitical-map
description: "Dựng video theo mẫu Fullscreen Geopolitical Map của VidAI. Chọn khi người dùng gọi đúng mẫu hoặc yêu cầu phong cách này. Video cần bản đồ toàn màn hình để trình bày diễn biến khu vực, số liệu, so sánh quốc gia và timeline trực quan theo vị trí địa lý."
---

# Fullscreen Geopolitical Map

## Chỉ dẫn dựng

- Nhận chủ đề hoặc kịch bản, đối tượng xem, thời lượng và tư liệu. Nếu thiếu chủ đề, hỏi một câu trước khi viết. Ưu tiên yêu cầu trực tiếp về tỷ lệ và thời lượng.
- Khung mặc định 9:16. Xử lý độc lập khi thiếu mẫu. Dùng nội dung mới và công cụ người dùng chọn.
- Bố cục. Dùng bản đồ phủ kín nền xanh đen. Vùng trọng tâm vàng đất, vùng đối chiếu đỏ gạch, vùng phụ xanh dầu. Giữ đường bờ liền mạch khi phóng gần. Vẽ tuyến mảnh với chấm nút và nhãn nhỏ. Dùng bản đồ có nguồn và mốc thời gian phù hợp.
- Nhịp hình. Đầu tiên xác định vị trí ở góc rộng. Phóng đến vùng vàng khi nêu lý do. Đặt thẻ xanh đen ở nửa trên bên ít dữ liệu, tiêu đề trắng đậm và một dòng vàng. Chuyển thẻ sang bên kia nếu che đường nối. Thu về toàn cảnh và hạ sáng khi kết.
- Cách kể đề xuất. Dẫn như phân tích địa lý, mỗi câu chỉ một quan hệ không gian. Nhấn tên vùng khi vùng sáng lên. Phụ đề một dòng gần 85% chiều cao, từ khóa vàng. Không biến dự báo thành dữ kiện hay tự suy ra chủ quyền từ màu minh họa.

## Thực hiện

Lập bảng cảnh gồm thời điểm đầu và cuối, lời đọc, bố cục, hành động, chuyển cảnh, phụ đề và âm thanh. Đổi số cảnh theo nội dung. Nếu công cụ đích quy định số cảnh, gộp các ý phụ thành nhịp bên trong cảnh.

Khi được yêu cầu dựng phim, dùng công cụ dựng sẵn có trên máy đích. Nếu chỉ hỗ trợ văn bản, trả về bảng cảnh và prompt riêng cho từng cảnh. Khi xuất được MP4, kiểm tra dấu tiếng Việt, đồng bộ lời với hành động và khung kết trước khi bàn giao.

## Căn cứ

Đã xem sáu khung hình phân bố đều trong video. Giọng và chuyển động là hướng dẫn đề xuất, chưa thẩm định toàn bộ âm thanh và diễn biến từng khung.

[Mẫu tham chiếu](https://www.youtube.com/watch?v=XuUJ7mJI6kE)

## Dữ liệu đối chiếu ngoại tuyến

Mẫu dài 98.85 giây. Sáu màu chiếm diện tích lớn theo thứ tự giảm dần là #1e232c #030a13 #0e151e #060f17 #83654b #45363a. Dùng làm gợi ý cho nền và mảng lớn, giữ màu nhấn riêng. Các mốc biến đổi hình mạnh ở 2 khung/giây (giây) gồm 5.0, 20.5, 32.5, 48.0, 60.0, 77.0, 88.5. Khi đổi độ dài, thử nhân từng mốc với tỷ số thời lượng mới/cũ rồi căn theo lời. Đây có thể là chuyển động trong cảnh, không tự động cắt tại mọi mốc.

Mức RMS trung vị của bản trộn mono là -21.0 dBFS. Khoảng 7.7% số cửa sổ 100 ms dưới −38 dBFS. Dùng để so độ thưa của âm thanh, không suy ra tốc độ nói hay khoảng nghỉ từ mức âm tổng.
