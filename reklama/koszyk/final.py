# montaż końcowy: kolor, najazdy, napisy, ziarno
import cv2,numpy as np,subprocess as sp
W,H=1080,1920;rng=np.random.default_rng(3)
# źródło,start,klatki,środek kadru,najazd od-do,(b,g,r),gamma,nasycenie,napis
C=[('18306',3.7,30,.5,1.0,1.07,(1,1,1),1.12,1.05,0),('371',2.6,17,.55,1.08,1.02,(1.0,.99,1.0),1.0,1.0,1),('383',.4,17,.62,1.0,1.06,(1.02,1.0,.98),.98,1.0,2),
   ('50417',.1,17,.2,1.0,1.06,(1.03,.99,1.035),1.38,1.08,3),('4911',5.6,27,.74,1.06,1.0,(1.04,.97,1.02),1.16,1.02,4),('a',0,44,0,1,1,(1,1,1),1.05,1.03,5),('b',0,40,0,1,1,(1,1,1),1.05,1.03,6),
   ('50417',3.45,42,.36,1.0,1.06,(1.035,.99,1.04),1.36,1.08,7)]
T=[cv2.imread(f't4/{i}.png',-1).astype(np.float32) for i in range(8)];E=cv2.imread('t4/end.png').astype(np.float32);END=36
def clip(s,t,d,x):
    if len(s)==1:return [cv2.imread(f'ph4/{s}{j:03d}.png') for j in range(d)]
    w,h=map(int,sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f'v/{s}.mp4']).decode().strip().split(',')[:2]);w2=round(w*H/h/2)*2;x0=int(min(max(w2*x-W/2,0),w2-W))
    r=sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',f'v/{s}.mp4','-vf',f'fps=24,scale={w2}:{H}:flags=lanczos,crop={W}:{H}:{x0}:0','-frames:v',str(d),'-f','rawvideo','-pix_fmt','bgr24','-']);return list(np.frombuffer(r,np.uint8).reshape(-1,H,W,3))
def title(im,t,k,left):
    p=min(1,k/5);e=1-(1-p)**3;a=min(1,(k+1)/3)*min(1,(left+1)/2);s=.93+.07*e
    M=np.float32([[s,0,W/2*(1-s)],[0,s,H/2*(1-s)+(1-e)*26]]);q=t if p>=1 else cv2.warpAffine(t,M,(W,H),flags=cv2.INTER_LINEAR);al=q[...,3:]/255*a
    return im*(1-al)+q[...,:3]*al
tot=sum(c[2] for c in C)+END;grain=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.8)[...,None]*4.2 for _ in range(6)]
out=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-maxrate','18M','-bufsize','30M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','silent.mp4'],stdin=sp.PIPE)
n=0;cut=[0]
for s,t,d,x,z0,z1,wb,gm,sat,ti in C:
    fr=clip(s,t,d,x);assert len(fr)==d,(s,len(fr))
    lut=np.clip(255*(np.arange(256)/255)**(1/gm),0,255);cv=lut/255;lut=(cv+.10*np.sin((cv-.5)*2*np.pi)*.5)*255   # lekki kontrast
    for j,f in enumerate(fr):
        g=lut[f].astype(np.float32)*np.float32(wb);l=g@np.float32([.07,.72,.21]);g=l[...,None]+(g-l[...,None])*sat
        z=z0+(z1-z0)*j/(d-1)
        if z!=1:g=cv2.warpAffine(g,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC)
        g=g+grain[n%6]*.8;g=title(g,T[ti],j,d-1-j);out.stdin.write(np.clip(g,0,255).astype(np.uint8).tobytes());n+=1
    cut.append(n)
for j in range(END):out.stdin.write(E.astype(np.uint8).tobytes())
out.stdin.close();out.wait();print('klatki',tot,'czas',tot/24,'cięcia',cut)
for w,o in(('koszyk3','blask-koszyk-v3'),('koszyk3_sfx','blask-koszyk-v3-bez-muzyki')):sp.run(['ffmpeg','-v','error','-y','-i','silent.mp4','-i',f'../ad/{w}.wav','-c:v','copy','-c:a','aac','-b:a','256k','-t',str(tot/24),'-movflags','+faststart',o+'.mp4'],check=True)
