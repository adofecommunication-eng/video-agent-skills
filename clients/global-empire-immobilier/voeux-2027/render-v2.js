// Vœux 2027 v2 (style de la référence) : 1920 × 1080, 30 i/s, 63,5 s. SHOTS="t1,t2,…" : images de contrôle.
const {chromium}=require('playwright');const path=require('path'),fs=require('fs');
(async()=>{const dir=__dirname,frames=process.env.FRAMES||path.join(dir,'frames');
 fs.rmSync(frames,{recursive:true,force:true});fs.mkdirSync(frames,{recursive:true});
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
 p.on('pageerror',e=>console.log('ERR',e.message));
 await p.goto('file://'+path.join(dir,'voeux-v2.html'),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
 const FPS=30,DUR=63.5;
 const T=process.env.SHOTS?process.env.SHOTS.split(',').map(Number):[...Array(Math.round(FPS*DUR)).keys()].map(i=>i/FPS);
 for(let i=0;i<T.length;i++){await p.evaluate(t=>window.seek(t),T[i]);await p.screenshot({path:path.join(frames,String(i).padStart(4,'0')+'.jpg'),type:'jpeg',quality:93});}
 await b.close();console.log(T.length,'images');})();
