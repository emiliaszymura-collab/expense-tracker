# Składa 3 nowe reklamy ze wspólnej biblioteki ad.html
import re
s=open('ad/ad.html').read()
css=s[:s.index('</style>')]
js=s[s.index("const $=i=>"):s.index("// produkty 3D")] if "// produkty 3D" in s else s[s.index("const $=i=>"):s.index("// produkty (proste")]
STAR='<svg class="star a" viewBox="0 0 24 24"><path fill="#fff" style="filter:drop-shadow(0 .5px .6px rgba(120,80,0,.55))" d="M12 .8C13 8 16 11 23.2 12 16 13 13 16 12 23.2 11 16 8 13 .8 12 8 11 11 8 12 .8Z"/></svg>'
CSS=css+'''
.c{text-align:center}.big{font-weight:800;font-size:236px;letter-spacing:-.065em;line-height:1;font-variant-numeric:tabular-nums}
.pill{border-radius:80px;font-weight:700;letter-spacing:-.02em;white-space:nowrap;box-shadow:0 22px 44px rgba(60,50,15,.16),inset 0 3px 3px rgba(255,255,255,.8),inset 0 -6px 10px rgba(80,70,30,.09);background:#fff}
#burst{position:absolute;inset:0;perspective:1300px}.pc{position:absolute;left:0;top:0;width:1080px;height:1920px}
.reel{position:relative;width:150px;height:260px;overflow:hidden;background:linear-gradient(#e9e9e6,#fff 22%,#fff 78%,#e9e9e6);border-radius:34px;box-shadow:0 22px 40px rgba(60,50,15,.16),inset 0 0 0 2px #fff}
.reel div{position:absolute;left:0;right:0;text-align:center;font-weight:800;font-size:190px;letter-spacing:-.05em;line-height:260px}
</style></head><body><div id="stage"><div id="cam">'''
END='''</div><div class="a" id="note" style="font-size:25px;font-weight:500;color:#85837B">NOTE</div>
<div class="a y" id="ico" style="width:300px;height:300px;border-radius:66px;box-shadow:0 30px 60px rgba(170,125,5,.36),inset 0 6px 9px rgba(255,255,255,.85),inset 0 -9px 18px rgba(178,122,0,.5)">'''+STAR+'''</div><div class="a y" id="wipe" style="width:400px;height:400px;border-radius:50%"></div>
<div class="a c" id="e1" style="font-weight:800;font-size:128px;letter-spacing:-.05em;line-height:1.02">E1</div>
<div class="a" id="e2" style="font-weight:800;font-size:76px;letter-spacing:-.05em">blask<span style="color:#D9A900">.</span></div>
<div class="a" id="e3" style="font-weight:700;font-size:44px;background:#17150F;color:#fff;border-radius:60px;padding:28px 52px">blaskceny.pl</div>
<canvas id="cv" width="1080" height="1920" style="position:absolute;inset:0;pointer-events:none"></canvas></div><script>
'''
LIB='''
const rnd=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
// złote iskry: [czas, x, y, ile, siła]
function sparks(t,L){const c=$('cv').getContext('2d');c.clearRect(0,0,1080,1920);L.forEach(([a,x,y,n,f],k)=>{const d=t-a;if(d<0||d>1.7)return;for(let i=0;i<n;i++){const q=i+k*999,an=rnd(q)*6.283,v=f*(.25+rnd(q+.3)),life=.7+rnd(q+.7);if(d>life)continue;const dr=(1-Math.exp(-d*3.2))/3.2,px=x+Math.cos(an)*v*dr,py=y+Math.sin(an)*v*dr*1.1+520*d*d,r=(3+rnd(q+.9)*9)*(1-d/life);c.save();c.translate(px,py);c.rotate(d*6+q);c.fillStyle=['#F6DC63','#EFC93C','#D9A900','#fff'][i%4];c.beginPath();c.moveTo(0,-r*2);c.quadraticCurveTo(0,0,r*2,0);c.quadraticCurveTo(0,0,0,r*2);c.quadraticCurveTo(0,0,-r*2,0);c.quadraticCurveTo(0,0,0,-r*2);c.fill();c.restore()}})}
function finale(t,E){{const g=inn((t-E)/.34),h=out((t-E-.34)/.5);S('wipe',{x:540,y:L(1500,900,C(g*1.3)),s:t<E+.34?L(.01,8,g):8,o:t<E?0:1-seg(t,E+.34,.3)});}
 const p=sp(t,E+.36,13,.6);S('ico',{x:540,y:560,s:C(p,0,2),r:(1-p)*-30,o:t>E+.36?1:0});const st=document.querySelector('.star');st.style.width=st.style.height='186px';S(st,{x:150,y:150,s:C(sp(t,E+.55,14,.55),0,2),r:(1-sp(t,E+.55,14,.6))*-120});
 T('e1',t,E+.6,99,{y:920});T('e2',t,E+.9,99,{y:1150});{const p=sp(t,E+1.1,14,.6);S('e3',{y:1290,s:C(p,0,2),o:C((t-E-1.1)/.1)})}}
const kick=(t,a,g)=>{const d=t-a;return d>0?Math.exp(-d*13)*Math.sin(d*70)*g:0};
const IM=(n,w,x='')=>`<img src="p/${n}.png" style="position:absolute;left:0;top:0;width:${w}px;height:${w*1.6}px;${x}">`;
function turn(el,pre,A,w){el.style.width=w+'px';el.style.height=w*1.6+'px';el.innerHTML='<div style="position:absolute;inset:0;filter:drop-shadow(0 34px 30px rgba(50,42,15,.28))">'+A.map(a=>IM(pre+a,w,'visibility:hidden')).join('')+'</div>';const I=[...el.querySelectorAll('img')];let c=0;return a=>{let b=0;A.forEach((v,i)=>{if(Math.abs(v-a)<Math.abs(A[b]-a))b=i});I[c].style.visibility='hidden';c=b;I[b].style.visibility='inherit'}}
const TA=[];for(let a=-150;a<=-25;a+=5)TA.push(a);for(let a=-24;a<=16;a++)TA.push(a);const SA=[];for(let a=-45;a<=45;a+=3)SA.push(a);
'''
BOOT='''
Promise.all([document.fonts.ready,...[...document.images].map(i=>i.decode())]).then(()=>{render(0);window.OK=1});
</script></body></html>'''
def make(n,body,code,e1,note):
    open(f'ad/{n}.html','w').write(CSS+body+END.replace('E1<',e1+'<',1).replace('NOTE',note)+js+LIB+code+BOOT)
