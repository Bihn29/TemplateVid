# Chuẩn demo độc lập, bản quyền & kiểm kê P2 (TemplateVid)

Tài liệu này mô tả chuẩn quản lý demo độc lập cho đủ **239 mẫu phong cách** trong `demos.json`, quy tắc giấy phép, checklist đánh giá đa chủ đề / duyệt từng video, và bảng kiểm kê công việc theo nhóm (không nhập hàng loạt).

---

## 1. Chuẩn demo độc lập & 4 trạng thái (`demos.json` + `scripts/demos.py`)

TemplateVid **không giả 239 demo dựng sẵn**. Mọi mẫu phải được theo dõi trung thực trong `demos.json` (khớp 1-1 với `templates.json`, `styles/<id>.json`, `references/<file>`), tách bạch **trạng thái demo** với **trạng thái duyệt video (`approvalStatus`)**:

| `status` | `editableSource` | `technicalCheck` | `approvalStatus` | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `standalone_verified` | `true` | `passed` | `pending_review` hoặc `approved` | Có bộ nguồn `project.json` + `film.html` riêng (không trùng ID khác) và đã qua kiểm tra kỹ thuật ngoại tuyến. |
| `standalone_unreviewed` | `true` | `pending` | `pending_review` | Có bộ nguồn riêng chỉnh sửa được nhưng chưa chạy kiểm tra kỹ thuật ngoại tuyến. |
| `shared_preview` | `false` | `not_applicable` | `pending_review` hoặc `not_applicable` | Chỉ có bản xem trước HTML trình duyệt dùng chung (ví dụ `demo.html`), chưa có nguồn `project.json` + `film.html` độc lập. |
| `missing` | `false` | `none` | `not_applicable` | Mới có hồ sơ phong cách (`styles/` + `references/`), chưa có demo độc lập. |

Hiện trạng sau khi chuyển đủ 133 demo gốc `explainer-video` (MIT, giữ ghi công) và dựng 2 demo độc lập đầu tiên nhóm `vidai`:
- **135 `standalone_verified`:** 132 demo gốc `explainer-video` trong `demos/<id>/` (kèm `demos/LICENSE` và `demos/glb-3d-showcase/assets/orbital-relay.glb`), 1 pilot `macbook-3d-showcase` (`scripts/examples/titan.html` + `scripts/examples/titan.json`), và **2 demo `vidai` gốc TemplateVid** (`san-khau-giay` Canvas 2D + `sach-giay-bat-3d` Three.js 3D); tất cả giữ **`approvalStatus: "pending_review"`** — dừng chờ nghiệm thu từng video.
- **0 `standalone_unreviewed`.**
- **0 `shared_preview`.**
- **104 `missing`:** các mẫu `vidai` chưa có demo độc lập.

### Lệnh CLI (`scripts/demos.py`)

Thay `S` bằng đường dẫn thư mục Skill `templatevid`. CLI hoạt động giống nhau từ repo gốc, bản ZIP giải nén và bản cài `.agents/` / `.claude/`:

| Lệnh | Mục đích |
| --- | --- |
| `python -B -X utf8 "S/scripts/demos.py" check` | Kiểm tra `demos.json` khớp đủ 239 ID với `templates.json`, `styles/`, `references/` (và `catalog.json` nếu có). |
| `python -B -X utf8 "S/scripts/demos.py" list [--status ...] [--approval ...] [--source ...] [--group ...]` | Liệt kê trạng thái thực tế của từng mẫu theo bộ lọc. |
| `python -B -X utf8 "S/scripts/demos.py" status <id>` | Xem chi tiết trạng thái, tệp nguồn, ghi chú kỹ thuật và giấy phép của một ID. |
| `python -B -X utf8 "S/scripts/demos.py" init <id> --out <thu-muc-moi>` | Tạo bản nguồn chỉnh sửa được trong **thư mục con mới** kèm tệp license. Từ chối mẫu `missing` / `shared_preview`, không ghi đè, chặn path traversal (`..`, thoát ngoài workspace, ghi vào Skill hoặc `.git`/`.agents`/`.claude`/`.templatevid`). |
| `python -B -X utf8 "S/scripts/demos.py" inventory [--source all\|explainer-video\|vidai]` | Tổng hợp kiểm kê 133 mẫu `explainer-video` và 106 mẫu `vidai` theo nhóm. |

---

## 2. Quy tắc License & ghi công

