// uso: node render.js pagina.html saida.mp4 [stills: t1,t2,...]
const {chromium}=require('playwright');const {spawn}=require('child_process');const fs=require('fs');
(async()=>{const [,,page,out,stills]=process.argv;const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/'+page);await p.waitForTimeout(800);await p.evaluate(()=>document.fonts.ready);
if(stills){for(const s of stills.split(',')){await p.evaluate(t=>render(t),+s);await p.screenshot({path:`${out}-${s}.jpg`,type:'jpeg',quality:80});}await b.close();return}
const tl=await p.evaluate(()=>window.TIMELINE);fs.writeFileSync(out+'.timeline.json',JSON.stringify(tl));
const FPS=30,N=Math.round(tl.total*FPS);
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',''+FPS,'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',out]);
for(let i=0;i<N;i++){await p.evaluate(t=>render(t),i/FPS);const buf=await p.screenshot({type:'jpeg',quality:93});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%60==0)process.stdout.write(i+' ')}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('ok',out)})();
