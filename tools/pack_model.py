# Packs a Morfessor segmentation file (the library's own models) into what `tez morph` reads.
# Usage: python pack_model.py LANG IN.model OUT.tezm
import sys,struct,math,morfessor
from indicnlp import langinfo
lang,src,dst=sys.argv[1:4]; lo=langinfo.SCRIPT_RANGES[lang][0]
m=morfessor.BaselineModel(); m.load_segmentations(morfessor.MorfessorIO().read_segmentation_file(src))
c,x=m._corpus_coding,m._lexicon_coding; assert m.nosplit_re is None and c.weight==1.0 and c.tokens>0
L=math.log(c.tokens+c.boundaries+1.0); b=x.boundaries
gap=(b+1.0)*math.log(b+1.0)-b*math.log(b)
o=[b'TEZMORF1',lang.encode().ljust(8,b'\0'),struct.pack('<2d',L,gap)]
o.append(struct.pack('<32d',*[(l+1)*math.log(x.tokens+l+1)-math.log(b+1) for l in range(32)]))
o.append(struct.pack('<128d',*[math.log(x.atoms[chr(lo+i)]) if chr(lo+i) in x.atoms else 0.0 for i in range(128)]))
leaf=[(k,a.count) for k,a in m._analyses.items() if not a.splitloc and len(k)<=30 and all(lo<=ord(h)<lo+128 for h in k)]
o.append(struct.pack('<Q',len(leaf)))
for k,n in sorted(leaf): o.append(struct.pack('<dB',L-math.log(n+1.0),len(k))+bytes(ord(h)-lo for h in k))
open(dst,'wb').write(b''.join(o)); print(lang,len(leaf),sum(map(len,o)))
