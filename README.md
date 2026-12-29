<p align="center">
  <img src="./docs/readme/hero.svg" width="100%" alt="TemplateVid — Tạo video MP4 từ một câu nhắc trong AI Agent với 239 hồ sơ phong cách">
</p>

<p align="center">
  <a href="docs/README.en.md">English</a> ·
  <a href="#bắt-đầu-nhanh">Bắt đầu nhanh</a> ·
  <a href="#chọn-mẫu-bằng-hình-ảnh">Thư viện mẫu</a> ·
  <a href="#tích-hợp-với-ai">Tích hợp AI &amp; MCP</a> ·
  <a href="docs/CONTRIBUTING.md">Đóng góp</a> ·
  <a href="docs/CHANGELOG.md">Thay đổi</a> ·
  <a href="LICENSE">MIT License</a>
</p>

**TemplateVid** biến một câu nhắc thành video MP4 ngay trong các AI Agent có khả năng đọc Skill và chạy mã (**Codex**, **Claude Code**, **Antigravity**, **Cursor**). Thư viện gồm **239 hồ sơ phong cách** — **106 mẫu theo chủ đề** và **133 phong cách bổ sung** (bao gồm ba biến thể) — chạy cục bộ bằng Canvas/Three.js + FFmpeg mà không cần API AI trả phí.

<p align="center">
  <img src="./docs/readme/workflow.svg" width="100%" alt="Quy trình 3 bước của TemplateVid: Cài Skill và chọn mẫu, gửi câu nhắc hoặc duyệt khung mẫu, xuất phim MP4 cục bộ">
</p>

---

## Bắt đầu nhanh

### Cách 1: Cài trực tiếp bằng trợ lý lập trình

Gửi câu sau cho AI có thể dùng Git và chạy Python trong thư mục làm việc của bạn:

```text
Hãy cài https://github.com/Bihn29/TemplateVid vào dự án hiện tại.
Dùng bản đã tải nếu có, đọc skills/templatevid/SKILL.md, chạy
python -B skills/templatevid/install.py --project <đường dẫn tuyệt đối đến dự án của tôi>
rồi kiểm tra bằng lệnh find "sân khấu giấy". Hỏi tôi trước khi tải thêm môi trường dựng.
```

### Cách 2: Cài thủ công vào dự án

1. Clone kho Git hoặc giải nén gói mã nguồn, sau đó mở thư mục gốc chứa README này:
   - **Windows** (Python 3.10+): nhấp đúp **`Cai-TemplateVid.cmd`**.
   - **macOS / Linux**: chạy `python3 skills/templatevid/install.py`.

   Trình cài chỉ tạo bản cục bộ trong `.agents/skills` và `.claude/skills` của dự án, không thay đổi cấu hình tài khoản người dùng.

2. Mở lại đúng thư mục dự án trong **Codex**, **Claude Code** hoặc **Antigravity**, tạo phiên mới rồi gửi yêu cầu:

```text
$templatevid Làm video 30 giây giải thích cách hoạt động của đồng hồ cát.
```

```text
$templatevid --template san-khau-giay --review Kể truyện Quạ và bình nước trong 20 giây.
```

> [!TIP]
> - **Claude Code:** thay `$templatevid` bằng `/templatevid`.
> - **Antigravity:** yêu cầu *"Dùng Skill templatevid"* kèm nội dung cần làm.
> - **Tự chọn & duyệt trước:** bỏ qua `--template` để AI tự chọn phong cách phù hợp; thêm `--review` để dừng lại duyệt kịch bản và khung mẫu trước khi xuất phim hoàn chỉnh.

---

## Chọn mẫu bằng hình ảnh

Mở **`app/Mo-TemplateVid.pyw`** trên Windows hoặc chạy `python3 app/library.py` để duyệt trực quan 239 hồ sơ trên máy:

- **Sao chép lệnh:** chọn mẫu, nhập chủ đề, chọn nền tảng AI rồi sao chép câu lệnh sẵn sàng gửi.
- **Toàn bộ Skill:** sao chép chỉ dẫn của từng mẫu riêng để dán vào AI chưa cài Skill.
- **Tải Skill tổng:** tải gói gồm đầy đủ công cụ dựng và trình cài (giải nén thư mục `templatevid` ngay trong dự án rồi chạy `Cai-TemplateVid.cmd`).
- **Video tham chiếu riêng:** bạn có thể nhập video của mình vào thư viện; các tệp này lưu cục bộ và không đưa lên Git (khi chưa nhập video, thẻ mẫu hiển thị bảng màu minh họa).

