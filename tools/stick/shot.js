const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:2});
for(const n of ['sheet','thumb']){await p.goto('file://'+process.cwd()+'/'+n+'.svg');await p.waitForTimeout(400);await p.screenshot({path:n+'.png'});}
await b.close();})();
