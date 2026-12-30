"""Memory, start-up, size, and 1 against 4 cores on 100 MB."""
import subprocess,os,time,re,statistics as st,sys
TEZ=os.path.dirname(os.path.abspath(__file__))+'/../bin/tez'; PY=os.environ['PYTHON']
def run(c,**e):
    s=time.perf_counter(); p=subprocess.Popen(c,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env={**os.environ,**e}); _,st_,ru=os.wait4(p.pid,0); p.returncode=st_
    assert st_==0; return time.perf_counter()-s,ru.ru_maxrss/1024
open('/dev/shm/e','w').write('नमस्ते\n')
print('start tez',st.median(run([TEZ,'normalize','/dev/shm/e','/dev/shm/o','-l','hi'])[0] for _ in range(20)))
code="from indicnlp import common,loader; loader.load(); from indicnlp.normalize.indic_normalize import IndicNormalizerFactory as F; print(F().get_normalizer('hi').normalize('नमस्ते'))"
print('start py ',st.median(run([PY,'-c',code])[0] for _ in range(7)), 'MB',run([PY,'-c',code])[1])
big='/dev/shm/big'; subprocess.run(f'cat {os.environ["CORPUS"]}/hi.txt > {big}',shell=True); n=os.path.getsize(big); print('bytes',n)
for op,a in(('normalize',[]),('tokenize',[]),('syllabify',[]),('script_convert',['-t','te'])):
    for th in '1','4':
        x=[run([TEZ,op,big,'/dev/shm/o','-l','hi',*a],BLOOD_THREADS=th) for _ in range(5)]
        t=st.median(q for q,_ in x); print(op,th,'cores',round(t,3),'s',round(n/t/1e6),'MB/s  peak',round(x[0][1]),'MB',flush=True)
