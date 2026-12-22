import os
os.chdir('/tmp/claude-0/s/694174497748/scratchpad/ad');exec(open('snd.py').read().split("put(whoosh(.7,.15),0,.35)")[0]);exec(open('snd2.py').read().split("import numpy as np,wave\n")[1].split("render('b_rozbita'")[0])
c=[0,18,36,54,88,114,234,278];t=[x/24 for x in c]
def fx():
    for i in(0,1,2):put(pop(330+70*i),t[i]+.03,.3);put(tick(900),t[i],.15)
    put(whoosh(.4,.9,120,1500),t[3]-.3,.25);put(hit(46,.6,.2),t[3],.5)
    for k in range(16):put(bell(2100+(k*617)%1500,.35),t[3]+.05+k*.085+((k*37)%10)/200,.05)
    put(whoosh(.18,.8,300,3000),t[4]-.1,.15);put(whoosh(.35,.8,150,1800),t[5]-.25,.22)
    for f in(1,14,28):put(tick(1500),t[5]+f/24,.35);put(pop(330+f*4,.08),t[5]+f/24+.04,.22)
    put(whoosh(.6,.7,150,1400),t[5]+44/24,.2);put(bell(1046,1.2),t[5]+60/24,.12);put(bell(1568,1.2),t[5]+60/24+.09,.09)
    put(whoosh(.4,.8,150,1800),t[6]-.25,.2);put(hit(42,.8,.3),t[7],.75);put(bell(784,1.4),t[7]+.05,.12);put(bell(1175,1.4),t[7]+.12,.09)
render('koszyk',316/24,fx,t[5],0)
