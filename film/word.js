const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:1000}});
await p.setContent("<style>@font-face{font-family:D;src:url('file:///x')}</style>");
const f=require('fs').readFileSync('/tmp/bl/fonts/AnekDevanagari.ttf').toString('base64');
await p.setContent(`<style>@font-face{font-family:D;src:url(data:font/ttf;base64,${f});font-weight:100 900;font-stretch:62.5% 125%}body{margin:0;background:#fff;width:1600px;height:1000px;display:grid;place-items:center}span{font:800 620px/1.4 D;font-stretch:100%}</style><span>तेज़</span>`);
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:'/tmp/bl/film/drop/word.png'});await b.close()})()
