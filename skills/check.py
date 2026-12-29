import sys,subprocess as sp,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'app'))
import samples,packs
reg=samples.skill_profiles()
assert len(reg)==106
assert all(v['markdown'].count('## Dữ liệu đối chiếu ngoại tuyến')==1 for v in reg.values())
meta=json.loads(packs.read(packs.PACK/'templates.json'))
assert len(set(r['id'] for r in meta))==len(meta)==239
name,data=packs.archive('templatevid',reg,True)
stats=packs.validate_public_zip(data,expect_master=True)
assert stats['styles']==239 and stats['references']==239
_,single_demo_zip=packs.archive('Y9O-YpKYCRE',reg,True)
packs.validate_public_zip(single_demo_zip,expect_master=False)
for query,expected in [('san khau giay','san-khau-giay'),('macbook-3d-showcase','macbook-3d-showcase')]:
    result=sp.check_output([sys.executable,'-B','-X','utf8',str(packs.PACK/'scripts/run.py'),'find',query]).decode()
    assert expected in result
print('OK 239 styles and master ZIP')
