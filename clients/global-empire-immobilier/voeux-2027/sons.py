# Habillage sonore des vœux 2027 v2 : whooshes aux transitions, « pop » sur les mots-clés, feux d'artifice synthétisés, voix off.
import json,subprocess,numpy as np,wave,os,sys
SR=48000;DUR=63.5;D=json.load(open('timeline.json'));rng=np.random.default_rng(7)
out=np.zeros((int(SR*DUR)+SR,2))
def load(p):
    r=subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(r,dtype=np.float32).reshape(-1,2)
def add(x,t,g=1.0,pan=0.0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:len(out)-i]*g
    if x.ndim==1:x=np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)
    out[i:i+len(x)]+=x
def lp(x,a):  # filtre passe-bas simple
    y=np.empty_like(x);s=0.0
    for i,v in enumerate(x):s+=a*(v-s);y[i]=s
    return y
S=sys.argv[1]
W=[load(S+'/'+f) for f in ['whoosh-short-realistic.mp3','whoosh-flutter.mp3','whoosh-take-flight.mp3','whoosh-dragon.mp3']]
WE=load(S+'/whoosh-end.mp3')
# whooshes : à chaque changement de bloc (sortie floue), en alternant
for k,b in enumerate(D['blocks'][:-1]):
    w=W[k%len(W)];pk=np.argmax(np.abs(w).sum(1));add(w,max(0,b['b']-0.12-pk/SR),0.38,0.0)
# pop « verre » sur chaque bulle de mot-clé
t=np.arange(int(.09*SR))/SR
pop=(np.sin(2*np.pi*1850*t)*0.6+np.sin(2*np.pi*3700*t)*0.25)*np.exp(-t*55)
for b in D['blocks']:
    for l in b['lines']:
        ws=l['w'];
        for j,(tt,w,k) in enumerate(ws):
            if k and (j+1==len(ws) or not ws[j+1][2]) and l['cls']!='year': add(pop,tt+0.12,0.13)
# feux d'artifice : sifflement de montée, détonation, crépitements
for (t0,x,y,h,sz) in D['fw']:
    pan=(x-960)/1300
    n=int(.7*SR);tt=np.arange(n)/SR;f=900+1600*tt/.7
    wh=np.sin(2*np.pi*np.cumsum(f)/SR)*np.linspace(0,1,n)**2*0.12+rng.normal(0,1,n)*0.02*np.linspace(0,1,n)
    add(wh,t0-0.7,0.6*sz,pan)
    n=int(1.6*SR);tt=np.arange(n)/SR
    boom=lp(rng.normal(0,1,n),0.025)*np.exp(-tt*4.5)*7+np.sin(2*np.pi*55*tt)*np.exp(-tt*6)*0.6
    add(boom,t0,0.55*sz,pan)
    n=int(2.4*SR);cr=np.zeros(n)
    for _ in range(int(140*sz)):
        i=int(rng.uniform(0.15,2.3)*SR);L=int(.004*SR)
        if i+L<n:cr[i:i+L]+=rng.normal(0,1,L)*np.exp(-np.arange(L)/40)*rng.uniform(.2,1)
    cr*=np.exp(-np.arange(n)/SR*1.0)
    add(cr,t0,0.22*sz,pan*0.6)
# grand whoosh final sur le logo et le 2027
add(WE,52.7,0.42);add(W[2],57.9,0.4)
# voix off
# les effets sont compressés doucement, puis la voix passe par-dessus à pleine puissance
pk=np.abs(out).max();print('pic effets',round(pk,2))
out=np.tanh(out*1.6)/1.6
vo=load(S+'/voix.mp3');vb=np.zeros_like(out);vb[:len(vo)]=vo[:len(out)]
env=np.convolve(np.abs(vb).mean(1),np.ones(SR//10)/(SR//10),'same');duck=1-0.45*np.clip(env/0.05,0,1)
out=out*duck[:,None]+vb
out=out[:int(SR*DUR)]
# fondu de fin
fd=int(.6*SR);out[-fd:]*=np.linspace(1,0,fd)[:,None]
pk=np.abs(out).max();out=out/max(pk,1)*0.97 if pk>0.97 else out
with wave.open('/'.join([os.environ.get('OUT','.'),'mix.wav']),'wb') as f:
    f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((out*32767).astype(np.int16).tobytes())
print('ok',pk)
