// Vidéo de vœux 2027 : rendu image par image (1920 × 1080, 30 i/s, 50,2 s). SHOTS=1 : quelques images de contrôle seulement.
const {chromium}=require('playwright');const path=require('path'),fs=require('fs'),{execFileSync}=require('child_process');
(async()=>{const dir=__dirname,frames=process.env.FRAMES||path.join(dir,'frames');
 fs.rmSync(frames,{recursive:true,force:true});fs.mkdirSync(frames,{recursive:true});
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1920,height:1080}});
 await p.goto('file://'+path.join(dir,'voeux.html'),{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
 const FPS=30,DUR=50.2;
 const T=process.env.SHOTS?[1.2,4.8,12.4,16.5,23.5,34.5,40.2,44.2,48.0]:[...Array(Math.round(FPS*DUR)).keys()].map(i=>i/FPS);
 for(let i=0;i<T.length;i++){await p.evaluate(t=>window.seek(t),T[i]);await p.screenshot({path:path.join(frames,String(i).padStart(4,'0')+'.jpg'),type:'jpeg',quality:94});}
 await b.close();console.log(T.length,'images');})();
