"""Install the master skill into project-local discovery folders only."""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

src = Path(__file__).resolve().parent

MARKER = '.templatevid-install'
PLATFORMS = ('.agents', '.claude')
SHA256_RE = re.compile(r'^[0-9a-f]{64}$')
REQUIRED_SCRIPTS = (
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
    'scripts/core/LICENSE',
    'scripts/core/runtime/reflow.js',
    'scripts/core/runtime/cinema.js',
    'scripts/core/runtime/cinema-fx.js',
    'scripts/core/runtime/glb-loader.js',
    'scripts/core/runtime/primitives.js',
    'scripts/core/runtime/shaders.js',
    'scripts/core/runtime/sketch-fx.js',
    'demos/LICENSE',
    'guides/dao-dien.md',
    'guides/hook-tieng-viet.md',
    'guides/demo-doc-lap-va-kiem-ke.md',
)
IGNORE_PATTERNS = (
    '__pycache__',
    '*.pyc',
    '*.pyo',
    'node_modules',
    '.git',
    '.venv',
    'venv',
    '.env',
    '.env.*',
    '*.log',
    '.DS_Store',
    'Thumbs.db',
    '.templatevid',
    'cache',
    'outputs',
    '*.mp4',
    '*.mov',
    '*.mkv',
    '*.avi',
    '*.webm',
    '*.wav',
    '*.mp3',
    '*.flac',
    '*.ogg',
    '*.onnx',
    '*.bin',
    '*.pt',
    '*.pth',
    '*.ckpt',
)
MAX_MANIFEST_BYTES = 4 * 1024 * 1024

TreeSnapshot = tuple[frozenset[str], dict[str, str]]


@dataclass
class TargetInspection:
    kind: str  # 'missing' | 'foreign' | 'v1' | 'v2' | 'corrupt_manifest' | 'unsupported_version'
    manifest: dict[str, str] | None = None
    reason: str = ''


@dataclass
class PlatformPlan:
    platform: str
    action: str  # 'skipped' | 'unchanged' | 'install' | 'update'
    root: Path
    platform_dir: Path
    folder: Path
    dst: Path
    existed_platform_dir: bool
    existed_folder: bool
    preserve_custom: list[str] = field(default_factory=list)
    preserve_modified: list[str] = field(default_factory=list)
    original_snapshot: TreeSnapshot | None = None
    stage_dir: Path | None = None
    new_dir: Path | None = None
    hold_dir: Path | None = None
    backup_dst: Path | None = None
    backup_complete: bool = False
    state: str = 'planned'  # 'planned' | 'staged' | 'parked' | 'swapped' | 'committed'


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            try:
                stream.reconfigure(encoding='utf-8', errors='replace')
            except Exception:
                pass


def _is_ignored(rel_parts: tuple[str, ...]) -> bool:
    for part in rel_parts:
        for pat in IGNORE_PATTERNS:
            if fnmatch.fnmatch(part, pat):
                return True
    return False


def _is_valid_rel_posix_path(rel: str) -> bool:
    if not rel or '\\' in rel or ':' in rel or '\x00' in rel:
        return False
    if rel.startswith('/') or rel.endswith('/') or rel == MARKER:
        return False
    parts = rel.split('/')
    return all(part and part not in ('.', '..') for part in parts)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def _full_tree_snapshot(base: Path) -> TreeSnapshot | None:
    if not base.is_dir() or base.is_symlink():
        return None
    dirs: set[str] = set()
    files: dict[str, str] = {}
    try:
        for p in sorted(base.rglob('*')):
            if p.is_symlink():
                return None
            rel = p.relative_to(base).as_posix()
            if p.is_dir():
                dirs.add(rel)
            elif p.is_file():
                files[rel] = _sha256(p)
    except OSError:
        return None
    return frozenset(dirs), files


