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
    action: str  # 'skipped' | 'unchanged' | 'install' | 'update' | 'conflict' | 'foreign' | 'corrupt_manifest' | 'unsupported_version'
    root: Path
    platform_dir: Path
    folder: Path
    dst: Path
    existed_platform_dir: bool
    existed_folder: bool
    preserve_custom: list[str] = field(default_factory=list)
    preserve_modified: list[str] = field(default_factory=list)
    added: list[str] = field(default_factory=list)
    updated: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)
    reason: str = ''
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


def _list_stale_stages(folder: Path) -> list[Path]:
    if not folder.is_dir() or folder.is_symlink():
        return []
    out: list[Path] = []
    try:
        for entry in sorted(folder.iterdir()):
            if entry.is_symlink():
                continue
            if entry.is_dir() and entry.name.startswith(('.templatevid-stage-', '.templatevid-discard-')):
                out.append(entry)
    except OSError:
        return []
    return out


def _cleanup_stale_stages(folder: Path) -> list[str]:
    cleaned: list[str] = []
    for entry in _list_stale_stages(folder):
        try:
            shutil.rmtree(entry)
            cleaned.append(entry.name)
        except OSError:
            pass
    return cleaned


def _plan_platform(
    root: Path,
    platform: str,
    source: Path,
    source_files: dict[str, str],
    manifest_text: str,
    *,
    force: bool,
    allow_issues: bool = False,
) -> PlatformPlan:
    platform_dir = root / platform
    folder = platform_dir / 'skills'
    for anc in (platform_dir, folder):
        if anc.is_symlink() or (anc.exists() and not anc.is_dir()):
            msg = f'Đường dẫn đích không hợp lệ: {anc}'
            if allow_issues:
                return PlatformPlan(
                    platform=platform,
                    action='foreign',
                    root=root,
                    platform_dir=platform_dir,
                    folder=folder,
                    dst=folder / 'templatevid',
                    existed_platform_dir=platform_dir.exists(),
                    existed_folder=folder.exists(),
                    reason=msg,
                )
            raise SystemExit(msg)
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
        if allow_issues:
            return PlatformPlan(
                platform=platform,
                action=inspection.kind,
                root=root,
                platform_dir=platform_dir,
                folder=folder,
                dst=dst,
                existed_platform_dir=existed_platform_dir,
                existed_folder=existed_folder,
                reason=inspection.reason,
            )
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
            added=sorted(source_files.keys()),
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
        added = sorted(r for r in source_files if r not in dst_files)
        updated = sorted(r for r in source_files if r in dst_files and dst_files[r] != source_files[r])
        return PlatformPlan(
            platform=platform,
            action='update',
            root=root,
            platform_dir=platform_dir,
            folder=folder,
            dst=dst,
            existed_platform_dir=existed_platform_dir,
            existed_folder=existed_folder,
            preserve_custom=sorted(preserve_custom),
            added=added,
            updated=updated,
            original_snapshot=original_snapshot,
        )

    assert inspection.kind == 'v2' and inspection.manifest is not None
    old_manifest = inspection.manifest
    conflicts: list[str] = []
    conflict_reasons: list[str] = []

    for rel, cur_h in dst_files.items():
        if rel not in old_manifest:
            if rel not in source_files:
                preserve_custom.append(rel)
            elif cur_h != source_files[rel] and not force:
                msg = (
                    f"Xung đột cập nhật tại {dst}: tệp tùy chỉnh '{rel}' trùng tên với tệp của phiên bản mới. "
                    f"Hãy đổi tên/sao lưu tệp này hoặc dùng --force."
                )
                if allow_issues:
                    conflicts.append(rel)
                    conflict_reasons.append(msg)
                else:
                    raise SystemExit(msg)
        elif rel in source_files:
            old_h = old_manifest[rel]
            new_h = source_files[rel]
            if cur_h != old_h and cur_h != new_h:
                if new_h != old_h:
                    if not force:
                        msg = (
                            f"Xung đột cập nhật tại {dst}: tệp '{rel}' đã được chỉnh sửa riêng và phiên bản mới cũng thay đổi tệp này. "
                            f"Hãy sao lưu thay đổi riêng hoặc dùng --force."
                        )
                        if allow_issues:
                            conflicts.append(rel)
                            conflict_reasons.append(msg)
                        else:
                            raise SystemExit(msg)
                else:
                    if not force:
                        preserve_modified.append(rel)
        else:
            old_h = old_manifest[rel]
            if cur_h != old_h and not force:
                msg = (
                    f"Xung đột cập nhật tại {dst}: tệp '{rel}' đã được chỉnh sửa riêng nhưng phiên bản mới đã loại bỏ tệp này. "
                    f"Hãy sao lưu tệp riêng hoặc dùng --force."
                )
                if allow_issues:
                    conflicts.append(rel)
                    conflict_reasons.append(msg)
                else:
                    raise SystemExit(msg)

    obsolete_managed = sorted(rel for rel in old_manifest if rel in dst_files and rel not in source_files)
    added = sorted(rel for rel in source_files if rel not in dst_files)
    updated = sorted(
        rel
        for rel, h in source_files.items()
        if rel in dst_files and dst_files[rel] != h and rel not in preserve_modified and rel not in conflicts
    )

    if conflicts:
        return PlatformPlan(
            platform=platform,
            action='conflict',
            root=root,
            platform_dir=platform_dir,
            folder=folder,
            dst=dst,
            existed_platform_dir=existed_platform_dir,
            existed_folder=existed_folder,
            preserve_custom=sorted(preserve_custom),
            preserve_modified=sorted(preserve_modified),
            added=added,
            updated=updated,
            removed=obsolete_managed,
            conflicts=sorted(conflicts),
            reason=' '.join(conflict_reasons),
            original_snapshot=original_snapshot,
        )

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
            preserve_custom=sorted(preserve_custom),
            preserve_modified=sorted(preserve_modified),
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
        preserve_custom=sorted(preserve_custom),
        preserve_modified=sorted(preserve_modified),
        added=added,
        updated=updated,
        removed=obsolete_managed,
        original_snapshot=original_snapshot,
    )


