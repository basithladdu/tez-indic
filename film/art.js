const fs=require('fs'),{chromium}=require('playwright');
const src=fs.readFileSync('/mnt/project-files/tez-indic/page-built/art.js','utf8').replace(/export\s+(default\s+)?/g,'');
const ART=new Function(src+';return ART')();const C={red:'#D90F23',ink:'#140B0A',black:'#140B0A',paper:'#F6EBD3',cream:'#F6EBD3',deep:'#9E0B19'};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2200,height:1100}});let all='',x=0;
for(const[n,a]of Object.entries(ART)){const w=Math.round(a.w*10);console.log(n,a.w,[...new Set(a.parts.map(q=>q[0]))].join());
const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="1000" viewBox="0 0 ${a.w} 100">${a.parts.map(([c,d])=>`<path fill="${C[c]||c}" fill-rule="evenodd" d="${d}"/>`).join('')}</svg>`;
await p.setContent('<style>body{margin:0;background:transparent}</style>'+svg);await p.locator('svg').screenshot({path:`/tmp/bl/film/img/${n}.png`,omitBackground:true});all+=svg.replace(/width="\d+" height="1000"/,'height="500"')}
await p.setContent('<body style="background:#D90F23;margin:10px">'+all);await p.screenshot({path:'/tmp/bl/film/art.png'});await b.close()})()
