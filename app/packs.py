"""Portable skill packs. Only package curated local documents, never media."""
from pathlib import Path
import json, zipfile, io, re

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'skills' / 'templatevid'
MASTER = 'templatevid'

_GENERIC_USERNAMES = frozenset({
    'runner', 'runneradmin', 'root', 'admin', 'administrator', 'user',
    'ubuntu', 'debian', 'alpine', 'vscode', 'codespace', 'github',
    'actions', 'build', 'builder', 'ci', 'default', 'guest', 'test',
    'app', 'dev', 'owner', 'home', 'studio', 'video', 'player', 'stage',
})

_FORBIDDEN_ZIP_SEGMENTS = frozenset({
    'node_modules',
    '__pycache__',
    '.templatevid',
    'backups',
    'cache',
    'work',
    'outputs',
    'video-mau',
    '.git',
    '.venv',
    'venv',
    '.agents',
    '.claude',
    '.DS_Store',
    'Thumbs.db',
})
_FORBIDDEN_CREDENTIAL_NAMES = frozenset({'id_rsa', 'id_ed25519', '.npmrc', '.pypirc'})
_FORBIDDEN_ZIP_SUFFIXES = frozenset({
    '.pyc', '.pyo', '.mp4', '.mov', '.mkv', '.avi', '.webm',
    '.wav', '.mp3', '.flac', '.ogg', '.m4a', '.aac',
    '.pem', '.key', '.p12', '.pfx', '.onnx', '.bin', '.pt', '.pth', '.ckpt',
})
_MASTER_ROOT_ALLOWLIST = frozenset({
    'SKILL.md',
    'index.md',
    'templates.json',
    'demos.json',
    'install.py',
    'Cai-TemplateVid.cmd',
    'LICENSE-TemplateVid.txt',
    'LICENSE-explainer-video.txt',
    'THIRD_PARTY_NOTICES.md',
})
_MASTER_OPTIONAL_ALLOWLIST = frozenset({
    'examples/quạ-và-bình-nước.html',
})
_MASTER_GUIDES_ALLOWLIST = frozenset({
    'guides/dao-dien.md',
    'guides/hook-tieng-viet.md',
    'guides/demo-doc-lap-va-kiem-ke.md',
})
_SCRIPT_ALLOWED_SUFFIXES = frozenset({'.js', '.cjs', '.json', '.md', '.py', '.html'})
_DEMO_ALLOWED_SUFFIXES = frozenset({'.html', '.json', '.glb'})
_MAX_GLB_BYTES = 5 * 1024 * 1024
_TEXT_SECURITY_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ('embedded-media-data-uri', re.compile(r'data\s*:\s*(?:audio|video)/', re.I)),
    ('windows-user-path', re.compile(r'[A-Za-z]:[\\/]+Users[\\/]+', re.I)),
    ('local-project-path', re.compile(r'[A-Za-z]:[\\/]+tai_lieu(?:[\\/]|$)', re.I)),
    ('unix-user-home-path', re.compile(r'/(?:Users|home)/[A-Za-z0-9._-]+/')),
    ('private-key-block', re.compile(r'-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----')),
    (
        'credential-token',
        re.compile(
            r'\b(?:sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35})\b'
        ),
    ),
)


def read(p: Path) -> str:
    return p.read_text('utf-8-sig')


def public_demo_path() -> Path:
    return PACK / 'demo.html'


def demo_path(*, allow_local: bool = True) -> Path:
    if allow_local:
        local = ROOT / 'work' / 'review' / 'demo.html'
        if local.is_file():
            return local
    return public_demo_path()


def index():
    return json.loads(read(PACK / 'catalog.json'))


def content(row):
    if not re.fullmatch('[a-z0-9-]+', row['slug']):
        raise ValueError(row['slug'])
    return _read_public_source(PACK / 'references' / (row['slug'] + '.md'))


def _has_forbidden_rel_part(rel: Path) -> bool:
    return any(
        part in _FORBIDDEN_ZIP_SEGMENTS
        or part == '.env'
        or part.startswith('.env.')
        or part in _FORBIDDEN_CREDENTIAL_NAMES
        for part in rel.parts
    )


def _validate_public_path(path: Path) -> Path:
    root = ROOT.resolve(strict=True)
    if path.is_symlink():
        raise ValueError(f'Invalid public source path: {path.name}')
    try:
        rel_unres = path.relative_to(ROOT)
    except ValueError:
        rel_unres = None
    if rel_unres is not None:
        walk = ROOT
        for part in rel_unres.parts:
            walk = walk / part
            if walk.is_symlink():
                raise ValueError(f'Invalid public source path: {path.name}')
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(root):
        raise ValueError(f'Invalid public source path: {path.name}')
    rel_parts = resolved.relative_to(root).parts
    if rel_parts and rel_parts[0] in {'work', 'outputs', 'video-mau', '.templatevid', '.agents', '.claude', '.git'}:
        raise ValueError(f'Refusing to package non-public path: {rel_parts[0]}')
    return resolved


