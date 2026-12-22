import sys;exec(open('snd.py').read().split("put(whoosh(.7,.15),0,.35)")[0])
import numpy as np,wave
def render(name,dur,fx,start,gapfill):
    global N,B
    N=int(SR*dur);B=np.zeros((N,2));fx();S=B.copy();B=np.zeros((N,2))
    ch=[(110,[440,523.25,659.25]),(87.31,[440,523.25,698.46]),(130.81,[392,523.25,659.25]),(98,[392,493.88,587.33])]
    t=start;b=0;duck=np.ones(N)
    while t<dur-.05:
        bar=ch[(b//4)%4];last=t>dur-1.6
        if not last:
            put(hit(50,.3,.12),t,.5);i=int(t*SR);n=min(N-i,int(.22*SR));duck[i:i+n]=np.minimum(duck[i:i+n],np.linspace(.45,1,n))
            if b%2:
                x=T(.16);n_=bp(rng.standard_normal(len(x)),900,5200);put(n_/abs(n_).max()*np.exp(-x*32),t,.16)
            x=T(.05);h=bp(rng.standard_normal(len(x)),5000,9500);put(h/abs(h).max()*np.exp(-x*90),t+.25,.05,.3)
        t+=.5;b+=1
    M=B;B=np.zeros((N,2));t=start;b=0
    while t<dur-.05:
        f,c=ch[(b//8)%4]
        if b%2==0 and t<dur-1.4:
            x=T(.24);put(np.tanh(1.8*np.sin(2*np.pi*f*x))*np.exp(-x*5)*np.minimum(1,x*300),t,.17)
        q=c[[0,2,1,2,0,1,2,1][b%8]];x=T(.5);put((np.sin(2*np.pi*q*x)+.3*np.sin(4*np.pi*q*x))*np.exp(-x*9)*np.minimum(1,x*500),t,.06,[-.35,.35][b%2])
        if b%8==0:
            x=T(2.05);e=np.minimum(1,x*3)*np.minimum(1,(2.05-x)*4)
            for k,q in enumerate(c):put(sum(np.sin(2*np.pi*q/2*d*x) for d in(.997,1,1.003))/3*e,t,.035,[-.4,0,.4][k])
        t+=.25;b+=1
    B*=duck[:,None]*1.0
    for nm,X in((name,S+(M+B)*.62),(name+'_sfx',S)):
        w=bp(rng.standard_normal(int(SR*.6)),200,4500)*np.exp(-T(.6)*8);w/=np.sqrt((w**2).sum());L=2**int(np.ceil(np.log2(N+len(w))));Y=X.copy()
        for c in(0,1):Y[:,c]+=.11*np.fft.irfft(np.fft.rfft(X[:,c],L)*np.fft.rfft(np.roll(w,c*311),L),L)[:N]
        Y=np.tanh(Y*1.15);Y*=.84/abs(Y).max();Y[-4800:]*=np.linspace(1,0,4800)[:,None]
        h=wave.open(nm+'.wav','wb');h.setnchannels(2);h.setsampwidth(2);h.setframerate(SR);h.writeframes((Y*32767).astype('<i2').tobytes())
def glass(t,g=1):
    for i in range(46):
        d=abs(rng.normal(0,.16));f=rng.uniform(1700,5200);x=T(.35);put(np.sin(2*np.pi*f*x)*np.exp(-x*rng.uniform(14,34)),t+d,g*.055*np.exp(-d*3),rng.uniform(-.7,.7))
def fin(E):
    put(whoosh(.6,.6),E-.12,.5);put(hit(42,.9,.35),E+.36,.75);put(pop(520),E+.6,.25);put(bell(1318,1.8),E+.6,.12);put(bell(1976,1.8),E+.7,.07);put(pop(380),E+1.12,.25)
def fb():
    put(hit(60,.3,.2),0,.4)
    for t,g in((.5,.4),(1,.6)):put(tick(2400),t,g);glass(t,.25);put(hit(80,.2,.3),t,.35)
    put(whoosh(.5,.92),1.04,.45);put(hit(40,1,.6),1.5,1);glass(1.5,1.25);put(whoosh(.5,.5),2.2,.3);put(hit(55),2.62,.65);put(bell(1046),2.7,.12);put(whoosh(.5,.5),4.0,.35)
    k=4.4
    while k<5.75:put(tick(1100),k,.16);k+=.045+(k-4.4)*.03
    for i in range(4):put(hit(90+i*8,.15,.3),5+i*.25,.35);put(tick(1500),5+i*.25,.3)
    for i,f in enumerate((784,988,1319,1568)):put(bell(f,1.3),5.8+i*.07,.15)
    fin(7.6)
def fc():
    put(whoosh(1.2,.5,90,900),0,.4)
    put(hit(50,.5,.3),2,.7)
    for i in range(10):put(pop(320+i*35),2.05+i*.05,.24,[-.4,.4][i%2])
    put(whoosh(.5,.5),4.8,.35);k=5.1
    while k<5.9:put(tick(900),k,.13);k+=.05
    for a in(6.5,8):
        put(tick(900),a,.5);put(pop(300,.09),a+.02,.35);put(hit(60,.3,.2),a+.1,.5);put(whoosh(.45,.3),a+.1,.25);k=a+.15
        while k<a+.65:put(tick(1300),k,.11);k+=.045
    for i,f in enumerate((784,988,1319)):put(bell(f,1.3),8.4+i*.08,.15)
    fin(9.6)
def fd():
    put(hit(40,.9,.6),.02,1);put(whoosh(.3,.2),0,.3)
    for t in(.5,1):put(hit(70,.2,.3),t,.4)
    put(pop(240,.2),1.52,.4);put(whoosh(.9,.45,150,2600),2.4,.6);x=T(.5);n=bp(rng.standard_normal(len(x)),1200,4200);put(n/abs(n).max()*(np.sin(2*np.pi*38*x)>0)*np.exp(-x*4),2.45,.13)
    put(pop(420),3.6,.28);x=T(2.5);p=np.interp(x/2.5,[0,.79,.85,.955,.97,1],[0,0,1,1,0,0]);f=294*2**p;put(np.sin(2*np.pi*np.cumsum(f)/SR)*np.minimum(1,x*8)*np.minimum(1,(2.5-x)*9),3,.055)
    put(hit(70,.3,.3),4.85,.55);put(pop(520),5,.3);put(pop(260,.18),5.5,.35);put(hit(48,.6,.3),6.05,.8)
    for i,f in enumerate((784,988,1319)):put(bell(f,1.3),6.1+i*.08,.14)
    fin(7.6)
render('b_rozbita',11,fb,2.0,0);render('c_sklad',12,fc,2.0,0);render('d_promocja',11,fd,3.0,0)
