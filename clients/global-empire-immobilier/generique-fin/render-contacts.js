// Générique « contacts » : rendu image par image en 2160 × 3840 (30 i/s, 16,8 s), puis voix off.
const {chromium}=require('playwright');const path=require('path'),fs=require('fs'),{execFileSync}=require('child_process');
(async()=>{const dir=__dirname,frames=process.env.FRAMES||path.join(dir,'frames-contacts');
 fs.rmSync(frames,{recursive:true,force:true});fs.mkdirSync(frames,{recursive:true});
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:2});
 await p.goto('file://'+path.join(dir,'contacts.html'),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
 const FPS=30,DUR=16.8;
 for(let i=0;i<FPS*DUR;i++){await p.evaluate(t=>window.seek(t),i/FPS);await p.screenshot({path:path.join(frames,String(i).padStart(4,'0')+'.jpg'),type:'jpeg',quality:95});}
 await b.close();console.log(frames);})();
