import json,sys,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from story import L;import art
J=json.load(open("time.json"));FPS=30;w,h=1080,1920;NF=int(J["T"]*FPS);A=art.build()
sf=lambda n,s:ImageFont.truetype(f"/usr/share/fonts/opentype/inter/InterDisplay-{n}.otf",s)
F=sf("Bold",68);FC=sf("Medium",46)
yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
vig=(1-.62*np.clip(((xx-w/2)/(w*.75))**2+((yy-h*.46)/(h*.62))**2,0,1))[...,None]
rng=np.random.default_rng(0);gr=[cv2.resize(rng.normal(0,.022,(h//2,w//2)).astype(np.float32),(w,h))[...,None] for _ in range(8)]
def text(i):
    from PIL import ImageFilter
    im=Image.new("RGBA",(w,h));d=ImageDraw.Draw(im);sh=Image.new("RGBA",(w,h));e=ImageDraw.Draw(sh);l=L[i]
    lines=[""]
    for q in l[4].split():
        c=(lines[-1]+" "+q).strip()
        if d.textlength(c,F)>820: lines.append(q)
        else: lines[-1]=c
    y=1240
    for s in lines:
        for D,c in((e,(0,0,0,255)),(d,(240,242,245,255))): D.text((500,y),s,c,font=F,anchor="mm")
        y+=86
    for D,b in((e,1),(d,0)):
        D.text((90,190),l[1],(0,0,0,255) if b else (225,230,236,255),font=FC)
        D.text((90,250),f"People home: {l[2]}",(0,0,0,255) if b else ((255,110,95,255) if l[2]>1 else (150,205,220,255)),font=FC)
    sh=sh.filter(ImageFilter.GaussianBlur(9));sh=Image.alpha_composite(sh,sh);im=Image.alpha_composite(sh,im)
    a=np.asarray(im).astype(np.float32)/255;return a[...,:3],a[...,3:]
TX=[text(i) for i in range(len(L))]
st=[0]+[t[0]-.25 for t in J["t"][1:]]
def frame(n):
    t=n/FPS
    if t>=J["off"]:
        k=t-J["off"]
        if k<.3:
            im=A["flash"]*(1-.5*(int(k*30)%4==2));u=.5
        else: return np.zeros((h,w,3),np.uint8)
        i=None
    else:
        i=max(k for k in range(len(L)) if st[k]<=t);s=L[i][0];u=(t-st[i])/6;r=t-J["t"][i][0]
        if s=="halllit":
            on=r>1.0;fl=1 if r>1.45 else .35+.65*(int(r*30)%3==0)
            im=A["hall"] if not on else A["hall"]*(1-fl)+A["halllit"]*fl
        elif s=="halloff":
            q=r-1.55;im=A["halllit"] if q<0 else A["hall"]+(A["hallfig"]-A["hall"])*np.clip((q-.7)/1.0,0,1)
        elif s=="spk": im=A["spk"]+A["ring"]*(.22+.9*J["env"][min(n,len(J["env"])-1)])
        elif s=="bed2": im=A["bed"]+(A["bed2"]-A["bed"])*np.clip((r-1)/2.5,0,1)
        elif s=="ext2": im=A["ext"]+(A["ext2"]-A["ext"])*np.clip((r-1.7)/.5,0,1)
        else: im=A[s]
    z=(w/art.W)*(1.005+.075*min(u,1.6));cx,cy=art.W/2,art.H*.44
    dx=2.5*np.sin(t*1.1);dy=3*np.sin(t*.8)
    M=np.float32([[z,0,w/2-cx*z+dx],[0,z,h*.44-cy*z+dy]])
    f=cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*vig
    if i is not None: f*=np.clip((t-st[i])/.22,0,1) if L[i][0] not in("halloff",) else 1
    f=f+gr[(n*5)%8]
    if i is not None:
        c,a=TX[i];a=a*np.clip((t-st[i]-.1)/.2,0,1);f=f*(1-a)+c*a
    return (np.clip(f,0,1)*255).astype(np.uint8)
if sys.argv[1]=="test":
    ts=[2,J["t"][1][0]+1.5,J["t"][2][0]+2,J["t"][3][0]+1.5,J["t"][4][0]+2.5,J["t"][5][1]+.7,J["t"][6][0]+2,J["t"][11][0]+3,J["t"][12][1],J["t"][13][0]+1.5,J["t"][14][0]+1,J["off"]+.05]
    ims=[cv2.resize(frame(int(t*FPS)),(450,800),interpolation=cv2.INTER_AREA) for t in ts]
    Image.fromarray(np.vstack([np.hstack(ims[:6]),np.hstack(ims[6:])])).save("sheet.png")
else:
    k,m=int(sys.argv[2]),int(sys.argv[3]);a,b=NF*k//m,NF*(k+1)//m
    p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r","30","-i","-","-c:v","libx264","-crf","19","-preset","veryfast","-pix_fmt","yuv420p",f"p{k}.tmp.mp4"],stdin=subprocess.PIPE)
    for n in range(a,b): p.stdin.write(frame(n).tobytes())
    p.stdin.close();assert p.wait()==0
    import os;os.rename(f"p{k}.tmp.mp4",f"p{k}.mp4")