def _scan_files(base: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not base.is_dir():
        return out
    for p in sorted(base.rglob('*')):
        if p.is_symlink():
            raise SystemExit(f'Phát hiện liên kết tượng trưng không an toàn trong Skill: {p}')
        if not p.is_file():
            continue
        rel = p.relative_to(base)
        if rel.as_posix() == MARKER or _is_ignored(rel.parts):
            continue
        out[rel.as_posix()] = _sha256(p)
    return out


def inspect_target(dst: Path) -> TargetInspection:
    if not dst.exists() and not dst.is_symlink():
        return TargetInspection(kind='missing')
    if dst.is_symlink() or not dst.is_dir():
        return TargetInspection(
            kind='foreign',
            reason='Đã có Skill riêng không thuộc trình cài TemplateVid. Hãy sao lưu trước khi cài: ' + str(dst),
        )
    marker = dst / MARKER
    if marker.is_symlink() or not marker.exists() or not marker.is_file():
        return TargetInspection(
            kind='foreign',
            reason='Đã có Skill riêng không thuộc trình cài TemplateVid. Hãy sao lưu trước khi cài: ' + str(dst),
        )
    try:
        size = marker.stat().st_size
        if size > MAX_MANIFEST_BYTES:
            return TargetInspection(
                kind='corrupt_manifest',
                reason=f'Manifest {MARKER} vượt quá kích thước hợp lệ tại {dst}. Đã dừng để bảo vệ dữ liệu; hãy sao lưu thư mục này trước khi cài lại.',
            )
        raw_bytes = marker.read_bytes()
        raw_text = raw_bytes.decode('utf-8')
    except (OSError, UnicodeDecodeError):
        return TargetInspection(
            kind='corrupt_manifest',
            reason=f'Manifest {MARKER} không đọc được hoặc lỗi mã hóa tại {dst}. Đã dừng để bảo vệ dữ liệu; hãy sao lưu thư mục này trước khi cài lại.',
        )

    if '\x00' in raw_text:
        return TargetInspection(
            kind='corrupt_manifest',
            reason=f'Manifest {MARKER} bị hỏng tại {dst}. Đã dừng để bảo vệ dữ liệu; hãy sao lưu thư mục này trước khi cài lại.',
        )

    stripped = raw_text.strip()
    if not stripped:
        return TargetInspection(
            kind='corrupt_manifest',
            reason=f'Manifest {MARKER} bị rỗng tại {dst}. Đã dừng để bảo vệ dữ liệu; hãy sao lưu thư mục này trước khi cài lại.',
        )

    # Strictly recognize V1 only when the marker matches the exact known V1 format ("1").
    if stripped == '1':
        return TargetInspection(kind='v1')

    try:
        data = json.loads(stripped)
    except json.JSONDecodeError:
        return TargetInspection(
            kind='corrupt_manifest',
            reason=f'Manifest {MARKER} bị hỏng JSON tại {dst}. Đã dừng để bảo vệ dữ liệu; hãy sao lưu thư mục này ra vị trí an toàn trước khi cài lại.',
        )

    if not isinstance(data, dict) or 'version' not in data:
        return TargetInspection(
            kind='corrupt_manifest',
            reason=f'Manifest {MARKER} sai cấu trúc tại {dst}. Đã dừng để bảo vệ dữ liệu; hãy sao lưu thư mục này trước khi cài lại.',
        )

    ver = data['version']
    if type(ver) is not int:
        return TargetInspection(
            kind='corrupt_manifest',
            reason=f'Trường version trong {MARKER} không hợp lệ tại {dst}. Đã dừng để bảo vệ dữ liệu; hãy sao lưu thư mục này trước khi cài lại.',
        )
    if ver != 2:
        return TargetInspection(
            kind='unsupported_version',
            reason=f'Manifest {MARKER} có phiên bản không hỗ trợ (version={ver}) tại {dst}. Đã dừng để bảo vệ dữ liệu; hãy cập nhật trình cài hoặc sao lưu thư mục này trước khi cài lại.',
        )

    if set(data.keys()) != {'version', 'files'}:
        return TargetInspection(
            kind='corrupt_manifest',
            reason=f'Manifest {MARKER} có trường lạ hoặc thiếu trường files tại {dst}. Đã dừng để bảo vệ dữ liệu; hãy sao lưu thư mục này trước khi cài lại.',
        )

    files = data['files']
    if not isinstance(files, dict) or not files:
        return TargetInspection(
            kind='corrupt_manifest',
            reason=f'Danh sách files trong {MARKER} không hợp lệ tại {dst}. Đã dừng để bảo vệ dữ liệu; hãy sao lưu thư mục này trước khi cài lại.',
        )

    validated: dict[str, str] = {}
    for k, v in files.items():
        if not isinstance(k, str) or not _is_valid_rel_posix_path(k):
            return TargetInspection(
                kind='corrupt_manifest',
                reason=f'Đường dẫn tệp trong {MARKER} không hợp lệ tại {dst}. Đã dừng để bảo vệ dữ liệu; hãy sao lưu thư mục này trước khi cài lại.',
            )
        if not isinstance(v, str) or not SHA256_RE.fullmatch(v):
            return TargetInspection(
                kind='corrupt_manifest',
                reason=f'Mã băm SHA-256 trong {MARKER} không hợp lệ tại {dst}. Đã dừng để bảo vệ dữ liệu; hãy sao lưu thư mục này trước khi cài lại.',
            )
        validated[k] = v

    return TargetInspection(kind='v2', manifest=validated)


def validate_source(source: Path = src) -> None:
    for req in (
        'SKILL.md',
        'templates.json',
        'demos.json',
        'index.md',
        'LICENSE-TemplateVid.txt',
        'THIRD_PARTY_NOTICES.md',
        *REQUIRED_SCRIPTS,
    ):
        if not (source / req).is_file():
            raise SystemExit(f'Gói Skill thiếu tệp bắt buộc: {req}')
    if not (source / 'LICENSE-explainer-video.txt').is_file() and not (source / 'LICENSE').is_file():
        raise SystemExit('Gói Skill thiếu giấy phép gốc explainer-video (LICENSE hoặc LICENSE-explainer-video.txt).')
    repo_root = source.parent.parent
    if (repo_root / 'app' / 'packs.py').is_file() or (repo_root / 'packs.py').is_file():
        for root_name, skill_name in (('LICENSE', 'LICENSE-TemplateVid.txt'), ('THIRD_PARTY_NOTICES.md', 'THIRD_PARTY_NOTICES.md')):
            root_file = repo_root / root_name
            skill_file = source / skill_name
            if root_file.is_file():
                root_norm = root_file.read_text(encoding='utf-8-sig').replace('\r\n', '\n')
                skill_norm = skill_file.read_text(encoding='utf-8-sig').replace('\r\n', '\n')
                if root_norm != skill_norm:
                    raise SystemExit(f'Phát hiện lệch nội dung giữa {root_name} và skills/templatevid/{skill_name}.')
    refs = list((source / 'references').glob('*.md')) if (source / 'references').is_dir() else []
    styles = list((source / 'styles').glob('*.json')) if (source / 'styles').is_dir() else []
    if len(refs) != 239 or len(styles) != 239:
        raise SystemExit(
            f'Cần gói Skill tổng đã giải nén đủ 239 mẫu (hiện có {len(refs)} references, {len(styles)} styles).'
        )


def _stage_skill(source: Path, new: Path) -> dict[str, str]:
    new.mkdir()
    for f in ('SKILL.md', 'templates.json', 'demos.json', 'index.md', 'LICENSE-explainer-video.txt', 'LICENSE-TemplateVid.txt', 'THIRD_PARTY_NOTICES.md'):
        if (source / f).is_file():
            shutil.copyfile(source / f, new / f)
    if (source / 'LICENSE').is_file() and not (new / 'LICENSE-explainer-video.txt').is_file():
        shutil.copyfile(source / 'LICENSE', new / 'LICENSE-explainer-video.txt')
    ignore = shutil.ignore_patterns(*IGNORE_PATTERNS)
    for foldername in ('references', 'scripts', 'styles', 'guides', 'demos'):
        shutil.copytree(source / foldername, new / foldername, ignore=ignore)
    return _scan_files(new)


def _collect_source_hashes(source: Path) -> dict[str, str]:
    with tempfile.TemporaryDirectory() as tmp:
        return _stage_skill(source, Path(tmp) / 'templatevid')


def _prepare_backup_session(root: Path) -> Path:
    tv_dir = root / '.templatevid'
    if tv_dir.is_symlink():
        raise OSError(f'Thư mục cấu hình không được là symlink: {tv_dir}')
    backups_root = tv_dir / 'backups'
    if backups_root.is_symlink():
        raise OSError(f'Thư mục sao lưu không được là symlink: {backups_root}')
    backups_root.mkdir(parents=True, exist_ok=True)
    session_dir = Path(tempfile.mkdtemp(prefix='tmp', dir=backups_root))
    probe = session_dir / '.write-probe'
    probe.write_text('ok', encoding='utf-8')
    probe.unlink()
    return session_dir


def _park_existing(dst: Path, hold: Path) -> None:
    dst.rename(hold)


def _swap_into_place(new: Path, dst: Path) -> None:
    new.rename(dst)


def _persist_backup(hold: Path, backup_dst: Path) -> None:
    try:
        hold.rename(backup_dst)
        return
    except OSError:
        pass

    expected = _full_tree_snapshot(hold)
    if expected is None:
        raise OSError(f'Nguồn sao lưu không hợp lệ: {hold}')

    if backup_dst.exists() or backup_dst.is_symlink():
        shutil.rmtree(backup_dst, ignore_errors=True)
    try:
        shutil.copytree(hold, backup_dst, symlinks=True)
        if _full_tree_snapshot(backup_dst) != expected:
            raise OSError(f'Bản sao lưu chưa hoàn tất tại: {backup_dst}')
    except Exception:
        if backup_dst.exists() or backup_dst.is_symlink():
            shutil.rmtree(backup_dst, ignore_errors=True)
        raise

    # Backup at backup_dst is verified complete; source cleanup failure must not invalidate it.
    try:
        shutil.rmtree(hold)
    except OSError:
        pass


def _restore_previous(saved_old: Path, dst: Path) -> None:
    expected = _full_tree_snapshot(saved_old)
    if expected is None:
        raise OSError(f'Nguồn khôi phục không hợp lệ: {saved_old}')

    discard: Path | None = None
    if dst.exists() or dst.is_symlink():
        discard = dst.parent / f'.templatevid-discard-{os.getpid()}'
        if discard.exists() or discard.is_symlink():
            shutil.rmtree(discard, ignore_errors=True)
        dst.rename(discard)
    try:
        try:
            saved_old.rename(dst)
        except OSError:
            if dst.exists() or dst.is_symlink():
                shutil.rmtree(dst, ignore_errors=True)
            shutil.copytree(saved_old, dst, symlinks=True)
            if _full_tree_snapshot(dst) != expected:
                raise OSError(f'Bản khôi phục chưa hoàn tất tại: {dst}')
            try:
                shutil.rmtree(saved_old)
            except OSError:
                pass
        else:
            if _full_tree_snapshot(dst) != expected:
                raise OSError(f'Bản khôi phục không khớp dữ liệu gốc tại: {dst}')
    except Exception:
        if dst.exists() or dst.is_symlink():
            if _full_tree_snapshot(dst) != expected:
                shutil.rmtree(dst, ignore_errors=True)
        if discard is not None and discard.exists():
            shutil.rmtree(discard, ignore_errors=True)
        raise
    else:
        if discard is not None and discard.exists():
            shutil.rmtree(discard, ignore_errors=True)


def _select_intact_recovery_dir(p: PlatformPlan) -> Path | None:
    expected = p.original_snapshot
    candidates: list[Path] = []
    if p.backup_complete and p.backup_dst is not None:
        candidates.append(p.backup_dst)
    if p.hold_dir is not None:
        candidates.append(p.hold_dir)
    if not p.backup_complete and p.backup_dst is not None:
        candidates.append(p.backup_dst)

    chosen: Path | None = None
    for cand in candidates:
        if cand.is_dir() and not cand.is_symlink():
            if expected is not None and _full_tree_snapshot(cand) == expected:
                chosen = cand
                break

    if chosen is None:
        for cand in (p.hold_dir, p.backup_dst):
            if cand is not None and cand.is_dir() and not cand.is_symlink():
                chosen = cand
                break

    # Remove any partial/duplicate copy only after confirming chosen matches original_snapshot
    if chosen is not None and expected is not None and _full_tree_snapshot(chosen) == expected:
        for other in (p.backup_dst, p.hold_dir):
            if other is not None and other != chosen and (other.exists() or other.is_symlink()):
                shutil.rmtree(other, ignore_errors=True)

    return chosen


def _plan_platform(
    root: Path,
    platform: str,
    source: Path,
    source_files: dict[str, str],
    manifest_text: str,
    *,
    force: bool,
) -> PlatformPlan:
    platform_dir = root / platform
    folder = platform_dir / 'skills'
    for anc in (platform_dir, folder):
        if anc.is_symlink() or (anc.exists() and not anc.is_dir()):
            raise SystemExit(f'Đường dẫn đích không hợp lệ: {anc}')
    if not folder.resolve().is_relative_to(root):
        raise SystemExit('Thư mục đích nằm ngoài dự án.')

    dst = folder / 'templatevid'
    existed_platform_dir = platform_dir.exists()
    existed_folder = folder.exists()

    if dst.exists() and not dst.is_symlink() and dst.resolve() == source.resolve():
        return PlatformPlan(
            platform=platform,
            action='skipped',
            root=root,
            platform_dir=platform_dir,
            folder=folder,
            dst=dst,
            existed_platform_dir=existed_platform_dir,
            existed_folder=existed_folder,
        )

    inspection = inspect_target(dst)
    if inspection.kind in ('foreign', 'corrupt_manifest', 'unsupported_version'):
        raise SystemExit(inspection.reason)

    if inspection.kind == 'missing':
        return PlatformPlan(
            platform=platform,
            action='install',
            root=root,
            platform_dir=platform_dir,
            folder=folder,
            dst=dst,
            existed_platform_dir=existed_platform_dir,
            existed_folder=existed_folder,
        )

    dst_files = _scan_files(dst)
    original_snapshot = _full_tree_snapshot(dst)
    if original_snapshot is None:
        raise SystemExit(f'Không thể đọc trạng thái bản cài hiện tại: {dst}')

    preserve_custom: list[str] = []
    preserve_modified: list[str] = []

    if inspection.kind == 'v1':
        for rel in dst_files:
            if rel not in source_files and rel != 'LICENSE':
                preserve_custom.append(rel)
            elif rel in source_files and rel not in ('SKILL.md', 'templates.json', 'demos.json', 'index.md', 'LICENSE', 'LICENSE-explainer-video.txt', 'LICENSE-TemplateVid.txt', 'THIRD_PARTY_NOTICES.md') and not rel.startswith(('references/', 'scripts/', 'styles/', 'guides/', 'demos/')):
                preserve_custom.append(rel)
        return PlatformPlan(
            platform=platform,
            action='update',
            root=root,
            platform_dir=platform_dir,
            folder=folder,
            dst=dst,
            existed_platform_dir=existed_platform_dir,
            existed_folder=existed_folder,
            preserve_custom=preserve_custom,
            original_snapshot=original_snapshot,
        )

    assert inspection.kind == 'v2' and inspection.manifest is not None
    old_manifest = inspection.manifest

    for rel, cur_h in dst_files.items():
        if rel not in old_manifest:
            if rel not in source_files:
                preserve_custom.append(rel)
            elif cur_h != source_files[rel] and not force:
                raise SystemExit(
                    f"Xung đột cập nhật tại {dst}: tệp tùy chỉnh '{rel}' trùng tên với tệp của phiên bản mới. "
                    f"Hãy đổi tên/sao lưu tệp này hoặc dùng --force."
                )
        elif rel in source_files:
            old_h = old_manifest[rel]
            new_h = source_files[rel]
            if cur_h != old_h and cur_h != new_h:
                if new_h != old_h:
                    if not force:
                        raise SystemExit(
                            f"Xung đột cập nhật tại {dst}: tệp '{rel}' đã được chỉnh sửa riêng và phiên bản mới cũng thay đổi tệp này. "
                            f"Hãy sao lưu thay đổi riêng hoặc dùng --force."
                        )
                else:
                    if not force:
                        preserve_modified.append(rel)
        else:
            old_h = old_manifest[rel]
            if cur_h != old_h and not force:
                raise SystemExit(
                    f"Xung đột cập nhật tại {dst}: tệp '{rel}' đã được chỉnh sửa riêng nhưng phiên bản mới đã loại bỏ tệp này. "
                    f"Hãy sao lưu tệp riêng hoặc dùng --force."
                )

    obsolete_managed = [rel for rel in old_manifest if rel in dst_files and rel not in source_files]
    managed_unchanged = all(
        dst_files.get(rel) == h
        or (not force and rel in preserve_modified and old_manifest.get(rel) == h)
        for rel, h in source_files.items()
    )
    marker_current = (dst / MARKER).read_text(encoding='utf-8') == manifest_text

    if managed_unchanged and not obsolete_managed and marker_current:
        return PlatformPlan(
            platform=platform,
            action='unchanged',
            root=root,
            platform_dir=platform_dir,
            folder=folder,
            dst=dst,
            existed_platform_dir=existed_platform_dir,
            existed_folder=existed_folder,
            preserve_custom=preserve_custom,
            preserve_modified=preserve_modified,
            original_snapshot=original_snapshot,
        )

    return PlatformPlan(
        platform=platform,
        action='update',
        root=root,
        platform_dir=platform_dir,
        folder=folder,
        dst=dst,
        existed_platform_dir=existed_platform_dir,
        existed_folder=existed_folder,
        preserve_custom=preserve_custom,
        preserve_modified=preserve_modified,
        original_snapshot=original_snapshot,
    )


def install_all(
    root: Path,
    platforms: tuple[str, ...] = PLATFORMS,
    *,
    source: Path = src,
    force: bool = False,
) -> dict[str, str]:
    validate_source(source)
    source_files = _collect_source_hashes(source)
    manifest_text = json.dumps({'version': 2, 'files': source_files}, ensure_ascii=False, sort_keys=True)

    # Phase 1: Preflight all target platforms before mutating anything on disk
    plans = [
        _plan_platform(root, platform, source, source_files, manifest_text, force=force)
        for platform in platforms
    ]

    active_plans = [p for p in plans if p.action in ('install', 'update')]
    needs_backup = any(p.action == 'update' for p in active_plans)

    if not active_plans:
        results: dict[str, str] = {}
        for p in plans:
            if p.action == 'unchanged':
                for rel in p.preserve_modified:
                    print('Giữ nguyên tệp đã chỉnh sửa riêng:', rel)
                print('OK (không thay đổi)', p.dst)
            results[p.platform] = p.action
        return results

    existed_tv_dir = (root / '.templatevid').exists()
    existed_backups_root = (root / '.templatevid' / 'backups').exists()
    session_backup_dir: Path | None = None

    if needs_backup:
        session_backup_dir = _prepare_backup_session(root)

    unrecovered: list[tuple[Path, Path, Exception]] = []
    failed = False

    try:
        # Phase 2: Stage every active platform completely before touching any live dst
        for p in active_plans:
            p.folder.mkdir(parents=True, exist_ok=True)
            p.stage_dir = Path(tempfile.mkdtemp(prefix='.templatevid-stage-', dir=p.folder))
            p.new_dir = p.stage_dir / 'templatevid'
            p.hold_dir = p.stage_dir / 'previous'
            if p.action == 'update':
                assert session_backup_dir is not None
                p.backup_dst = session_backup_dir / p.platform

            _stage_skill(source, p.new_dir)
            for rel in p.preserve_custom:
                target = p.new_dir / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p.dst / rel, target)
            for rel in p.preserve_modified:
                target = p.new_dir / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p.dst / rel, target)
            (p.new_dir / MARKER).write_text(manifest_text, encoding='utf-8')
            if not (p.new_dir / 'SKILL.md').is_file() or not (p.new_dir / MARKER).is_file():
                raise RuntimeError(f'Bản dựng tạm không hợp lệ tại {p.new_dir}')
            p.state = 'staged'

        # Phase 3: Commit all platforms with full transactional rollback on any error
        for p in active_plans:
            assert p.new_dir is not None and p.hold_dir is not None
            if p.action == 'install':
                _swap_into_place(p.new_dir, p.dst)
                if not (p.dst / 'SKILL.md').is_file() or not (p.dst / MARKER).is_file():
                    raise RuntimeError(f'Bản cài mới thiếu tệp cốt lõi tại {p.dst}')
                p.state = 'committed'
            else:
                assert p.backup_dst is not None
                _park_existing(p.dst, p.hold_dir)
                p.state = 'parked'
                _swap_into_place(p.new_dir, p.dst)
                if not (p.dst / 'SKILL.md').is_file() or not (p.dst / MARKER).is_file():
                    raise RuntimeError(f'Bản cập nhật thiếu tệp cốt lõi tại {p.dst}')
                p.state = 'swapped'
                _persist_backup(p.hold_dir, p.backup_dst)
                if p.original_snapshot is not None and _full_tree_snapshot(p.backup_dst) != p.original_snapshot:
                    raise RuntimeError(f'Bản sao lưu không hoàn tất tại {p.backup_dst}')
                p.backup_complete = True
                p.state = 'committed'

    except Exception as exc:
        failed = True
        for p in reversed(active_plans):
            if p.action == 'install':
                if p.state == 'committed' or p.dst.exists():
                    shutil.rmtree(p.dst, ignore_errors=True)
            elif p.action == 'update':
                saved_old = _select_intact_recovery_dir(p)
                if saved_old is not None:
                    try:
                        _restore_previous(saved_old, p.dst)
                    except Exception as rb_exc:
                        # Keep intact original copy untouched; attempt atomic rename to backup dir only if clean
                        if (
                            saved_old == p.hold_dir
                            and p.backup_dst is not None
                            and session_backup_dir is not None
                            and session_backup_dir.is_dir()
                            and not p.backup_dst.exists()
                        ):
                            try:
                                p.hold_dir.rename(p.backup_dst)
                                if p.original_snapshot is None or _full_tree_snapshot(p.backup_dst) == p.original_snapshot:
                                    saved_old = p.backup_dst
                            except Exception:
                                pass
                        if p.new_dir is not None and p.new_dir.exists():
                            shutil.rmtree(p.new_dir, ignore_errors=True)
                        unrecovered.append((p.dst, saved_old, rb_exc))

        if unrecovered:
            details = '; '.join(
                f'{dst} -> bản cũ được giữ an toàn tại: {recovery} (lỗi rollback: {rb_exc})'
                for dst, recovery, rb_exc in unrecovered
            )
            raise RuntimeError(f'Cập nhật và khôi phục tự động gặp lỗi: {details}') from exc
        raise
    finally:
        unrecovered_paths = [rec for _, rec, _ in unrecovered]
        for p in active_plans:
            keep_stage = p.stage_dir is not None and any(
                rec == p.stage_dir or p.stage_dir in rec.parents for rec in unrecovered_paths
            )
            if p.stage_dir is not None and p.stage_dir.exists() and not keep_stage:
                shutil.rmtree(p.stage_dir, ignore_errors=True)
            if failed and not (p.stage_dir is not None and p.stage_dir.exists()):
                if not p.existed_folder and p.folder.is_dir() and not any(p.folder.iterdir()):
                    try:
                        p.folder.rmdir()
                    except OSError:
                        pass
                if not p.existed_platform_dir and p.platform_dir.is_dir() and not any(p.platform_dir.iterdir()):
                    try:
                        p.platform_dir.rmdir()
                    except OSError:
                        pass

        if failed and session_backup_dir is not None and session_backup_dir.is_dir():
            keep_backup_session = any(
                rec == session_backup_dir or session_backup_dir in rec.parents for rec in unrecovered_paths
            )
            if not keep_backup_session:
                shutil.rmtree(session_backup_dir, ignore_errors=True)
                backups_root = root / '.templatevid' / 'backups'
                if not existed_backups_root and backups_root.is_dir() and not any(backups_root.iterdir()):
                    try:
                        backups_root.rmdir()
                    except OSError:
                        pass
                tv_dir = root / '.templatevid'
                if not existed_tv_dir and tv_dir.is_dir() and not any(tv_dir.iterdir()):
                    try:
                        tv_dir.rmdir()
                    except OSError:
                        pass

    results = {}
    for p in plans:
        if p.action == 'unchanged':
            for rel in p.preserve_modified:
                print('Giữ nguyên tệp đã chỉnh sửa riêng:', rel)
            print('OK (không thay đổi)', p.dst)
            results[p.platform] = 'unchanged'
        elif p.action == 'install':
            print('OK', p.dst)
            results[p.platform] = 'installed'
        elif p.action == 'update':
            for rel in p.preserve_custom:
                print('Giữ lại tệp tùy chỉnh:', rel)
            for rel in p.preserve_modified:
                print('Giữ nguyên tệp đã chỉnh sửa riêng:', rel)
            print('Backup:', p.backup_dst)
            print('OK (đã cập nhật)', p.dst)
            results[p.platform] = 'updated'
        else:
            results[p.platform] = 'skipped'
    return results


