import cv2,numpy as np
N=84;S=.5
cap=cv2.VideoCapture('v/42636.mp4');cap.set(cv2.CAP_PROP_POS_FRAMES,38)
bgc=cv2.VideoCapture('v/381.mp4');bgc.set(cv2.CAP_PROP_POS_FRAMES,280)
F=[];Q=[]
def fit(m):
    c=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea)[:,0].astype(np.float32)
    (cx,cy),(w,h),a=cv2.minAreaRect(c)
    if w>h:w,h=h,w;a+=90
    if a>45:a-=90
    if a<-45:a+=90
    t=np.deg2rad(a);R=np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]]);p=(c-[cx,cy])@R.T;L=[]
    for ax,sg,o,d,e in((0,-1,1,h,w),(1,-1,0,w,h),(0,1,1,h,w),(1,1,0,w,h)):   # lewa góra prawa dół
        q=p[(np.abs(p[:,o])<d*.33)&(p[:,ax]*sg>e*.5-e*(.012 if (ax,sg)==(1,-1) else .12))]
        k=np.polyfit(q[:,o],q[:,ax],1);r=np.abs(np.polyval(k,q[:,o])-q[:,ax]);q=q[r<np.median(r)*2.5+1];L.append((ax,np.polyfit(q[:,o],q[:,ax],1)))
    def X(v,hh):   # x=a*y+b ; y=c*x+d
        a_,b_=v[1];c_,d_=hh[1];x=(a_*d_+b_)/(1-a_*c_);return[x,c_*x+d_]
    return np.array([X(L[0],L[1]),X(L[2],L[1]),X(L[2],L[3]),X(L[0],L[3])])@R+[cx,cy]
for i in range(N):
    ok,f=cap.read();f=cv2.resize(f,None,fx=S,fy=S,interpolation=cv2.INTER_AREA);b,g,r=[f[...,k].astype(np.int16) for k in range(3)]
    m=((b>120)&(b-g>60)&(b-r>90)).astype(np.uint8)*255;m2=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8));F.append((f,m));Q.append(fit(m2))
Q=np.array(Q)
# górna krawędź jest zasłonięta przez wycięcie: licz ją z boków i stałych proporcji ekranu
w=np.linalg.norm(Q[:,2]-Q[:,3],axis=1);hl=np.linalg.norm(Q[:,0]-Q[:,3],axis=1);hr=np.linalg.norm(Q[:,1]-Q[:,2],axis=1)
rl,rr=np.median(hl/w),np.median(hr/w);print('proporcje',rl,rr,'odchył',np.abs(hl/w-rl).max(),np.abs(hr/w-rr).max())
for a,b_,r in((0,3,2.18),(1,2,2.18)):
    u=Q[:,a]-Q[:,b_];u/=np.linalg.norm(u,axis=1)[:,None];Q[:,a]=Q[:,b_]+u*(w*r)[:,None]
print('róg min',Q.min((0,1)),'max',Q.max((0,1)))
K=np.hanning(9);K/=K.sum();QS=np.stack([[np.convolve(np.pad(Q[:,a,b],4,mode='edge'),K,'valid') for b in range(2)] for a in range(4)]).transpose(2,0,1)
e=np.abs(Q-QS).max((1,2));print('drgania śledzenia max',e.max(),'klatka',e.argmax(),'mediana',np.median(e));print('skok klatka-klatka po wygładzeniu',np.abs(np.diff(QS,2,axis=0)).max())

# dwa osobne ujęcia telefonu: A = wrzucanie do koszyka, B = zbliżenie na najtańszy sklep
import os
os.makedirs('ph4',exist_ok=True)
OH,OW=1920,1080
def solidfill(fg,key,near):
    """kolor brzegu dłoni bierz z jej wnętrza, bez zielonej poświaty"""
    m=cv2.erode((key<.04).astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32)
    n=cv2.GaussianBlur(m,(0,0),3.2)[...,None]+1e-4;e=cv2.GaussianBlur(fg*m[...,None],(0,0),3.2)/n
    lum=fg.max(2);band=cv2.GaussianBlur((near*(m==0)*(lum>70)).astype(np.float32),(0,0),1.0)[...,None];return fg*(1-band)+np.where(n>.02,e,fg)*band
