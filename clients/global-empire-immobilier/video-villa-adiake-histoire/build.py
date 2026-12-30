import subprocess,os
A='/root/.claude/uploads/3208a358-fd31-5569-990a-8cb64b72e51e/207c472c-Villa_Adiake_montage.mov'
B='/mnt/user-data/uploads/d8cfcb4e-d22a-4be9-b8ba-6fe2f2762222/Villa-basse-GEI-46M-montage.mp4'
GA="eq=contrast=1.06:saturation=1.08,colorbalance=bm=0.03:rm=-0.01:bh=0.01"
# (source, début, fin, vitesse, mouvement)  mouvement: push=poussée, pull=recul, tilt=inclinaison qui se redresse, tiltr=inverse, none
CL=[(A,17.0,19.2,0.8,'push'),   # 1 accroche nuit
    (B,0.0,3.0,1.0,'tilt'),     # 2 jour : avancée de toit
    (B,3.6,5.2,1.0,'push'),     # 3 portail
    (B,5.2,7.0,1.0,'none'),     # 4 porte
    (B,8.8,11.0,1.0,'tiltr'),   # 5 façade fenêtre
    (B,12.0,15.5,1.0,'none'),   # 6 avancée de toit, spots
    (B,18.0,20.4,1.0,'push'),   # 7 façade
    (A,0.0,2.4,1.0,'tilt'),     # 8 salon, luminaire
    (A,6.2,8.0,1.0,'push'),     # 9 couloir
    (A,8.0,10.4,1.0,'tiltr'),   # 10 chambre
    (A,10.4,12.4,1.0,'push'),   # 11 douche
    (A,12.6,14.4,1.0,'tilt'),   # 12 chambre 2
    (A,15.0,16.9,1.0,'push'),   # 13 salle de bain
    (B,23.0,26.2,1.0,'none'),   # 14 terrasse couverte
    (B,20.6,23.0,1.0,'tiltr'),  # 15 cour pavée
    (B,27.3,33.0,1.0,'pull'),   # 16 vue d'ensemble
    (A,17.0,20.9,0.5,'push')]   # 17 retour du soir
TR=['fadeblack','hblur','smoothleft','hblur','smoothup','hblur','zoomin','hblur','smoothleft','hblur','smoothright','hblur','fadewhite','hblur','smoothleft','fadeblack']
T=0.28
os.makedirs('c',exist_ok=True); D=[]
for k,(src,a,b,sp,mv) in enumerate(CL):
    d=(b-a)/sp; D.append(d)
    if mv=='push': m=f"scale=w='trunc(1080*(1.03+0.09*t/{d:.3f})/2)*2':h=-2:eval=frame,crop=1080:1920"
    elif mv=='pull': m=f"scale=w='trunc(1080*(1.14-0.10*t/{d:.3f})/2)*2':h=-2:eval=frame,crop=1080:1920"
    elif mv in('tilt','tiltr'):
        s=-1 if mv=='tilt' else 1
        m=f"scale=1296:2304,rotate=a='{s}*0.07*(1-min(1,t/{d*0.8:.3f}))^2':ow=1296:oh=2304:c=black,crop=1080:1920"
    else: m="scale=1134:2016,crop=1080:1920"
    g=GA+',' if src==A else ''
    fade=f",fade=t=out:st={d-1.6:.2f}:d=1.6" if k==len(CL)-1 else ""
    vf=f"setpts={1/sp:.4f}*PTS,{g}{m},fps=30,setsar=1{fade}"
    subprocess.run(['nice','ffmpeg','-loglevel','error','-y','-ss',str(a),'-t',f'{b-a:.3f}','-i',src,'-vf',vf,'-an','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-r','30',f'c/{k:02d}.mp4'],check=True)
inp=[];
for k in range(len(CL)): inp+=['-i',f'c/{k:02d}.mp4']
fc=[];prev='[0:v]';acc=D[0]
for k in range(1,len(CL)):
    off=acc-T; out=f'[x{k}]'
    fc.append(f"{prev}[{k}:v]xfade=transition={TR[k-1]}:duration={T}:offset={off:.3f}{out}")
    prev=out; acc=off+D[k]
subprocess.run(['nice','ffmpeg','-loglevel','error','-y',*inp,'-filter_complex',';'.join(fc),'-map',prev,'-c:v','libx264','-preset','slow','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','Villa-Adiake-GEI-histoire.mp4'],check=True)
# repères pour la voix off
acc=0
for k,d in enumerate(D):
    print(k+1, f'{acc:5.2f}-{acc+d:5.2f}'); acc+=d-T
