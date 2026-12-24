const { chromium } = require('playwright'); const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1});
await p.goto('file://'+path.resolve(__dirname,'fonts_compare.html'));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
for(const id of ['a','b','c']) await p.locator('#'+id).screenshot({path:path.resolve(__dirname,'..','review',`font_direction_${id}.png`)});
await b.close();})();
