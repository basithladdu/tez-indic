# tables taken from the library itself, so they cannot drift from it. Usage: python gen2.py RESOURCES > tables.blood
import re,sys
from indicnlp import common,loader; common.set_resources_path(sys.argv[1]); loader.load()
from indicnlp.transliterate import unicode_transliterate as u
from indicnlp.transliterate.sinhala_transliterator import SinhalaDevanagariTransliterator as S
from indicnlp.tokenize import sentence_tokenize as st
import inspect
def esc(s): return ''.join(c if 32<ord(c)<127 and c not in '"\\' else '\\x%02x'%b if 0 else ('\\x%02x'%b) for ch in s for b in ch.encode() for c in [chr(b) if b<127 else '\x7f'])
def b(s): return 'b"'+esc(s)+'"'
def arr(name,t,doc): return f"/// {doc}\npub const {name}: [u8; 128] = [\n"+''.join('    '+', '.join(map(str,t[i:i+16]))+',\n' for i in range(0,128,16))+"]\n"
print("/// Tables read out of indic-nlp-library 0.92 (Anoop Kunchukuttan, MIT) by gen2.py. Don't edit.\nnamespace tez\n")
print("/// The ITRANS spelling of letter `low`. The library writes Devanagari where ITRANS has no spelling.\npub fn roman_of(low: u8) -> [u8] {\n    match low {")
for o in range(128):
    v=u.OFFSET_TO_ITRANS.get(o)
    if isinstance(v,str): print(f"        {o} => {b(v)},")
print('        _ => b"",\n    }\n}\n')
keys={k:v for k,v in u.ITRANS_TO_OFFSET.items() if isinstance(k,str)}
asc={k:v for k,v in keys.items() if k.isascii()}
assert max(map(len,asc))==3 and all(len(k)==1 and 0x900<=ord(k)<0x980 and v==[ord(k)-0x900] for k,v in keys.items() if not k.isascii()) and all(len(v)<=2 for v in keys.values())
dev=[0]*128
for k in keys:
    if not k.isascii(): dev[ord(k)-0x900]=1
print(arr('ROMAN_KEEPS',dev,'Devanagari letters the library reads as ITRANS and moves to the target script.'))
print("/// ITRANS spelling (its bytes, first one highest), then its one or two letters; 255 for no second.\npub const ROMAN: [(u32, u8, u8); %d] = ["%len(asc))
for k,v in sorted(asc.items()):
    n=0
    for c in k: n=n<<8|ord(c)
    print(f"    ({n}, {v[0]}, {v[1] if len(v)>1 else 255}),")
print("]\n")
t=[255]*128
for k,v in S.sinhala_devnag_map.items(): t[ord(k)-0xd80]=ord(v)-0x900
print(arr('FROM_SINHALA',t,'Devanagari letter for each Sinhala one; 255 where the library has none.'))
t=[255]*128
for k,v in S.devnag_sinhala_map.items(): t[ord(k)-0x900]=ord(v)-0xd80
print(arr('TO_SINHALA',t,'Sinhala letter for each Devanagari one; 255 where the library has none.'))
src=inspect.getsource(st.is_acronym_abbvr); body=src[src.index('ack_chars'):src.index('return unicode')]; ns={}
import textwrap; exec(body.strip(),ns); A=sorted(ns['ack_chars'])
print("/// Letter names, letters and honorifics after which a full stop doesn't end a sentence.\npub fn is_short_form(w: [u8]) -> bool {\n    if w.len() == 0 || w.len() > %d { return false }"%max(len(a.encode()) for a in A))
print("    let all: [[u8]; %d] = [\n        "%len(A)+',\n        '.join(b(a) for a in A)+",\n    ]\n    for a in all { if a == w { return true } }\n    false\n}\n")
r=[]; 
for c in range(0x110000):
    if chr(c).isnumeric():
        if r and r[-1][1]==c-1: r[-1][1]=c
        else: r.append([c,c])
print("/// Ranges of characters Python calls numeric.\npub const NUMERIC: [(u32, u32); %d] = ["%len(r)); 
for i in range(0,len(r),6): print('    '+' '.join(f"({a}, {z})," for a,z in r[i:i+6]))
print("]")
