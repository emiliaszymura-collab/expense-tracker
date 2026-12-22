import cv2,numpy as np
N=84;M_=120;S=.5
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
IX=[i if i<72 else int(round(72+11*np.sin((i-72)/11))) if i-72<17 else None for i in range(M_)]
IX=[(x if x is not None else max(0,int(round(83-(i-89)*1.0)))) for i,x in enumerate(IX)]
print('indeksy',IX[68:100])
LO=1e9;LX=-1e9
for i in range(M_):
    f,m=F[IX[i]]
    s=cv2.imread(f'scr2/{i:03d}.png');h,w=s.shape[:2]
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(QS[IX[i]]))
    ff=f.astype(np.float32);b,g,r=ff[...,0],ff[...,1],ff[...,2]
    al=np.clip((b-np.maximum(g,r)-22)/60,0,1);key=np.clip((g-np.maximum(r,b)-4)/26,0,1)
    g2=np.minimum(g,np.maximum(r,b)*.97);b2=np.where(al>0,np.minimum(b,np.maximum(g2,r)*1.05),b);fg=np.dstack([b2,g2,r])
    OH,OW=1920,1080
    # najazd na wiersz z najtańszym sklepem
    k=np.clip((i-58)/26,0,1);k=k*k*k*(k*(6*k-15)+10)
    z=1.62+(2.2-1.62)*k
    c0=QS.mean((0,1));c=QS[IX[i]].mean(0);c=c-(c-c0)*.15
    row=cv2.perspectiveTransform(np.float32([[[w*.5,520]]]),M)[0,0]
    foc=c*(1-k)+row*k;tx=OW*(.47+.03*k);ty=OH*.578*(1-k)+945*k
    A=np.float32([[z,0,tx-foc[0]*z],[0,z,ty-foc[1]*z]]);A3=np.vstack([A,[0,0,1]]).astype(np.float64)
    LO=min(LO,A[1,2]+f.shape[0]*z);LX=max(LX,A[0,2])
    W=cv2.warpPerspective(s,A3@M,(OW,OH),flags=cv2.INTER_LINEAR if k>.5 else cv2.INTER_AREA).astype(np.float32)*.95+4
    sm=lambda m:np.clip((cv2.GaussianBlur(cv2.warpAffine(m,A,(OW,OH),flags=cv2.INTER_CUBIC),(0,0),1.6)-.5)*1.7+.5,0,1)[...,None]
    aw=sm(al);kw=np.clip((sm(1-key)-.35)/.65,0,1)
    ok,B=bgc.read();B=cv2.GaussianBlur(cv2.resize(B,(f.shape[1],f.shape[0])),(0,0),17).astype(np.float32)*.8
    bz=OH/B.shape[0];x0=int(B.shape[1]*bz*.42);Bv=cv2.resize(B,None,fx=bz,fy=bz)[:,x0:x0+OW]
    sh=cv2.GaussianBlur(cv2.warpAffine((1-key).astype(np.float32),np.float32([[z,0,A[0,2]+26],[0,z,A[1,2]+40]]),(OW,OH)),(0,0),40)[...,None]
    fgw=cv2.warpAffine(fg,A,(OW,OH),flags=cv2.INTER_CUBIC);fgw=fgw*(1-aw)+W*aw
    out=Bv*(1-.38*sh)*(1-kw)+fgw*kw
    cv2.imwrite(f'ph3/{i:03d}.png',np.clip(out,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
print('dół źródła min',LO,'(>=1920)','lewy max',LX,'(<=0)')
