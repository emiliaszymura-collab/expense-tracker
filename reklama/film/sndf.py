# Dźwięk filmu: deszcz, uderzenia, niski pomruk. Bez melodii.
import numpy as np,os
P='/tmp/claude-0/s/694174497748/scratchpad/ad/';os.chdir(P)
exec(open('snd.py').read().split("put(whoosh(.7,.15),0,.35)")[0]);exec(open('snd2.py').read().split("import numpy as np,wave\n")[1].split("render('b_rozbita'")[0])
F=1/24;CUT=[0,27*F,61*F,101*F,127*F];END=(127+60)*F;DUR=END+1.6
def drop(t,g=1,p=0):
    x=T(.12);f=rng.uniform(700,1900);put(np.sin(2*np.pi*np.cumsum(f*(1+1.1*x/.12))/SR)*np.exp(-x*46)*np.minimum(1,x*900),t,g,p)
def boom(t,g=1):
    x=T(1.6);y=np.sin(2*np.pi*np.cumsum(34+70*np.exp(-x*16))/SR)*np.exp(-x*3);n=bp(rng.standard_normal(len(x)),60,900);put(np.tanh(2.2*y)*.8+n/abs(n).max()*np.exp(-x*16)*.5,t,g)
def splash(t,g=1):
    x=T(.9);n=bp(rng.standard_normal(len(x)),700,6500);put(n/abs(n).max()*np.exp(-x*6.5)*np.minimum(1,x*140),t,.55*g)
    for _ in range(26):drop(t+.05+rng.exponential(.22),.05*g,rng.uniform(-.8,.8))
def film():
    x=T(DUR);n=bp(rng.standard_normal(len(x)),900,7200);m=bp(rng.standard_normal(len(x)),140,620);lvl=np.interp(x,[0,CUT[1],CUT[2],CUT[4],END,DUR],[.075,.05,.085,.1,.07,0])
    put(n/n.std()*lvl*.55,0,1,.15);put(np.roll(n,4100)/n.std()*lvl*.55,0,1,-.15);put(m/m.std()*lvl*.5,0)
    t=0
    while t<END:drop(t,rng.uniform(.01,.045),rng.uniform(-.9,.9));t+=rng.exponential(.045)
    d=(np.sin(2*np.pi*43.6*x)+.6*np.sin(2*np.pi*65.4*x+np.sin(x*2)))*np.interp(x,[0,1,CUT[4],END-.2,END+.05,DUR],[0,.05,.1,.15,.02,0]);put(d,0)
    s=5*F;put(whoosh(.24,.9,120,1600),max(0,s-.2),.5);boom(s,1);put(hit(70,.35,.7),s,.7);splash(s,1)
    boom(CUT[1],.45);put(whoosh(.8,.3,90,800),CUT[1]+.1,.22);boom(CUT[2],.6);put(whoosh(1.4,.6,100,1300),CUT[2],.3)
    put(whoosh(1.0,.5,160,2600),CUT[3]-.05,.75);boom(CUT[4],.95);splash(CUT[4],.35)
    put(whoosh(2.2,.96,80,1500),END-2.2,.5);boom(END,1)
    drop(END+.55,.35);drop(END+.62,.12,.4)
render('film',DUR,film,DUR+9,0);print(DUR)