def diff_all(
    root: Path,
    platforms: tuple[str, ...] = PLATFORMS,
    *,
    source: Path = src,
    force: bool = False,
) -> dict[str, object]:
    """Read-only diff between source Skill and target project installations."""
    validate_source(source)
    source_files = _collect_source_hashes(source)
    manifest_text = json.dumps({'version': 2, 'files': source_files}, ensure_ascii=False, sort_keys=True)
    plans = [
        _plan_platform(root, platform, source, source_files, manifest_text, force=force, allow_issues=True)
        for platform in platforms
    ]
    out_platforms: dict[str, object] = {}
    has_changes = False
    has_conflicts = False
    has_errors = False
    for p in plans:
        stale = [s.name for s in _list_stale_stages(p.folder)]
        if p.action in ('install', 'update'):
            has_changes = True
        elif p.action == 'conflict':
            has_conflicts = True
        elif p.action in ('foreign', 'corrupt_manifest', 'unsupported_version'):
            has_errors = True
        out_platforms[p.platform] = {
            'action': p.action,
            'dst': str(p.dst),
            'added': p.added,
            'updated': p.updated,
            'removed': p.removed,
            'preserveCustom': p.preserve_custom,
            'preserveModified': p.preserve_modified,
            'conflicts': p.conflicts,
            'leftoverStages': stale,
            'counts': {
                'added': len(p.added),
                'updated': len(p.updated),
                'removed': len(p.removed),
                'preserveCustom': len(p.preserve_custom),
                'preserveModified': len(p.preserve_modified),
                'conflicts': len(p.conflicts),
            },
            'reason': p.reason or None,
        }
    return {
        'project': str(root),
        'ok': not has_conflicts and not has_errors,
        'hasChanges': has_changes,
        'hasConflicts': has_conflicts,
        'hasErrors': has_errors,
        'platforms': out_platforms,
    }


