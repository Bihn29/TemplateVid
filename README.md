<p align="center">
  <img src="./docs/readme/hero.svg" width="100%" alt="TemplateVid — Tạo video MP4 từ một câu nhắc trong AI Agent với 239 hồ sơ phong cách">
</p>

<p align="center">
  <a href="https://github.com/Bihn29/TemplateVid/actions/workflows/check.yml"><img src="https://github.com/Bihn29/TemplateVid/actions/workflows/check.yml/badge.svg" alt="CI Status"></a>
  <a href="https://github.com/Bihn29/TemplateVid/releases"><img src="https://img.shields.io/badge/Version-v1.0.1-0f766e?style=flat-square" alt="Version v1.0.1"></a>
  <a href="https://bihn29.github.io/TemplateVid/"><img src="https://img.shields.io/badge/Live_Gallery-239_Styles_%C2%B7_135_Demos-1f4fd6?style=flat-square" alt="Live Gallery 239 Styles · 135 Demos"></a>
  <a href="https://github.com/Bihn29/TemplateVid/releases"><img src="https://img.shields.io/badge/Render-Canvas_%2B_Three.js-d9381e?style=flat-square" alt="Canvas and Three.js"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-16a34a?style=flat-square" alt="MIT License"></a>
</p>

<p align="center">
  <a href="docs/README.en.md">English</a> ·
  <a href="https://bihn29.github.io/TemplateVid/"><b>▶ Thư viện trực tuyến ↗</b></a> ·
  <a href="#showcase">Mẫu nổi bật</a> ·
  <a href="#bắt-đầu-nhanh">Bắt đầu nhanh</a> ·
  <a href="#tích-hợp-với-ai">Tích hợp AI &amp; MCP</a> ·
  <a href="#faq">FAQ</a>
</p>

**TemplateVid** biến một câu nhắc thành video MP4 ngay trong các AI Agent có khả năng đọc Skill và chạy mã (**Codex**, **Claude Code**, **Antigravity**, **Cursor**). Thư viện gồm **239 hồ sơ phong cách** — trong đó **135 mẫu đã có demo độc lập chạy ngay** (133 mẫu kế thừa MIT từ `explainer-video` kèm đủ 12 module runtime + `.glb`, cộng 2 demo gốc TemplateVid `san-khau-giay` & `sach-giay-bat-3d`; kiểm tra kỹ thuật: `135` `standalone_verified`, `0` `standalone_unreviewed`; duyệt thủ công: `0` `approved`, `135` `pending_review`) và **104 mẫu theo chủ đề tiếng Việt** đang phát triển demo — chạy cục bộ bằng Canvas/Three.js + FFmpeg với **$0 chi phí API tạo video**.

<p align="center">
  <a href="https://bihn29.github.io/TemplateVid/"><b>▶ Duyệt trực tuyến 239 phong cách &amp; sao chép lệnh ↗</b></a> &nbsp;·&nbsp;
  <a href="https://github.com/Bihn29/TemplateVid/releases"><b>Tải gói Skill ZIP ↗</b></a>
</p>

---

## Vì sao chọn TemplateVid?

| Cách làm | Độ chính xác chữ tiếng Việt &amp; số liệu | Chi phí mỗi video | Quy trình &amp; quyền riêng tư |
| :--- | :--- | :--- | :--- |
| **AI tạo video trả phí** (Sora / Runway / Kling) | Dễ sai dấu tiếng Việt, méo số liệu và biểu đồ | Cao theo mỗi lượt thử lại | Khó sửa từng câu chữ; phải gửi nội dung lên đám mây |
| **Tự code từ đầu** (Remotion / Manim) | Chữ và biểu đồ sắc nét | $0 | Tốn nhiều giờ dựng bố cục, camera và phụ đề thủ công |
| **TemplateVid (Skill này)** | **1080p Canvas / Three.js chuẩn dấu + kiểm tra bố cục** | **$0 API tạo video** | **239 hồ sơ sẵn có, chế độ `--review` duyệt trước, lưu cục bộ 100%** |

---

<a id="showcase"></a>

## Mẫu nổi bật (tự dựng 100% từ mã nguồn)

