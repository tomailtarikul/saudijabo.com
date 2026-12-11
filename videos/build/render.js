// usage: node render.js <w> <h> <start> <end> <out.mp4|dir-for-png> [mode]
// mode "video" (default): pipe frames into ffmpeg; mode "stills": t values list, save jpgs
const {chromium}=require('playwright');const {spawn}=require('child_process');const path=require('path');const fs=require('fs');
(async()=>{
  const [w,h,start,end,out,mode]=process.argv.slice(2);const W=+w,H=+h,FPS=30;
  const b=await chromium.launch({args:['--allow-file-access-from-files','--disable-web-security']});
  const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:1});
  p.on('console',m=>{if(m.type()==='error')console.error('PAGE',m.text())});p.on('pageerror',e=>console.error('PAGEERR',e.message));
  await p.goto('file://'+path.resolve(__dirname,'index.html')+`?w=${W}&h=${H}`);
  await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
  if(mode==='stills'){fs.mkdirSync(out,{recursive:true});
    for(const t of start.split(',')){const tt=t==='invite'?await p.evaluate(()=>window.INVITE_T):+t;await p.evaluate(t=>window.renderAt(t),tt);
      await p.screenshot({path:path.join(out,`${W}x${H}_${t}.jpg`),type:'jpeg',quality:92})}
    await b.close();return}
  const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-r',String(FPS),out],{stdio:['pipe','inherit','inherit']});
  const f0=Math.round(+start*FPS),f1=Math.round(+end*FPS);const t0=Date.now();
  for(let f=f0;f<f1;f++){await p.evaluate(t=>window.renderAt(t),f/FPS);
    const buf=await p.screenshot({type:'jpeg',quality:93});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));
    if((f-f0)%300===0)console.log(out,f-f0,'/',f1-f0,((Date.now()-t0)/1000).toFixed(0)+'s')}
  ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();
})();
