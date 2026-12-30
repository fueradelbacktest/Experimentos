"""Cuantas estrategias SIN ventaja parecen buenas segun el numero de operaciones. EURUSD real, entradas al azar, SL=TP=1 ATR."""
from datos import *
import importlib; e=importlib.import_module('1_stop')
R=np.concatenate([e.corre(e.o,e.h,e.l,e.c,e.A,s,1.,1.,10**9)[0] for s in range(300)])
print('ops reales',len(R),'media',R.mean(),'acierto',(R>0).mean())
rng=np.random.default_rng(20261230); R=R-R.mean()
J={}
for N in (20,30,50,100,200,300,500,1000,2000):
    x=rng.choice(R,(20000 if N<=500 else 6000,N)); g=np.where(x>0,x,0).sum(1); p=-np.where(x<0,x,0).sum(1); pf=g/p
    print(N,'PF>=1.3: %.1f%%'%((pf>=1.3).mean()*100),'PF>=1.2: %.1f%%'%((pf>=1.2).mean()*100),'PF p2.5-p97.5',np.percentile(pf,[2.5,97.5]).round(2),'acierto ±%.1f'%(1.96*50/np.sqrt(N)))

    J[str(N)]=round(float((pf>=1.3).mean()*100),2)
guarda('4_muestra',{'pct_de_bots_sin_ventaja_con_PF_1.3_o_mas':J})