Các bản xem trước dưới đây được kết xuất trực tiếp bằng Canvas 2D và Three.js cục bộ từ mã nguồn công khai của dự án (không dùng khung hình bên thứ ba). Bấm vào tên mẫu để mở đặc tả hoặc xem trên thư viện trực tuyến:

<table width="100%">
  <tr>
    <td width="50%" valign="top">
      <a href="https://bihn29.github.io/TemplateVid/?template=san-khau-giay"><img src="./docs/readme/preview-san-khau-giay.webp" width="100%" alt="Sân Khấu Giấy — Hoạt cảnh Canvas 2D"></a><br>
      <a href="skills/templatevid/references/vidai-san-khau-giay.md"><b>Sân Khấu Giấy</b></a> &nbsp;<code>san-khau-giay</code><br>
      <sub>Rèm nhung, ánh đèn sân khấu và lớp giấy cắt nhiều tầng cho truyện kể và ngụ ngôn · Canvas 2D.</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://bihn29.github.io/TemplateVid/?template=macbook-3d-showcase"><img src="./docs/readme/preview-titan-3d.webp" width="100%" alt="Mở Hộp Laptop Titan 3D — Three.js"></a><br>
      <a href="skills/templatevid/references/macbook-3d-showcase.md"><b>Mở Hộp Laptop Titan 3D</b></a> &nbsp;<code>macbook-3d-showcase</code><br>
      <sub>Máy tính 3D mở nắp trên bệ sáng studio với màn hình động và chuyển động camera liền mạch · Three.js 3D.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://bihn29.github.io/TemplateVid/?template=sach-giay-bat-3d"><img src="./docs/readme/preview-sach-giay-bat-3d.webp" width="100%" alt="Sách Giấy Bật 3D — Minh họa bảng màu"></a><br>
      <a href="skills/templatevid/references/vidai-sach-giay-bat-3d.md"><b>Sách Giấy Bật 3D</b></a> &nbsp;<code>sach-giay-bat-3d</code><br>
      <sub>Trang sách mở ra với mô hình giấy bật nổi, nắng vàng ấm và nhịp kể giàu chiều sâu · Minh họa Canvas 2D theo cấu hình mẫu.</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://bihn29.github.io/TemplateVid/?template=bds-do-thi-toi"><img src="./docs/readme/preview-bds-do-thi-toi.webp" width="100%" alt="BĐS đô thị tối — Minh họa bảng màu"></a><br>
      <a href="skills/templatevid/references/vidai-bds-do-thi-toi.md"><b>BĐS Đô Thị Tối</b></a> &nbsp;<code>bds-do-thi-toi</code><br>
      <sub>Phối cảnh kiến trúc ban đêm phát sáng cyan kết hợp thẻ số liệu quy hoạch và tăng trưởng · Minh họa Canvas 2D theo cấu hình mẫu.</sub>
    </td>
  </tr>
</table>

<p align="center">
  <img src="./docs/readme/workflow.svg" width="100%" alt="Quy trình 3 bước của TemplateVid: Cài Skill và chọn mẫu, gửi câu nhắc hoặc duyệt khung mẫu, xuất phim MP4 cục bộ">
</p>

---

## Bắt đầu nhanh

### 1. Cài vào dự án (không sửa cấu hình toàn máy)

