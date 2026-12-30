import subprocess,json,html
S=[('hi','Devanagari'),('ta','Tamil'),('bn','Bangla'),('te','Telugu'),('gu','Gujarati'),('ml','Malayalam'),('pa','Gurmukhi'),('kn','Kannada'),('or','Odia'),('si','Sinhala')]
w='नमस्ते'
def conv(t): return w if t=='hi' else subprocess.run(['/tmp/bl/repo/bin/tez','script_convert','-l','hi','-t',t,'-','-'],input=w+'\n',capture_output=True,text=True,check=True).stdout.strip()
items=[('m'+l,conv(l),f,300,'#F6EBD3') for l,f in S]+[(f'l{i}',c,'Devanagari',300,'#140B0A') for i,c in enumerate('नमस')]
print([x[1] for x in items]); json.dump([x[1] for x in items[:10]],open('ten.json','w'))
css=''.join(f"@font-face{{font-family:'{f}';src:url('file:///tmp/bl/fonts/{'Anek'+f if f!='Sinhala' else f}.ttf');font-weight:100 900;font-stretch:62.5% 125%}}" for f in {x[2] for x in items})
open('t2.html','w').write('<meta charset=utf-8><style>'+css+"body{margin:0;background:transparent}span{position:absolute;left:0;font-weight:800;font-stretch:90%;white-space:pre;line-height:1.9;padding:0 24px}</style>"+''.join(f"<span id='{a}' style=\"font-family:'{c}';font-size:{d}px;color:{e};top:{i*700}px\">{html.escape(b)}</span>" for i,(a,b,c,d,e) in enumerate(items)))
page=open('/home/user/site/public/index.html').read(); a=page.index('function city(){'); b=page.index('function resize(){'); city=page[a:b]
shape=page[page.index('function shape('):page.index('function city(){')]
open('shot2.js','w').write('''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2400,height:900}});await p.goto('file:///tmp/bl/film/t2.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
for(const id of await p.$$eval('span',s=>s.map(x=>x.id)))await p.locator('#'+id).screenshot({path:'img/'+id+'.png',omitBackground:true});
await p.setContent('<body style="margin:0;background:transparent"><canvas width=1920 height=972></canvas><script>const deep="#9E0B19",red="#D90F23",ink="#140B0A",c=document.querySelector("canvas").getContext("2d");c.scale(2,2);const W=960,H=486;'+'''+json.dumps(shape+city)+'''+';city()</script>');await p.locator('canvas').screenshot({path:'img/city.png',omitBackground:true});
await p.setContent('<body style="margin:0;background:transparent"><svg width=840 height=600 viewBox="0 0 42 30" fill="#F6EBD3"><path d="M10 2h32L24 28H5l6-9H0l2-3h16l2-3H5l2-3h19l2-3H7Z"/></svg>');await p.locator('svg').screenshot({path:'img/bolt.png',omitBackground:true});
await b.close()})()''')
subprocess.run(['node','shot2.js'],check=True)
from PIL import Image
o={}
for a,*_ in items:
    m=Image.open(f'img/{a}.png').convert('RGBA'); bb=m.getbbox(); m=m.crop(bb); m.save(f'img/{a}.png'); o[a]=m.size
for a in('qutub','elephant','person','charminar','coconut'): o[a]=Image.open(f'img/{a}.png').size
print(o)