def uninstall_all(
    root: Path,
    platforms: tuple[str, ...] = PLATFORMS,
    *,
    dry_run: bool = False,
    force: bool = False,
    quiet: bool = False,
) -> dict[str, object]:
    """Safely uninstall only TemplateVid-managed files without touching user files or other skills."""
    plans: list[dict[str, object]] = []
    errors: list[str] = []

    for platform in platforms:
        platform_dir = root / platform
        folder = platform_dir / 'skills'
        dst = folder / 'templatevid'
        for anc in (platform_dir, folder):
            if anc.is_symlink() or (anc.exists() and not anc.is_dir()):
                msg = f'Đường dẫn đích không hợp lệ: {anc}'
                errors.append(msg)
                plans.append({'platform': platform, 'action': 'error', 'dst': str(dst), 'reason': msg})
                break
        else:
            if not folder.resolve().is_relative_to(root):
                raise SystemExit('Thư mục đích nằm ngoài dự án.')
            stale = _list_stale_stages(folder)
            inspection = inspect_target(dst)
            if inspection.kind == 'missing':
                plans.append({
                    'platform': platform,
                    'action': 'missing',
                    'dst': str(dst),
                    'folder': folder,
                    'platform_dir': platform_dir,
                    'stale': stale,
                    'removeManaged': [],
                    'preserveModified': [],
                    'preserveCustom': [],
                })
                continue
            if inspection.kind in ('foreign', 'corrupt_manifest', 'unsupported_version'):
                errors.append(inspection.reason)
                plans.append({
                    'platform': platform,
                    'action': inspection.kind,
                    'dst': str(dst),
                    'reason': inspection.reason,
                })
                continue
            if inspection.kind == 'v1':
                msg = (
                    f'Bản cài V1 tại {dst} không có danh sách SHA-256 từng tệp nên không tự gỡ để tránh xóa nhầm tệp riêng. '
                    f'Hãy cập nhật lên V2 hoặc sao lưu/xóa thủ công.'
                )
                errors.append(msg)
                plans.append({'platform': platform, 'action': 'v1_unsupported', 'dst': str(dst), 'reason': msg})
                continue

            assert inspection.kind == 'v2' and inspection.manifest is not None
            old_manifest = inspection.manifest
            dst_files = _scan_files(dst)
            remove_managed: list[str] = []
            modified_managed: list[str] = []
            custom_files: list[str] = []
            for rel, cur_h in sorted(dst_files.items()):
                if rel not in old_manifest:
                    custom_files.append(rel)
                elif cur_h == old_manifest[rel]:
                    remove_managed.append(rel)
                else:
                    modified_managed.append(rel)

            plans.append({
                'platform': platform,
                'action': 'uninstall',
                'dst': str(dst),
                'dst_path': dst,
                'folder': folder,
                'platform_dir': platform_dir,
                'stale': stale,
                'removeManaged': remove_managed + (modified_managed if force else []),
                'removedModifiedWithForce': modified_managed if force else [],
                'preserveModified': [] if force else modified_managed,
                'preserveCustom': custom_files,
            })

    if errors:
        if dry_run:
            return {
                'project': str(root),
                'dryRun': True,
                'ok': False,
                'errors': errors,
                'platforms': {
                    str(p['platform']): {
                        'action': p['action'],
                        'dst': p['dst'],
                        'reason': p.get('reason'),
                    }
                    for p in plans
                },
            }
        raise SystemExit('\n'.join(errors))

    if dry_run:
        return {
            'project': str(root),
            'dryRun': True,
            'ok': True,
            'errors': [],
            'platforms': {
                str(p['platform']): {
                    'action': p['action'],
                    'dst': p['dst'],
                    'removeCount': len(p.get('removeManaged') or []),
                    'preserveModified': p.get('preserveModified') or [],
                    'preserveCustom': p.get('preserveCustom') or [],
                    'leftoverStages': [s.name for s in (p.get('stale') or [])],
                }
                for p in plans
            },
        }

    needs_backup = any(bool(p.get('removedModifiedWithForce')) for p in plans)
    session_backup_dir: Path | None = _prepare_backup_session(root) if needs_backup else None

    result_platforms: dict[str, object] = {}
    for p in plans:
        plat = str(p['platform'])
        folder = p['folder']
        platform_dir = p['platform_dir']
        assert isinstance(folder, Path) and isinstance(platform_dir, Path)
        cleaned_stale = _cleanup_stale_stages(folder)
        if p['action'] == 'missing':
            if cleaned_stale:
                try:
                    if folder.is_dir() and not any(folder.iterdir()):
                        folder.rmdir()
                    if platform_dir.is_dir() and not any(platform_dir.iterdir()):
                        platform_dir.rmdir()
                except OSError:
                    pass
                if not quiet:
                    print(f'Đã dọn thư mục tạm cài dở tại {folder}: {", ".join(cleaned_stale)}')
            if not quiet:
                print('Không có bản cài TemplateVid tại', p['dst'])
            result_platforms[plat] = {
                'action': 'missing',
                'dst': p['dst'],
                'removedCount': 0,
                'preservedFiles': [],
                'leftoverStagesCleaned': cleaned_stale,
            }
            continue

        dst = p['dst_path']
        assert isinstance(dst, Path)
        backup_dst: Path | None = None
        if p.get('removedModifiedWithForce'):
            assert session_backup_dir is not None
            backup_dst = session_backup_dir / plat
            shutil.copytree(dst, backup_dst, symlinks=True)
            if not quiet:
                print('Backup trước khi gỡ (--force):', backup_dst)

        remove_list = list(p['removeManaged'])
        for rel in remove_list:
            fp = dst / rel
            if fp.is_file() and not fp.is_symlink():
                fp.unlink()

        marker = dst / MARKER
        if marker.is_file() and not marker.is_symlink():
            marker.unlink()

        # Prune empty subdirectories inside dst bottom-up without touching preserved user files
        for sub in sorted((d for d in dst.rglob('*') if d.is_dir() and not d.is_symlink()), key=lambda x: len(x.parts), reverse=True):
            try:
                if not any(sub.iterdir()):
                    sub.rmdir()
            except OSError:
                pass

        dst_removed = False
        try:
            if dst.is_dir() and not any(dst.iterdir()):
                dst.rmdir()
                dst_removed = True
        except OSError:
            pass
        try:
            if folder.is_dir() and not any(folder.iterdir()):
                folder.rmdir()
        except OSError:
            pass
        try:
            if platform_dir.is_dir() and not any(platform_dir.iterdir()):
                platform_dir.rmdir()
        except OSError:
            pass

        preserved = sorted(list(p['preserveCustom']) + list(p['preserveModified']))
        if not quiet:
            if preserved:
                print(f'OK (đã gỡ {len(remove_list)} tệp quản lý; giữ nguyên {len(preserved)} tệp người dùng tại {dst})')
                for rel in preserved:
                    print('  Giữ lại:', rel)
            else:
                print(f'OK (đã gỡ {len(remove_list)} tệp quản lý) {dst}')

        result_platforms[plat] = {
            'action': 'uninstalled',
            'dst': str(dst),
            'removedCount': len(remove_list),
            'dstRemoved': dst_removed,
            'preservedFiles': preserved,
            'backup': str(backup_dst) if backup_dst else None,
            'leftoverStagesCleaned': cleaned_stale,
        }

    return {
        'project': str(root),
        'dryRun': False,
        'ok': True,
        'errors': [],
        'platforms': result_platforms,
    }