1. **133 mẫu catalog `explainer-video`, đủ 12 module runtime `scripts/core/runtime/`, 132 demo gốc `demos/<id>/` (kèm `orbital-relay.glb`) và pilot Titan:** tuân theo **MIT License của `explainer-video` (Copyright 2026 Crazy Mei)**. Giữ nguyên `scripts/core/LICENSE`, `demos/LICENSE`, `LICENSE-explainer-video.txt` và `THIRD_PARTY_NOTICES.md`.
2. **Mã nguồn TemplateVid và demo viết mới cho 106 mẫu còn lại:** tuân theo **MIT License của `TemplateVid` (Copyright 2026 Bihn29)**. Giữ nguyên `LICENSE-TemplateVid.txt`.
3. **Liên kết tham chiếu bên thứ ba (trong 106 mẫu):** chỉ dùng để học ngôn ngữ thị giác/nhịp kể. Tuyệt đối **không sao chép** video, ảnh bìa, nhân vật có bản quyền, nhạc nền hay kịch bản gốc của bên thứ ba; mọi demo phải dựng nội dung mới 100%.
4. **Không nhân đôi & giữ ghi công khi khởi tạo:** `demos.py init` chỉ chép bản nguồn chỉnh sửa sang thư mục làm việc mới của người dùng kèm đầy đủ tệp giấy phép; giữ nguyên các tệp đó khi chia sẻ hoặc phân phối lại.

---

## 3. Checklist đánh giá phong cách nhiều chủ đề & duyệt từng video

### A. Đánh giá phong cách nhiều chủ đề (bắt buộc trước khi nâng cấp mẫu)
- [ ] Đã dựng thử hoặc đối chiếu **tối thiểu 2 chủ đề khác nhau** (ví dụ: sản phẩm công nghệ và giáo dục/câu chuyện đời sống).
- [ ] Ngôn ngữ tạo hình đặc trưng của mẫu được giữ nguyên (chất liệu, ánh sáng, chuyển động máy quay, bố cục), **không** biến thành slide đổi chữ/màu đơn thuần.
- [ ] Không hardcode chữ, logo, số liệu hay tài sản của chủ đề mẫu gốc.
- [ ] Bảng màu tuân thủ 60–30–10 theo `styles/<id>.json` và độ tương phản chữ/nền đọc rõ.

### B. Kiểm tra kỹ thuật ngoại tuyến
- [ ] Chạy `run.py review <project.json> --out <thu-muc-moi>` ngoại tuyến thành công (không tải mạng/asset ngoài).
- [ ] Qua kiểm tra DOM + Canvas + chống kéo méo tỷ lệ khung hình ở đầu, giữa và cuối mỗi cảnh.
- [ ] Kiểm tra dấu tiếng Việt Unicode NFC (`ă, â, đ, ê, ô, ơ, ư, ề, ổ, ử, ẫ, ệ`) không bị cắt đỉnh/đáy, tràn khung hay chồng lấn.
- [ ] Ghi rõ phạm vi đạt thực tế vào `technicalCheckScope` (ví dụ chỉ đạt `9:16` hay cả `9:16` + `16:9`; có giọng thật hay phụ đề ước lượng).

### C. Duyệt từng video (không tự duyệt)
- [ ] Chạy `demos.py init` sang thư mục mới, sau đó chỉ tạo khung xem trước (`scene-N.jpg`) khi đang trong bước kiểm thử pilot.
- [ ] Kiểm tra bằng mắt từng ảnh `scene-N.jpg` và ghi rõ **điểm chưa đạt / giới hạn mở**.
- [ ] Giữ `approvalStatus: "pending_review"` cho đến khi người dùng hoặc bộ nghiệm thu xác nhận duyệt.
- [ ] **Không** tự đánh dấu `approved`, **không** tự xuất hàng loạt, **không** chuyển sang mẫu kế tiếp khi chưa có phản hồi duyệt.

---

## 4. P2.2 Kiểm kê 133 mẫu `explainer-video` & 106 mẫu còn lại + Thứ tự theo nhóm

Không nhập hàng loạt. Mỗi đợt chỉ chọn **1–2 mẫu đại diện/nhóm** để dựng, kiểm thử đa chủ đề và dừng duyệt từng video.

### 4.1. Nhóm `explainer-video` (133 mẫu: 116 `threejs`, 17 `canvas2d`; 86 `9:16`, 47 `16:9` — 133 `standalone_verified`, đều `pending_review`)

| Nhóm | Số mẫu | 3D / 2D | 9:16 / 16:9 | Trạng thái hiện tại | Ghi chú ghép chéo / pilot |
| --- | ---: | ---: | ---: | --- | --- |
| Khoa học và 3D | 33 | 31 / 2 | 22 / 11 | 33 `standalone_verified` | 1 ghép chéo: `pharma-moa-whiteboard` (`pending_review`) |
| Tài chính và bản đồ | 31 | 26 / 5 | 21 / 10 | 31 `standalone_verified` | 1 ghép chéo: `geohistory-map-chronicle` (`pending_review`) |
| AI và công nghệ | 18 | 16 / 2 | 12 / 6 | 18 `standalone_verified` | `pending_review` |
| Phim tài liệu | 14 | 13 / 1 | 8 / 6 | 14 `standalone_verified` | `pending_review` |
| Sản phẩm | 11 | 10 / 1 | 5 / 6 | 11 `standalone_verified` | **Pilot:** `macbook-3d-showcase` (`titan.html`, `pending_review`) |
| Video ngắn | 11 | 8 / 3 | 8 / 3 | 11 `standalone_verified` | 1 ghép chéo: `casually-minimal-doodle` (`pending_review`) |
| Khóa học và sách | 9 | 7 / 2 | 6 / 3 | 9 `standalone_verified` | `pending_review` |
| Thương hiệu | 6 | 5 / 1 | 4 / 2 | 6 `standalone_verified` | `pending_review` |

