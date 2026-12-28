"""Portable skill packs. Only package curated local documents, never media."""
from pathlib import Path
import json, zipfile, io, re
ROOT=Path(__file__).resolve().parent
PACK=ROOT/'skills'/'templatevid'
MASTER='templatevid'

def read(p):
    return p.read_text('utf-8-sig')

def demo_path():
    local=ROOT/'work'/'review'/'demo.html'
    return local if local.is_file() else PACK/'demo.html'

def index():
    return json.loads(read(PACK/'catalog.json'))

def content(row):
    if not re.fullmatch('[a-z0-9-]+',row['slug']):raise ValueError(row['slug'])
    return read(PACK/'references'/(row['slug']+'.md'))

def archive(key,profiles,full=False):
    rows=index()
    by_id={r['slug']:r for r in rows}
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
        def add(path,data): z.writestr(name+'/'+path,data)
        if key==MASTER:
            name=MASTER
            add('SKILL.md',read(PACK/'SKILL.md'))
            add('LICENSE-TemplateVid.txt',read(ROOT/'LICENSE'))
            add('THIRD_PARTY_NOTICES.md',read(ROOT/'THIRD_PARTY_NOTICES.md'))
            add('index.md',read(PACK/'index.md'))
            for f in ('templates.json','install.py','Cai-TemplateVid.cmd'):
                add(f,read(PACK/f))
            for f in sorted((PACK/'scripts').rglob('*')):
                if f.is_file() and not set(f.parts).intersection({'node_modules','__pycache__','.templatevid'}) and (f.name=='LICENSE' or f.suffix in {'.js','.cjs','.json','.md','.py','.html'}):
                    add(f.relative_to(PACK).as_posix(),read(f))
            for style in sorted((PACK/'styles').glob('*.json')):
                add('styles/'+style.name,read(style))
            for k,s in profiles.items():add('references/'+s['name']+'.md',s['markdown'])
            for row in rows:add('references/'+row['slug']+'.md',content(row))
        elif key in profiles:
            name=profiles[key]['name']
            add('SKILL.md',profiles[key]['markdown'])
            if full:
                for row in rows:
                    if row['match']==key:add('references/'+row['slug']+'.md',content(row))
        elif key in by_id:
            name='tv-'+key
            add('SKILL.md',content(by_id[key]))
        else:return None
        if full:
            add('guides/Doi-giong-doc.html',read(ROOT/'ui'/'Doi-giong-doc.html'))
        if full and key in (MASTER,'Y9O-YpKYCRE'):
            add('examples/quạ-và-bình-nước.html',read(demo_path()))
        if full or key not in profiles:add('LICENSE-explainer-video.txt',read(PACK/'LICENSE'))
    return name,buf.getvalue()
