const { chromium } = require('playwright'); const path=require('path'); const fs=require('fs'); const {spawn}=require('child_process');
(async()=>{const args=process.argv.slice(2);const b=await chromium.launch({args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('console',m=>console.log('page:',m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+path.resolve(__dirname,'video.html'));await p.evaluate(()=>window.ready);
const dur=await p.evaluate(()=>TL.duration);
if(args[0]==='stills'){for(const t of args.slice(1)){const d=await p.evaluate(t=>draw(t),+t);fs.writeFileSync(path.resolve(__dirname,'..','stills',`t${t}.jpg`),Buffer.from(d,'base64'))}await b.close();return}
const fps=30,n=Math.ceil(dur*fps);const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',String(fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',path.resolve(__dirname,'..','video_silent.mp4')],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<n;i++){const d=await p.evaluate(t=>draw(t),i/fps);if(!ff.stdin.write(Buffer.from(d,'base64')))await new Promise(r=>ff.stdin.once('drain',r));if(i%300===0)console.log('frame',i,'/',n)}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('done',n)})();
