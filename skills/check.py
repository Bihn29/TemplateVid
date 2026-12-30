import sys,subprocess as sp,json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'app'))
sys.path.insert(0,str(root/'skills'))
import samples,packs,validate_styles,sync_metadata
reg=samples.skill_profiles()
assert len(reg)==106
assert all(v['markdown'].count('## Dữ liệu đối chiếu ngoại tuyến')==1 for v in reg.values())
meta=json.loads(packs.read(packs.PACK/'templates.json'))
assert len(set(r['id'] for r in meta))==len(meta)==239
validate_styles.assert_valid_catalog(packs.PACK)
skill_md=packs.read(packs.PACK/'SKILL.md')
render_md=packs.read(packs.PACK/'scripts'/'RENDER.md')
assert 'styles/<id>.json' in skill_md and 'referenceDuration' in skill_md
assert 'tối đa 3 vòng' in skill_md and '--review' in skill_md and 'không ghi đè' in skill_md
assert 'guides/dao-dien.md' in skill_md and 'guides/hook-tieng-viet.md' in skill_md
assert 'loudnorm' in skill_md and 'subtitles.srt' in skill_md and 'thumbnail.jpg' in skill_md
assert 'tối đa 3 vòng' in render_md and 'static' in render_md and 'Không ghi đè' in render_md
assert 'loudnorm' in render_md and 'subtitles.vtt' in render_md and 'reflow.js' in render_md
for req_rel in (
    'demos.json',
    'LICENSE',
    'LICENSE-TemplateVid.txt',
    'THIRD_PARTY_NOTICES.md',
    'guides/dao-dien.md',
    'guides/hook-tieng-viet.md',
    'guides/demo-doc-lap-va-kiem-ke.md',
    'scripts/demos.py',
    'scripts/template_search.py',
    'scripts/mcp_launcher.cjs',
    'scripts/mcp_server.py',
    'scripts/studio_app.html',
    'scripts/subtitles.py',
    'scripts/storyboard.py',
    'scripts/thumbnail.py',
    'scripts/core/runtime/reflow.js',
    'scripts/core/runtime/cinema.js',
    'scripts/core/runtime/cinema-fx.js',
    'scripts/core/runtime/glb-loader.js',
    'scripts/core/runtime/primitives.js',
    'scripts/core/runtime/shaders.js',
    'scripts/core/runtime/sketch-fx.js',
    'demos/LICENSE',
):
    p=packs.PACK/req_rel
    assert p.is_file() and not p.is_symlink() and p.stat().st_size>0, f'Missing {req_rel}'
# Anti-drift check: synced notices inside self-contained Skill must match repo root exactly
for root_name, skill_name in (('LICENSE', 'LICENSE-TemplateVid.txt'), ('THIRD_PARTY_NOTICES.md', 'THIRD_PARTY_NOTICES.md')):
    root_text = packs.read(root / root_name).replace('\r\n', '\n')
    skill_text = packs.read(packs.PACK / skill_name).replace('\r\n', '\n')
    assert root_text == skill_text, f'Notice drift between {root_name} and skills/templatevid/{skill_name}'
ev_lic_base = packs.read(packs.PACK / 'LICENSE').replace('\r\n', '\n')
assert 'Crazy Mei' in ev_lic_base and 'MIT License' in ev_lic_base
for ev_copy in ('scripts/core/LICENSE', 'demos/LICENSE'):
    assert packs.read(packs.PACK / ev_copy).replace('\r\n', '\n') == ev_lic_base, f'explainer-video LICENSE drift in {ev_copy}'
notices_text = packs.read(root / 'THIRD_PARTY_NOTICES.md')
for marker in ('Bihn29', 'Crazy Mei', 'Mã nguồn', 'Tài sản', 'Phông chữ', 'Dữ liệu'):
    assert marker in notices_text, f'THIRD_PARTY_NOTICES.md missing required marker: {marker}'
assert 'demos.json' in skill_md and 'demos.py' in skill_md and 'guides/demo-doc-lap-va-kiem-ke.md' in skill_md
# Verify every relative guide/script path referenced in SKILL.md exists inside skills/templatevid/
for rel_ref in sorted(set(re.findall(r'\b((?:guides|scripts)/[A-Za-z0-9_./-]+\.(?:md|py|js|cjs))\b', skill_md))):
    target = packs.PACK / rel_ref
    assert target.is_file() and target.stat().st_size > 0, f'SKILL.md references missing file: {rel_ref}'
