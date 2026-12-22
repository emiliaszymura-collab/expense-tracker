import numpy as np,wave
SR=48000;D=17.8;N=int(SR*D);B=np.zeros((N,2));rng=np.random.default_rng(4)
T=lambda d:np.arange(int(SR*d))/SR
def put(x,t,g=1,pan=0):
    i=int(t*SR);x=x[:max(0,N-i)];B[i:i+len(x),0]+=x*g*(1-max(0,pan));B[i:i+len(x),1]+=x*g*(1+min(0,pan))
def bp(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(F/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4),len(x))
def whoosh(d,peak=.55,lo=180,hi=1500):
    x=T(d)/d;e=np.where(x<peak,(x/peak)**2.2,((1-x)/(1-peak))**1.6);y=bp(rng.standard_normal(len(x)),lo,hi);return y/abs(y).max()*e
def hit(f=52,d=.45,c=.25):
    x=T(d);y=np.sin(2*np.pi*np.cumsum(f+130*np.exp(-x*38))/SR)*np.exp(-x*9);n=bp(rng.standard_normal(len(x)),300,2600);return np.tanh(1.6*y)*.8+n/abs(n).max()*np.exp(-x*70)*c
def bell(f,d=1.1):
    x=T(d);return sum(a*np.sin(2*np.pi*f*m*x)*np.exp(-x*k) for m,a,k in[(1,1,4.5),(2,.35,7),(3.01,.12,11)])*np.minimum(1,x*400)
def pop(f=420,d=.13):
    x=T(d);return np.sin(2*np.pi*np.cumsum(f*(1+.9*x/d))/SR)*np.exp(-x*32)*np.minimum(1,x*600)
def tick(f=1300):
    x=T(.05);return np.sin(2*np.pi*f*x)*np.exp(-x*110)
put(whoosh(.7,.15),0,.35);put(pop(520),.32,.35);put(bell(1318),.36,.1)
put(whoosh(.45),.98,.2);put(pop(360),1.32,.25);put(tick(900),2.02,.45);put(pop(300,.09),2.05,.3)
put(whoosh(.9,.5,120,1100),2.2,.5);put(pop(260),3.0,.3)
for i,t in enumerate([3.42,3.68,3.94,4.2,4.46,4.72]):put(hit(56+i*3),t+.1,.5,[-.3,.3][i%2]);put(whoosh(.2,.8),t-.08,.12)
put(whoosh(.55,.85),4.85,.4);put(hit(42,.9,.5),5.38,.95);put(bell(1046),5.95,.16);put(bell(1568),6.03,.13)
put(whoosh(.7,.45),6.32,.45)
for i,t in enumerate([7.22,7.44,7.64,7.84]):put(hit(85+i*8,.2,.3),t,.33);put(pop(300+i*60),t,.25)
put(whoosh(.6,.5),8.05,.36)
for i in range(4):put(tick(1000+i*120),8.42+i*.16,.28);put(pop(440+i*70,.09),8.42+i*.16,.2)
for i in range(4):put(tick(700),9.12+i*.11,.22)
put(bell(1174),9.78,.13);put(bell(1760),9.85,.1)
put(whoosh(1.0,.35,150,2200),10.75,.6);put(hit(48,.6,.2),11.0,.5)
# ton podąża za ceną: w górę, potem w dół
x=T(2.5);u=x/2.5;f=330*2**(np.interp(u,[0,.55,.62,1],[0,1.0,1.0,-.35]));y=np.sin(2*np.pi*np.cumsum(f)/SR)+.3*np.sin(4*np.pi*np.cumsum(f)/SR);put(y*np.minimum(1,x*8)*np.minimum(1,(2.5-x)*10)*(.75+.25*np.sin(2*np.pi*11*x)),10.95,.07)
for i,fq in enumerate([784,988,1319]):put(bell(fq,1.4),13.47+i*.09,.17)
put(hit(60,.35,.1),13.45,.4)
put(whoosh(.6,.6),14.68,.6);put(hit(42,.9,.35),15.1,.8);put(pop(520),15.4,.3);put(bell(1318,1.8),15.45,.13);put(bell(1976,1.8),15.55,.08);put(pop(380),15.98,.28)
# lekki pogłos
w=bp(rng.standard_normal(int(SR*.7)),200,4500)*np.exp(-T(.7)*8);w/=np.sqrt((w**2).sum());L=2**int(np.ceil(np.log2(N+len(w))))
for c in(0,1):B[:,c]+=.13*np.fft.irfft(np.fft.rfft(B[:,c],L)*np.fft.rfft(np.roll(w,c*311),L),L)[:N]
B=np.tanh(B*1.1);B*=.84/abs(B).max();B[-4800:]*=np.linspace(1,0,4800)[:,None]
h=wave.open('sfx.wav','wb');h.setnchannels(2);h.setsampwidth(2);h.setframerate(SR);h.writeframes((B*32767).astype('<i2').tobytes())
