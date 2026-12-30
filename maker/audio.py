import subprocess,numpy as np,json
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
from story import L
SR=44100;rng=np.random.default_rng(3);t=1.0;out=[];voc=[]
for i,l in enumerate(L):
    open(f"a/{i}.txt","w").write(l[3])
    subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i",f"flite=textfile=a/{i}.txt:voice=slt","-af","aresample=44100,asetrate=44100*0.91,aresample=44100,atempo=1.0","-ac","1",f"a/{i}.wav"],check=True)
    w=wavfile.read(f"a/{i}.wav")[1].astype(float)/32768
    k=np.where(abs(w)>.01)[0];w=w[max(0,k[0]-800):k[-1]+3000]
    out.append([t,t+len(w)/SR]);voc.append(w);t+=len(w)/SR+l[5]
T=t+2.2;N=int(T*SR);v=np.zeros(N)
for (a,b),w in zip(out,voc):
    s=int(a*SR);v[s:s+len(w)]+=w
v=sosfilt(butter(2,[170,6000],'band',fs=SR,output='sos'),v)
ir=rng.normal(size=int(.9*SR))*np.exp(-np.arange(int(.9*SR))/SR*7);ir/=np.sqrt((ir**2).sum())
v=v/abs(v).max()*.75;v=v+.13*fftconvolve(v,ir)[:N]
x=np.arange(N)/SR
d=sum(a*np.sin(2*np.pi*f*x+2*np.sin(2*np.pi*r*x)) for f,a,r in[(55,.5,.05),(58.3,.35,.07),(82.4,.22,.03),(110.6,.12,.06),(165.5,.05,.04)])
n=sosfilt(butter(2,[90,420],'band',fs=SR,output='sos'),rng.normal(size=N))
bed=(.10*d+.16*n*(.6+.4*np.sin(2*np.pi*.09*x)))*(.45+.75*x/T)
def add(at,w,g):
    s=int(at*SR);e=min(N,s+len(w));bed[s:e]+=g*w[:e-s]
def click():
    m=int(.06*SR);q=np.arange(m)/SR;return rng.normal(size=m)*np.exp(-q*160)+.7*np.sin(2*np.pi*1900*q)*np.exp(-q*120)
def thud():
    q=np.arange(int(1.8*SR))/SR;return np.sin(2*np.pi*(38*q+14*(1-np.exp(-q*9))/9*3))*np.exp(-q*2.6)
def swell(d):
    q=np.arange(int(d*SR))/SR;e=(q/d)**2.5;return e*sum(np.sin(2*np.pi*f*q) for f in(466,494,523,740))/4
def chime():
    q=np.arange(int(1.1*SR))/SR;return (np.sin(2*np.pi*660*q)+.6*np.sin(2*np.pi*990*q))*np.exp(-q*5)
add(.25,chime(),.12);add(out[4][0]+1.0,click(),.45);add(out[5][0]+1.55,click(),.6);add(out[5][0]+1.6,thud(),.5)
add(out[7][1]-.1,thud(),.35);add(out[11][0]+1.9,thud(),.5);add(out[14][0]-.3,thud(),.5)
off=out[14][1]+1.4
add(off-3.0,swell(3.0),.22)
bed[int(off*SR):]*=0.0
add(off,click(),.9)
v[int(off*SR):]=0
m=bed+v;m=np.tanh(m*1.15)*.9
wavfile.write("mix.wav",SR,(m*32000).astype(np.int16))
fr=SR//30;env=np.sqrt(np.convolve(v**2,np.ones(3000)/3000,'same'))[::fr];env/=env.max()
json.dump(dict(t=out,T=T,off=off,env=env.tolist()),open("time.json","w"));print(T,out)
