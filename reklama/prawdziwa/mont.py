import subprocess as sp
# źródło, start, klatki, środek kadru w poziomie (0-1)
C=[('367',9.2,28,.69),('384',8.5,20,.66),('50426',1.3,24,.62),('51181',3.0,16,.72),('382',2.2,24,.6),('381',1.6,24,.42),('51172',1.9,46,.56),('PH',0,82,0),('39798',.2,42,.47)]
T=[(0,28+20,0),(48,88,1),(88,112,2),(112,136,3),(138,182,4),(184,262,5),(264,306,6)]   # napisy: od, do klatki
a=[];f='';n=len(C)
for k,(s,t,d,x) in enumerate(C):
    if s=='PH':a+=['-framerate','24','-i','ph/%03d.png'];f+=f'[{k}:v]trim=end_frame={d},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[c{k}];'
    else:
        a+=['-ss',str(t),'-t',str(d/24+.3),'-i',f'v/{s}.mp4']
        eq={'39798':',eq=gamma=1.06:saturation=1.08','50426':',eq=gamma=1.12:contrast=1.04','51172':',eq=contrast=1.06:saturation=1.05','51181':',eq=contrast=1.05'}.get(s,'')
        f+=f"[{k}:v]fps=24,scale=-2:1920:flags=lanczos,crop=1080:1920:'min(max(iw*{x}-540,0),iw-1080)':0{eq},trim=end_frame={d},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[c{k}];"
f+=''.join(f'[c{k}]' for k in range(n))+f'concat=n={n}:v=1[m];';tot=sum(c[2] for c in C);E=tot;D=E+38
f+=f'[m]tpad=stop=38:color=0xF6DC63[p0];'
for j,(x,y,i) in enumerate(T):a+=['-i',f'n{i}.png'];f+=f"[p{j}][{n+j}:v]overlay=0:0:enable='between(n,{x},{y-1})'[p{j+1}];"
a+=['-i','n7.png'];f+=f"[p{len(T)}][{n+len(T)}:v]overlay=0:0:enable='gte(n,{E})',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"
print('czas',D/24,'cięcia',[round(sum(c[2] for c in C[:k])/24,3) for k in range(n+1)])
for w,o in(('real','blask-prawdziwa'),('real_sfx','blask-prawdziwa-bez-muzyki')):
    sp.run(['ffmpeg','-v','error','-y']+a+['-i',f'../ad/{w}.wav','-filter_complex',f,'-map','[v]','-map',f'{n+len(T)+1}:a','-c:v','libx264','-preset','medium','-crf','19','-maxrate','18M','-bufsize','30M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-r','24','-c:a','aac','-b:a','256k','-t',str(D/24),'-movflags','+faststart',o+'.mp4'],check=True)