- **Từ gói ZIP tổng [`templatevid-full.zip`](https://github.com/Bihn29/TemplateVid/releases) (khuyên dùng cho người mới):**
  Giải nén tạo thư mục `templatevid/` chứa `templatevid/install.py`. Mở terminal tại **thư mục dự án đích** và chạy (thay `<thư-mục-giải-nén>` bằng đường dẫn thật, giữ nguyên dấu ngoặc kép):
  ```sh
  # Windows (Python 3.10+)
  python -B -X utf8 "<thư-mục-giải-nén>/templatevid/install.py" --project .

  # macOS / Linux (Python 3.10+)
  python3 -B -X utf8 "<thư-mục-giải-nén>/templatevid/install.py" --project .
  ```
  *(Trên Windows, nếu giải nén `templatevid/` ngay bên trong thư mục dự án đích, bạn cũng có thể nhấp đúp `templatevid\Cai-TemplateVid.cmd`.)*

- **Từ bản clone kho Git (`skills/templatevid/install.py`):**
  Mở terminal tại **thư mục dự án đích** (hoặc gốc bản clone) và chạy:
  ```sh
  # Windows (Python 3.10+)
  python -B -X utf8 "<thư-mục-clone>/skills/templatevid/install.py" --project .

  # macOS / Linux (Python 3.10+)
  python3 -B -X utf8 "<thư-mục-clone>/skills/templatevid/install.py" --project .
  ```
  *(Trong thư mục gốc bản clone trên Windows, có thể nhấp đúp `Cai-TemplateVid.cmd` để cài trực tiếp vào chính thư mục đó.)*

- **Hoặc nhờ AI Agent cài từ bản clone:**
  ```text
  Hãy cài https://github.com/Bihn29/TemplateVid vào dự án hiện tại bằng
  python -B -X utf8 "<thư-mục-clone>/skills/templatevid/install.py" --project .
  rồi kiểm tra cài đặt đã sẵn sàng để tôi mở phiên mới gọi $templatevid hoặc /templatevid.
  Hỏi tôi trước khi tải thêm môi trường dựng.
  ```

Trình cài chỉ ghi vào `.agents/skills/templatevid` và `.claude/skills/templatevid` của dự án đích (kiểm tra SHA-256, bảo vệ tệp tùy chỉnh, tự sao lưu trong `.templatevid/backups/` và rollback an toàn). Hỗ trợ thêm `--doctor` (chỉ chẩn đoán, không sửa tệp), `--diff` / `--update` (xem khác biệt trước khi cập nhật) và `--uninstall` (chỉ gỡ tệp TemplateVid quản lý, giữ nguyên tệp riêng và Skill khác).

### 2. Gọi trong chat AI hoặc CLI — Chat vs CLI (tại thư mục dự án đích)

Mở lại đúng thư mục dự án trong **Codex** (`$templatevid`), **Claude Code** (`/templatevid`), **Antigravity** hoặc **Cursor** (phiên mới) rồi gửi trong **chat**:

```text
# 1) Gọi trống — hỏi đúng 1 câu, không dựng bừa
$templatevid

# 2) Câu tự nhiên — AI chọn phong cách phù hợp và dựng
$templatevid Làm video 30 giây giải thích cách hoạt động của đồng hồ cát.

# 3) Chỉ tìm mẫu (tối đa 3 gợi ý có ID, trạng thái demo & lệnh sao chép — không dựng)
$templatevid find kể chuyện dân gian Việt Nam bằng sân khấu giấy
# Trả lời tiếp: "chọn mẫu 2" để khóa gợi ý thứ 2

# 4) Khóa đúng ID + duyệt 2 bước (sai ID sẽ từ chối, không tự đoán)
$templatevid --template san-khau-giay --aspect 9:16 --review Kể truyện Quạ và bình nước trong 20 giây.
```

Các lệnh **CLI sao chép chạy ngay** từ thư mục dự án đích (thay `python` bằng `python3` trên macOS/Linux; thêm `--json` cho lệnh `find` nếu cần xuất JSON):

```sh
python -B -X utf8 .agents/skills/templatevid/scripts/run.py find "kể chuyện dân gian Việt Nam bằng sân khấu giấy" --limit 3
python -B -X utf8 .agents/skills/templatevid/scripts/run.py find san-khau-giay --exact
python -B -X utf8 .agents/skills/templatevid/scripts/run.py doctor
python -B -X utf8 .agents/skills/templatevid/scripts/run.py check
python -B -X utf8 .agents/skills/templatevid/scripts/run.py setup
# Tùy chọn ngoại tuyến khi đã có bộ nhớ đệm npm/Chromium cục bộ:
python -B -X utf8 .agents/skills/templatevid/scripts/run.py setup --offline --cache-dir <thư-mục-cache>
```

### 3. ZIP tổng vs Gói ZIP lẻ

Tải tại [GitHub Releases](https://github.com/Bihn29/TemplateVid/releases) (hoặc xuất cục bộ từ `app/library.py`):

| Gói tải về | Bao gồm gì? | Dùng khi nào? |
| :--- | :--- | :--- |
| **ZIP tổng (`templatevid-full.zip`)** | Đủ 239 hồ sơ, 135 demo độc lập + `.glb`, mã dựng (`scripts/`), `install.py`, MCP và đầy đủ giấy phép. | **Khuyên dùng** cho người mới muốn cài Skill và xuất MP4 cục bộ. |
| **Gói ZIP lẻ (từng mẫu)** | **Chỉ hướng dẫn (`instruction-only`)**: `SKILL.md`, tài liệu tham chiếu liên quan, `README.md` và giấy phép; **không** có `scripts/`, `demos/` hay `install.py`. | Chỉ cần đọc/chép hướng dẫn phong cách vào chat hoặc dự án có sẵn công cụ dựng. |

### 4. Môi trường, quyền riêng tư, chi phí & xử lý lỗi nhanh

- **Yêu cầu môi trường:** AI Agent có quyền tạo tệp và chạy lệnh (chat chỉ xử lý văn bản không tự xuất phim). 239 hồ sơ hướng dẫn AI viết cảnh Canvas/Three.js. Máy cần **Python 3.10+**, **Node.js 18+** (kèm `npm`), **FFmpeg** và **FFprobe** trên `PATH` (không cần HyperFrames). Lệnh `setup` cài Three.js + Playwright Core từ `package-lock.json` (`--ignore-scripts`) và Chromium (chỉ khi thiếu Chrome/Edge) vào `.templatevid/` của dự án.
- **Quyền riêng tư & chi phí:** Tìm mẫu, storyboard, kiểm tra bố cục và dựng MP4 chạy **cục bộ 100%**, chi phí API tạo video là **$0** (gói AI Agent hoặc dịch vụ giọng đọc ngoài nếu bạn chọn sẽ tính phí riêng). Kịch bản **không** tự gửi ra ngoài (kể cả Edge TTS tùy chọn). Trong kho TemplateVid, `.gitignore` loại trừ `work/`, `outputs/`, `video-mau/`, `.templatevid/`, `.agents/`, `.claude/` và bộ đóng gói chặn dữ liệu riêng khỏi gói ZIP công khai; **dự án đích cần tự cấu hình `.gitignore` theo nhu cầu của mình**.
- **Xử lý lỗi lần đầu:**
  - *Thiếu `node` / `npm` / `ffmpeg` / `ffprobe`:* cài đủ công cụ trên `PATH`, mở lại terminal rồi chạy lại `run.py check`.
  - *Chưa có thư viện dựng / `setup` lỗi mạng:* chạy `run.py setup` khi có mạng (chỉ 1 lần cho mỗi dự án).
  - *Báo sai ID hoặc xung đột cập nhật:* dùng `find` lấy đúng ID (hệ thống không tự đoán thay); khi cập nhật gặp tệp tự sửa, trình cài dừng an toàn để bảo vệ dữ liệu — chỉ dùng `--force` sau khi đã kiểm tra bản sao lưu trong `.templatevid/backups/`.

---

## Chọn mẫu bằng hình ảnh

- **Trực tuyến (không cần cài):** mở **[https://bihn29.github.io/TemplateVid/](https://bihn29.github.io/TemplateVid/)** để lọc 239 phong cách không dấu theo nhóm hoặc trạng thái demo, **chạy thử trực tiếp 135 demo thật (`16:9` / `9:16`) ngay trong modal chi tiết**, chọn đúng cú pháp cho **Codex / Claude Code / Antigravity / Cursor** và sao chép liên kết mẫu.
- **Trên máy:** mở **`app/Mo-TemplateVid.pyw`** trên Windows hoặc chạy `python3 app/library.py` để duyệt cục bộ, lưu mẫu yêu thích, tải gói Skill ZIP hoặc nhập video tham chiếu riêng (tệp nhập chỉ lưu trên máy, không đưa lên Git).

<details>
<summary><strong>Lệnh CLI mẫu (dựng Titan, tìm mẫu, khởi tạo demo) &amp; giọng đọc</strong></summary>

```sh
python -B -X utf8 skills/templatevid/scripts/run.py setup
python -B -X utf8 skills/templatevid/scripts/run.py check
python -B -X utf8 skills/templatevid/scripts/run.py find "kể chuyện dân gian Việt Nam bằng sân khấu giấy" --limit 3 --json
python -B -X utf8 skills/templatevid/scripts/run.py find san-khau-giay --exact
python -B -X utf8 skills/templatevid/scripts/demos.py list --status standalone_verified --limit 10
python -B -X utf8 skills/templatevid/scripts/demos.py init vox-halftone --out outputs/my-vox
python -B -X utf8 skills/templatevid/scripts/run.py review skills/templatevid/scripts/examples/titan.json
python -B -X utf8 skills/templatevid/scripts/run.py render skills/templatevid/scripts/examples/titan.json
```

- Ví dụ `titan.json` xuất hình và phụ đề (không kèm thu âm) vào `outputs/titan`. Khi chạy lại, truyền `--out <thư mục mới>` để giữ nguyên bản cũ.
- Xem thêm [hướng dẫn dựng chi tiết](skills/templatevid/scripts/RENDER.md).
- Dùng giọng của AI hoặc bản thu WAV/MP3. Nếu muốn, chọn [Edge TTS](skills/templatevid/SKILL.md#giọng-đọc-dùng-trong-video) để lấy mốc từng từ. Dịch vụ này chỉ gửi lời đọc tới Microsoft khi bạn cho phép.

</details>

---

## Tích hợp với AI

| Nền tảng | Cách tích hợp | Trạng thái kiểm chứng thực tế |
| :--- | :--- | :--- |
| **Antigravity** | Cài Skill theo dự án vào `.agents/skills/templatevid` bằng `install.py --project .` (tự nạp ngay trong phiên); nếu máy có `agy` CLI, có thể dùng thêm `agy plugin validate .` và `agy plugin install .`. | **Đã thử thực tế** (Windows 10/11, Antigravity `2.43.1`: nạp Skill, chat `find`/chọn mẫu, CLI, xuất MP4, MCP stdio). |
| **Claude Code** | Marketplace: `/plugin marketplace add Bihn29/TemplateVid` rồi `/plugin install templatevid@bihn29-templatevid`; hoặc `claude --plugin-dir .` (cần đăng nhập để dùng chat). | **Đã xác thực** bằng `claude plugin validate .` (Claude Code `2.1.358`, `rc=0`); phiên chat `/templatevid` chưa thử do máy chưa đăng nhập. |
| **Codex / Skills CLI** | Cài một dòng: `npx skills add Bihn29/TemplateVid` hoặc `python -B -X utf8 skills/templatevid/install.py --project .` vào `.agents/skills/templatevid`. | **Đã thử cài thực tế** bằng `npx skills add` & `install.py`; phiên chat `$templatevid` trong Codex CLI cần xác nhận thêm trên từng máy. |
| **Cursor** | Kho có sẵn manifest tại `.cursor-plugin/plugin.json`, hoặc yêu cầu đọc trực tiếp `skills/templatevid/SKILL.md`. | **Mới xác thực schema** (chưa thử trực tiếp trong ứng dụng Cursor). |
| **MCP & Studio App** | Mặc định chạy qua launcher đa nền tảng `node <abs-path>/skills/templatevid/scripts/mcp_launcher.cjs` (cần **Node.js 18+**, tự dò **Python 3.10+** qua `python3` / `python` / `py -3`, hỗ trợ `TEMPLATEVID_PYTHON` hoặc `--python "<đường dẫn>"` có dấu cách/Unicode). Nếu không dùng Node, vẫn giữ lệnh Python trực tiếp: `python3 -B -X utf8 <abs-path>/skills/templatevid/scripts/mcp_server.py` (hoặc `python` trên Windows). Cung cấp **4 công cụ chỉ đọc** (`search_templates`, `get_template`, `list_demos`, `open_templatevid_studio`) kèm giao diện **TemplateVid Studio** (`ui://templatevid/studio.html`) cho Antigravity. | **Đã kiểm stdio thực tế** trên Windows & Ubuntu CI (`4` công cụ + tài nguyên Studio); macOS chưa chạy kiểm chứng trực tiếp. |

---

<a id="faq"></a>

## Câu hỏi thường gặp (FAQ)

<details>
<summary><b>TemplateVid có thực sự miễn phí và không cần API tạo video?</b></summary>

Có. Mã nguồn phát hành theo giấy phép MIT. Hình ảnh và chuyển động được kết xuất cục bộ bằng Canvas/Three.js, trình duyệt headless và FFmpeg nên tốn **$0 chi phí API tạo ảnh/video**. (Bạn vẫn tự trả phí gói AI Agent hoặc dịch vụ giọng đọc ngoài nếu có dùng.)

</details>

<details>
<summary><b>Có giữ đúng dấu tiếng Việt và căn cảnh theo giọng đọc không?</b></summary>

Có. Bộ dựng sử dụng phông hệ thống Unicode NFC để vẽ tiêu đề/phụ đề sắc nét, bộ tìm kiếm hỗ trợ cả tiếng Việt có dấu và không dấu (gồm `đ/Đ`), còn `scripts/audio.py` tự căn mốc cảnh theo tệp `WAV`/`MP3` thực tế kèm **17 hiệu ứng âm thanh thủ tục**, **6 nền nhạc thủ tục tùy chọn** (mặc định tắt), **sidechain ducking thật** (`-9 dB`) dưới giọng đọc và chuẩn hóa âm lượng LUFS hai lượt (`loudnorm`).

</details>

<details>
<summary><b>Có thể dùng video xuất ra cho mục đích thương mại không?</b></summary>

Phần mã bạn tự dựng thuộc giấy phép MIT. Tuy nhiên, nếu dùng kịch bản, hình ảnh, nhạc hoặc giọng đọc của bên thứ ba, bạn cần tuân thủ điều khoản của từng nguồn tương ứng (xem [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).

</details>

<details>
<summary><b>Có cần GPU rời hoặc biết lập trình Three.js không?</b></summary>

Không bắt buộc. Bạn chỉ cần chọn mã mẫu và nêu nội dung; AI Agent sẽ viết cảnh, chạy kiểm tra bố cục/khung hình duyệt trước và xuất MP4 trên laptop thông thường.

</details>

<details>
<summary><b>Dữ liệu cá nhân và video tham chiếu của tôi có bị đưa lên Git hoặc gói ZIP?</b></summary>

Không. Trong kho TemplateVid, `work/`, `outputs/`, `video-mau/`, `ui/`, `.templatevid/`, `.agents/`, `.claude/` đều nằm trong `.gitignore` của kho, còn bộ đóng gói `app/packs.py` và `skills/build_site.py` kiểm duyệt allowlist và chặn dữ liệu cục bộ, khóa bí mật và âm thanh/video cá nhân nhúng dạng data URI. Khi cài sang dự án đích khác, bạn cần tự thêm các thư mục này vào `.gitignore` của dự án đó nếu muốn loại trừ khỏi Git.

</details>

---

## Tài liệu & Kiểm tra dự án

<details>
<summary><strong>Dựng thư viện web tĩnh &amp; kiểm tra kho mã nguồn</strong></summary>

- **Thư viện web cục bộ:** chạy `python -B -X utf8 skills/build_site.py` rồi `python -m http.server 8000 --bind 127.0.0.1 --directory dist`, sau đó mở `http://127.0.0.1:8000` (di chuyển bản `dist` cũ trước khi dựng lại).
- **GitHub Pages:** tự động xuất bản qua `.github/workflows/pages.yml` khi cập nhật `docs/` hoặc `skills/templatevid/` trên nhánh `main`.
- **Kiểm tra đầy đủ:** chạy `npm run check` (hoặc `python -B -X utf8 skills/check.py`) và `npm test` (chạy kiểm tra danh mục, test JS và toàn bộ test Python).

</details>

- **Kiến trúc & cấu trúc mã:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **Hướng dẫn cho tác nhân lập trình:** [AGENTS.md](AGENTS.md)
- **Đóng góp & thay đổi:** [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) · [docs/CHANGELOG.md](docs/CHANGELOG.md)
- **Bảo mật & giấy phép:** [SECURITY.md](SECURITY.md) · [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) · [LICENSE](LICENSE)
