"""Build a public gallery from an explicit allowlist. No local recordings."""
from pathlib import Path
import json, re, shutil

root=Path(__file__).resolve().parents[1]
source=root/'skills'/'templatevid'
out=root/'dist'
if out.exists() or out.is_symlink():
    raise SystemExit('dist already exists. Move the previous build before rebuilding.')
rows=json.loads((source/'templates.json').read_text('utf8'))
assert len(rows)==239
docs_files=['index.html','site.css','site.js','logo.svg','og-cover.png','robots.txt','sitemap.xml','llms.txt']
assets={f:root/'docs'/f for f in docs_files}
assets.update({f:source/f for f in ['templates.json','demo.html','LICENSE']})
assets.update({f:root/f for f in ['THIRD_PARTY_NOTICES.md','README.md']})
assets['LICENSE-TemplateVid.txt']=root/'LICENSE'
for row in rows:
    assert re.fullmatch(r'[a-z0-9-]+[.]md',row['file'])
    f='references/'+row['file']
    assets[f]=source/f
    sf='styles/'+row['id']+'.json'
    assets[sf]=source/sf
for name,path in assets.items():
    assert path.resolve().is_relative_to(root) and not path.is_symlink()
    assert path.stat().st_size<1000000,name
    if path.suffix.lower()=='.png':
        assert path.read_bytes().startswith(b'\x89PNG\r\n\x1a\n'),name
    else:
        assert not re.search(r'data:(audio|video)/',path.read_text('utf8'),re.I),name
for name,path in assets.items():
    dest=out/name
    dest.parent.mkdir(exist_ok=True,parents=True)
    shutil.copyfile(path,dest)
(out/'.nojekyll').write_text('',encoding='utf8')
print('Public gallery:',len(rows),'styles')