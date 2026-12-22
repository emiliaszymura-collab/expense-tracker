import os
os.chdir('/tmp/claude-0/s/694174497748/scratchpad/ad');exec(open('snd.py').read().split("put(whoosh(.7,.15),0,.35)")[0]);exec(open('snd2.py').read().split("import numpy as np,wave\n")[1].split("render('b_rozbita'")[0])
c=[0,28,48,72,88,112,136,182,264,306];t=[x/24 for x in c]
def fx():
    for i in(1,2,3,4,5):put(whoosh(.16,.8,300,3000),t[i]-.1,.16);put(tick(700),t[i],.12)
    put(whoosh(.5,.9,120,1500),t[6]-.4,.28);put(hit(46,.6,.2),t[6],.5)
    put(pop(430),t[7],.3)
    for f in(12,30,60):put(tick(1500),t[7]+f/24,.35);put(pop(330,.08),t[7]+f/24+.04,.2)
    put(whoosh(.4,.8,150,1800),t[8]-.25,.22);put(hit(42,.8,.3),t[9],.75);put(bell(784,1.4),t[9]+.05,.12);put(bell(1175,1.4),t[9]+.12,.09)
render('real',344/24,fx,t[7],0)
