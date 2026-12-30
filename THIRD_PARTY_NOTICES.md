# Nguồn và giấy phép (Notices & Licensing)

TemplateVid phân tách rõ giấy phép cho **mã nguồn**, **tài sản số**, **phông chữ** và **dữ liệu/liên kết tham chiếu**, đồng thời giữ nguyên toàn bộ thông báo bản quyền gốc của từng tác giả. Tệp này được đồng bộ giống hệt nhau giữa `THIRD_PARTY_NOTICES.md` ở gốc kho và `skills/templatevid/THIRD_PARTY_NOTICES.md` bên trong Skill tự chứa.

## 1. Mã nguồn (Code)

- **TemplateVid** (`Copyright (c) 2026 Bihn29`): Phát hành theo giấy phép **MIT** — toàn văn nằm tại `LICENSE` (gốc kho) và được đồng bộ tại `LICENSE-TemplateVid.txt` bên trong `skills/templatevid/`, gói ZIP và thư mục khởi tạo bởi `demos.py init`. Giấy phép này áp dụng cho phần mã nguồn, công cụ cài đặt, kiểm thử, tài liệu và demo gốc thuộc quyền sở hữu của Bihn29 (bao gồm 2 demo độc lập gốc `san-khau-giay` và `sach-giay-bat-3d` sử dụng chung runtime MIT bên dưới).
- **explainer-video** (`Copyright (c) 2026 Crazy Mei (@CrazyKaomei / github.com/kaomei)`, tham chiếu [doorlessai/explainer-video@342e7a0](https://github.com/doorlessai/explainer-video/tree/342e7a0d4ec2924d45d6bac742a09133706b5198)): Giấy phép **MIT**. Giấy phép gốc được giữ nguyên tại `skills/templatevid/LICENSE`, `skills/templatevid/scripts/core/LICENSE` và `skills/templatevid/demos/LICENSE` (trong gói cài, gói ZIP và thư mục khởi tạo kèm `LICENSE-explainer-video.txt`). Phần mã sử dụng gồm:
  - Đủ 12 module runtime trong `skills/templatevid/scripts/core/runtime/` (`cinema-fx.js`, `cinema.js`, `glb-loader.js`, `motion.js`, `physical-world.js`, `player.js`, `primitives.js`, `repo-payload.js`, `shaders.js`, `sketch-fx.js`, `stage.js`, `three-helpers.js`).
  - 132 demo gốc trong `skills/templatevid/demos/<id>/index.html` và pilot `skills/templatevid/scripts/examples/titan.html` (chuyển thể từ `macbook-3d-showcase`).
  - Tài liệu phong cách cho 133 mẫu, các hàm chuyển động của ví dụ sân khấu giấy và cách căn mốc từ tham khảo [`core/audio/tts_align.py`](https://github.com/doorlessai/explainer-video/blob/main/core/audio/tts_align.py).
- **Thư viện cài riêng lúc dựng (không đóng gói sẵn trong Skill)**:
  - **Three.js** (giấy phép MIT) và **Playwright Core** (giấy phép Apache-2.0) được tải riêng theo `skills/templatevid/scripts/package-lock.json`.
  - **edge-tts** ([rany2/edge-tts](https://github.com/rany2/edge-tts)) là tùy chọn giọng đọc do người dùng tự cung cấp riêng và chỉ chạy khi người dùng cho phép gửi văn bản ra ngoài; TemplateVid không đóng gói thư viện hoặc giọng đọc.
  - **FFmpeg / FFprobe** và trình duyệt Chromium do người dùng chuẩn bị trên máy và tuân theo giấy phép của từng dự án tương ứng.

## 2. Tài sản số & mô hình 3D (Assets)

- Mô hình 3D `skills/templatevid/demos/glb-3d-showcase/assets/orbital-relay.glb` đi kèm nguồn MIT từ `explainer-video` (`Copyright (c) 2026 Crazy Mei`, xem `skills/templatevid/demos/LICENSE`).
- Các hiệu ứng âm thanh (SFX) và nền nhạc thủ tục (BGM) trong `skills/templatevid/scripts/audio.py` được tổng hợp cục bộ bằng mã nguồn MIT của TemplateVid.
- Bản nguồn và các gói phân phối **không** kèm video, ảnh bìa, nhạc hay bản thu giọng đọc của bên thứ ba. Mọi ảnh, video, âm thanh, mô hình 3D hoặc bản thu do người dùng tự đưa vào giữ nguyên bản quyền và điều khoản của chủ sở hữu tương ứng.

## 3. Phông chữ (Fonts)

- TemplateVid **không đóng gói tệp phông chữ nhị phân** (`.ttf`, `.otf`, `.woff`, `.woff2`) và không tự tải phông chữ từ dịch vụ trực tuyến.
- Bộ dựng và tài liệu phong cách chỉ dùng phông chữ hệ thống sẵn có trên máy người dùng (ví dụ `Segoe UI`, `Arial`, `sans-serif`) hoặc nêu tên họ phông tham khảo (`Inter`, `Fraunces`, `Cormorant Garamond`, …). Nếu người dùng tự cài đặt hoặc nhúng tệp phông riêng vào video xuất ra, việc sử dụng và phân phối phải tuân theo giấy phép của phông chữ đó.

## 4. Dữ liệu, danh mục & liên kết tham chiếu (Data)

- Tệp danh mục và cấu hình JSON (`templates.json`, `demos.json`, `catalog.json`, `styles/*.json`) thuộc phạm vi dự án TemplateVid theo giấy phép MIT và giữ nguyên thông tin ghi công `explainer-video` cho 133 mẫu tương ứng.
- Các mô tả của 106 mẫu `vidai` có liên kết tham chiếu tới video của bên thứ ba và danh mục tham khảo [Trạm AI](https://tramai.net/templates). Liên kết chỉ nhằm mô tả phong cách, **không chuyển giao quyền sử dụng** nội dung gốc; bản nguồn không kèm các video hoặc ảnh bìa từ các liên kết đó.
- **Phân biệt gói phân phối**: Gói Skill tổng (`templatevid-full.zip` hoặc thư mục tự chứa `skills/templatevid/`) chứa đủ mã dựng, demo độc lập, trình cài đặt và giấy phép. Các **gói ZIP lẻ** từng mẫu chỉ chứa tài liệu hướng dẫn phong cách (`instruction-only`) kèm tệp giấy phép/thông báo, không gồm bộ chạy cục bộ hay demo.

Giữ nguyên toàn bộ tệp giấy phép (`LICENSE`, `LICENSE-TemplateVid.txt`, `LICENSE-explainer-video.txt`, `scripts/core/LICENSE`, `demos/LICENSE`) và `THIRD_PARTY_NOTICES.md` khi sao chép, chỉnh sửa hoặc phân phối lại.
