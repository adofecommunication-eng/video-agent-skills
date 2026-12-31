import json,subprocess
A='vo_src.wav'
# (début, fin dans l'audio, position dans la vidéo)
SEG=[(0.0,10.75,0.0),(10.95,14.25,10.8),(14.35,18.88,15.2),(18.88,21.12,22.3),(21.12,24.95,24.8),
     (24.95,28.78,29.0),(28.78,31.15,33.0),(31.15,35.25,35.3),(35.25,39.47,39.3)]
W=json.load(open('V.words.json'))
out=[]
for i,(s,e,t) in enumerate(W):
    for a,b,p in SEG:
        if a<=s<b: out.append([round(s-a+p,2),round(e-a+p,2),t]); break
json.dump(out,open('V.words.synced.json','w'),ensure_ascii=False)
parts=[];lab=[]
for k,(a,b,p) in enumerate(SEG):
    parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b-a-0.04:.3f}:d=0.04,adelay={int(p*1000)}|{int(p*1000)}[s{k}]"); lab.append(f"[s{k}]")
fc=';'.join(parts)+';'+''.join(lab)+f"amix=inputs={len(SEG)}:normalize=0,apad=whole_dur=44.2[out]"
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',A,'-filter_complex',fc,'-map','[out]','-ar','48000','-ac','2','vo_synced.wav'],check=True)
print('ok')
