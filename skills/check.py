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
assert 'tối đa 3 vòng' in render_md and 'static' in render_md and 'Không ghi đè' in render_md
name,data=packs.archive('templatevid',reg,True)
stats=packs.validate_public_zip(data,expect_master=True)
assert stats['styles']==239 and stats['references']==239
_,single_demo_zip=packs.archive('Y9O-YpKYCRE',reg,True)
packs.validate_public_zip(single_demo_zip,expect_master=False)
for query,expected in [('san khau giay','san-khau-giay'),('macbook-3d-showcase','macbook-3d-showcase')]:
    result=sp.check_output([sys.executable,'-B','-X','utf8',str(packs.PACK/'scripts/run.py'),'find',query]).decode()
    assert expected in result
print('OK 239 styles and master ZIP')