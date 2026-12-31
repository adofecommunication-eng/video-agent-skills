import subprocess,os,sys
V='/mnt/user-data/uploads/fe3358a9-3000-4418-86fc-2cbaf8f705a2/vid evolution.mov'
G="eq=gamma=1.32:contrast=1.14:saturation=1.32:brightness=0.035,colorbalance=rs=-0.03:bs=0.06:rm=0.05:bm=-0.05:rh=0.03:bh=-0.01,curves=all='0/0 0.3/0.29 0.6/0.67 1/1',unsharp=5:5:0.5,vignette=angle=PI/7"
UP="crop=iw*0.56:ih*0.56:(iw-ow)/2:0,"     # haut du plan (gravats au sol)
TR="crop=iw*0.52:ih*0.52:0:0,"             # terrasse : toiture + mur, sans tuyau ni objets
# (nom, début, fin, vitesse, recadrage, poussée)
CL=[('cloture',0.0,0.45,0.5,"crop=iw*0.80:ih*0.80:(iw-ow)/2:0,",1),
    ('portail',0.5,1.4,0.5,UP,1),
    ('porte',1.5,2.2,0.5,'',0),
    ('facade',3.4,5.4,0.6,'',0),
    ('avancee',5.5,6.7,0.5,'',0),
    ('cour',7.85,8.65,0.5,'',1),
    ('arriere',8.75,9.95,0.5,'',0),
    ('annexe',10.0,10.95,0.5,'',1),
    ('couloir',11.0,12.1,0.5,'',1),
    ('terrasse',13.8,14.9,0.5,TR,1),
    ('dependance',15.25,16.2,0.5,'',1)]
T=0.6
os.makedirs('c',exist_ok=True); D=[]
for k,(n,a,b,sp,cr,push) in enumerate(CL):
    d=(b-a)/sp; D.append(d)
    mv=f",scale=w='trunc(1080*(1.0+0.06*t/{d:.3f})/2)*2':h=-2:eval=frame,crop=1080:1920" if push else ""
    fade=f",fade=t=out:st={d-1.2:.2f}:d=1.2" if k==len(CL)-1 else ""
    vf=f"{cr}scale=1080:1920,{G},minterpolate=fps=60:mi_mode=blend,setpts={1/sp:.4f}*PTS{mv},fps=30,setsar=1{fade}"
    subprocess.run(['nice','ffmpeg','-loglevel','error','-y','-ss',str(a),'-t',f'{b-a:.3f}','-i',V,'-vf',vf,'-an','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-r','30',f'c/{k:02d}.mp4'],check=True)
    print(n,round(d,2),flush=True)
inp=[]
for k in range(len(CL)): inp+=['-i',f'c/{k:02d}.mp4']
fc=[];prev='[0:v]';acc=D[0]
for k in range(1,len(CL)):
    off=acc-T; out=f'[x{k}]'
    fc.append(f"{prev}[{k}:v]xfade=transition=fade:duration={T}:offset={off:.3f}{out}"); prev=out; acc=off+D[k]
subprocess.run(['nice','ffmpeg','-loglevel','error','-y',*inp,'-filter_complex',';'.join(fc),'-map',prev,'-c:v','libx264','-preset','slow','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','Villa-Adiake-evolution-etalonnee.mp4'],check=True)
acc=0
for k,d in enumerate(D): print(f"{CL[k][0]:11s} {acc:5.1f}-{acc+d:5.1f}"); acc+=d-T
