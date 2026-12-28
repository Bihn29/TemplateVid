import sys,subprocess as sp,io,json,zipfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import samples,packs
reg=samples.skill_profiles()
assert len(reg)==106
assert all(v['markdown'].count('## Dữ liệu đối chiếu ngoại tuyến')==1 for v in reg.values())
meta=json.loads(packs.read(packs.PACK/'templates.json'))
assert len(set(r['id'] for r in meta))==len(meta)==239
name,data=packs.archive('templatevid',reg,True)
with zipfile.ZipFile(io.BytesIO(data)) as z:
    assert not z.testzip()
    for f in ['install.py','SKILL.md','templates.json','Cai-TemplateVid.cmd','scripts/run.py','scripts/render.cjs','scripts/examples/titan.html','scripts/core/LICENSE']:
        assert 'templatevid/'+f in z.namelist()
    for r in meta:
        style=json.loads(z.read('templatevid/styles/'+r['id']+'.json'))
        assert style['id']==r['id'] and style['file']==r['file']
        assert z.read('templatevid/references/'+r['file'])
        assert r['id'] in r['file']
    assert not any('node_modules/' in f for f in z.namelist())
for query,expected in [('san khau giay','san-khau-giay'),('macbook-3d-showcase','macbook-3d-showcase')]:
    result=sp.check_output([sys.executable,'-B','-X','utf8',str(packs.PACK/'scripts/run.py'),'find',query]).decode()
    assert expected in result
print('OK 239 styles and master ZIP')