def _read_public_source(path: Path) -> str:
    return read(_validate_public_path(path))


def _read_public_bytes(path: Path) -> bytes:
    resolved = _validate_public_path(path)
    data = resolved.read_bytes()
    if resolved.suffix.lower() == '.glb':
        if len(data) >= _MAX_GLB_BYTES or not data.startswith(b'glTF'):
            raise ValueError(f'Invalid GLB asset: {path.name}')
    return data


def _iter_pack_files(subdir: Path, *, recursive: bool = True, pattern: str = '*'):
    root = ROOT.resolve(strict=True)
    if subdir.is_symlink() or not subdir.resolve(strict=True).is_relative_to(root):
        raise ValueError(f'Invalid public source directory: {subdir.name}')
    entries = subdir.rglob(pattern) if recursive else subdir.glob(pattern)
    for p in sorted(entries):
        rel = p.relative_to(PACK)
        if _has_forbidden_rel_part(rel):
            continue
        resolved = p.resolve(strict=False)
        if p.is_symlink():
            if not resolved.is_relative_to(root):
                raise ValueError(f'Symlink escapes repository root: {rel.as_posix()}')
            continue
        if not resolved.is_relative_to(root):
            raise ValueError(f'Path escapes repository root: {rel.as_posix()}')
        if p.is_file():
            yield p, rel


def _read_synced_notice(pack_rel: str, root_rel: str) -> str:
    pack_text = _read_public_source(PACK / pack_rel)
    root_path = ROOT / root_rel
    if root_path.is_file():
        root_text = _read_public_source(root_path)
        if pack_text.replace('\r\n', '\n') != root_text.replace('\r\n', '\n'):
            raise ValueError(
                f'Notice drift detected between {root_rel} and skills/templatevid/{pack_rel}'
            )
    return pack_text


def _build_single_zip_readme(name: str, key: str, full: bool) -> str:
    scope = 'mở rộng kèm tệp tham chiếu biến thể' if full else 'gọn một phong cách'
    return (
        f'# {name} — Gói ZIP lẻ chỉ hướng dẫn (Instruction-Only)\n\n'
        f'Gói ZIP lẻ này (`{key}`, bản {scope}) **chỉ chứa tài liệu hướng dẫn phong cách** '
        '(`SKILL.md`, tệp tham chiếu nếu có và các tệp giấy phép/thông báo bắt buộc). '
        'Đây là gói **instruction-only**: **không** bao gồm bộ mã dựng cục bộ (`scripts/`), '
        'demo độc lập (`demos/`), mô hình 3D hay trình cài đặt (`install.py`).\n\n'
        'Để cài Skill tự chứa đầy đủ 239 phong cách, khởi tạo demo độc lập (`demos.py init`) '
        'hoặc xuất video MP4 cục bộ, hãy dùng gói Skill tổng `templatevid-full.zip` hoặc cài từ '
        'thư mục tự chứa `skills/templatevid/` của TemplateVid.\n\n'
        '## Giấy phép & thông báo đi kèm\n\n'
        '- `LICENSE-TemplateVid.txt`: giấy phép MIT của TemplateVid (`Copyright (c) 2026 Bihn29`).\n'
        '- `THIRD_PARTY_NOTICES.md`: phân biệt rõ giấy phép mã nguồn, tài sản số, phông chữ và dữ liệu/liên kết tham chiếu.\n'
        '- `LICENSE-explainer-video.txt` (khi áp dụng): giấy phép MIT gốc của `explainer-video` (`Copyright (c) 2026 Crazy Mei`).\n'
    )


