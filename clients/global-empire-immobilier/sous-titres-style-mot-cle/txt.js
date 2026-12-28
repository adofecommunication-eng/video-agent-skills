const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const cards=JSON.parse(fs.readFileSync('cards.json'));
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:600}});
await p.setContent(`<html><head><style>
@font-face{font-family:K;src:url(file:///usr/share/fonts/opentype/inter/InterDisplay-Black.otf)}
@font-face{font-family:L;src:url(file:///usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf)}
html,body{margin:0;background:transparent}
#k{display:inline-block;padding:30px 40px 60px;font-family:'Inter Display';font-weight:900;font-size:250px;line-height:1;letter-spacing:-.045em;white-space:nowrap;
 background:linear-gradient(180deg,#ffffff 0%,#fbfbfd 40%,#d9dbe2 70%,#a9adb8 100%);-webkit-background-clip:text;background-clip:text;color:transparent;
 filter:drop-shadow(0 14px 22px rgba(0,0,0,.55)) drop-shadow(0 2px 3px rgba(0,0,0,.35))}
#l{display:inline-block;padding:20px 30px 30px;font-family:'Inter Display';font-weight:800;font-size:92px;line-height:1;letter-spacing:-.035em;white-space:nowrap;color:#fff;
 filter:drop-shadow(0 6px 10px rgba(0,0,0,.6))}
</style></head><body><span id=k></span><br><span id=l></span></body></html>`);
await p.evaluate(()=>document.fonts.ready);fs.mkdirSync('build',{recursive:true});
for(let i=0;i<cards.length;i++){const c=cards[i];
 await p.evaluate(([k,l])=>{const K=document.getElementById('k');K.textContent=k;K.style.fontSize='250px';
   const max=1290; if(K.getBoundingClientRect().width>max) K.style.fontSize=(250*max/K.getBoundingClientRect().width)+'px';
   document.getElementById('l').textContent=l||' ';},[c.key,c.lead]);
 await (await p.$('#k')).screenshot({path:`build/k${i}.png`,omitBackground:true});
 if(c.lead) await (await p.$('#l')).screenshot({path:`build/l${i}.png`,omitBackground:true});
}
await b.close();})();
