"""The original on the same 101 MB file as bench_big.py: Hindi to Telugu letters, one core, loading not counted."""
import os,sys,time,hashlib
sys.path.insert(0,os.environ['INDICNLP'])
from indicnlp.transliterate.unicode_transliterate import UnicodeIndicTransliterator as U
L=open(os.environ['CORPUS']+'/hi.txt',encoding='utf-8',newline='').read().split('\n'); U.transliterate(L[0],'hi','te')
for _ in range(3):
    t=time.perf_counter(); o=[U.transliterate(x,'hi','te') for x in L]; print(round(time.perf_counter()-t,2),'s',flush=True)
print('sha256',hashlib.sha256('\n'.join(o).encode()).hexdigest())