# Verify single-source version (package.json), 5 manifests, MCP serverInfo/tools, and synced docs
sync_facts = sync_metadata.assert_metadata_synced(root)
manifest_docs = {}
for m_rel in ('plugin.json', '.claude-plugin/plugin.json', '.claude-plugin/marketplace.json', '.cursor-plugin/plugin.json', 'package.json'):
    mp = root / m_rel
    assert mp.is_file(), f'Missing manifest: {m_rel}'
    manifest_docs[m_rel] = json.loads(mp.read_text(encoding='utf-8-sig'))
expected_version = manifest_docs['package.json'].get('version')
assert isinstance(expected_version, str) and expected_version == sync_facts.version
for m_rel in ('plugin.json', '.claude-plugin/plugin.json', '.cursor-plugin/plugin.json', 'package.json'):
    assert manifest_docs[m_rel].get('version') == expected_version, f'{m_rel} version mismatch: {manifest_docs[m_rel].get("version")!r}'
assert manifest_docs['.claude-plugin/plugin.json'].get('skills') == './skills/'
assert manifest_docs['.cursor-plugin/plugin.json'].get('skills') == ['./skills/templatevid']
mkt_plugins = manifest_docs['.claude-plugin/marketplace.json'].get('plugins') or []
assert any(
    isinstance(p, dict)
    and p.get('name') == 'templatevid'
    and p.get('source') == './'
    and p.get('version') == expected_version
    for p in mkt_plugins
), 'marketplace.json missing templatevid plugin with synced version'
banned_word='vie'+'neu'
for check_rel in ('SKILL.md','scripts/RENDER.md','guides/dao-dien.md','guides/hook-tieng-viet.md','guides/demo-doc-lap-va-kiem-ke.md','scripts/demos.py','scripts/audio.py','scripts/subtitles.py','scripts/storyboard.py','scripts/thumbnail.py','scripts/run.py','scripts/render.cjs','scripts/core/runtime/reflow.js'):
    content_lc=packs.read(packs.PACK/check_rel).lower()
    assert banned_word not in content_lc, f'Unexpected removed reference in {check_rel}'
sys.path.insert(0,str(packs.PACK/'scripts'))
import demos as tv_demos, mcp_server as tv_mcp
tv_demos.assert_valid_demo_registry(packs.PACK)
mcp_inst = tv_mcp.MCPServer()
mcp_init = mcp_inst.handle_message({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2024-11-05', 'capabilities': {}}})
assert mcp_init['result']['serverInfo']['version'] == expected_version, 'MCP serverInfo.version drift'
mcp_tools_resp = mcp_inst.handle_message({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list', 'params': {}})
assert tuple(t['name'] for t in mcp_tools_resp['result']['tools']) == sync_facts.mcp_tools, 'MCP tools/list drift'
demo_chk=sp.check_output([sys.executable,'-B','-X','utf8',str(packs.PACK/'scripts/demos.py'),'check']).decode('utf-8')
assert 'OK 239' in demo_chk, demo_chk
name,data=packs.archive('templatevid',reg,True)
stats=packs.validate_public_zip(data,expect_master=True)
assert stats['styles']==239 and stats['references']==239
_,single_demo_zip=packs.archive('Y9O-YpKYCRE',reg,True)
packs.validate_public_zip(single_demo_zip,expect_master=False)
_,single_slim_zip=packs.archive('Y9O-YpKYCRE',reg,False)
packs.validate_public_zip(single_slim_zip,expect_master=False)
_,single_slug_zip=packs.archive('vox-halftone',reg,False)
packs.validate_public_zip(single_slug_zip,expect_master=False)
for query,expected in [('san khau giay','san-khau-giay'),('macbook-3d-showcase','macbook-3d-showcase')]:
    result=sp.check_output([sys.executable,'-B','-X','utf8',str(packs.PACK/'scripts/run.py'),'find',query]).decode()
    assert expected in result
print('OK 239 styles, demos registry, and master ZIP (P1+P2 verified)')
