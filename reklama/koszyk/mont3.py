import subprocess as sp
# źródło, start, klatki, środek kadru w poziomie (0-1)
C=[('18306',3.7,34,.5),('371',2.6,17,.55),('383',.4,17,.62),('50417',.1,17,.2),('4911',5.6,28,.74),('PH',0,120,0),('50417',3.45,42,.36)]
T=[(0,34,0),(34,51,1),(51,68,2),(68,85,3),(85,113,4),(113,157,5),(159,233,6),(235,275,7)]
a=[];f='';n=len(C)
for k,(s,t,d,x) in enumerate(C):
    if s=='PH':a+=['-framerate','24','-i','ph3/%03d.png'];f+=f'[{k}:v]trim=end_frame={d},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[c{k}];'
    else:
        a+=['-ss',str(t),'-t',str(d/24+.3),'-i',f'v/{s}.mp4']
        eq={'50417':',eq=gamma=1.22:contrast=1.08:saturation=1.05','4911':',eq=gamma=1.12:contrast=1.04','18306':',eq=gamma=1.15:contrast=1.05','39798':',eq=gamma=1.06:saturation=1.08','50426':',eq=gamma=1.12:contrast=1.04','51172':',eq=contrast=1.06:saturation=1.05','51181':',eq=contrast=1.05'}.get(s,'')
        f+=f"[{k}:v]fps=24,scale=-2:1920:flags=lanczos,crop=1080:1920:'min(max(iw*{x}-540,0),iw-1080)':0{eq},trim=end_frame={d},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[c{k}];"
f+=''.join(f'[c{k}]' for k in range(n))+f'concat=n={n}:v=1[m];';tot=sum(c[2] for c in C);E=tot;D=E+38
f+=f'[m]tpad=stop=38:color=0xF6DC63[p0];'
for j,(x,y,i) in enumerate(T):a+=['-i',f'd{i}.png'];f+=f"[p{j}][{n+j}:v]overlay=0:0:enable='between(n,{x},{y-1})'[p{j+1}];"
a+=['-i','d8.png'];f+=f"[p{len(T)}][{n+len(T)}:v]overlay=0:0:enable='gte(n,{E})',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"
print('czas',D/24,'cięcia',[round(sum(c[2] for c in C[:k])/24,3) for k in range(n+1)])
for w,o in(('koszyk2','blask-koszyk-v2'),('koszyk2_sfx','blask-koszyk-v2-bez-muzyki')):
    sp.run(['ffmpeg','-v','error','-y']+a+['-i',f'../ad/{w}.wav','-filter_complex',f,'-map','[v]','-map',f'{n+len(T)+1}:a','-c:v','libx264','-preset','medium','-crf','19','-maxrate','18M','-bufsize','30M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-r','24','-c:a','aac','-b:a','256k','-t',str(D/24),'-movflags','+faststart',o+'.mp4'],check=True)
