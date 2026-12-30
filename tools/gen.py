import csv
B=dict(Valid=1,is_vowel=2,is_consonant=4,nukta=8,anusvara=16,misc=32,dependent_vowel=64,plosive=128)
def tab(f):
    rows=list(csv.reader(open(f,encoding='utf-8'))); out=[0]*128
    for i,r in enumerate(rows[1:]):
        if i>=0x70: break
        assert int(r[1])==i
        vec=[int(x) for x in r[6:]]
        if int(r[5])==0: continue
        v=1 if sum(vec)>0 else 0
        # vector order: vowel, consonant, nukta, halanta, anusvara, misc, ... 12 = dependent, 13 = plosive
        for idx,b in((0,2),(1,4),(2,8),(4,16),(5,32),(12,64),(13,128)):
            if vec[idx]==1: v|=b
        out[i]=v
    return out
def show(n,t): return f"pub const {n}: [u8; 128] = [\n"+''.join('    '+', '.join(map(str,t[i:i+16]))+',\n' for i in range(0,128,16))+"]\n"
print("/// Letter classes from indic_nlp_resources (Anoop Kunchukuttan), made by gen.py.\n/// Bits: 1 valid, 2 vowel, 4 consonant, 8 nukta, 16 anusvara, 32 misc, 64 dependent vowel, 128 plosive.\nnamespace tez\n")
print(show('CLASS_ALL',tab('resources/script/all_script_phonetic_data.csv'))); print(show('CLASS_TAMIL',tab('resources/script/tamil_script_phonetic_data.csv')))