def install(root: Path, platform: str, *, source: Path = src, force: bool = False) -> str:
    return install_all(root, (platform,), source=source, force=force)[platform]


def main(argv: list[str] | None = None) -> None:
    _configure_stdio()
    if sys.version_info < (3, 10):
        raise SystemExit(f'Cần Python 3.10 trở lên (hiện tại {sys.version_info.major}.{sys.version_info.minor}).')
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', type=Path, default=Path.cwd())
    parser.add_argument('--setup', action='store_true')
    parser.add_argument('--force', action='store_true', help='Ghi đè cả tệp managed đã được chỉnh sửa riêng trên bản V2 hợp lệ')
    args = parser.parse_args(argv)
    if not args.project.exists():
        raise SystemExit(f'Thư mục dự án không tồn tại: {args.project}. Hãy tạo thư mục trước hoặc kiểm tra lại đường dẫn.')
    if not args.project.is_dir():
        raise SystemExit(f'Đường dẫn --project phải là thư mục: {args.project}')
    root = args.project.resolve(strict=True)
    install_all(root, PLATFORMS, source=src, force=args.force)
    if args.setup:
        try:
            subprocess.run([sys.executable, '-B', '-X', 'utf8', str(src / 'scripts' / 'run.py'), 'setup'], cwd=root, check=True)
        except subprocess.CalledProcessError as exc:
            raise SystemExit(f'Cài thư viện dựng (run.py setup) thất bại (mã thoát {exc.returncode}). Kiểm tra thông báo ở trên.') from None
    print('Mở lại dự án trong AI và gọi $templatevid hoặc /templatevid.')


if __name__ == '__main__':
    main()
