// node shot.cjs stills t1,t2..  |  node shot.cjs frames START STEP COUNT TOTAL SUB
const {chromium}=require('/opt/node22/lib/node_modules/playwright');const fs=require('fs');
(async()=>{const D=__dirname,b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1243/chrome-linux/chrome'}).catch(()=>chromium.launch());
const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+D+'/ad.html');await p.waitForFunction('window.OK');
if(process.argv[2]=='stills'){for(const t of process.argv[3].split(',')){await p.evaluate(t=>render(+t),t);await p.screenshot({path:`${D}/s_${(+t).toFixed(2).padStart(5,'0')}.png`})}}
else{const [k,n,sub,fps]=process.argv.slice(3).map(Number),dur=await p.evaluate('DUR'),N=Math.round(dur*fps);const out=fs.createWriteStream(`/dev/null`);
 for(let f=k;f<N;f+=n)for(let s=0;s<sub;s++){await p.evaluate(t=>render(t),(f+s/sub*.6)/fps);await p.screenshot({path:`${D}/f/${String(f*sub+s).padStart(6,'0')}.jpg`,type:'jpeg',quality:94})}}
await b.close()})();
