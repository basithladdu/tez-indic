# hostile text for one language: python fuzz2.py LANG SEED LINES KIND(script|roman|sent)
import random,sys
l,seed,N,kind=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; r=random.Random(f'{l}{seed}{kind}')
base=dict(pa=0xa00,gu=0xa80,ta=0xb80,te=0xc00,kn=0xc80,ml=0xd00,si=0xd80,bn=0x980); base['as']=0x980; base['or']=0xb00
b=base.get(l,0x900); block=[chr(b+i) for i in range(128)]
hot=[chr(b+i) for i in (0,1,2,2,3,5,0x0d,0x0f,0x11,0x12,0x13,0x15,0x15,0x17,0x19,0x1c,0x1e,0x1f,0x23,0x24,0x28,0x28,0x29,0x2a,0x2e,0x30,0x31,0x31,0x32,0x35,0x3c,0x3c,0x3e,0x3f,0x40,0x41,0x42,0x45,0x46,0x47,0x48,0x49,0x4b,0x4c,0x4d,0x4d,0x4d,0x4d,0x55,0x56,0x57,0x58,0x5c,0x64,0x65,0x66,0x69,0x70,0x71,0x71,0x72,0x73,0x7a,0x7f)]
U=list('آأابپتٹثجچحخدڈذرڑزژسشصضطظعغفقکگلمنںوؤہۂۃھءیئےۓ۰۱۹؛،٫؟۔٪')+[chr(0x64b+i) for i in range(16)]+[chr(i) for i in (0x670,0x640,0x643,0x649,0x64a,0x647,0x629,0x660,0xfe8d,0xfefb,0xfb56,0x17f,0x212a,0x5d,0x5c)]+['آ','أ','ۓ']+[a+b for a in ('ہے','تھا','گا','ہیں','گے','اور','جس','کہ','تو','گھر','میں') for b in (' ',' ۔',' ،','۔ ','؟ ',' ؟')]
P=list("''''::::||,.,./  \t\"\\-!`~0123456789 12 , 3@#$%&()[]{}<>=+*;?_^")+['@RA','@LA','@RA ',' @LA','@','RA']+list('\ufeff\ufffe\u2060\u00ad\u200b\u00a0\u200c\u200d\u200d\u200d„“”–—´‘‚’…\u0964\u0965\uaaf1\uaaf0\uabeb\uabec\uabef\u1c7e\u1c7f\u1c80\uabea\uaaf2\u2003\u3000\x85\x1c\u2028é😀中\u0900\u0a71क\u0d15\u0dcaa\u202f\u205f\u1680\x0b\x0c²½௰٣۔،؟؞٪٫٬٭؉؊')
roman=list("aaaaiiuueeooAIUHMNTDRLLLlldkghcCjjnnnnpbmyrvwxsShzhtdOM.~^^*..  ::0123")+['aa','ii','uu','R^i','R^I','RRi','RRI','L^i','LLi','LLI','.m','.e','.o','ai','au','kh','gj','dny','x','OM','AUM','~n','~N','*n','.a','.n','ch','Sh','zh','ld','ldny','w','.','..']
sent=['.','.','.','?','!','।','॥',' ',' ',' ','  ','.','. ','. ','. ',' .','\uaaf1','\u1c7e','www','a.b','x-y','_','1','9.','é.','²']
words=['डॉ','श्री','ए','बी','के','ज़ेड','एम्','कु','व्ही','क','राम','गया','घर','सौ']
def tr(w): return ''.join(chr(ord(c)-0x900+b) if 0x900<=ord(c)<0x970 else c for c in w)
sent+=[tr(w)+x for w in words for x in ('','.','. ',' ')]
out=[]
for _ in range(N):
    m=r.random(); k=r.randint(0,16)
    if kind=='roman': pool=roman if m<.6 else roman+hot[:40]+P[:30] if m<.9 else roman+block+[chr(0x900+i) for i in range(128)]
    elif kind=='sent': pool=sent if m<.8 else sent+P+hot
    else: pool=list('0123  ,.:/') if m<.1 else hot+P if m<.5 else hot+['\u200d',':',"'",' ',','] if m<.8 else block+hot+P
    if l=='ur': pool=U if m<.6 else U+P+list('abcXYZ 0129')
    out.append(''.join(r.choice(pool) for _ in range(k)))
sys.stdout.buffer.write(['\r\n','\r','\n'][seed%3].join(out).encode())