yy,xx=np.mgrid[0:1688,0:780].astype(np.float32);refl=np.clip(1-np.abs((xx/780*1.0+yy/1688*1.3)-.75)/.55,0,1)[...,None]**2
def shot(name,n,scr0,h0,z0,z1,focus,ty,bt):
    bg=cv2.VideoCapture('v/52033.mp4');bg.set(cv2.CAP_PROP_POS_MSEC,bt*1000);lim=[1e9,-1e9,1e9]
    for j in range(n):
        f,_=F[h0+j];q=QS[h0+j];s=cv2.imread(f'scr2/{scr0+j:03d}.png').astype(np.float32);h,w=s.shape[:2]
        s=s*np.float32([.83,.865,.885])+refl[:h,:w]*13+5
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(q))
        ff=f.astype(np.float32);b,g,r=ff[...,0],ff[...,1],ff[...,2]
        al=np.clip((b-np.maximum(g,r)-22)/60,0,1);key=np.clip((g-np.maximum(r,b)-5)/24,0,1);near=cv2.dilate((key>.8).astype(np.uint8),np.ones((9,9),np.uint8));near=cv2.morphologyEx(near,cv2.MORPH_OPEN,np.ones((15,15),np.uint8));key=key*near
        g2=np.minimum(g,np.maximum(r,b)*.95);b2=np.where(al>0,np.minimum(b,np.maximum(g2,r)*1.05),b);ed=cv2.GaussianBlur(cv2.dilate((al>.05).astype(np.uint8),np.ones((9,9),np.uint8)).astype(np.float32),(0,0),1.2)[...,None];b0=np.dstack([b2,g2,r]);fg=solidfill(b0,key,near);fg=fg*(1-ed)+np.minimum(fg,r[...,None]*np.float32([1.04,1.0,1.0]))*ed
        fg=np.clip(fg*np.float32([.93,.99,1.05]),0,255);fg=255*np.power(fg/255,1.06)
        k=j/(n-1);z=z0+(z1-z0)*k
        c0=QS[h0:h0+n].mean((0,1));c=q.mean(0);c=c-(c-c0)*.12
        if focus is not None:
            d=cv2.perspectiveTransform(np.float32([[focus]]),M)[0,0]-q.mean(0);c=c+d
        A=np.float32([[z,0,OW*.49-c[0]*z],[0,z,ty-c[1]*z]]);A3=np.vstack([A,[0,0,1]]).astype(np.float64)
        lim=[min(lim[0],A[1,2]+f.shape[0]*z),max(lim[1],A[0,2]),0]
        W=cv2.GaussianBlur(cv2.warpPerspective(s,A3@M,(OW,OH),flags=cv2.INTER_AREA),(0,0),.75)
        sm=lambda m:np.clip((cv2.GaussianBlur(cv2.warpAffine(m,A,(OW,OH),flags=cv2.INTER_CUBIC),(0,0),1.8)-.5)*1.6+.5,0,1)[...,None]
        aw=sm(al);kw=np.clip((sm(1-key)-.45)/.55,0,1)
        ok,B=bg.read();B=cv2.resize(B,(1920,1080),interpolation=cv2.INTER_AREA);B=cv2.GaussianBlur(B,(0,0),15 if focus is None else 24).astype(np.float32)
        Bv=cv2.resize(B,None,fx=OH/1080,fy=OH/1080)[:,1150:1150+OW]*1.04
        sh=cv2.GaussianBlur(cv2.warpAffine((1-key).astype(np.float32),np.float32([[z,0,A[0,2]+26],[0,z,A[1,2]+44]]),(OW,OH)),(0,0),46)[...,None]
        P=cv2.warpAffine(fg,A,(OW,OH),flags=cv2.INTER_CUBIC);P=P*(1-aw)+W*aw
        Bd=Bv*(1-.3*sh);wrap=cv2.GaussianBlur(1-kw,(0,0),12)[...,None]*kw*.28*(1-aw)   # światło tła zachodzi na krawędzie
        P=P*(1-wrap)+np.maximum(P,cv2.GaussianBlur(Bv,(0,0),20))*wrap
        cv2.imwrite(f'ph4/{name}{j:03d}.png',np.clip(Bd*(1-kw)+P*kw,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
    print(name,'dół',lim[0],'lewy',lim[1])
import sys
if 'a' in sys.argv[1]:shot('a',44,4,0,1.60,1.66,None,OH*.585,.3)
if 'b' in sys.argv[1]:shot('b',40,64,34,2.22,2.42,(390,560),985,5.0)
