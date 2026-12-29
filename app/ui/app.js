const icons={
video:'M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2 M10 9l5 3-5 3z',
layers:'M2 7l10-5 10 5-10 5z M2 12l10 5 10-5M2 17l10 5 10-5',
bookmark:'M6 3h12a1 1 0 0 1 1 1v17l-7-5-7 5V4a1 1 0 0 1 1-1Z',
download:'M12 3v12m-5-5 5 5 5-5M4 15v4q0 2 2 2h12q2 0 2-2v-4',
book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5Q17 3 12 6v14',
search:'M18 10a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0m-2 5.5L22 22',
grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
play:'M6 3L21 12L6 21Z',close:'M6 6l12 12M6 18L18 6',next:'M9 5l7 7-7 7',up:'M5 15l7-7 7 7',
copy:'M10 8h9q2 0 2 2v9q0 2-2 2h-9q-2 0-2-2v-9q0-2 2-2M4 16q-1 0-1-2V5q0-2 2-2h9q2 0 2 2',
film:'M3 10h18v9q0 2-2 2H5q-2 0-2-2zM3 10 2 6l18-4 1 4zM7 5l3 3m3-5 3 4',
magic:'M10 5q0 8 8 8-8 0-8 8 0-8-8-8 8 0 8-8zM18 2v6m-3-3h6M20 17v4m-2-2h4',
shop:'M4 8h16l1 13H3zM8 10V6a4 4 0 0 1 8 0v4',
home:'M2 11 12 3l10 8M5 9v12h5v-7h4v7h5V9',
user:'M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21q0-7 8-7t8 7',
pen:'M3 21l1-6L17 2l5 5L9 20zM14 5l5 5M4 15l5 5',
photo:'M3 4h18v16H3zM4 18l7-7 4 4 2-2 4 4M9 8a1 1 0 1 1-2 0 1 1 0 0 1 2 0',
swap:'M2 8h19l-5-5m6 13H3l5 5',
world:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2q-8 10 0 20 8-10 0-20',
leaf:'M20 3Q2 4 5 16Q21 24 20 3zM3 21l11-11',
news:'M5 5h16v14q0 2-2 2H4q-2 0-2-2V9h3v11M9 9h8M9 13h8M9 17h5',
star:'M12 2l3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1z',
cup:'M7 3h10v6a5 5 0 0 1-10 0zM7 5H3q0 7 5 7m9-7h4q0 7-5 7m-4 2v6m-5 1h10',
heart:'M12 21Q-3 10 4 5q4-3 8 2 4-5 8-2 7 5-8 16z',
chart:'M4 19V9M10 19V5M16 19v-7M22 19H2',
plane:'M2 11l20-8-8 19-3-8zM11 14 22 3',
car:'M3 17v-5l3-6h12l3 6v5zM4 11h16M6 14h2m8 0h2M5 17v3m14-3v3',
screen:'M2 4h20v13H2zM12 17v4m-5 0h10'}
const icon=k=>'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path class="'+(k==='bookmark'?'flag':'')+'" d="'+(icons[k]||icons.grid)+'" '+(k==='play'?'fill="currentColor"':'')+'/></svg>'
document.querySelectorAll('[data-icon]').forEach(el=>el.insertAdjacentHTML('afterbegin',icon(el.dataset.icon)))
const page=location.pathname==='/explainer'?'styles':location.pathname==='/saved'?'saved':'home'
const get=id=>document.getElementById(id),gallery=document.querySelector('main'),dialog=document.querySelector('dialog')
const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replaceAll('đ','d').replaceAll('Đ','D').toLowerCase()
const mk=(tag,cl='',txt='')=>{const el=document.createElement(tag);el.className=cl;el.textContent=txt;return el}
const find=get('find'),topic=get('topic'),source=get('source')
const expanded=new Set()
let items=[],saved=new Set(),active,timer
const sideIcons='film magic shop home user pen photo swap world leaf news star cup heart chart plane car book screen'.split(' ')
const styleIcons='shop video screen film world layers book pen'.split(' ')
get(page).setAttribute('aria-current','page')
get('sideName').textContent=page==='styles'?'Nhóm phong cách':'Chủ đề'
get('title').textContent={home:'Thư viện video',styles:'Phong cách bổ sung',saved:'Đã lưu'}[page]
document.title=get('title').textContent+' | TemplateVid'
const count=mk('small');get('title').append(count)
function toast(t){clearTimeout(timer);get('toast').hidden=false;get('toast').textContent=t;timer=setTimeout(()=>get('toast').hidden=true,2300)}
function mark(b,v){
 b.innerHTML=icon('bookmark')
 b.setAttribute('aria-pressed',saved.has(v.video))
 b.title=(saved.has(v.video)?'Bỏ lưu ':'Lưu ')+v.name
 b.setAttribute('aria-label',b.title)
 b.onclick=async()=>{
  const add=!saved.has(v.video)
  b.disabled=true
  try{
   const res=await fetch('/favorites',{method:'POST',headers:{'X-Studio':'1'},body:JSON.stringify({id:v.video,add})})
   if(!res.ok)throw Error()
   saved=new Set(await res.json())
   mark(b,v);if(page==='saved')render();else get('totalSaved').textContent=saved.size||'';if(dialog.open&&page!=='saved')render();toast(add?'Đã lưu '+v.name:'Đã bỏ lưu '+v.name)
  }catch{toast('Không lưu được. Hãy kiểm tra quyền ghi thư mục dự án.')}
  finally{b.disabled=false}
 }
}
function palette(v){
 const sw=mk('span','swatch')
 for(const col of v.colors){let b=mk('b');b.style.backgroundColor=col;sw.append(b)}
 return sw
}
async function loadSkill(v){
 if(v.skill?.markdown)return v.skill
 if(!v.extra)throw Error()
 const r=await fetch('/style/'+v.video)
 if(!r.ok)throw Error()
 const markdown=await r.text()
 return v.skill={markdown,name:markdown.match(/^name: (.+)$/m)?.[1]||'tv-'+v.video}
}
function shortCall(v,topic='',review=false,platform='Codex'){
 const slug=v.extra?v.slug:v.skill.name.replace(/^vidai-/,'')
 const name=platform==='Claude Code'?'/templatevid':platform==='Antigravity'?'Dùng Skill templatevid':'$templatevid'
 return name+' --template '+slug+(review?' --review':'')+' '+(topic.trim()||'[Chủ đề video]')
}
function syncCall(){
 if(!active?.skill)return
 get('call').value=shortCall(active,get('idea').value,get('review').checked,get('platform').value)
 get('copyResult').textContent=''
}
get('idea').oninput=syncCall
get('review').onchange=syncCall
get('callButton').onclick=async()=>{
 try{
   await navigator.clipboard.writeText(get('call').value)
   get('copyResult').textContent=get('idea').value.trim()?'Đã sao chép lệnh. Dán vào AI đã cài TemplateVid.':'Đã sao chép. Thay [Chủ đề video] bằng nội dung của bạn.'
 }catch{get('call').select();get('copyResult').textContent='Nhấn Ctrl+C để sao chép câu lệnh.'}
}
async function fastCopy(v,b){
 b.disabled=true
 try{
 try{await navigator.clipboard.writeText(shortCall(v));toast('Đã sao chép lệnh. Thay [Chủ đề video] trong AI.')}
 catch{await preview(v);get('call').select();get('copyResult').textContent='Nhấn Ctrl+C để sao chép.'}
 }catch{toast('Không đọc được Skill. Hãy thử mở lại mẫu.')}
 finally{b.disabled=false}
}
function artwork(v){
 const tile=mk('span','art')
 const colors=v.colors.filter(c=>/^#[0-9a-f]{6}$/i.test(c))
 if(colors.length<3)return palette(v)
 const seed=[...v.video].reduce((t,x)=>t+x.charCodeAt(0),0)
 const c=i=>colors[i%colors.length]
 let paths='',mode=seed%6
 for(let i=0;i<7;i++){
   const x=i*62-42, y=(i*37+seed)%66,fill=c(i+2)
   paths+=[
    '<rect x="'+x+'" y="-70" rx="32" width="108" height="300" transform="rotate(34 '+x+' 70)" fill="'+fill+'"/>',
    '<circle cx="'+(120+seed%140)+'" cy="134" r="'+(246-i*37)+'" fill="'+fill+'"/>',
    '<path d="M'+x+' 150v-'+(y+30)+'l62 -48v180Z" fill="'+fill+'"/>',
    '<rect x="'+x+'" y="'+(y-12)+'" width="122" height="146" rx="28" fill="'+fill+'"/>',
    '<path d="M'+x+' -20q108 50 0 95t0 90h100V-20Z" fill="'+fill+'"/>',
    '<circle cx="'+(x+45)+'" cy="'+(i%2?40:98)+'" r="68" fill="'+fill+'"/>'
   ][mode]
 }
 tile.innerHTML='<svg width="100%" height="100%" viewBox="0 0 400 140" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><rect width="400" height="140" fill="'+c(0)+'"/>'+paths+'</svg>'
 return tile
}
function card(v){
 const item=mk('article',v.extra?'styleItem':'')
 const cover=mk('button','cover'),heart=mk('button','heart'),title=mk('button','title',v.name),fast=mk('button','fast')
 cover.setAttribute('aria-label','Xem '+v.name)
 if(v.preview){
   const frame=mk('video','still')
   frame.muted=true;frame.playsInline=true;frame.preload='metadata';frame.src=v.preview+'#t=17.5'
   frame.onerror=()=>frame.replaceWith(artwork(v))
   cover.append(frame)
 }else if(v.extra||v.cover===false)cover.append(artwork(v))
 else{
  const img=new Image();img.alt='';img.loading='lazy';img.src='/covers/'+v.video
  img.onerror=()=>img.replaceWith(palette(v));cover.append(img)
 }
 if(!v.extra||v.preview){
 const time=mk('span','time',v.extra?(v.status||'Xem thử'):v.local?v.duration:'Thiếu tệp')
 if(v.local)time.insertAdjacentHTML('afterbegin',icon('play'))
 cover.append(time)
 }
 cover.onclick=title.onclick=()=>preview(v)
 mark(heart,v)
 fast.title='Sao chép lệnh nhanh cho '+v.name;fast.setAttribute('aria-label',fast.title)
 fast.innerHTML=icon('copy');fast.onclick=()=>fastCopy(v,fast)
 const row=mk('div','row');row.append(title,fast)
 item.append(cover,heart,row)
 if(v.extra)item.append(mk('small','',v.match?'Biến thể của '+v.base:v.en))
 return item
}
function optionList(){
 const types=page==='home'?{'':'Tất cả nguồn',local:'Trên máy',missing:'Thiếu tệp'}:page==='styles'?{'':'Tất cả loại',preview:'Có video',new:'Mẫu mới',variant:'Biến thể'}:{'':'Tất cả loại',original:'Video mẫu',extra:'Phong cách'}
 for(const [value,label] of Object.entries(types))source.add(new Option(label,value))
}
function render(){
 const q=norm(find.value.trim()),filter=source.value
 get('totalSaved').textContent=saved.size||''
 const base=items.filter(v=>(page!=='saved'||saved.has(v.video))&&(!filter||({local:v.local,missing:!v.local,preview:!!v.preview,new:!v.match,variant:!!v.match,original:!v.extra,extra:v.extra})[filter])&&v.terms.includes(q))
 const groups=[...new Set(items.map(v=>v.category))]
 const chosen=topic.value
 const list=base.filter(v=>!chosen||chosen===v.category)
 count.textContent=list.length
 const all=page==='styles'?'Tất cả nhóm':'Tất cả chủ đề'
 get('topics').replaceChildren();topic.replaceChildren()
 for(const [i,key] of ['',...groups].entries()){
  const n=key?base.filter(v=>v.category===key).length:base.length
  if(page==='saved'&&key&&!items.some(v=>saved.has(v.video)&&v.category===key)&&chosen!==key)continue
  const txt=key||all
  topic.add(new Option(txt,key,false,key===chosen))
  const b=mk('button')
  b.innerHTML=icon(i?(page==='styles'?styleIcons:sideIcons)[i-1]:'grid')
  b.append(document.createTextNode(txt),mk('small','',n))
  b.setAttribute('aria-pressed',key===chosen)
  b.onclick=()=>{topic.value=key;resetView();get('topics').children[[...topic.options].findIndex(o=>o.value===key)]?.focus({preventScroll:true})}
  get('topics').append(b)
 }
 gallery.replaceChildren()
 for(const key of groups){
  const arr=list.filter(v=>v.category===key).sort((a,b)=>b.rank-a.rank)
  if(!arr.length)continue
  const section=mk('section'),head=mk('div','heading'),grid=mk('div','grid'+(arr[0].extra?' stylesGrid':''))
  head.append(mk('h2','',key),mk('small','',arr.length+' mẫu'))
  section.append(head,grid);gallery.append(section)
  const more=mk('button')
  const populate=()=>{
   const max=getComputedStyle(grid).gridTemplateColumns.split(' ').length
   const show=Boolean(q||chosen||filter||expanded.has(key)||page==='saved')
   more.hidden=!!(q||chosen||filter||arr.length<=max||page==='saved')
   more.innerHTML=show?'Thu gọn'+icon('up'):'Xem tất cả'+icon('next')
   more.setAttribute('aria-expanded',show)
   grid.replaceChildren(...(show?arr:arr.slice(0,max)).map(card))
  }
  more.onclick=()=>{expanded.has(key)?expanded.delete(key):expanded.add(key);populate()}
  head.append(more);populate()
 }
 if(!list.length){
 const blank=mk('div','empty'),empty=page==='saved'&&!saved.size
 const action=mk('button','primary',empty?'Xem video mẫu':'Xóa bộ lọc')
 action.onclick=()=>{if(empty)location.href='/';else{topic.value=source.value=find.value='';resetView()}}
 blank.append(mk('h2','',empty?'Chưa có mẫu đã lưu':'Không tìm thấy mẫu'),mk('p','',empty?'Bấm dấu trang trên ảnh bìa để lưu mẫu tại đây.':'Thử từ khóa ngắn hơn hoặc chọn lại chủ đề.'),action)
 gallery.append(blank)
 }
}
function resetView(){expanded.clear();render();window.scrollTo(0,0)}
for(const el of [topic,find,source])el.oninput=resetView
window.addEventListener('pageshow',async e=>{if(e.persisted){try{const res=await fetch('/favorites');if(res.ok){saved=new Set(await res.json());render()}}catch{}}})
document.onkeydown=e=>{if(e.key==='/'&&!dialog.open&&document.activeElement!==find&&!e.ctrlKey&&!e.metaKey){e.preventDefault();find.focus()}}
get('close').onclick=()=>dialog.close()
dialog.onclose=()=>{active=null;get('player').replaceChildren()}
dialog.onclick=e=>{if(e.target===dialog)dialog.close()}
async function start(){
 const json=async url=>{const res=await fetch(url);if(!res.ok)throw Error();return res.json()}
 saved=new Set(await json('/favorites'))
 if(page!=='styles')items=videos
 if(page!=='home'){
  const rows=await json('/styles.json')
  items=items.concat(rows.map(r=>({...r,category:r.group,extra:true,video:r.slug,name:r.title_vi,local:!!r.preview,style:r.reason,tags:[r.en,r.status].filter(Boolean),rank:0})))
 }
 for(const v of items)v.terms=norm([v.name,v.category,v.video,v.skill?.name,v.base,v.extra?v.style:'',...v.tags].join(' '))
 optionList();render()
 const hit=items.find(v=>v.video===location.hash.slice(1))
 if(hit)preview(hit)
}
start().catch(()=>{gallery.textContent='Không đọc được thư viện. Hãy tải lại trang.'})
for(const width of [550,750,1170,1740])matchMedia('(max-width:'+width+'px)').onchange=()=>{if(items.length)render()}

function showMedia(v){
  const player=get('player')
  player.dataset.key=v.video
  player.classList.toggle('palette',!!v.extra&&!v.preview)
  if(v.extra){
    get('upload').hidden=true
    get('importStatus').textContent=v.previewNote?.replace(' (chưa có thu âm Nhật Phong, chưa có nhạc)',' (chưa có âm thanh)')||''
    if(!v.preview){
    const board=mk('div','paletteBoard')
    const labels=mk('div','hexes')
    for(const color of v.colors)labels.append(mk('span','',color))
    board.append(artwork(v),palette(v),labels)
    player.replaceChildren(board);return
    }
    const video=mk('video')
    video.controls=video.playsInline=true;video.src=v.preview
    video.onerror=()=>get('importStatus').textContent='Không phát được bản xem thử.'
    player.replaceChildren(video);return
  }
  const media=document.createElement(v.local?'video':'img')
  get('upload').hidden=v.local
  get('importStatus').textContent=v.local?'':'Chỉ có ảnh bìa. Nhập tệp gốc để xem video trên máy.'
  if(v.local){
    media.src='/video-mau/'+v.video
    media.controls=true
    media.playsInline=true
    if(v.cover!==false)media.poster='/covers/'+v.video
    media.onerror=()=>{get('importStatus').textContent='Không phát được video. Kiểm tra tệp và định dạng trên máy.'}
  }else{
    if(v.cover===false){player.replaceChildren(artwork(v));get('importStatus').textContent='Chưa có video cục bộ. Bạn vẫn có thể dùng Skill hoặc nhập video của mình.';return}
    media.alt=v.name
    media.src='/covers/'+v.video
  }
  player.replaceChildren(media)
}
const platforms={
  Codex:{folder:'.agents',prefix:'$',docs:'https://developers.openai.com/codex/skills/'},
  'Claude Code':{folder:'.claude',prefix:'/',docs:'https://code.claude.com/docs/en/skills'},
  Antigravity:{folder:'.gemini\\config',prefix:'/',docs:'https://antigravity.google/docs/skills/'}
}
function showInstall(skill){
  const platform=platforms[get('platform').value]
  const directory='%USERPROFILE%\\'+platform.folder+'\\skills'
  get('directory').textContent=directory
  get('filePath').textContent=directory+'\\'+skill.name+'\\SKILL.md'
  get('invoke').textContent=platform.prefix+skill.name+' Tạo video về [chủ đề của bạn]'
  get('docs').href=platform.docs
}
function configureSkill(v){
  for(const id of ['skillPanel','guide','saveZip','use','hint'])get(id).hidden=!v.skill
  get('quick').hidden=get('callButton').hidden=!v.skill
  get('idea').value=''
  get('review').checked=false
  syncCall()
  get('copyResult').textContent=''
  get('use').innerHTML=icon('copy')+'Toàn bộ Skill';get('skillPanel').open=false
  get('guide').open=false
  if(!v.skill){
    get('copyResult').textContent='Chưa có SKILL.md cho mẫu này.'
    return
  }
  const skill=v.skill
  const related=get('related')
  related.replaceChildren()
  function link(label,url){
    const a=document.createElement('a')
    a.textContent=label
    a.href=url
    related.append(a,document.createTextNode('  '))
  }
  if(v.match)link('Mẫu gốc · '+v.base,'/#'+v.match)
  if(v.video==='Y9O-YpKYCRE')link('Xem diễn thử · Quạ và bình nước ↗','/demo')
  for(const r of skill.variants||[])link('Biến thể · '+r.title_vi,'/explainer#'+r.slug)
  link('ZIP mở rộng ↓','/skills/'+v.video+'.full.zip')
  related.hidden=!related.childElementCount
  get('skillName').textContent='Xem nội dung · '+skill.name
  get('status').textContent=v.extra?'Tài liệu phong cách từ explainer-video':v.video==='Y9O-YpKYCRE'?'20 mục hướng dẫn · Đã đối chiếu mốc rèm':skill.variants?.length?'Đã xem 6 khung hình · Giọng kể đề xuất':skill.status==='sampled'?'Đã khảo sát hình và tiếng ở nhiều mốc':'Bản nháp từ mô tả, chờ đối chiếu video'
  get('skillText').value=skill.markdown
  get('saveZip').href='/skills/'+v.video+'.zip'
  get('saveZip').download=skill.name+'.zip'
  get('platform').onchange=()=>{showInstall(skill);syncCall()}
  showInstall(skill)
  get('use').onclick=async()=>{
    try{
      await navigator.clipboard.writeText(skill.markdown)
      get('copyResult').textContent='Đã sao chép toàn bộ Skill '+skill.name+'.';get('use').textContent='Đã sao chép'
    }catch{
      get('skillPanel').open=true
      get('skillText').focus()
      get('skillText').select()
      get('copyResult').textContent='Đã chọn toàn bộ nội dung. Nhấn Ctrl+C để sao chép.'
    }
  }
}
async function preview(v){
  active=v
  if(v.extra){
    try{await loadSkill(v)}catch{toast('Không tải được Skill. Hãy thử lại.');return}
    if(active!==v)return
  }
  mark(get('saveItem'),v)
  get('related').replaceChildren()
  configureSkill(v)
  get('category').textContent=v.category
  get('name').textContent=v.name
  get('description').textContent=v.style
  get('best').textContent=v.best
  get('purpose').hidden=!v.best
  get('tags').replaceChildren(...v.tags.map(tag=>{
    const label=document.createElement('span')
    label.textContent=tag
    return label
  }))
  showMedia(v)
  const input=get('original')
  const upload=get('upload')
  upload.onclick=()=>input.click()
  input.onchange=async()=>{
    const file=input.files[0]
    input.value=''
    if(!file)return
    const id=file.name.match(/\[([a-zA-Z0-9_-]{11})\]\.[^.]+$/)
    if(id&&id[1]!==v.video){
      get('importStatus').textContent='Mã video trong tên file thuộc một mẫu khác.'
      return
    }
    upload.disabled=true
    get('importStatus').textContent='Đang lưu và kiểm tra video…'
    try{
      const response=await fetch('/import-sample/'+v.video,{
        method:'POST',headers:{'X-Studio':'1'},body:file
      })
      if(!response.ok)throw Error(await response.text())
      v.local=true
      render()
      if(dialog.open&&get('player').dataset.key===v.video)showMedia(v)
    }catch(error){
      if(get('player').dataset.key===v.video)get('importStatus').textContent=error.message
    }finally{upload.disabled=false}
  }
  dialog.showModal()
  dialog.scrollTop=0;dialog.querySelector('.info').scrollTop=0
}
let refreshing=false
async function refreshFiles(){
  if(page==="styles"||document.hidden||refreshing||get('upload').disabled)return
  refreshing=true
  try{
    const response=await fetch('/video-mau/status',{cache:'no-store'})
    if(response.status===404){
      clearInterval(refreshTimer)
      return
    }
    if(!response.ok)return
    const available=new Set(await response.json())
    let changed=false
    for(const v of videos){
      const local=available.has(v.video)
      if(v.local===local)continue
      v.local=local
      changed=true
      if(dialog.open&&get('player').dataset.key===v.video)showMedia(v)
    }
    if(changed)render()
  }catch(error){
    console.warn('Chưa cập nhật được danh sách video.',error)
  }finally{
    refreshing=false
  }
}
const refreshTimer=setInterval(refreshFiles,5000)
document.addEventListener('visibilitychange',refreshFiles)
