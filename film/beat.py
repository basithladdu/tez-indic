# Our own drum bed: a dhol-like low hit and a tabla-like ring, 120 beats a minute, cut to the film.
import numpy as np, wave
R=48000; END=26.5; N=int(R*END); out=np.zeros(N); g=np.random.default_rng(7)
def add(at,x,v):
    i=int(at*R); n=min(len(x),N-i)
    if n>0: out[i:i+n]+=x[:n]*v
def tone(f0,f1,d,bend,dec):
    t=np.arange(int(R*d))/R; f=f1+(f0-f1)*np.exp(-t/bend); return np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t/dec)
low=np.tanh(1.8*tone(170,58,.55,.035,.16)); bend=tone(75,118,.4,.09,.14)
na=sum(a*tone(f*1.03,f,.3,.01,d) for f,a,d in((392,1,.07),(784,.6,.05),(1180,.35,.03)))
n=g.normal(size=int(R*.05)); tick=np.diff(n,prepend=0)*np.exp(-np.arange(len(n))/R/.008)
def bar(t0,t1,lows,nas,ticks,v=1):
    t=t0
    while t<t1-1e-6:
        for l in lows:
            if t+l<t1: add(t+l,low,.8*v)
        for k in nas:
            if t+k<t1: add(t+k,na,.26*v)
        for k in ticks:
            if t+k<t1: add(t+k,tick,.10*v)
        t+=2
S=lambda *a:[x*.125 for x in a]
# ten drops land: each is a short rising blip, like water
def drop(f):
    t=np.arange(int(R*.16))/R; h=f*(1+2.2*t/.16); return np.sin(2*np.pi*np.cumsum(h)/R)*np.exp(-t/.035)*np.minimum(t/.002,1)
for i in range(10): add(.12+i*.075,drop([420,520,470,610,560,390,680,500,740,450][i]),.34)
add(1.0,low,.9); add(1.25,low,.7); add(2.0,na,.2); add(2.25,na,.25)
bar(2.5,5,S(0,4,8,12),S(3,6,11,14),S(2,10))
bar(5,7,S(0,8),S(6,14),S(4,12),.7)
# silence from 7 to 7.75, then BLOOD
add(7.75,low,1.1); add(8.25,low,.7); add(8.375,low,.8)
bar(8.5,16.25,S(0,3,8,11),S(2,5,6,10,13,14),S(1,4,7,9,12,15),.95)
for i in range(8): add(15.25+i*.125,na,.12+.03*i)
add(16.25,low,1.2)
add(17.3,bend,.6)
bar(19.25,20.5,S(0,3,8,11),S(6,14),S(4,12),.8)
bar(20.5,21.25,S(0,3),S(2,5),S(4),.8)
bar(21.25,23.25,S(0,3,6,8,11,14),S(2,5,10,13),S(1,4,7,9,12,15),.95)
bar(23.25,26,S(0,3,8,11),S(2,5,6,10,13,14),S(4,12),.9); add(26.0,low,1.1)
out=np.tanh(out*.9); f=int(R*.25); out[-f:]*=np.linspace(1,0,f)
w=wave.open('beat.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((out*.85*32767).astype('<i2').tobytes())
