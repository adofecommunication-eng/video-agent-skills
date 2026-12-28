import json,os,shutil
from PIL import Image,ImageFilter
C=json.load(open('cards.json')); FPS=30; BW,BH=1440,820; KEYTOP=330
shutil.rmtree('frames',ignore_errors=True); os.makedirs('frames')
def glyph(im):
    a=im.split()[3].point(lambda v:255 if v>60 else 0); return a.getbbox()
def anim(im,p):
    if p>=1: return im
    e=1-(1-p)**3; s=1.10-0.10*e
    w,h=im.size; im2=im.resize((max(1,int(w*s)),max(1,int(h*s))),Image.LANCZOS)
    r=16*(1-e)
    if r>0.3: im2=im2.filter(ImageFilter.GaussianBlur(r))
    a=im2.split()[3].point(lambda v:int(v*min(1,e*1.3))); im2.putalpha(a)
    return im2
def paste_c(band,im,cx,cy):
    band.alpha_composite(im,(int(cx-im.size[0]/2),int(cy-im.size[1]/2)))
layout=[]
for i,c in enumerate(C):
    k=Image.open(f'build/k{i}.png').convert('RGBA'); kb=glyph(k)
    kx=BW/2-(kb[0]+kb[2])/2; ky=KEYTOP-kb[1]
    L=None
    if c['lead']:
        l=Image.open(f'build/l{i}.png').convert('RGBA'); lb=glyph(l)
        lx=kx+kb[0]+6-lb[0]; ly=ky+kb[1]+int((kb[3]-kb[1])*0.06)-lb[3]
        lx=max(20-lb[0],lx); L=(l,lx,ly)
    layout.append((k,kx,ky,L))
DUR=int(94.6*FPS); T_IN=7
states=[]
for f in range(DUR):
    t=f/FPS; st=None
    for i,c in enumerate(C):
        if c['ls']<=t<c['end']:
            pl=min(1,(f-c['ls']*FPS)/T_IN) if c['lead'] else 1
            pk=0 if t<c['ks'] else min(1,(f-c['ks']*FPS)/T_IN)
            st=(i,round(pl,3),round(pk,3)); break
    states.append(st)
lst=[];cache={};prev=None;run=0;n=0
def render(st):
    band=Image.new('RGBA',(BW,BH),(0,0,0,0))
    if st:
        i,pl,pk=st; k,kx,ky,L=layout[i]
        if L and pl>0:
            l,lx,ly=L; im=anim(l,pl); paste_c(band,im,lx+l.size[0]/2,ly+l.size[1]/2)
        if pk>0:
            im=anim(k,pk); paste_c(band,im,kx+k.size[0]/2,ky+k.size[1]/2)
    return band
seq=[]
for st in states:
    if seq and seq[-1][0]==st: seq[-1][1]+=1
    else: seq.append([st,1])
for st,cnt in seq:
    if st not in cache:
        p=f'frames/{len(cache):05d}.png'; render(st).save(p,compress_level=1); cache[st]=p
    lst.append(f"file '{os.path.abspath(cache[st])}'\nduration {cnt/FPS:.5f}")
lst.append(f"file '{os.path.abspath(cache[seq[-1][0]])}'")
open('overlay.txt','w').write('\n'.join(lst)); print(len(cache),'images',len(seq),'plans')
# planche de contrôle
sh=Image.new('RGB',(1440//3*4,820//3*3),'gray')
for j,i in enumerate([1,8,16,28,34,46,54,66,85,98,103,110]):
    b=Image.new('RGBA',(BW,BH),(70,60,60,255)); b.alpha_composite(render((i,1,1))); sh.paste(b.convert('RGB').resize((480,273)),((j%4)*480,(j//4)*273))
sh.save('check.png')
