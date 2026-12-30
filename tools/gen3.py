# Urdu tables, read out of urduhack 1.1.1 (MIT). Usage: python gen3.py > urdu_tables.blood
from urduhack.normalization import character as c
from urduhack.preprocessing import regexes as x
from urduhack import urdu_characters as u
from urduhack.tokenization import eos
import string
def b(s): return 'b"'+''.join('\\x%02x'%k for k in s.encode())+'"'
print("/// Tables read out of urduhack 1.1.1 (Urdu Hack, MIT) by gen3.py. Don't edit.\nnamespace tez\n")
t=sorted((k,v) for k,v in c._TRANSLATOR.items() if v!=chr(k))
print("/// A presentation or Arabic form, then the one or two letters to write instead (0 for none).\npub const URDU_FORMS: [(u32, u32, u32); %d] = ["%len(t))
for i in range(0,len(t),4): print('    '+' '.join("(%d, %d, %d),"%(k,ord(v[0]) if v else 0,ord(v[1]) if len(v)>1 else 0) for k,v in t[i:i+4]))
print("]\n")
p=list(c.COMBINE_URDU_CHARACTERS.items()); assert all(len(k) in(1,2) and len(v)==1 for k,v in p)
print("/// Letter, mark, and the single character for both.\npub const URDU_JOINS: [(u32, u32, u32); %d] = [%s]\n"%(len(p),', '.join('(%d, %d, %d)'%(ord(k[0]),ord(k[-1]),ord(v)) for k,v in p)))
kind=[0]*256
P=set(u.URDU_PUNCTUATIONS)
for ch in u.URDU_ALL_CHARACTERS: assert 0x600<=ord(ch)<0x700; kind[ord(ch)-0x600]|=1
for ch in P: kind[ord(ch)-0x600]|=2
for ch in u.URDU_DIACRITICS: kind[ord(ch)-0x600]|=4
print("/// For U+0600 to U+06FF: 1 an Urdu character, 2 punctuation, 4 a vowel mark.\npub const URDU_KIND: [u8; 256] = [")
for i in range(0,256,16): print('    '+', '.join(map(str,kind[i:i+16]))+',')
print("]\n")
for n,w,d in (('is_joiner_word',eos._URDU_CONJUNCTIONS,'Words that carry a sentence on.'),('is_ending_word',eos._URDU_NEWLINE_WORDS,'Words that usually end one.')):
    w=sorted(set(w)); print(f"/// {d}\npub fn {n}(w: [u8]) -> bool {{\n    let all: [[u8]; {len(w)}] = [{', '.join(b(k) for k in w)}]\n    for a in all {{ if a == w {{ return true }} }}\n    false\n}}\n")
