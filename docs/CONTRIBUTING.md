# Đóng góp cho TemplateVid

Cảm ơn bạn đã đóng góp cho [Bihn29/TemplateVid](https://github.com/Bihn29/TemplateVid). Vui lòng giữ thay đổi gọn, đúng phạm vi và tuân thủ ranh giới dữ liệu của dự án.

## Nguyên tắc sửa mã

- Sửa bản nguồn của Skill trong `skills/templatevid/`. Không sửa trực tiếp bản cài cục bộ trong `.agents/skills` hoặc `.claude/skills`.
- Mã thư viện trên máy nằm ở `app/library.py`, `app/samples.py`, `app/packs.py` và giao diện trong `app/ui/`. Xem chi tiết tại [ARCHITECTURE.md](ARCHITECTURE.md) và [AGENTS.md](../AGENTS.md).
- Sau khi sửa Skill, chạy lại `python3 skills/templatevid/install.py` (hoặc `Cai-TemplateVid.cmd` trên Windows) nếu cần cập nhật bản cục bộ để thử nghiệm.

## Thêm hoặc cập nhật mẫu

239 mục hiện có (106 mẫu theo chủ đề và 133 phong cách bổ sung) là hồ sơ hướng dẫn phong cách cho AI. Khi thêm hoặc sửa mẫu:

1. Cập nhật danh mục tương ứng (`app/catalog/danh-sach.json` kèm `skills/index.json`, hoặc `skills/templatevid/catalog.json`).
2. Thêm hoặc cập nhật tài liệu tham chiếu trong `skills/templatevid/references/` và danh mục chung `skills/templatevid/templates.json`.
3. Cập nhật và đối chiếu số lượng kiểm tra trong `skills/check.py`.

## Ranh giới dữ liệu và bản quyền

- Không đưa dữ liệu cá nhân, tệp cục bộ hoặc thư mục sinh ra khi chạy lên Git: `work/`, `outputs/`, `.templatevid/`, `.agents/`, `.claude/`, video tham chiếu tự nhập, ảnh bìa riêng, bản thu giọng đọc hoặc khóa bí mật.
- Không đính kèm video hay ảnh bìa của bên thứ ba vào kho mã.
- Giữ nguyên thông báo bản quyền và giấy phép của các thành phần bên thứ ba theo [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md). Không tự ý áp đặt giấy phép mới cho toàn bộ dự án.

## Kiểm tra trước khi gửi Pull Request

Chạy lệnh kiểm tra từ thư mục gốc của dự án (không cần tải thư viện dựng):

```sh
python -B -X utf8 skills/check.py
```

Nếu thay đổi liên quan đến quy trình dựng, kiểm tra thêm môi trường và bản duyệt mẫu:

```sh
python -B skills/templatevid/scripts/run.py check
python -B skills/templatevid/scripts/run.py review skills/templatevid/scripts/examples/titan.json
```

Trong mô tả Pull Request tại `Bihn29/TemplateVid`, nêu rõ mục đích thay đổi, các tệp chính đã sửa và kết quả chạy `skills/check.py`.
