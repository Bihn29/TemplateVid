# Nguồn và giấy phép

TemplateVid sử dụng mã của [explainer-video](https://github.com/doorlessai/explainer-video/tree/342e7a0d4ec2924d45d6bac742a09133706b5198) theo giấy phép MIT. Bản quyền 2026 Crazy Mei. Giấy phép gốc nằm trong `skills/templatevid/LICENSE`, `skills/templatevid/scripts/core/LICENSE` và `skills/templatevid/demos/LICENSE` bên trong Skill. Phần sử dụng gồm:

- Đủ 12 module runtime trong `skills/templatevid/scripts/core/runtime/` (`cinema-fx.js`, `cinema.js`, `glb-loader.js`, `motion.js`, `physical-world.js`, `player.js`, `primitives.js`, `repo-payload.js`, `shaders.js`, `sketch-fx.js`, `stage.js`, `three-helpers.js`).
- 132 demo gốc trong `skills/templatevid/demos/<id>/index.html` kèm mô hình 3D `skills/templatevid/demos/glb-3d-showcase/assets/orbital-relay.glb` và pilot `skills/templatevid/scripts/examples/titan.html` (chuyển thể từ `macbook-3d-showcase`).
- Tài liệu phong cách cho 133 mẫu và các hàm chuyển động của ví dụ sân khấu giấy.

Tùy chọn giọng đọc dùng [edge-tts](https://github.com/rany2/edge-tts) do người dùng cung cấp riêng. Cách căn mốc từ tham khảo [Explainer Video](https://github.com/doorlessai/explainer-video/blob/main/core/audio/tts_align.py). Không đóng gói thư viện hoặc giọng đọc.

Three.js và Playwright Core được tải riêng theo package-lock.json. Mã, mô hình và dịch vụ đi kèm tuân theo điều khoản của nhà cung cấp.

Các mô tả của 106 mẫu có liên kết tham chiếu tới video của bên thứ ba. Danh mục tham khảo [Trạm AI](https://tramai.net/templates). Liên kết không chuyển giao quyền sử dụng nội dung. Bản nguồn không kèm các video hoặc ảnh bìa đó. [MIT của TemplateVid](LICENSE) áp dụng cho phần mã thuộc quyền sở hữu của Bihn29. Giữ nguyên giấy phép và ghi công của từng thành phần bên thứ ba.
