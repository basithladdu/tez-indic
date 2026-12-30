import subprocess,json,html,os
W=[('te','తెలుగు','Telugu'),('hi','हिन्दी','Devanagari'),('ta','தமிழ்','Tamil'),('bn','বাংলা','Bangla'),('gu','ગુજરાતી','Gujarati'),('ml','മലയാളം','Malayalam'),('pa','ਪੰਜਾਬੀ','Gurmukhi'),('or','ଓଡ଼ିଆ','Odia'),('kn','ಕನ್ನಡ','Kannada'),('mr','मराठी','Devanagari'),
('as','অসমীয়া','Bangla'),('kK','कोंकणी','Devanagari'),('ne','नेपाली','Devanagari'),('sa','संस्कृतम्','Devanagari'),('sd','सिन्धी','Devanagari'),('si','සිංහල','Sinhala'),('ur','اردو','Gulzar')]
def syl(l,w):
    r=subprocess.run(['/tmp/bl/repo/bin/tez','syllabify','-l',l,'-','-'],input=w+'\n',capture_output=True,text=True).stdout.strip(); return r.split(' ')
items=[];words=[]
for i,(l,w,f) in enumerate(W):
    if i<9:
        p=syl(l,w); words.append([l,len(p)]); print(l,p)
        for k,s in enumerate(p): items.append((f'w{l}{k}',s,f,340,'#140B0A'))
for l,w,f in W: items.append((f'n{l}',w,f,150,'#F6EBD3'))
css=''.join(f"@font-face{{font-family:'{f}';src:url('file:///tmp/bl/fonts/{'Anek'+f if f not in('Sinhala','Gulzar') else f}.ttf');font-weight:100 900;font-stretch:62.5% 125%}}" for f in {x[2] for x in items})
open('t.html','w').write('<meta charset=utf-8><style>'+css+"body{margin:0;background:transparent}span{position:absolute;left:0;font-weight:800;font-stretch:75%;white-space:pre;line-height:1.7;padding:0 24px}</style>"+''.join(f"<span id='{a}' style=\"font-family:'{c}';font-size:{d}px;color:{e};top:{i*800}px;{'direction:rtl;font-weight:400' if c=='Gulzar' else ''}\">{html.escape(b)}</span>" for i,(a,b,c,d,e) in enumerate(items)))
open('shot.js','w').write('''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1800,height:900},deviceScaleFactor:1});await p.goto('file:///tmp/bl/film/t.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
for(const id of await p.$$eval('span',s=>s.map(x=>x.id)))await p.locator('#'+id).screenshot({path:'img/'+id+'.png',omitBackground:true});await b.close()})()''')
subprocess.run(['node','shot.js'],check=True)
from PIL import Image
S={}
for a,*_ in items:
    m=Image.open(f'img/{a}.png').convert('RGBA'); bb=m.getbbox(); full=m.size
    # keep height (shared baseline), trim the sides
    y0,y1=(0,full[1]) if a[0]=='w' else (bb[1],bb[3]); m=m.crop((bb[0],y0,bb[2],y1)); m.save(f'img/{a}.png'); S[a]=[*m.size,bb[1]-y0,bb[3]-y0]
json.dump(dict(size=S,words=words),open('img.json','w')); print(len(S))
