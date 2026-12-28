"""Install the master skill into project-local discovery folders only."""
import argparse,shutil,tempfile,subprocess,sys
from pathlib import Path
src=Path(__file__).resolve().parent
def install(root,platform):
    folder=root/platform/'skills'
    if not folder.resolve().is_relative_to(root):raise SystemExit('Thư mục đích nằm ngoài dự án.')
    folder.mkdir(parents=True,exist_ok=True)
    dst=folder/'templatevid'
    if dst.resolve()==src:return
    if dst.exists() or dst.is_symlink():
        if not (dst/'.templatevid-install').is_file() or dst.is_symlink():raise SystemExit('Đã có Skill riêng. Hãy sao lưu trước khi cài: '+str(dst))
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        new=Path(tmp)/'templatevid'
        new.mkdir()
        for f in ['SKILL.md','templates.json','index.md','LICENSE-explainer-video.txt','LICENSE','LICENSE-TemplateVid.txt','THIRD_PARTY_NOTICES.md']:
            if (src/f).is_file():shutil.copyfile(src/f,new/f)
        if (src.parent.parent/'packs.py').is_file():
            for f,d in [('LICENSE','LICENSE-TemplateVid.txt'),('THIRD_PARTY_NOTICES.md','THIRD_PARTY_NOTICES.md')]:
                shutil.copyfile(src.parent.parent/f,new/d)
        for foldername in ['references','scripts','styles']:
            shutil.copytree(src/foldername,new/foldername,ignore=shutil.ignore_patterns('__pycache__','*.pyc','node_modules'))
        (new/'.templatevid-install').write_text('1',encoding='utf8')
        if dst.exists():
            backup=root/'.templatevid'/'backups'
            backup.mkdir(parents=True,exist_ok=True)
            old=Path(tempfile.mkdtemp(dir=backup))/platform
            dst.rename(old)
            print('Backup:',old)
        new.rename(dst)
    print('OK',dst)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--project',type=Path,default=Path.cwd())
    parser.add_argument('--setup',action='store_true')
    args=parser.parse_args()
    root=args.project.resolve(strict=True)
    if not (src/'SKILL.md').exists() or len(list((src/'references').glob('*.md')))!=239:
        raise SystemExit('Cần gói Skill tổng đã giải nén đủ 239 mẫu.')
    for platform in ['.agents','.claude']:install(root,platform)
    if args.setup:
        subprocess.run([sys.executable,'-B',str(src/'scripts'/'run.py'),'setup'],cwd=root,check=True)
    print('Mở lại dự án trong AI và gọi $templatevid hoặc /templatevid.')
