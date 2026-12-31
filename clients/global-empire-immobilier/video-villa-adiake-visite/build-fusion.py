import subprocess,os
RAW='/mnt/user-data/uploads/b5ef5cae-1cae-4d13-910c-3ea6f47355ec/1798666315949909.mp4'
A='/root/.claude/uploads/3208a358-fd31-5569-990a-8cb64b72e51e/207c472c-Villa_Adiake_montage.mov'
V='/tmp/claude-0/s/123867400427/scratchpad/villa/'
TM=open(V+'tm.txt').read().strip(); G=open(V+'g.txt').read().strip()
GA="eq=contrast=1.06:saturation=1.08,colorbalance=bm=0.03:rm=-0.01:bh=0.01"
CA="crop=iw*0.55:ih*0.55:(iw-ow)/2:ih*0.02,"; CT="crop=iw*0.55:ih*0.55:(iw-ow)/2:0,"
# (nom, source, début, fin, vitesse, recadrage, poussée)
CW="crop=iw*0.78:ih*0.78:(iw-ow)/2:ih*0.06,"
PUB='/mnt/user-data/uploads/6ef3e589-3900-45ec-b11b-b88896992599/Villa basse Adiaké Pub.mp4'
CW="crop=iw*0.78:ih*0.78:(iw-ow)/2:ih*0.06,"
CK="crop=iw*0.40:ih*0.40:iw*0.30:ih*0.05,"     # cuisine : haut du plan seulement (ni logo, ni texte, ni chantier)
CF="crop=iw*0.56:ih*0.56:0:ih*0.14,"
EVO='/mnt/user-data/uploads/fe3358a9-3000-4418-86fc-2cbaf8f705a2/vid evolution.mov'
GE="eq=gamma=1.32:contrast=1.14:saturation=1.32:brightness=0.035,colorbalance=rs=-0.03:bs=0.06:rm=0.05:bm=-0.05:rh=0.03:bh=-0.01,curves=all='0/0 0.3/0.29 0.6/0.67 1/1',unsharp=5:5:0.5,vignette=angle=PI/7"
CL=[('cloture',RAW,0.0,0.5,0.25,CF,1),
    ('approche',RAW,2.9,4.0,0.6,CA,1),
    ('portail',RAW,5.0,7.0,0.7,CA,0),
    ('entree',RAW,10.6,12.6,0.8,'',0),
    ('terrasse',RAW,18.0,22.0,0.6,'',0),
    ('terrasse2',RAW,24.0,27.5,0.7,'',0),
    ('salon',A,0.0,2.4,0.6,'',1),
    ('couloir',A,6.25,8.0,0.7,'',0),
    ('chambre1',A,8.1,10.3,0.7,'',1),
    ('douche',A,10.5,12.4,0.7,'',1),
    ('chambre2',A,12.6,14.6,0.7,'',1),
    ('sdb',A,14.8,16.6,0.7,'',1),
    ('cuisine',PUB,10.2,11.6,0.6,CK,1),
    ('arriere',RAW,66.8,69.4,0.7,CT,0),
    ('evo_arriere',EVO,8.75,9.95,0.5,'',0),
    ('evo_annexe',EVO,10.0,10.95,0.5,'',1),
    ('evo_couloir',EVO,11.0,12.1,0.5,'',1),
    ('evo_dependance',EVO,15.25,16.2,0.5,'',1),
    ('espace',RAW,34.0,39.0,0.8,'',0),
    ('clim',RAW,27.6,30.4,0.7,'',0),
    ('final',RAW,39.0,41.3,0.5,'',0),
    ('final2',RAW,19.6,22.4,0.45,'',1)]
T=0.6
os.makedirs('cf',exist_ok=True); D=[]
for k,(n,src,a,b,sp,cr,push) in enumerate(CL):
    d=(b-a)/sp; D.append(d)
    base=f"{cr}scale=1080:1920,{GE},minterpolate=fps=60:mi_mode=blend" if src==EVO else f"{cr}{TM},{G}" if src==RAW else (f"{cr}scale=1080:1920,{GA}" if src==PUB else f"{GA},scale=1080:1920")
    mv=f",scale=w='trunc(1080*(1.0+0.06*t/{d:.3f})/2)*2':h=-2:eval=frame,crop=1080:1920" if push else ""
    fade=f",fade=t=out:st={d-1.8:.2f}:d=1.8" if k==len(CL)-1 else ""
    vf=f"{base},setpts={1/sp:.4f}*PTS{mv},fps=30,setsar=1{fade}"
    subprocess.run(['nice','ffmpeg','-loglevel','error','-y','-ss',str(a),'-t',f'{b-a:.3f}','-i',src,'-vf',vf,'-an','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-r','30',f'cf/{k:02d}.mp4'],check=True)
    print(n,round(d,2),flush=True)
inp=[]
for k in range(len(CL)): inp+=['-i',f'cf/{k:02d}.mp4']
fc=[];prev='[0:v]';acc=D[0]
for k in range(1,len(CL)):
    tr='fade'
    off=acc-T; out=f'[x{k}]'
    fc.append(f"{prev}[{k}:v]xfade=transition={tr}:duration={T}:offset={off:.3f}{out}"); prev=out; acc=off+D[k]
subprocess.run(['nice','ffmpeg','-loglevel','error','-y',*inp,'-filter_complex',';'.join(fc),'-map',prev,'-c:v','libx264','-preset','slow','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart','Villa-basse-Adiake-visite-complete.mp4'],check=True)
acc=0
with open('reperes-fusion.txt','w') as f:
    for k,d in enumerate(D):
        f.write(f"{CL[k][0]} {acc:5.1f}-{acc+d:5.1f}\n"); acc+=d-T
print(open('reperes-fusion.txt').read())
