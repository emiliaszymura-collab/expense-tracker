// prawdziwa strona Blask nagrana klatka po klatce (84 klatki, 24/s)
const {chromium}=require('/opt/node22/lib/node_modules/playwright');(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'});const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true});
await p.goto('file:///home/user/expense-tracker/cosmetics-price-compare/renderer/index.html');await p.waitForSelector('[data-inghero]');
await p.addStyleTag({content:'*{scroll-behavior:auto!important;transition:none!important}header.main{padding-top:34px}'});
await p.click('[data-inghero="w0"]');await p.waitForTimeout(700);await p.click('[data-ing="w0"]');
const top=async d=>p.evaluate(d=>{const y=document.querySelector('.toolbar').getBoundingClientRect().top+scrollY;window.scrollTo(0,y-170+d)},d);
const tap=async s=>p.evaluate(s=>{const r=document.querySelector(s).getBoundingClientRect();let d=document.getElementById('tp')||document.body.appendChild(Object.assign(document.createElement('div'),{id:'tp'}));d.style.cssText=`position:fixed;z-index:999;left:${r.left+r.width/2-24}px;top:${r.top+r.height/2-24}px;width:48px;height:48px;border-radius:50%;background:rgba(0,0,0,.22)`},s);
const un=()=>p.evaluate(()=>document.getElementById('tp')?.remove());
for(let f=0;f<96;f++){
 if(f==0)await top(0);if(f==12)await tap('[data-ing="w0"]');if(f==15){await un();await p.click('[data-ing="w0"]');await top(0)}
 if(f==30)await tap('[data-ing="f0"]');if(f==33){await un();await p.click('[data-ing="f0"]');await top(0)}
 if(f>44&&f<58){const k=(f-44)/13;await top(430*k*k*(3-2*k))}
 if(f==60){await p.click('#pgrid .pcard');await p.evaluate(()=>{const y=document.getElementById('ingredients').getBoundingClientRect().top+scrollY;window.scrollTo(0,y-190)})}
 if(f>66){await p.evaluate(()=>window.scrollBy(0,3))}
 await p.screenshot({path:`scr/${String(f).padStart(3,'0')}.png`})}
await b.close()})()
