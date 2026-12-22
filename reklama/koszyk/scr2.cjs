// prawdziwy koszyk Blask; nazwy marek i sklepów zamienione na neutralne, bo ceny na stronie są jeszcze przykładowe
const {chromium}=require('/opt/node22/lib/node_modules/playwright');(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'});const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true});
await p.goto('file:///home/user/expense-tracker/cosmetics-price-compare/renderer/index.html');await p.waitForSelector('.pcard');
await p.addStyleTag({content:'*{scroll-behavior:auto!important;transition:none!important;animation:none!important}#demoBar,.toast,#toast{display:none!important}'});
const pick=await p.evaluate(()=>{const f=(re)=>RAW.map((r,i)=>[i,r]).filter(x=>re.test(x[1][1])).slice(0,8).map(x=>[x[0],x[1][0],x[1][1],x[1][4]]);return{sz:f(/szmink|pomadk/i),tu:f(/tusz/i),kr:f(/krem/i)}}).catch(e=>String(e));console.log(JSON.stringify(pick));
let ids=[0,0,0];const nm=['Szminka','Tusz do rzęs','Krem do twarzy'];
const add=i=>p.evaluate(i=>{const e=document.createElement('button');e.dataset.add=i;(document.querySelector('.pcard').parentNode).appendChild(e);e.click();e.remove()},ids[i]);
const open=()=>p.evaluate(()=>{document.getElementById('cartCnt').closest('button,a').click()});
const neu=()=>p.evaluate(({ids,nm})=>{ids.forEach((id,i)=>{document.querySelectorAll(`.citem [data-open="${id}"].citem-info`).forEach(e=>{e.querySelector('.citem-brand').textContent='KOSMETYK '+(i+1);e.querySelector('.citem-name').textContent=nm[i]})});
 const S=window.__S||(window.__S={});const w=document.createTreeWalker(document.getElementById('cartBody'),NodeFilter.SHOW_TEXT);const L=['Rossmann','Hebe','Notino','Douglas','Sephora','Superpharm','Ezebra'];const rows=[...document.querySelectorAll('.ccmp-nm')].map(e=>e.textContent);if(rows.length&&!Object.keys(S).length)rows.concat(L).forEach(n=>{if(L.includes(n)&&!S[n])S[n]='Sklep '+'ABCDEFG'[Object.keys(S).length]});
 let n;while(n=w.nextNode())for(const s of L)if(n.data.includes(s))n.data=n.data.split(s).join(S[s]||'sklepie')},{ids,nm});
const Y=()=>p.evaluate(()=>{const c=document.querySelector('.ccmp');return c?c.getBoundingClientRect().top+scrollY:0});
const top0=()=>p.evaluate(()=>document.querySelector('.cart-head').getBoundingClientRect().top+scrollY);
// wybierz zestaw, który ma w całości co najmniej 4 sklepy
let best=null;const clr=()=>p.evaluate(()=>document.getElementById('cartClear')?.click());
for(const a of pick.sz.slice(0,6))for(const t of pick.tu.slice(0,6))for(const k of pick.kr.slice(0,5)){ids=[a[0],t[0],k[0]];await clr();for(const i of [0,1,2])await add(i);await open();
 const r=await p.evaluate(()=>({n:document.querySelectorAll('.ccmp-row').length,part:!!document.querySelector('.ccmp-part'),s:parseFloat((document.querySelector('.ccmp-save')?.textContent||'0').replace(/[^0-9,]/g,'').replace(',','.'))}));
 if(!r.part&&(!best||r.n>best.n||(r.n==best.n&&r.s>best.s)))best={...r,ids}}
ids=best.ids;console.log('zestaw',JSON.stringify(best));await clr();
// poznaj mapę sklepów z pełnego koszyka, potem zacznij od jednej rzeczy
for(const i of [0,1,2])await add(i);await open();await neu();console.log('sklepy',JSON.stringify(await p.evaluate(()=>window.__S)),(await p.innerText('.ccmp')).replace(/\n/g,' | '));
for(const i of [2,1]){await p.click(`[data-rm="${ids[i]}"]`);}await neu();
let y0=await top0();const go=y=>p.evaluate(y=>window.scrollTo(0,y),y);let y1;
for(let f=0;f<120;f++){
 if(f==14||f==28){await p.evaluate(()=>document.querySelector('.logo,[data-home],header a')?.click());await add(f==14?1:2);await open();await neu()}
 if(f<44)await go(y0-150);
 if(f==43)y1=await Y();
 if(f>=44){const k=Math.min(1,(f-44)/16),e=k*k*(3-2*k);await go((y0-150)+(y1-190-(y0-150))*e)}
 await p.screenshot({path:`scr2/${String(f).padStart(3,'0')}.png`})}
await b.close()})()
