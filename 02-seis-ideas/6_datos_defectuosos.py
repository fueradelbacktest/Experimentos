"""Mismo bot, mismos datos de EURUSD H1, con y sin 40 velas defectuosas (0,04 % del total). Sin costes.
Bot: compra limitada a 1 ATR bajo el cierre anterior y venta simetrica; sale 24 velas despues o con stop de 1 ATR."""
from datos import *
d=h1('EURUSD'); A=atr_h1(d); m=A.notna(); d=d[m]; a=A[m].values; o,h,l,c=[d[k].values.copy() for k in d]
@njit
def bot(o,h,l,c,a,x):
    R=[];T=[];i=1;n=len(c)
    while i<n-30:
        s=0
        if l[i]<=c[i-1]-x*a[i]: s=1
        elif h[i]>=c[i-1]+x*a[i]: s=-1
        if s==0: i+=1; continue
        e=min(o[i],c[i-1]-x*a[i]) if s>0 else max(o[i],c[i-1]+x*a[i]); g=0.;f=False
        for j in range(i+1,i+25):
            w=(l[j]-e) if s>0 else (e-h[j])
            if w<=-a[i]: g=-a[i];f=True;break
        if not f: g=(c[i+24]-e)*s; j=i+24
        R.append(g/a[i]);T.append(j);i=j+1
    return np.array(R),np.array(T)
pf=lambda r:r[r>0].sum()/-r[r<0].sum()
for x in (.5,.75,1.):
    R,T=bot(o,h,l,c,a,x); q=[]
    for k in range(200):
        g=np.random.default_rng(k); H,L=h.copy(),l.copy(); z=g.choice(np.arange(100,len(c)-50),40,replace=False)
        for i in z:
            t=g.uniform(1.5,3)*a[i]
            if g.random()<.5: L[i]=min(o[i],c[i])-t
            else: H[i]=max(o[i],c[i])+t
        r,_=bot(o,H,L,c,a,x); q.append((len(r),r.sum(),pf(r)))
    if x==1.: v=np.array([k[2] for k in q]); guarda('6_datos',{'velas':len(c),'velas_falsas':40,'pf_limpio':round(pf(R),2),'pf_con_velas_falsas_mediana':round(float(np.median(v)),2),'repeticiones_con_pf_mayor_que_1':int((v>1).sum()),'repeticiones':len(v)})
    print(x,'limpio n %d suma %.1f PF %.2f'%(len(R),R.sum(),pf(R)),'| sucio',np.median(q,0).round(2),'rango PF',np.percentile([v[2] for v in q],[5,95]).round(2))
