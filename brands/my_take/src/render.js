const { chromium } = require('playwright'); const path=require('path'); const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2600,height:2000},deviceScaleFactor:1});
await p.goto('file://'+path.resolve(__dirname,'sheet.html'));await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
const out=path.resolve(__dirname,'..','assets');
const map={banner:'channel/my-take-banner-2560x1440.png',coverA:'templates/shorts-cover-yellow-1080x1920.png',coverB:'templates/shorts-cover-ink-1080x1920.png',cap:'templates/shorts-caption-1080x1920.png',end:'templates/shorts-end-1080x1920.png'};
for(const [id,f] of Object.entries(map)){fs.mkdirSync(path.dirname(path.join(out,f)),{recursive:true});await p.locator('#'+id).screenshot({path:path.join(out,f)});}
const a=await b.newPage({viewport:{width:800,height:800}});await a.setViewportSize({width:1000,height:1000});
await a.goto('file://'+path.join(out,'logos','my-take-avatar.svg'));
await a.waitForTimeout(300);await a.screenshot({path:path.join(out,'channel','my-take-avatar-1000.png')});await b.close();})();