def archive(key, profiles, full=False, *, include_local_demo=False):
    rows = index()
    by_id = {r['slug']: r for r in rows}
    demo_read = read if include_local_demo else _read_public_source
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        def add(path, data):
            z.writestr(name + '/' + path, data)

        if key == MASTER:
            name = MASTER
            add('SKILL.md', _read_public_source(PACK / 'SKILL.md'))
            add('LICENSE-TemplateVid.txt', _read_synced_notice('LICENSE-TemplateVid.txt', 'LICENSE'))
            add('THIRD_PARTY_NOTICES.md', _read_synced_notice('THIRD_PARTY_NOTICES.md', 'THIRD_PARTY_NOTICES.md'))
            add('index.md', _read_public_source(PACK / 'index.md'))
            for f in ('templates.json', 'demos.json', 'install.py', 'Cai-TemplateVid.cmd'):
                add(f, _read_public_source(PACK / f))
            for f, rel_script in _iter_pack_files(PACK / 'scripts', recursive=True):
                if f.name == 'LICENSE' or f.suffix in _SCRIPT_ALLOWED_SUFFIXES:
                    add(rel_script.as_posix(), _read_public_source(f))
            for style, rel_style in _iter_pack_files(PACK / 'styles', recursive=False, pattern='*.json'):
                add(rel_style.as_posix(), _read_public_source(style))
            if (PACK / 'guides').is_dir():
                for guide, rel_guide in _iter_pack_files(PACK / 'guides', recursive=False, pattern='*.md'):
                    add(rel_guide.as_posix(), _read_public_source(guide))
            if (PACK / 'demos').is_dir():
                for demo_file, rel_demo in _iter_pack_files(PACK / 'demos', recursive=True):
                    if demo_file.name == 'LICENSE' or demo_file.suffix.lower() in _DEMO_ALLOWED_SUFFIXES:
                        rel_posix = rel_demo.as_posix()
                        if demo_file.suffix.lower() == '.glb':
                            add(rel_posix, _read_public_bytes(demo_file))
                        else:
                            add(rel_posix, _read_public_source(demo_file))
            for k, s in profiles.items():
                add('references/' + s['name'] + '.md', s['markdown'])
            for row in rows:
                add('references/' + row['slug'] + '.md', content(row))
        elif key in profiles:
            name = profiles[key]['name']
            add('SKILL.md', profiles[key]['markdown'])
            add('README.md', _build_single_zip_readme(name, key, full))
            add('LICENSE-TemplateVid.txt', _read_synced_notice('LICENSE-TemplateVid.txt', 'LICENSE'))
            add('THIRD_PARTY_NOTICES.md', _read_synced_notice('THIRD_PARTY_NOTICES.md', 'THIRD_PARTY_NOTICES.md'))
            if full:
                for row in rows:
                    if row['match'] == key:
                        add('references/' + row['slug'] + '.md', content(row))
        elif key in by_id:
            name = 'tv-' + key
            add('SKILL.md', content(by_id[key]))
            add('README.md', _build_single_zip_readme(name, key, full))
            add('LICENSE-TemplateVid.txt', _read_synced_notice('LICENSE-TemplateVid.txt', 'LICENSE'))
            add('THIRD_PARTY_NOTICES.md', _read_synced_notice('THIRD_PARTY_NOTICES.md', 'THIRD_PARTY_NOTICES.md'))
        else:
            return None
        if full and key in (MASTER, 'Y9O-YpKYCRE'):
            chosen_demo = demo_path(allow_local=include_local_demo)
            add('examples/quạ-và-bình-nước.html', demo_read(chosen_demo))
        if full or key not in profiles:
            add('LICENSE-explainer-video.txt', _read_public_source(PACK / 'LICENSE'))
    return name, buf.getvalue()


