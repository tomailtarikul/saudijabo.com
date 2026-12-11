const {chromium}=require('playwright');const path=require('path');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:640,height:360}});
p.on('pageerror',e=>console.error('PAGEERR',e.message));
await p.goto('file://'+path.resolve(__dirname,'index.html')+'?w=640&h=360');
const t=await p.evaluate(()=>window.TIMING);fs.writeFileSync(path.resolve(__dirname,'out/timing.json'),JSON.stringify(t,null,1));console.log(JSON.stringify(t));await b.close()})();
