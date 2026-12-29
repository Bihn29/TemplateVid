import sys,subprocess as sp,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'app'))
sys.path.insert(0,str(root/'skills'))
import samples,packs,validate_styles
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
    'guides/dao-dien.md',
    'guides/hook-tieng-viet.md',
    'guides/demo-doc-lap-va-kiem-ke.md',
    'scripts/demos.py',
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
    assert p.is_file() and p.stat().st_size>0, f'Missing {req_rel}'
assert 'demos.json' in skill_md and 'demos.py' in skill_md and 'guides/demo-doc-lap-va-kiem-ke.md' in skill_md
banned_word='vie'+'neu'
for check_rel in ('SKILL.md','scripts/RENDER.md','guides/dao-dien.md','guides/hook-tieng-viet.md','guides/demo-doc-lap-va-kiem-ke.md','scripts/demos.py','scripts/audio.py','scripts/subtitles.py','scripts/storyboard.py','scripts/thumbnail.py','scripts/run.py','scripts/render.cjs','scripts/core/runtime/reflow.js'):
    content_lc=packs.read(packs.PACK/check_rel).lower()
    assert banned_word not in content_lc, f'Unexpected removed reference in {check_rel}'
sys.path.insert(0,str(packs.PACK/'scripts'))
import demos as tv_demos
tv_demos.assert_valid_demo_registry(packs.PACK)
demo_chk=sp.check_output([sys.executable,'-B','-X','utf8',str(packs.PACK/'scripts/demos.py'),'check']).decode('utf-8')
assert 'OK 239' in demo_chk, demo_chk
name,data=packs.archive('templatevid',reg,True)
stats=packs.validate_public_zip(data,expect_master=True)
assert stats['styles']==239 and stats['references']==239
_,single_demo_zip=packs.archive('Y9O-YpKYCRE',reg,True)
packs.validate_public_zip(single_demo_zip,expect_master=False)
for query,expected in [('san khau giay','san-khau-giay'),('macbook-3d-showcase','macbook-3d-showcase')]:
    result=sp.check_output([sys.executable,'-B','-X','utf8',str(packs.PACK/'scripts/run.py'),'find',query]).decode()
    assert expected in result
print('OK 239 styles, demos registry, and master ZIP (P1+P2 verified)')
