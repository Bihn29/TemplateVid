"""TemplateVid CLI for agents. The agent authors the visual scene and timeline."""
import argparse,json,os,shutil,subprocess as sp,sys,unicodedata,math
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
def fail(msg):raise SystemExit(msg)
def parse(path):return json.loads(path.read_text('utf-8-sig'))
def norm(s):return ''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('đ','d')) if not unicodedata.combining(c))
def deps():
    return [name for name in ('node','npm','ffmpeg','ffprobe') if not shutil.which(name)]
def call(cmd,**kw):
    return sp.run(cmd,check=True,**kw)
def main():
    a=argparse.ArgumentParser()
    a.add_argument('action',choices=['find','check','setup','review','render'])
    a.add_argument('value',nargs='?',default='')
    a.add_argument('--out',type=Path)
    a.add_argument('--setup',action='store_true',help='Install pinned dependencies locally if missing')
    args=a.parse_args()
    if args.action=='find':
        q=norm(args.value)
        rows=parse(BASE/'templates.json')
        hits=[r for r in rows if q==r['id'] or q==norm(r['name'])]
        if not hits:
            hits=[r for r in rows if all(word in norm(' '.join(r.values())).replace('-',' ') for word in q.replace('-',' ').split())]
        if not hits:fail('Không tìm thấy mẫu. Thử từ khóa ngắn hơn.')
        for row in hits[:12]:print(row['id'],row['name'],row['group'],sep=' | ')
        return
    if deps():fail('Cần bổ sung '+', '.join(deps())+'. Kiểm tra PATH hoặc dùng công cụ dựng sẵn có.')
    root=Path.cwd()/'.templatevid'
    cache=root/'cache'
    cache.mkdir(exist_ok=True,parents=True)
    os.environ.update(TEMP=str(cache),TMP=str(cache),TMPDIR=str(cache),npm_config_cache=str(cache/'npm'),PLAYWRIGHT_BROWSERS_PATH=str(cache/'browsers'))
    for f in ('package.json','package-lock.json'):shutil.copyfile(HERE/f,root/f)
    expected=parse(root/'package.json')['dependencies']
    ready=all((root/'node_modules'/n/'package.json').is_file() and parse(root/'node_modules'/n/'package.json')['version']==v for n,v in expected.items())
    setup=args.action=='setup' or args.setup
    if not ready:
        if not setup:fail('Chưa có thư viện dựng. Dùng setup hoặc thêm --setup cho lần đầu.')
        call([shutil.which('npm'),'ci','--ignore-scripts','--no-audit','--no-fund'],cwd=root)
    cmd=[shutil.which('node'),str(HERE/'render.cjs'),str(root)]
    if args.action in ('check','setup'):
        call(cmd+['setup' if setup else 'check'])
        return
    path=Path(args.value).resolve()
    if not path.is_file():fail('Thiếu tệp dự án JSON.')
    job=parse(path)
    if not any(r['id']==job.get('template') for r in parse(BASE/'templates.json')):fail('Mã mẫu không có trong templates.json.')
    style=parse(BASE/'styles'/(job['template']+'.json'))
    job['style']=style
    out=(args.out or Path('outputs')/path.stem).resolve()
    out.mkdir(parents=True,exist_ok=True)
    if args.action=='render' and (out/'video.mp4').exists():fail('Đã có video.mp4. Chọn --out khác để giữ bản cũ.')
    sys.path.insert(0,str(HERE))
    import audio as tv_audio
    tv_audio.prepare_audio(job,path.parent,out)
    seconds=job['seconds']
    if not (0<seconds<=3600 and math.isfinite(seconds)):fail('Thời lượng không hợp lệ.')
    if job.get('fps',30) not in (24,25,30,50,60):fail('Sai FPS.')
    aspect=job.get('aspect','9:16')
    if aspect not in ('9:16','16:9'):fail('Chọn 9:16 hoặc 16:9.')
    w,h=(1080,1920) if aspect=='9:16' else (1920,1080)
    job.setdefault('width',w);job.setdefault('height',h)
    if not all(type(job[k]) is int and 180<=job[k]<=3840 and job[k]%2==0 for k in ('width','height')) or job['width']*h!=job['height']*w:fail('Sai kích thước khung hình.')
    starts=[s['start'] for s in job['scenes']]
    if not starts or starts[0]!=0 or starts!=sorted(set(starts)) or not all(0<=t<seconds for t in starts):fail('Mốc cảnh phải tăng dần từ 0 và nhỏ hơn thời lượng.')
    for key in ('html','audio'):
        if key=='audio' and not job.get(key):continue
        f=Path(job[key]) if Path(job[key]).is_absolute() else (path.parent/job[key]).resolve()
        if not f.is_file():fail('Thiếu '+str(f))
        job[key]=str(f)
    def inspect(f):
        return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_type','-of','json',str(f)]))
    if job.get('audio'):
        info=inspect(job['audio'])
        if not any(s['codec_type']=='audio' for s in info['streams']):fail('Không tìm thấy đường âm thanh.')
        if float(info['format']['duration'])>seconds+.05:fail('Lời dài hơn phim. Căn lại cảnh để giữ đủ lời.')
    job['aspect']=aspect
    job['fps']=job.get('fps',30)
    job['out']=str(out)
    if setup:call(cmd+['setup'])
    call(cmd+[args.action],input=json.dumps(job).encode())
    if args.action=='render':
        f=out/'video.mp4'
        info=inspect(f)
        kinds={s['codec_type'] for s in info['streams']}
        if 'video' not in kinds or ('audio' not in kinds and job.get('audio')) or abs(float(info['format']['duration'])-seconds)>.11:fail('Kiểm tra lại đường hình, tiếng và thời lượng.')
        call(['ffmpeg','-v','error','-xerror','-i',str(f),'-f','null','-'])
        print(f,info['format']['duration'],'s',sorted(kinds))
    else:print('Đang chờ duyệt tại',out)
if __name__=='__main__':main()
