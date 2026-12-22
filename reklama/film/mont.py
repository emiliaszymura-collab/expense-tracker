# Montaż i obróbka „z kamery": poświata, ziarno, winieta, napisy
import subprocess as sp,os,sys
D='/tmp/claude-0/s/694174497748/scratchpad/b3d/';A='/tmp/claude-0/s/694174497748/scratchpad/ad/'
seq=[('b',4,30),('a',0,33),('c',0,39),('d',0,25),('e',0,59)]
fr=[f'{D}film/{s}_{i:03d}.png' for s,a,b in seq for i in range(a,b+1)];miss=[f for f in fr if not os.path.exists(f)]
if miss:print('brak',len(miss));fr=[f for f in fr if os.path.exists(f)]
open(D+'l.txt','w').write(''.join(f"file '{f}'\nduration {1/24:.6f}\n" for f in fr))
n=len(fr)/24;print('czas',n)
V=("[0:v]fps=24,scale=1080:1920:flags=lanczos,unsharp=5:5:.45,format=gbrp,split[a][b];[b]curves=all='0/0 .62/0 1/1',gblur=26,colorchannelmixer=rr=1:gg=.72:bb=.5[h];[a][h]blend=all_mode=screen:all_opacity=.5,rgbashift=rh=1:bh=-1,vignette=PI/6.5,"
 "curves=all='0/0 0.5/0.6 0.82/0.95 1/1':red='0/0 0.5/0.52 1/1':green='0/0 0.5/0.49 1/0.99',eq=saturation=1.12,noise=alls=9:allf=t,format=yuv420p[v0];color=black:s=1080x1920:r=24:d=1.62[bk];[v0][bk]concat=n=2:v=1[v1];"
 "[1:v]format=rgba,fade=in:st=1.25:d=0.15:alpha=1,fade=out:st=2.4:d=0.12:alpha=1[t1];[2:v]format=rgba,fade=in:st=2.75:d=0.15:alpha=1,fade=out:st=4.05:d=0.12:alpha=1[t2];[3:v]format=rgba,fade=in:st=5.75:d=0.25:alpha=1,fade=out:st=%.3f:d=0.05:alpha=1[t3];[4:v]format=rgba,fade=in:st=%.3f:d=0.05:alpha=1[t4];"
 "[v1][t1]overlay=0:0[x1];[x1][t2]overlay=0:0[x2];[x2][t3]overlay=0:0[x3];[x3][t4]overlay=0:0,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]")%(n-.05,n+.02)
def go(out,wav):
    sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'l.txt']+sum([['-loop','1','-framerate','24','-t','12','-i',f'{D}n{i}.png'] for i in(1,2,3,4)],[])+['-i',A+wav,'-filter_complex',V,'-map','[v]','-map','5:a','-c:v','libx264','-preset','medium','-crf','17','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-r','24','-c:a','aac','-b:a','256k','-t',f'{n+1.6:.3f}','-movflags','+faststart',out],check=True)
go(D+'blask-film.mp4','film.wav')