def install_all(
    root: Path,
    platforms: tuple[str, ...] = PLATFORMS,
    *,
    source: Path = src,
    force: bool = False,
    update_only: bool = False,
    quiet: bool = False,
) -> dict[str, str]:
    validate_source(source)
    source_files = _collect_source_hashes(source)
    manifest_text = json.dumps({'version': 2, 'files': source_files}, ensure_ascii=False, sort_keys=True)

    # Phase 1: Preflight all target platforms before mutating anything on disk
    plans = [
        _plan_platform(root, platform, source, source_files, manifest_text, force=force)
        for platform in platforms
    ]

    if update_only and all(p.action == 'install' for p in plans):
        raise SystemExit(
            f'Chưa có bản cài TemplateVid trong {root} để cập nhật. '
            'Hãy chạy install.py không kèm --update để cài lần đầu.'
        )

    for p in plans:
        cleaned = _cleanup_stale_stages(p.folder)
        if cleaned and not quiet:
            print(f'Đã dọn thư mục tạm cài dở tại {p.folder}: {", ".join(cleaned)}')

    active_plans = [p for p in plans if p.action in ('install', 'update')]
    needs_backup = any(p.action == 'update' for p in active_plans)

    if not active_plans:
        results: dict[str, str] = {}
        for p in plans:
            if p.action == 'unchanged' and not quiet:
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
            if not quiet:
                for rel in p.preserve_modified:
                    print('Giữ nguyên tệp đã chỉnh sửa riêng:', rel)
                print('OK (không thay đổi)', p.dst)
            results[p.platform] = 'unchanged'
        elif p.action == 'install':
            if not quiet:
                print('OK', p.dst)
            results[p.platform] = 'installed'
        elif p.action == 'update':
            if not quiet:
                print(
                    f'Khác biệt ({p.platform}): +{len(p.added)} thêm, ~{len(p.updated)} cập nhật, '
                    f'-{len(p.removed)} xóa'
                )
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