def validate_public_zip(data: bytes, *, expect_master: bool = True) -> dict[str, int]:
    """Inspect all entries and contents of a ZIP archive in memory before extraction.

    Never includes matched secret values in error messages.
    """
    home_user = Path.home().name.strip()
    user_path_pat = (
        re.compile(rf'(?:[\\/]|~){re.escape(home_user)}(?:[\\/]|$)', re.I)
        if len(home_user) >= 3
        else None
    )
    user_word_pat = (
        re.compile(rf'(?<![A-Za-z0-9]){re.escape(home_user)}(?![A-Za-z0-9])', re.I)
        if len(home_user) >= 4 and home_user.lower() not in _GENERIC_USERNAMES
        else None
    )

    with zipfile.ZipFile(io.BytesIO(data)) as z:
        bad_crc = z.testzip()
        if bad_crc is not None:
            raise ValueError(f'Corrupted ZIP entry: {bad_crc}')
        names = z.namelist()
        if not names:
            raise ValueError('ZIP archive is empty')
        if len(set(names)) != len(names):
            raise ValueError('Duplicate entry names in ZIP archive')

        for entry in names:
            if not entry or '\\' in entry or ':' in entry or '\x00' in entry or entry.startswith('/'):
                raise ValueError(f'Unsafe ZIP entry path: {entry}')
            parts = [p for p in entry.split('/') if p]
            if not parts or any(p in ('.', '..') for p in parts):
                raise ValueError(f'Path traversal in ZIP entry: {entry}')
            for part in parts:
                if part in _FORBIDDEN_ZIP_SEGMENTS or part == '.env' or part.startswith('.env.'):
                    raise ValueError(f'Forbidden path segment ({part}) in ZIP entry: {entry}')
                if part in _FORBIDDEN_CREDENTIAL_NAMES:
                    raise ValueError(f'Forbidden credential file in ZIP entry: {entry}')
            suffix = Path(parts[-1]).suffix.lower()
            is_demo_glb = (
                expect_master
                and entry.startswith(MASTER + '/demos/')
                and suffix == '.glb'
            )
            if suffix in _FORBIDDEN_ZIP_SUFFIXES and not is_demo_glb:
                raise ValueError(f'Forbidden file extension ({suffix}) in ZIP entry: {entry}')

            if entry.endswith('/'):
                continue

            raw = z.read(entry)
            if is_demo_glb:
                if len(raw) >= _MAX_GLB_BYTES or not raw.startswith(b'glTF'):
                    raise ValueError(f'Invalid GLB asset in public ZIP: {entry}')
                continue

            try:
                text = raw.decode('utf-8')
            except UnicodeDecodeError as exc:
                raise ValueError(f'Non-UTF8 or binary file in public ZIP: {entry}') from exc

            for rule_name, pattern in _TEXT_SECURITY_RULES:
                if pattern.search(text):
                    raise ValueError(f'Forbidden content ({rule_name}) in ZIP entry: {entry}')
            if (user_path_pat is not None and user_path_pat.search(text)) or (
                user_word_pat is not None and user_word_pat.search(text)
            ):
                raise ValueError(f'Forbidden machine username reference in ZIP entry: {entry}')

            if suffix == '.json':
                try:
                    json.loads(text.lstrip('\ufeff'))
                except json.JSONDecodeError as exc:
                    raise ValueError(f'Invalid JSON in ZIP entry: {entry}') from exc

        if expect_master:
            prefix = MASTER + '/'
            for req in (
                'SKILL.md',
                'index.md',
                'templates.json',
                'demos.json',
                'install.py',
                'Cai-TemplateVid.cmd',
                'LICENSE-TemplateVid.txt',
                'THIRD_PARTY_NOTICES.md',
                'LICENSE-explainer-video.txt',
                'scripts/run.py',
                'scripts/render.cjs',
                'scripts/audio.py',
                'scripts/subtitles.py',
                'scripts/storyboard.py',
                'scripts/thumbnail.py',
                'scripts/demos.py',
                'scripts/template_search.py',
                'scripts/layout.cjs',
                'scripts/qa.py',
                'scripts/mcp_launcher.cjs',
                'scripts/mcp_server.py',
                'scripts/studio_app.html',
                'scripts/RENDER.md',
                'scripts/package.json',
                'scripts/package-lock.json',
                'scripts/examples/titan.html',
                'scripts/examples/titan.json',
                'scripts/core/LICENSE',
                'scripts/core/runtime/reflow.js',
                'demos/LICENSE',
                'guides/dao-dien.md',
                'guides/hook-tieng-viet.md',
                'guides/demo-doc-lap-va-kiem-ke.md',
            ):
                if prefix + req not in names:
                    raise ValueError(f'Missing required master ZIP file: {prefix + req}')

            meta = json.loads(z.read(prefix + 'templates.json').decode('utf-8-sig'))
            if len(meta) != 239 or len({r['id'] for r in meta}) != 239:
                raise ValueError('Master ZIP templates.json must contain 239 unique IDs')

            demos_doc = json.loads(z.read(prefix + 'demos.json').decode('utf-8-sig'))
            demo_entries = demos_doc.get('entries') if isinstance(demos_doc, dict) else None
            if not isinstance(demo_entries, list) or len(demo_entries) != 239:
                raise ValueError('Master ZIP demos.json must contain 239 entries')
            tpl_ids = {r['id'] for r in meta}
            demo_ids = [e.get('id') for e in demo_entries if isinstance(e, dict)]
            if len(demo_ids) != 239 or set(demo_ids) != tpl_ids:
                raise ValueError('Master ZIP demos.json IDs must match templates.json 1-to-1')
            summary = demos_doc.get('summary') if isinstance(demos_doc, dict) else None
            if not isinstance(summary, dict) or summary.get('total') != 239:
                raise ValueError('Master ZIP demos.json summary.total must equal 239')
            seen_html: set[str] = set()
            seen_proj: set[str] = set()
            for e in demo_entries:
                if e.get('status') in ('standalone_verified', 'standalone_unreviewed'):
                    html_rel = e.get('html')
                    proj_rel = e.get('project')
                    if not isinstance(html_rel, str) or prefix + html_rel not in names:
                        raise ValueError(f"Master ZIP missing standalone HTML for {e.get('id')}")
                    if not isinstance(proj_rel, str) or prefix + proj_rel not in names:
                        raise ValueError(f"Master ZIP missing standalone project for {e.get('id')}")
                    if html_rel in seen_html or proj_rel in seen_proj:
                        raise ValueError(f"Duplicate standalone demo source in Master ZIP: {e.get('id')}")
                    seen_html.add(html_rel)
                    seen_proj.add(proj_rel)
                    for asset_rel in (e.get('assets') or []):
                        if not isinstance(asset_rel, str) or prefix + asset_rel not in names:
                            raise ValueError(f"Master ZIP missing standalone asset {asset_rel!r} for {e.get('id')}")

            expected_refs = {f"references/{r['file']}" for r in meta}
            expected_styles = {f"styles/{r['id']}.json" for r in meta}
            if len(expected_refs) != 239 or len(expected_styles) != 239:
                raise ValueError('Master ZIP expected 239 distinct references and styles')

            for entry in names:
                if not entry.startswith(prefix):
                    raise ValueError(f'Entry outside {prefix} root: {entry}')
                rel = entry[len(prefix):]
                if not rel or rel.endswith('/'):
                    continue
                if rel in _MASTER_ROOT_ALLOWLIST or rel in _MASTER_OPTIONAL_ALLOWLIST or rel in _MASTER_GUIDES_ALLOWLIST:
                    continue
                if rel in expected_refs or rel in expected_styles:
                    continue
                if rel.startswith('scripts/'):
                    p = Path(rel)
                    if p.name == 'LICENSE' or p.suffix in _SCRIPT_ALLOWED_SUFFIXES:
                        continue
                if rel.startswith('demos/'):
                    p = Path(rel)
                    if p.name == 'LICENSE' or p.suffix.lower() in _DEMO_ALLOWED_SUFFIXES:
                        continue
                raise ValueError(f'Entry outside public distribution allowlist: {entry}')

            for r in meta:
                style_entry = f"{prefix}styles/{r['id']}.json"
                ref_entry = f"{prefix}references/{r['file']}"
                if style_entry not in names or ref_entry not in names:
                    raise ValueError(f"Missing style or reference for template: {r['id']}")
                style = json.loads(z.read(style_entry).decode('utf-8-sig'))
                if style.get('id') != r['id'] or style.get('file') != r['file']:
                    raise ValueError(f"Mismatched style metadata for template: {r['id']}")
                if not z.read(ref_entry).strip():
                    raise ValueError(f"Empty reference markdown for template: {r['id']}")
                if r['id'] not in r['file']:
                    raise ValueError(f"Reference filename does not match id: {r['id']}")

            if prefix + 'LICENSE' in names:
                raise ValueError('Duplicate ambiguous root LICENSE entry in Master ZIP')
            notices_text = z.read(prefix + 'THIRD_PARTY_NOTICES.md').decode('utf-8-sig')
            for marker in ('Bihn29', 'Crazy Mei', 'Mã nguồn', 'Tài sản', 'Phông chữ', 'Dữ liệu'):
                if marker not in notices_text:
                    raise ValueError(f'Master ZIP THIRD_PARTY_NOTICES.md missing required section/attribution: {marker}')

            return {
                'entries': len(names),
                'styles': len(expected_styles),
                'references': len(expected_refs),
            }

        top_roots = {entry.split('/', 1)[0] for entry in names}
        if len(top_roots) != 1:
            raise ValueError(f'Individual ZIP must have a single root folder, got: {sorted(top_roots)}')
        single_prefix = next(iter(top_roots)) + '/'
        for req in ('SKILL.md', 'README.md', 'LICENSE-TemplateVid.txt', 'THIRD_PARTY_NOTICES.md'):
            if single_prefix + req not in names:
                raise ValueError(f'Missing required individual ZIP file: {single_prefix + req}')
        if single_prefix + 'LICENSE' in names:
            raise ValueError('Duplicate ambiguous root LICENSE entry in individual ZIP')
        if any(e.startswith((single_prefix + 'scripts/', single_prefix + 'demos/')) for e in names):
            raise ValueError('Instruction-only individual ZIP must not bundle scripts/ or demos/')
        readme_text = z.read(single_prefix + 'README.md').decode('utf-8-sig').lower()
        if 'instruction-only' not in readme_text or 'hướng dẫn' not in readme_text:
            raise ValueError('Individual ZIP README.md must explicitly state instruction-only scope')

        return {'entries': len(names)}
