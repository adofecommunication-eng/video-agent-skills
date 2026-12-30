import subprocess,os
V='/mnt/user-data/uploads/b5ef5cae-1cae-4d13-910c-3ea6f47355ec/1798666315949909.mp4'
TM=open('tm.txt').read().strip(); G=open('g.txt').read().strip()
CA="crop=iw*0.60:ih*0.60:(iw-ow)/2:ih*0.03,"   # portail : gravats hors cadre
CT="crop=iw*0.55:ih*0.55:(iw-ow)/2:0,"         # terrasse : tuyau hors cadre
CA="crop=iw*0.55:ih*0.55:(iw-ow)/2:ih*0.02,"
CL=[(24.0,25.8,0.5,''),(2.4,4.0,1.0,CA),(5.0,7.0,1.0,CA),(11.0,12.6,1.0,''),(14.6,17.6,1.0,''),
    (18.0,21.6,0.6,''),(27.6,30.4,1.0,''),(39.0,41.4,1.0,''),
    (66.8,69.4,0.8,CT),(82.4,83.4,1.0,''),(34.0,41.0,0.6,'')]
os.makedirs('clips',exist_ok=True); L=[]
for k,(a,b,sp,cr) in enumerate(CL):
    out=f'clips/{k:02d}.mp4'; d=(b-a)/sp
    fade=f",fade=t=out:st={d-1.2:.2f}:d=1.2" if k==len(CL)-1 else ""
    vf=f"{cr}{TM},{G},setpts={1/sp:.4f}*PTS,fps=30{fade}"
    subprocess.run(['nice','ffmpeg','-loglevel','error','-y','-ss',str(a),'-t',f'{b-a:.3f}','-i',V,'-vf',vf,'-an',
        '-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-r','30',out],check=True)
    L.append(f"file '{os.path.abspath(out)}'"); print(k,round(d,2),flush=True)
open('list.txt','w').write('\n'.join(L))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','list.txt','-c','copy','-movflags','+faststart','Villa-basse-GEI-montage-sans-son.mp4'],check=True)
