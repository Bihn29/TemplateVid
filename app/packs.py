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
    return read(PACK / 'references' / (row['slug'] + '.md'))


def _read_public_source(path: Path) -> str:
    resolved = path.resolve(strict=True)
    if path.is_symlink() or not resolved.is_relative_to(ROOT):
        raise ValueError(f'Invalid public source path: {path.name}')
    rel_parts = resolved.relative_to(ROOT).parts
    if rel_parts and rel_parts[0] in {'work', 'outputs', 'video-mau', '.templatevid', '.agents', '.claude', '.git'}:
        raise ValueError(f'Refusing to package non-public path: {rel_parts[0]}')
    return read(resolved)


def _read_public_bytes(path: Path) -> bytes:
    resolved = path.resolve(strict=True)
    if path.is_symlink() or not resolved.is_relative_to(ROOT):
        raise ValueError(f'Invalid public source path: {path.name}')
    rel_parts = resolved.relative_to(ROOT).parts
    if rel_parts and rel_parts[0] in {'work', 'outputs', 'video-mau', '.templatevid', '.agents', '.claude', '.git'}:
        raise ValueError(f'Refusing to package non-public path: {rel_parts[0]}')
    data = resolved.read_bytes()
    if resolved.suffix.lower() == '.glb':
        if len(data) >= _MAX_GLB_BYTES or not data.startswith(b'glTF'):
            raise ValueError(f'Invalid GLB asset: {path.name}')
    return data


def archive(key, profiles, full=False, *, include_local_demo=False):
    rows = index()
    by_id = {r['slug']: r for r in rows}
    src_read = read if include_local_demo else _read_public_source
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        def add(path, data):
            z.writestr(name + '/' + path, data)

        if key == MASTER:
            name = MASTER
            add('SKILL.md', src_read(PACK / 'SKILL.md'))
            add('LICENSE-TemplateVid.txt', src_read(ROOT / 'LICENSE'))
            add('THIRD_PARTY_NOTICES.md', src_read(ROOT / 'THIRD_PARTY_NOTICES.md'))
            add('index.md', src_read(PACK / 'index.md'))
            for f in ('templates.json', 'demos.json', 'install.py', 'Cai-TemplateVid.cmd'):
                add(f, src_read(PACK / f))
            for f in sorted((PACK / 'scripts').rglob('*')):
                if (
                    f.is_file()
                    and not f.is_symlink()
                    and not set(f.parts).intersection({'node_modules', '__pycache__', '.templatevid'})
                    and (f.name == 'LICENSE' or f.suffix in _SCRIPT_ALLOWED_SUFFIXES)
                ):
                    add(f.relative_to(PACK).as_posix(), src_read(f))
            for style in sorted((PACK / 'styles').glob('*.json')):
                if not style.is_symlink():
                    add('styles/' + style.name, src_read(style))
            if (PACK / 'guides').is_dir():
                for guide in sorted((PACK / 'guides').glob('*.md')):
                    if guide.is_file() and not guide.is_symlink():
                        add('guides/' + guide.name, src_read(guide))
            if (PACK / 'demos').is_dir():
                for demo_file in sorted((PACK / 'demos').rglob('*')):
                    if (
                        demo_file.is_file()
                        and not demo_file.is_symlink()
                        and not set(demo_file.parts).intersection(_FORBIDDEN_ZIP_SEGMENTS)
                        and (demo_file.name == 'LICENSE' or demo_file.suffix.lower() in _DEMO_ALLOWED_SUFFIXES)
                    ):
                        rel_demo = demo_file.relative_to(PACK).as_posix()
                        if demo_file.suffix.lower() == '.glb':
                            payload = demo_file.read_bytes() if include_local_demo else _read_public_bytes(demo_file)
                            add(rel_demo, payload)
                        else:
                            add(rel_demo, src_read(demo_file))
            for k, s in profiles.items():
                add('references/' + s['name'] + '.md', s['markdown'])
            for row in rows:
                add('references/' + row['slug'] + '.md', content(row))
        elif key in profiles:
            name = profiles[key]['name']
            add('SKILL.md', profiles[key]['markdown'])
            if full:
                for row in rows:
                    if row['match'] == key:
                        add('references/' + row['slug'] + '.md', content(row))
        elif key in by_id:
            name = 'tv-' + key
            add('SKILL.md', content(by_id[key]))
        else:
            return None
        if full and key in (MASTER, 'Y9O-YpKYCRE'):
            chosen_demo = demo_path(allow_local=include_local_demo)
            add('examples/quạ-và-bình-nước.html', src_read(chosen_demo))
        if full or key not in profiles:
            add('LICENSE-explainer-video.txt', src_read(PACK / 'LICENSE'))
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
                if part in ('id_rsa', 'id_ed25519', '.npmrc', '.pypirc'):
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
                'scripts/layout.cjs',
                'scripts/qa.py',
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

            return {
                'entries': len(names),
                'styles': len(expected_styles),
                'references': len(expected_refs),
            }

        return {'entries': len(names)}