def _print_diff_report(report: dict[str, object]) -> None:
    print(f"TemplateVid Diff · dự án: {report['project']}")
    platforms_doc = report['platforms']
    assert isinstance(platforms_doc, dict)
    for plat, info in platforms_doc.items():
        assert isinstance(info, dict)
        counts = info['counts']
        assert isinstance(counts, dict)
        action = str(info['action'])
        print(
            f"  [{plat}] {action}: +{counts['added']} thêm, ~{counts['updated']} cập nhật, "
            f"-{counts['removed']} xóa, giữ {counts['preserveCustom']} tùy chỉnh / "
            f"{counts['preserveModified']} đã sửa, xung đột {counts['conflicts']}"
        )
        if info.get('leftoverStages'):
            print(f"    Thư mục tạm cài dở: {', '.join(info['leftoverStages'])}")
        for rel in (info.get('conflicts') or [])[:10]:
            print(f"    Xung đột: {rel}")
        if info.get('reason'):
            print(f"    Lý do: {info['reason']}")


def main(argv: list[str] | None = None) -> None:
    _configure_stdio()
    if sys.version_info < (3, 10):
        raise SystemExit(f'Cần Python 3.10 trở lên (hiện tại {sys.version_info.major}.{sys.version_info.minor}).')
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', type=Path, default=Path.cwd())
    parser.add_argument('--setup', action='store_true')
    parser.add_argument('--offline', action='store_true', help='Dùng chế độ ngoại tuyến khi kết hợp --setup')
    parser.add_argument('--cache-dir', type=Path, default=None, help='Thư mục bộ nhớ đệm ngoại tuyến cho --setup')
    parser.add_argument('--force', action='store_true', help='Ghi đè cả tệp managed đã được chỉnh sửa riêng trên bản V2 hợp lệ')
    parser.add_argument('--diff', '--dry-run', dest='dry_run', action='store_true', help='Chỉ kiểm tra khác biệt (hoặc mô phỏng gỡ) mà không ghi lên đĩa')
    parser.add_argument('--update', action='store_true', help='Cập nhật bản cài đã có kèm báo cáo khác biệt')
    parser.add_argument('--uninstall', action='store_true', help='Chỉ gỡ các tệp do TemplateVid quản lý, giữ nguyên tệp người dùng và Skill khác')
    parser.add_argument('--doctor', action='store_true', help='Chỉ chẩn đoán môi trường và dự án (không sửa tệp)')
    parser.add_argument('--json', action='store_true', dest='as_json', help='Xuất JSON cho --diff, --uninstall, --doctor')
    args = parser.parse_args(argv)

    if args.doctor and any((args.uninstall, args.update, args.setup, args.dry_run)):
        raise SystemExit('Không kết hợp --doctor với --uninstall, --update, --setup hoặc --diff.')
    if args.uninstall and any((args.update, args.setup)):
        raise SystemExit('Không kết hợp --uninstall với --update hoặc --setup.')
    if not args.project.exists():
        raise SystemExit(f'Thư mục dự án không tồn tại: {args.project}. Hãy tạo thư mục trước hoặc kiểm tra lại đường dẫn.')
    if not args.project.is_dir():
        raise SystemExit(f'Đường dẫn --project phải là thư mục: {args.project}')
    root = args.project.resolve(strict=True)

    if args.doctor:
        cmd = [sys.executable, '-B', '-X', 'utf8', str(src / 'scripts' / 'run.py'), 'doctor', '--project', str(root)]
        if args.as_json:
            cmd.append('--json')
        proc = subprocess.run(cmd, cwd=root)
        raise SystemExit(proc.returncode)

    try:
        if args.uninstall:
            report = uninstall_all(root, PLATFORMS, dry_run=args.dry_run, force=args.force, quiet=args.as_json)
            if args.as_json:
                print(json.dumps(report, ensure_ascii=False, indent=2))
            elif args.dry_run:
                print(f"TemplateVid Uninstall (dry-run) · dự án: {root}")
                pdoc = report['platforms']
                assert isinstance(pdoc, dict)
                for plat, info in pdoc.items():
                    assert isinstance(info, dict)
                    if info.get('reason'):
                        print(f"  [{plat}] {info['action']}: {info['reason']}")
                    else:
                        print(
                            f"  [{plat}] {info['action']}: sẽ gỡ {info.get('removeCount', 0)} tệp quản lý, "
                            f"giữ {len(info.get('preserveCustom') or [])} tùy chỉnh / "
                            f"{len(info.get('preserveModified') or [])} đã sửa"
                        )
            else:
                print('Đã giữ nguyên .templatevid/ (bộ nhớ đệm & bản sao lưu) và mọi tệp ngoài phạm vi quản lý.')
            if not report.get('ok', True):
                raise SystemExit(1)
            return

        if args.dry_run:
            report = diff_all(root, PLATFORMS, source=src, force=args.force)
            if args.as_json:
                print(json.dumps(report, ensure_ascii=False, indent=2))
            else:
                _print_diff_report(report)
            if not report['ok']:
                raise SystemExit(1)
            return

        results = install_all(root, PLATFORMS, source=src, force=args.force, update_only=args.update, quiet=args.as_json)
    except PermissionError as exc:
        raise SystemExit(
            f'Không có quyền ghi vào {root} ({exc.strerror or exc}). '
            'Hãy kiểm tra quyền thư mục hoặc chọn thư mục dự án khác.'
        ) from None
    except OSError as exc:
        raise SystemExit(f'Lỗi hệ thống tệp khi thao tác tại {root}: {exc.strerror or exc}') from None

    if args.setup:
        setup_cmd = [sys.executable, '-B', '-X', 'utf8', str(src / 'scripts' / 'run.py'), 'setup']
        if args.offline:
            setup_cmd.append('--offline')
        if args.cache_dir is not None:
            setup_cmd.extend(['--cache-dir', str(args.cache_dir)])
        try:
            subprocess.run(setup_cmd, cwd=root, check=True)
        except subprocess.CalledProcessError as exc:
            raise SystemExit(f'Cài thư viện dựng (run.py setup) thất bại (mã thoát {exc.returncode}). Kiểm tra thông báo ở trên.') from None
    if args.as_json:
        print(json.dumps({'project': str(root), 'ok': True, 'results': results}, ensure_ascii=False, indent=2))
    else:
        print('Mở lại dự án trong AI và gọi $templatevid hoặc /templatevid.')


if __name__ == '__main__':
    main()
