import os
os.chdir('/tmp/claude-0/s/694174497748/scratchpad/ad');exec(open('snd.py').read().split("put(whoosh(.7,.15),0,.35)")[0]);exec(open('snd2.py').read().split("import numpy as np,wave\n")[1].split("render('b_rozbita'")[0])
c=[0,34,51,68,85,113,233,275];t=[x/24 for x in c]
def fx():
    put(hit(44,.7,.25),.02,.6)
    for k in range(16):put(bell(2100+(k*617)%1500,.35),.04+k*.08+((k*37)%10)/200,.055)
    for i in(1,2,3):put(whoosh(.16,.8,300,3000),t[i]-.1,.16);put(pop(330+70*i),t[i]+.03,.28)
    put(whoosh(.3,.9,150,1800),t[4]-.2,.2);put(whoosh(.35,.8,150,1800),t[5]-.25,.22)
    for f in(1,14,28):put(tick(1500),t[5]+f/24,.35);put(pop(330+f*4,.08),t[5]+f/24+.04,.22)
    put(whoosh(.8,.7,150,1400),t[5]+52/24,.24);put(hit(50,.5,.15),t[5]+82/24,.35);put(bell(1046,1.2),t[5]+82/24,.13);put(bell(1568,1.2),t[5]+82/24+.09,.1)
    put(whoosh(.4,.8,150,1800),t[6]-.25,.2);put(hit(42,.8,.3),t[7],.75);put(bell(784,1.4),t[7]+.05,.12);put(bell(1175,1.4),t[7]+.12,.09)
render('koszyk2',313/24,fx,t[5],0)
