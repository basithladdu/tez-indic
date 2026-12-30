"""tez against the best other script converters: 1 MB of Hindi in Devanagari to Telugu script, one core, 7 runs.
Each rival gets the text both whole and line by line, warm, and keeps its better time. tez is a whole program, start-up included."""
import os,time,subprocess,statistics as st,json,sys
os.sched_setaffinity(0,{1})
raw=open(os.environ['CORPUS']+'/hi.txt','rb').read(12_000_000); parts=[]; at=0
for _ in range(8): e=raw.rindex(b'\n',at,at+1_000_000)+1; parts.append(raw[at:e].decode()); at=e
import vidyut.lipi as L, shlesha
from indic_transliteration import sanscript as S
from aksharamukha import transliterate as A
sh=shlesha.create_transliterator() if hasattr(shlesha,'create_transliterator') else shlesha
R={'vidyut-lipi 0.4.0 (Rust)':lambda t:L.transliterate(t,L.Scheme.Devanagari,L.Scheme.Telugu),
   'indic-transliteration 2.7.6 (Rust core)':lambda t:S.transliterate(t,S.DEVANAGARI,S.TELUGU),
   'shlesha 0.5.7 (Rust)':lambda t:sh.transliterate(t,'devanagari','telugu'),
   'aksharamukha 2.3 (Python)':lambda t:A.process('Devanagari','Telugu',t)}
out={}; T='/dev/shm/riv'; 
q=[]
for t in parts:
    open(T,'w').write(t); s=time.perf_counter(); subprocess.run([os.path.dirname(os.path.abspath(__file__))+'/../bin/tez','script_convert',T,T+'o','-l','hi','-t','te'],check=True,env={**os.environ,'BLOOD_THREADS':'1'}); q.append(time.perf_counter()-s)
ours=open(T+'o').read(); out['tez']=q[1:]; print('tez',st.median(q[1:])*1e3,'ms')
for n,f in R.items():
    best=None
    for mode in('whole','lines'):
        p=[]
        try:
            for t in parts:
                s=time.perf_counter(); r=f(t) if mode=='whole' else ''.join([f(x) for x in t.splitlines(True)]); p.append(time.perf_counter()-s)
                if p[-1]>12: break
        except Exception as e: print(n,mode,'failed',str(e)[:100]); continue
        m=st.median(p[1:] or p); print(n,mode,round(m*1e3,1),'ms',f'{m/st.median(q[1:]):.0f}x',flush=True)
        if best is None or m<best[0]: best=(m,mode,p,r)
    if best:
        same=sum(a==b for a,b in zip(best[3].split(),ours.split()))/max(1,len(ours.split())); out[n]=dict(ms=best[0]*1e3,mode=best[1],same_words=same); print('   words the same as ours',round(same*100,1),'%')
json.dump(out,open('rivals.json','w'))