# ---------------- B: rozbita cena ----------------
make('b_rozbita','''
<div class="a big" id="q" style="visibility:hidden">52,99 zł</div><div id="burst"></div>
<div class="a" id="tb"></div>
<div class="a h1" id="t0">Tyle dajesz za krem?</div>
<div class="a h1" id="t1">Ten sam krem.</div><div class="a h1" id="t2">Inny sklep.</div>
<div class="a y" id="np" style="border-radius:70px;padding:34px 66px;box-shadow:0 34px 60px rgba(170,125,5,.36),inset 0 5px 7px rgba(255,255,255,.8),inset 0 -9px 16px rgba(178,122,0,.42)"><div class="big" style="font-size:190px">38,99 zł</div></div>
<div class="a h1" id="s1">Zostaje Ci</div><div class="a" id="reels" style="display:flex;gap:16px;align-items:center"></div><div class="a h1" id="s2" style="font-size:84px">w kieszeni.</div>
''','''
window.DUR=11;const X=1.5;
// odłamki: siatka trójkątów nałożona na cenę
const PCS=[];{const gx=9,gy=5,x0=40,y0=760,w=1000,h=400,V=[];for(let j=0;j<=gy;j++)for(let i=0;i<=gx;i++)V.push([x0+w*i/gx+(i%gx?(rnd(i*7+j)-.5)*80:0),y0+h*j/gy+(j%gy?(rnd(i+j*13+5)-.5)*60:0)]);
 for(let j=0;j<gy;j++)for(let i=0;i<gx;i++){const a=V[j*(gx+1)+i],b=V[j*(gx+1)+i+1],c=V[(j+1)*(gx+1)+i],d=V[(j+1)*(gx+1)+i+1];for(const t of(i+j)%2?[[a,b,c],[b,d,c]]:[[a,b,d],[a,d,c]]){const e=document.createElement('div');e.className='pc';const cx=(t[0][0]+t[1][0]+t[2][0])/3,cy=(t[0][1]+t[1][1]+t[2][1])/3;
 e.style.clipPath='polygon('+t.map(p=>p[0].toFixed(1)+'px '+p[1].toFixed(1)+'px').join(',')+')';e.style.transformOrigin=cx+'px '+cy+'px';e.innerHTML='<div class="big" style="position:absolute;left:0;width:1080px;top:842px;text-align:center">52,99 zł</div>';$('burst').append(e);PCS.push([e,cx,cy,PCS.length])}}}
const tb=turn($('tb'),'tube_',TA,430);
$('reels').innerHTML=[1,4,',',0,0].map((d,i)=>d===','?'<div style="font-weight:800;font-size:190px;line-height:260px">,</div>':`<div class="reel" data-d="${d}">${[...Array(21)].map((_,k)=>`<div style="top:${k*260}px">${(k+d)%10}</div>`).join('')}</div>`).join('')+'<div style="font-weight:800;font-size:110px;letter-spacing:-.04em;margin-left:10px">zł</div>';
window.render=t=>{
 T('t0',t,-.5,X-.05,{y:560,s:.92});
 const cr=kick(t,.5,10)+kick(t,1,18);
 PCS.forEach(([e,cx,cy,i])=>{const d=t-X,r1=rnd(i+1)-.5,r2=rnd(i+50)-.5,r3=rnd(i+90);const pre=(t>.5?1.6:0)+(t>1?4.5:0);
  if(d<0){e.style.opacity=1;const p=1+.05*Math.exp(-Math.max(0,t)*6);e.style.transform=`translate(${r1*pre*2.6}px,${r2*pre*2.6+cr}px) rotate(${r1*pre*.7}deg) scale(${p})`;e.style.filter='none'}
  else{const k=(1-Math.exp(-d*4.5)),dx=(cx-540)*2.1*k+r1*520*k,dy=(cy-960)*3.4*k+r2*600*k+900*d*d;e.style.opacity=C(1.25-d*1.3);e.style.transform=`translate3d(${dx}px,${dy}px,${r3*900*k}px) rotateX(${r1*900*d}deg) rotateY(${r2*900*d}deg)`;e.style.filter=r3>.7?`blur(${k*10}px)`:'none'}});
 // nowa cena i krem
 const p=sp(t,X+.03,16,.55),up=seg(t,4.05,.4);tb(-150*(1-out((t-X)/1.1))+14*Math.sin((t-X)*1.4)*C((t-2.4)/.6));
 S('tb',{y:L(1010,860,p)-up*1500,s:L(.3,1,p),r:(1-p)*-25,o:t>X?1:0,b:up*18});
 const n=sp(t,2.5,17,.58);S('np',{y:L(2300,1360,n)-up*1900,s:L(.8,1,n),r:(1-n)*12-2,o:t>2.5?1:0,b:up*18});
 T('t1',t,2.0,4.0,{y:300});T('t2',t,3.0,4.0,{y:416});
 // licznik jak w automacie
 T('s1',t,4.2,7.3,{y:640});T('s2',t,6.0,7.3,{y:1290});
 {const a=sp(t,4.35,13,.7),z=seg(t,7.3,.3);S('reels',{y:980,s:L(.6,1,a),o:C((t-4.35)/.12)*(1-z),b:z*20});
  document.querySelectorAll('.reel').forEach((r,i)=>{const stop=5+i*.25,f=C((t-4.3)/(stop-4.3)),e=1-Math.pow(1-f,2.4),b=t>stop?Math.exp(-(t-stop)*12)*Math.sin((t-stop)*34)*26:0;const y=(1-e)*-20*260+0,off=L(20*260,0,1-e);[...r.children].forEach((c,k)=>{c.style.transform=`translateY(${-(20*260)*(1-e)+b}px)`});});}
 sparks(t,[[X,540,960,70,1500],[2.6,540,1360,26,900],[5.8,540,980,120,1700],[8.05,540,560,60,1300]]);
 $('cam').style.transform=`translateY(${kick(t,X,30)+kick(t,2.62,14)+kick(t,5.78,14)}px)`;
 S('note',{y:1650,o:seg(t,.2,.2)*(1-seg(t,7.4,.2))});
 finale(t,7.6)};
''','Nie przepłacaj<br>za blask.','Ceny przykładowe')
# ---------------- C: co jest w środku ----------------
CH=[('Aqua',0),('Glycerin',1),('Niacinamide',2),('Parfum',3),('Panthenol',1),('Sodium Hyaluronate',2),('Phenoxyethanol',0),('Limonene',3),('Ascorbic Acid',2),('Dimethicone',0)]
make('c_sklad','''
<div class="a" id="sb"></div><div id="chips"></div>
<div class="a h1" id="t0">Wiesz, co w nim jest?</div>
<div class="a h1" id="t1">Zobacz skład.</div>
<div class="a c" id="cnt" style="font-weight:800;font-size:270px;letter-spacing:-.065em;line-height:1;font-variant-numeric:tabular-nums"></div>
<div class="a" id="cl" style="font-weight:600;font-size:50px;color:#6d6758;letter-spacing:-.02em"></div>
<div class="a h1" id="h2">Wybierz, co chcesz.</div>
<div class="a pill" id="f1" style="font-size:50px;padding:30px 54px">Z niacynamidem</div><div class="a pill" id="f2" style="font-size:50px;padding:30px 54px">Bez zapachu</div>
<div id="grid"></div>
''','''
window.DUR=12;const CH=%s;const COL=['#fff','#E3F4E8','linear-gradient(150deg,#FFF0A0,#F6DC63 48%%,#EFC93C)','#FBE3EA'],INK=['#4d483c','#1F7A44','#17150F','#A93A5E'];
const sb=turn($('sb'),'serum_',SA,640);
const CE=CH.map((c,i)=>{const d=document.createElement('div');d.className='a pill';d.style.cssText=`font-size:46px;padding:24px 42px;background:${COL[c[1]]};color:${INK[c[1]]}`;d.textContent=c[0];$('chips').append(d);return d});
const GN=['serum_9','mas_0','szam_-10','tube_0'],G=[...Array(24)].map((_,i)=>{const d=document.createElement('div');d.className='a';d.style.cssText='width:120px;height:192px';d.innerHTML='<div style="position:absolute;inset:0;filter:drop-shadow(0 10px 9px rgba(50,42,15,.22))">'+IM(({3:'serum_9',10:'tube_0',14:'szam_-10',19:'serum_9'})[i]||GN[(i*7+(i>>2))%%4],120)+'</div>';$('grid').append(d);return d});
window.render=t=>{
 T('t0',t,-.5,2.0,{y:300,s:.94});T('t1',t,2.1,4.9,{y:300});
 const z=out(t/1.6),ex=seg(t,4.95,.4),sq=kick(t,2,.05);
 sb(L(-45,8,out(t/2))+16*Math.sin((t-2)*1.1)*C((t-2)/.6));
 S('sb',{y:L(1150,980,z)+ex*0,s:L(L(1.75,.98,z),.8,sp(t,2,11,.8))*(1-ex*.7),sx:undefined,o:(1-ex),b:(1-out(t/.7))*22+ex*20,r:Math.sin(t*1.3)*1.5});
 CE.forEach((e,i)=>{const a=2+i*.05,p=sp(t,a,10,.62),side=i%%2?1:-1,row=i>>1,x=540+side*(318+(row%%2)*14),y=560+row*200,f=Math.sin(t*1.6+i)*9;
  S(e,{x:L(540,x,p),y:L(900,y,p)+f,s:C(L(.1,.86,p),0,2),r:(1-p)*side*50+side*2,o:C((t-a)/.08)*(1-ex),b:ex*16})});
 // część 2: prawdziwe liczby z bazy
 const T1=6.5,T2=8,tq=Math.floor(t*30+1e-4)/30;let n=3006*out((tq-5.05)/.9);if(tq>T1+.1)n=L(3006,309,out((tq-T1-.1)/.6));if(tq>T2+.1)n=L(309,143,out((tq-T2-.1)/.5));
 const zz=seg(t,9.45,.3);$('cnt').textContent=Math.round(n).toLocaleString('pl-PL').replace(/^(\\d)(\\d{3})$/,'$1 $2');
 {const p=sp(t,5.05,13,.7);S('cnt',{y:560+kick(t,T1+.1,10)+kick(t,T2+.1,14),s:L(.7,1,p),o:C((t-5.05)/.15)*(1-zz),b:zz*20})}
 $('cl').textContent=t<T1+.1?'składów w naszej bazie':'kosmetyków dla Ciebie';S('cl',{y:735,o:C((t-5.2)/.2)*(1-zz),b:zz*20});
 T('h2',t,5.7,9.4,{y:300,s:.86});
 [['f1',T1,300],['f2',T2,785]].forEach(([id,a,x])=>{const p=sp(t,a-.7,14,.65),on=C((t-a)/.12),pr=seg(t,a-.1,.1)*(1-seg(t,a,.15));$(id).style.background=on>.5?COL[2]:'#fff';S(id,{x,y:880,s:C(p,0,2)*(1-.1*pr)*(1+.06*Math.sin(C((t-a)/.3)*3.14)),o:C((t-a+.7)/.1)*(1-zz),b:zz*20})});
 G.forEach((e,i)=>{const c=i%%6,r=i>>2>5?5:Math.floor(i/6),a=5.15+i*.018,p=sp(t,a,14,.7),k1=[0,3,5,8,10,13,14,17,19,22].includes(i)?0:1,k2=[3,10,14,19].includes(i)?0:1;const d=k1?seg(t,T1+.1+rnd(i)*.15,.4):(k2?seg(t,T2+.1+rnd(i)*.15,.4):0),keep=!k2?sp(t,T2+.3,12,.7):0,ki=[3,10,14,19].indexOf(i);
  let x=150+c*156,y=1100+r*150;x=L(x,240+ki*200,keep);y=L(y,1290,keep);S(e,{x,y:y+(1-p)*500+d*300,s:L(L(.5,.8,p),1.45,keep),r:d*(rnd(i+3)-.5)*90,o:C((t-a)/.1)*(1-d)*(1-zz),b:d*10+zz*16})});
 sparks(t,[[T1+.05,300,880,24,700],[T2+.05,785,880,24,700],[T2+.4,540,1290,50,1100],[10.05,540,560,60,1300]]);
 $('cam').style.transform=`translateY(${kick(t,2,16)}px)`;
 S('note',{y:1650,o:seg(t,2.3,.2)*(1-seg(t,4.8,.2))});
 finale(t,9.6)};
'''%str([list(c) for c in CH]),'Sprawdź skład,<br>zanim kupisz.','Przykładowy skład')
# ---------------- D: minus 50% ----------------
make('d_promocja','''
<svg class="a" id="ch" width="1080" height="1920" viewBox="0 0 1080 1920" style="overflow:visible"><defs><linearGradient id="fl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3D24B" stop-opacity=".6"/><stop offset="1" stop-color="#F3D24B" stop-opacity="0"/></linearGradient></defs><path id="ar" fill="url(#fl)"/><path id="ln" fill="none" stroke="#EBC22E" stroke-width="14" stroke-linejoin="round" stroke-linecap="round"/><circle id="dt" r="24" fill="#17150F" stroke="#fff" stroke-width="9"/></svg>
<div class="a pill" id="l1" style="font-size:44px;padding:20px 38px">wrzesień: <b>39 zł</b></div><div class="a pill" id="l2" style="font-size:44px;padding:20px 38px;background:#17150F;color:#fff">tydzień temu: <b>78 zł</b></div><div class="a pill" id="l3" style="font-size:44px;padding:20px 38px;background:#C8281E;color:#fff">„promocja”: <b>39 zł</b></div>
<div class="a h1" id="t1">Zdejmijmy naklejkę.</div><div class="a h1" id="t2">Było 39. Jest 39.</div>
<div class="persp"><div class="a" id="stk" style="width:900px;height:900px;border-radius:50%;background:radial-gradient(circle at 34% 26%,#F2564A,#D42A1F 55%,#A8170E);box-shadow:0 50px 80px rgba(120,20,10,.4),inset 0 10px 16px rgba(255,255,255,.4),inset 0 -18px 34px rgba(80,0,0,.45);color:#fff"><div class="a c" style="left:450px;top:400px;transform:translate(-50%,-50%);font-weight:800;font-size:330px;letter-spacing:-.07em;line-height:1">−50%</div><div class="a" style="left:450px;top:640px;transform:translate(-50%,-50%);font-weight:800;font-size:84px;letter-spacing:-.03em">SUPER OKAZJA</div></div></div>
<div class="a h1" id="t0" style="font-size:150px">Na pewno?</div>
''','''
window.DUR=11;const K=[[0,39],[.12,39.6],[.25,38.7],[.4,39.4],[.55,38.9],[.66,39.2],[.7,39],[.735,78],[.8,77.6],[.88,78],[.915,39],[1,39]];
const val=p=>{let i=1;while(i<K.length-1&&K[i][0]<p)i++;const a=K[i-1],b=K[i];return L(a[1],b[1],C((p-a[0])/(b[0]-a[0])))},px=p=>L(90,990,p),py=v=>L(1330,760,(v-30)/52);const PT=[];for(let i=0;i<=500;i++)PT.push([px(i/500),py(val(i/500))]);
window.render=t=>{
 const s=sp(t,-.12,17,.55),bt=kick(t,.5,.05)+kick(t,1,.05),pe=C((t-2.5)/.75),pk=pe*pe;
 S('stk',{x:540+pk*700,y:900-pk*1500+Math.sin(pe*3)*60,s:L(1.9,1,C(s,0,2))*(1+bt),r:-9+Math.sin(t*2.2)*2+pk*50,rx:pk*70,ry:pk*-85,o:1-C((pe-.85)/.15),b:(1-C((t+.12)/.25))*16});
 T('t0',t,1.5,2.4,{y:1530});T('t1',t,2.75,5.6,{y:330,s:.95});
 const d=C((t-3)/2.5),pr=d<.7?L(0,.7,io(d/.7)):L(.7,1,(d-.7)/.3),n=Math.max(1,Math.round(pr*500)),z=seg(t,7.4,.3),o=(t>2.95?1:0)*(1-z);
 $('ln').setAttribute('d','M'+PT.slice(0,n+1).map(p=>p.join(' ')).join('L'));$('ar').setAttribute('d','M'+PT.slice(0,n+1).map(p=>p.join(' ')).join('L')+`L${PT[n][0]} 1440L90 1440Z`);$('dt').setAttribute('cx',PT[n][0]);$('dt').setAttribute('cy',PT[n][1]);S('ch',{o,b:z*18});
 const lb=(id,a,x,y)=>{const p=sp(t,a,15,.6);S(id,{x,y,s:C(p,0,2),o:C((t-a)/.1)*(1-z),b:z*18})};lb('l1',3.6,300,1130);lb('l2',5.0,650,660);lb('l3',5.5,790,1440);
 T('t2',t,6.0,7.4,{y:330});
 {const p=sp(t,6.0,14,.5);$('t2').style.transform+=` scale(${C(L(.8,1,p),0,2)})`}
 sparks(t,[[0,540,900,40,1500],[6.02,540,330,50,1200],[8.05,540,560,60,1300]]);
 $('cam').style.transform=`translateY(${kick(t,.02,20)+kick(t,4.84,16)+kick(t,6.05,12)}px)`;
 S('note',{y:1650,o:seg(t,3.2,.2)*(1-z)});
 finale(t,7.6)};
''','Promocja?<br>Sprawdź.','Przykładowa historia ceny')