---

## Yêu cầu để xuất MP4

- **AI Agent:** cần tác nhân có quyền tạo tệp và chạy mã (chat chỉ xử lý văn bản không tự xuất phim). Không yêu cầu API AI trả phí; 239 hồ sơ hướng dẫn AI viết cảnh bằng Canvas hoặc Three.js (ví dụ laptop có sẵn mã 3D, các chủ đề khác AI sẽ tự tạo hình và chuyển động).
- **Công cụ trên máy:** **Python 3.10+**, **Node.js 18+** (kèm `npm`), **FFmpeg** và **FFprobe** trên `PATH`. Không cần cài HyperFrames.
- **Lần đầu chạy:** lệnh `setup` tự chuẩn bị Three.js, Playwright Core và Chromium (nếu máy thiếu Chrome/Edge) vào `.templatevid/` để dùng lại cho các lần sau.

<details>
<summary><strong>Lệnh dựng mẫu (Titan) &amp; hướng dẫn giọng đọc</strong></summary>

```sh
python -B skills/templatevid/scripts/run.py setup
python -B skills/templatevid/scripts/run.py check
python -B skills/templatevid/scripts/run.py find "san khau giay"
python -B skills/templatevid/scripts/run.py review skills/templatevid/scripts/examples/titan.json
python -B skills/templatevid/scripts/run.py render skills/templatevid/scripts/examples/titan.json
```

- Ví dụ `titan.json` xuất hình và phụ đề (không kèm thu âm) vào `outputs/titan`. Khi chạy lại, truyền `--out <thư mục mới>` để giữ nguyên bản cũ.
- Xem thêm [hướng dẫn dựng chi tiết](skills/templatevid/scripts/RENDER.md) và [hướng dẫn đổi giọng đọc](app/ui/Doi-giong-doc.html).
- Nếu dùng **VieNeu** hoặc bản thu có sẵn, tạo file `WAV`/`MP3` riêng rồi đính kèm để AI căn nhịp cảnh theo giọng đọc.

</details>

---

## Tích hợp với AI

| Nền tảng | Cách tích hợp |
| :--- | :--- |
| **Antigravity** | Chạy `agy plugin validate .` từ bản clone sạch; cài dạng plugin bằng `agy plugin install .`. |
| **Claude Code** | Chạy `claude --plugin-dir .` trong bản clone sạch (nếu đã cài Skill cục bộ thì chỉ cần một cách). |
| **Cursor** | Kho có sẵn manifest tại `.cursor-plugin/plugin.json`, hoặc yêu cầu đọc trực tiếp `skills/templatevid/SKILL.md`. |
| **MCP (chỉ đọc)** | Cấu hình stdio với lệnh `python` (hoặc `python3`), tham số `-B`, `-X`, `utf8` và đường dẫn tuyệt đối tới `skills/templatevid/scripts/mcp_server.py`. Cung cấp hai công cụ chỉ đọc `search_templates` và `get_template`. |

---

## Thư viện web & Tài liệu dự án

<details>
<summary><strong>Dựng thư viện web cục bộ / GitHub Pages &amp; kiểm tra kho mã nguồn</strong></summary>

- **Thư viện web cục bộ:** chạy `python -B skills/build_site.py` rồi `python -m http.server 8000 --bind 127.0.0.1 --directory dist`, sau đó mở `http://127.0.0.1:8000` (di chuyển bản `dist` cũ trước khi dựng lại).
- **Xuất bản GitHub Pages:** bật GitHub Actions trong **Settings → Pages** và chạy workflow **Publish gallery** trên nhánh `main` (gồm 239 hồ sơ và một demo HTML công khai; phần dựng MP4 chạy trên máy).
- **Kiểm tra không cần tải thư viện dựng:** chạy `python -B skills/check.py`. Sau khi chỉnh sửa `skills/templatevid/`, chạy lại trình cài để cập nhật bản cục bộ. Cấu hình và bản sao lưu nằm trong `.templatevid`.

</details>

- **Kiến trúc & cấu trúc mã:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **Hướng dẫn cho tác nhân lập trình:** [AGENTS.md](AGENTS.md)
- **Đóng góp & lịch sử thay đổi:** [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) · [docs/CHANGELOG.md](docs/CHANGELOG.md)
- **Nguồn & giấy phép thành phần:** [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) · [LICENSE](LICENSE)

> Video tham chiếu người dùng nhập chỉ lưu cục bộ trên máy. Khi chia sẻ dự án, chỉ dùng các tệp do Git quản lý.