### 4.2. Nhóm còn lại `vidai` (106 mẫu: 8 `threejs`, 98 `canvas2d`; 103 `9:16`, 3 `16:9`)

| Nhóm | Số mẫu | 3D / 2D | 9:16 / 16:9 | Trạng thái hiện tại | Ghi chú nền tảng đối chiếu (`skills/index.json`) |
| --- | ---: | ---: | ---: | --- | --- |
| Kể Chuyện Như Phim | 13 | 6 / 7 | 12 / 1 | 2 `standalone_verified`, 11 `missing` | `san-khau-giay` (Canvas 2D) & `sach-giay-bat-3d` (Three.js 3D), đều `pending_review` |
| Vẽ Tay Kể Chuyện | 11 | 0 / 11 | 9 / 2 | 11 `missing` | — |
| Bất động sản | 9 | 1 / 8 | 9 / 0 | 9 `missing` | — |
| AI tự sáng tạo | 8 | 1 / 7 | 8 / 0 | 8 `missing` | — |
| Bán Hàng - Affiliate | 8 | 0 / 8 | 8 / 0 | 8 `missing` | — |
| Thời sự | 8 | 0 / 8 | 8 / 0 | 8 `missing` | — |
| Giáo dục | 7 | 0 / 7 | 7 / 0 | 7 `missing` | 2 `sampled`: `math-lesson-light`, `math-lesson-dark` |
| So Sánh | 6 | 0 / 6 | 6 / 0 | 6 `missing` | 6 `sampled`: `comparison-*` |
| Tài chính | 6 | 0 / 6 | 6 / 0 | 6 `missing` | — |
| Địa Lý - Chính Trị | 5 | 0 / 5 | 5 / 0 | 5 `missing` | — |
| Nghệ Thuật Thị Giác | 4 | 0 / 4 | 4 / 0 | 4 `missing` | — |
| Nhân sinh - Cuộc đời | 4 | 0 / 4 | 4 / 0 | 4 `missing` | — |
| Sức khỏe - Làm đẹp | 4 | 0 / 4 | 4 / 0 | 4 `missing` | — |
| Xe cộ | 3 | 0 / 3 | 3 / 0 | 3 `missing` | — |
| An Nhiên - Thanh Tịnh | 2 | 0 / 2 | 2 / 0 | 2 `missing` | — |
| Công nghệ | 2 | 0 / 2 | 2 / 0 | 2 `missing` | — |
| Du lịch | 2 | 0 / 2 | 2 / 0 | 2 `missing` | — |
| Giải trí | 2 | 0 / 2 | 2 / 0 | 2 `missing` | — |
| Thể thao | 2 | 0 / 2 | 2 / 0 | 2 `missing` | — |

### 4.3. Thứ tự công việc đề xuất (theo đợt, không nhập hàng loạt)

- **Đợt 0 (Pilot hiện tại — dừng chờ nghiệm thu):** `Sản phẩm` / `macbook-3d-showcase`.
- **Đợt 1 (Ưu tiên cao — nhóm lõi có nền tảng đối chiếu):** `Kể Chuyện Như Phim` (nâng `san-khau-giay` từ `shared_preview` lên demo độc lập + 1 mẫu 3D), `So Sánh` (6 mẫu đã `sampled`), `Giáo dục` (bắt đầu từ `math-lesson-*`), phần còn lại của `Sản phẩm` (10) và đại diện `AI và công nghệ` (18).
- **Đợt 2 (Đồ họa kể chuyện & nhịp nhanh):** `Video ngắn` (11), `Khóa học và sách` (9), `Thương hiệu` (6), `Phim tài liệu` (14), `Vẽ Tay Kể Chuyện` (11), `Nghệ Thuật Thị Giác` (4), `AI tự sáng tạo` (8).
- **Đợt 3 (Dữ liệu, bản đồ & khoa học chuyên sâu):** `Tài chính và bản đồ` (31), `Khoa học và 3D` (33), `Địa Lý - Chính Trị` (5), `Tài chính` (6), `Bất động sản` (9).
- **Đợt 4 (Bản tin & chuyên đề dọc):** `Thời sự` (8), `Bán Hàng - Affiliate` (8), `Nhân sinh - Cuộc đời` (4), `Sức khỏe - Làm đẹp` (4), `Xe cộ` (3), `An Nhiên - Thanh Tịnh` (2), `Công nghệ` (2), `Du lịch` (2), `Giải trí` (2), `Thể thao` (2).
