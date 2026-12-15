"""Batida original sintetizada. musica.py <saida.wav> <duracao> <compasso s> <inicio do 1.º compasso> <estilo 0|1> <cortes,...> <pops,...>"""
import sys,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
out,D,B,O,st=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5])
cuts,pops=[[float(x) for x in a.split(',')] for a in sys.argv[6:8]]
SR=44100;N=int(D*SR);L=np.zeros(N+SR*4);R=L.copy();rng=np.random.default_rng(7)
f=lambda m:440*2**((m-69)/12)
flt=lambda x,c,k:sosfilt(butter(2,c,k,fs=SR,output='sos'),x)
def put(x,t,g,pan=0):
    i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(L)-i)
    if n>0: L[i:i+n]+=x[:n]*g*np.sqrt((1-pan)/2); R[i:i+n]+=x[:n]*g*np.sqrt((1+pan)/2)
T=lambda d:np.arange(int(d*SR))/SR
def ep(m,d):
    t=T(d);return np.sin(2*np.pi*f(m)*t+1.3*np.exp(-t*5)*np.sin(2*np.pi*2*f(m)*t))*np.exp(-t*2.2)*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.05)
def bass(m,d):
    t=T(d);return np.tanh(1.6*np.sin(2*np.pi*f(m)*t)+.35*np.sin(4*np.pi*f(m)*t))*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.04)
def kick():
    t=T(.32);return np.sin(2*np.pi*(48*t+26*(1-np.exp(-t*32))/6.5))*np.exp(-t*11)
def clap():
    t=T(.2);return flt(rng.standard_normal(len(t)),[900,5000],'band')*np.exp(-t*24)
def hat(d=.05):
    t=T(d*3);return flt(rng.standard_normal(len(t)),7500,'high')*np.exp(-t/d*2.2)
def whoosh():
    t=T(.6);e=np.sin(np.pi*t/.6)**3;return flt(rng.standard_normal(len(t)),[500,3500],'band')*e
def blip():
    t=T(.16);return np.sin(2*np.pi*(620*t+900*t*t))*np.exp(-t*26)*np.minimum(1,t/.003)
CH=[[(57,[64,67,72]),(53,[64,69,72]),(48,[64,67,71]),(55,[62,67,71])],[(50,[65,69,72]),(55,[65,71,74]),(48,[64,67,74]),(57,[64,67,72])]][st]
b=B/4;k=0;t0=O-B
while t0<D:
    root,ch=CH[k%4];last=t0+B>=D-.2
    for s in ([0,1.5,2.5] if st==0 else [0,.75,2,2.75]):
        for j,m in enumerate(ch): put(ep(m,min(1.6,B)),t0+s*b+j*.012,.16,(-.35,0,.35)[j])
    for j in range(8):
        if st==0 or j%2: put(ep(ch[(j*2)%3]+12,.5),t0+j*b/2,.07,.5 if j%2 else -.5)
    if t0>=O-.01:
        for s,d in ((0,1.2),(1.5,.45),(2.5,.9)): put(bass(root-12 if root>52 else root,d*b),t0+s*b,.24)
        for s in (0,2,2.5) if st==0 else (0,1.5,2): put(kick(),t0+s*b,.62)
        for s in (1,3): put(clap(),t0+s*b,.3)
        for j in range(8): put(hat(),t0+(j+(.12 if j%2 else 0))*b/2,.10 if j%2 else .06,.2)
    t0+=B;k+=1
for c in cuts: put(whoosh(),c-.05,.32)
for c in pops: put(blip(),c,.26)
x=np.stack([L,R],1)[:N]; fo=int(1.1*SR); x[-fo:]*=np.linspace(1,0,fo)[:,None]**1.4
x=np.tanh(x*1.2);x/=abs(x).max();wavfile.write(out,SR,(x*.85*32767).astype(np.int16))
