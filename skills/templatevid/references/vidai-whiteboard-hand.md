---
name: vidai-whiteboard-hand
description: "Dựng video theo mẫu Whiteboard Hand của VidAI. Chọn khi người dùng gọi đúng mẫu hoặc yêu cầu phong cách này. Video giải thích kiến thức, kể chuyện, trình bày quy trình và bài học cần cảm giác được vẽ trực tiếp trên bảng trắng."
---

# Whiteboard Hand

## Chỉ dẫn dựng

- Nhận chủ đề hoặc kịch bản, đối tượng xem, thời lượng và tư liệu. Nếu thiếu chủ đề, hỏi một câu trước khi viết. Ưu tiên yêu cầu trực tiếp về tỷ lệ và thời lượng.
- Khung mặc định 9:16. Xử lý độc lập khi thiếu mẫu. Dùng nội dung mới và công cụ người dùng chọn.
- Bố cục. Nền giấy kem #F6EEDE, tiêu đề nét tay đen ở 15% chiều cao, hình minh họa giữa khung và lời dưới khoảng 84%. Dùng vòng tròn lam cho vật chuyển động, cam cho tâm, mũi tên đỏ và xanh lá phân biệt hai tác động.
- Nhịp hình. Mở bằng một câu hỏi. Vẽ vật trước, nối quan hệ rồi thêm mũi tên. Với SVG, tính độ dài đường L, tại tiến độ p chỉ hiện p×L và đặt đầu bút đúng điểm đó. Nhấc tay trước khi sang đường mới. Xóa hình phụ và giữ ký hiệu gốc qua các bước.
- Cách kể đề xuất. Giọng giảng giải rõ, dừng sau câu hỏi. Nhắc tên đại lượng lúc nét vẽ kết thúc, chỉ sau đó tô sáng số liệu. Mỗi cảnh một ý và một nhãn chính. Kiểm tra đơn vị, chiều mũi tên, bàn tay không che nhãn và số liệu không bị cắt.

## Thực hiện

Lập bảng cảnh gồm thời điểm đầu và cuối, lời đọc, bố cục, hành động, chuyển cảnh, phụ đề và âm thanh. Đổi số cảnh theo nội dung. Nếu công cụ đích quy định số cảnh, gộp các ý phụ thành nhịp bên trong cảnh.

Khi được yêu cầu dựng phim, dùng công cụ dựng sẵn có trên máy đích. Nếu chỉ hỗ trợ văn bản, trả về bảng cảnh và prompt riêng cho từng cảnh. Khi xuất được MP4, kiểm tra dấu tiếng Việt, đồng bộ lời với hành động và khung kết trước khi bàn giao.

## Căn cứ

Đã xem sáu khung hình phân bố đều trong video. Giọng và chuyển động là hướng dẫn đề xuất, chưa thẩm định toàn bộ âm thanh và diễn biến từng khung.

[Mẫu tham chiếu](https://www.youtube.com/watch?v=vlkO_hmn1PY)

## Dữ liệu đối chiếu ngoại tuyến

Mẫu dài 68.01 giây. Sáu màu chiếm diện tích lớn theo thứ tự giảm dần là #f6eede #d4caba #f8f1e3 #f4eee0 #faeed9 #f9eede. Dùng làm gợi ý cho nền và mảng lớn, giữ màu nhấn riêng. Các mốc biến đổi hình mạnh ở 2 khung/giây (giây) gồm không có đỉnh rõ. Khi đổi độ dài, thử nhân từng mốc với tỷ số thời lượng mới/cũ rồi căn theo lời. Đây có thể là chuyển động trong cảnh, không tự động cắt tại mọi mốc.

Mức RMS trung vị của bản trộn mono là -17.3 dBFS. Khoảng 25.9% số cửa sổ 100 ms dưới −38 dBFS. Dùng để so độ thưa của âm thanh, không suy ra tốc độ nói hay khoảng nghỉ từ mức âm tổng.
