const fs=require('fs'),path=require('path'),{spawn,execFileSync}=require('child_process'),{once}=require('events')
const [root,mode]=process.argv.slice(2)
const mod=path.join(root,'node_modules'),pw=path.join(mod,'playwright-core'),{chromium}=require(pw)
async function launch(){
 for(const channel of ['chrome','msedge',undefined]){
  try{return await chromium.launch({channel,headless:true,chromiumSandbox:process.platform==='linux'&&process.getuid()!==0})}catch{}
 }
 if(mode!=='setup')throw Error('Thiếu trình duyệt. Chạy setup để bổ sung Chromium.')
 execFileSync(process.execPath,[path.join(pw,'cli.js'),'install','chromium','--only-shell'],{stdio:'inherit'})
 return chromium.launch()
}
function compose(t){
 const job=window.TV.project,canvas=document.querySelector('canvas#explainer-canvas,canvas#film')
 const c=window.TV.output ||= document.createElement('canvas')
 c.width=job.width;c.height=job.height
 const g=c.getContext('2d'),w=c.width,h=c.height,u=Math.min(w,h)/720
 g.drawImage(canvas,0,0,w,h)
 let i=job.scenes.findLastIndex(s=>s.start<=t),s=job.scenes[i],end=job.scenes[i+1]?.start??job.seconds
 const alpha=Math.min(1,(t-s.start+.07)*5,(end-t)*6)
 g.globalAlpha=Math.max(0,alpha)
 g.textAlign='center';g.textBaseline='middle'
 function lines(text,sz,weight,limit){
  g.font=weight+' '+sz+'px "Segoe UI",Arial,sans-serif'
  const result=[]
  for(const word of text.normalize('NFC').split(/\s+/)){
    if(g.measureText(word).width>limit)throw Error('Từ quá dài: '+word)
    const n=result.length-1
    if(n>=0&&g.measureText(result[n]+' '+word).width<=limit) result[n]+=' '+word
    else result.push(word)
  }
  if(result.length>3)throw Error('Rút ngắn chữ ở cảnh '+(i+1))
  return result
 }
 let titleBottom=0
 if(s.title){
  const sz=42*u,txt=lines(s.title,sz,700,w*.86)
  titleBottom=h*.125+(txt.length-1)*sz*1.18+sz*.65
  g.fillStyle=job.titleColor||'#171e32'
  txt.forEach((line,k)=>g.fillText(line,w/2,h*.125+k*sz*1.18))
 }
 if(s.caption){
  const sz=27*u,txt=lines(s.caption,sz,600,Math.min(w*.82,900*u))
  const tw=Math.max(...txt.map(x=>g.measureText(x).width))+42*u,th=(txt.length*36+26)*u,y=h*.905-th
  if(tw>w || y<titleBottom+8*u)throw Error('Tiêu đề và phụ đề thiếu chỗ ở cảnh '+(i+1))
  g.fillStyle='rgba(12,20,40,0.87)';g.beginPath();g.roundRect((w-tw)/2,y,tw,th,14*u);g.fill()
  g.fillStyle='white'
  txt.forEach((line,k)=>g.fillText(line,w/2,y+u*(31+36*k)))
 }
 return c.toDataURL('image/jpeg',.957).split(',')[1]
}
async function run(){
 const b=await launch()
 try{
 if(['setup','check'].includes(mode)){console.log('OK · Chromium '+b.version());return}
 const j=JSON.parse(fs.readFileSync(0,'utf8'))
 const page=await b.newPage({viewport:{width:j.width,height:j.height},serviceWorkers:'block'})
 let error
 page.on('pageerror',e=>{error=e})
 const origin='https://templatevid.test'
 await page.route('**/*',route=>{
    const url=new URL(route.request().url()),p=url.pathname
    if(url.origin!==origin)return route.abort()
    if(p==='/')return route.fulfill({body:fs.readFileSync(j.html),contentType:'text/html'})
    if(!/^\/(core\/runtime|node_modules\/three)\/[a-z0-9_./-]+\.js$/i.test(p)||p.includes('..'))return route.abort()
    const f=path.join(p.startsWith('/core/')?__dirname:root,p)
    if(!fs.existsSync(f))return route.abort()
    let body=fs.readFileSync(f,'utf8')
    if(p.endsWith('/stage.js'))body=body.replace(j.aspect==='9:16'?'width: 1080, height: 1920':'width: 1920, height: 1080','width: '+j.width+', height: '+j.height)
    return route.fulfill({body,contentType:'text/javascript'})
 })
 await page.addInitScript(project=>window.TV={project},{...j,audio:undefined,html:undefined,out:undefined})
 await page.goto(origin+'/?capture=1&aspect='+j.aspect+'&hud=0')
 if(error)throw error
 await page.waitForFunction(()=>typeof window.render==='function'&&document.querySelector('#film,#explainer-canvas'))
 const {inspectLayout}=require('./layout.cjs')
 const frame=async (t,audit=false)=>{

    await page.evaluate(async t=>{await window.render(t);await document.fonts.ready},t)
    if(error)throw error
    if(audit){
       const issues=await page.evaluate(inspectLayout)
       if(issues.length)throw Error('Kiểm tra chữ tại '+t.toFixed(2)+'s: '+JSON.stringify(issues.slice(0,3)))
    }
    return Buffer.from(await page.evaluate(compose,t),'base64')
 }
 const output=file=>path.join(j.out,file)
 for(let i=0;i<j.scenes.length;i++){
    const t=(j.scenes[i].start+(j.scenes[i+1]?.start??j.seconds))/2
    fs.writeFileSync(output('scene-'+(i+1)+'.jpg'),await frame(t,true))
 }
 if(mode==='review')return
 const args=['-nostdin','-n','-v','error','-f','image2pipe','-framerate',String(j.fps),'-vcodec','mjpeg','-i','pipe:0']
 if(j.audio)args.push('-i',j.audio,'-map','0:v','-map','1:a:0','-af','apad','-c:a','aac','-b:a','160k')
 const tmp=output('partial-'+process.pid+'.mp4')
 const proc=spawn('ffmpeg',[...args,'-t',String(j.seconds),'-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',tmp],{stdio:['pipe','ignore','inherit']})
 const finished=once(proc,'close')
 proc.stdin.on('error',e=>{error=e})
 try{
    for(let i=0;i<Math.ceil(j.seconds*j.fps);i++){
       const data=await frame(i/j.fps)
       if(!proc.stdin.write(data))await once(proc.stdin,'drain')
    }
    proc.stdin.end()
    if((await finished)[0]!==0)throw Error('FFmpeg không xuất được MP4')
    fs.renameSync(tmp,output('video.mp4'))
 }finally{if(proc.exitCode===null)proc.kill()}
 }finally{await b.close()}
}
run().catch(e=>{console.error(e.message);process.exitCode=1})
