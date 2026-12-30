"""Sencillo contra complejo: misma entrada (ruptura de N horas) y cada vez mas filtros elegidos por optimizacion.
11 mercados x 6 variantes de base. Backtest: primer 60 % del historico. Fuera de muestra: 40 % final. Sin costes."""
from datos import *
S=['AUDCAD','EURGBP','EURUSD','GBPJPY','GBPUSD','GER40','US100','US30','USDCAD','USDJPY','XAUUSD']
def filtros(d,A):
    c=d.Close; F={}
    for n in (24,72,120,240,480,1200):
        ma=c.rolling(n).mean(); F[f'ma{n}']=np.sign(c-ma)   # a favor / en contra de la direccion
    for n in (7,14,28):
        u=c.diff().clip(lower=0).rolling(n).mean(); v=-c.diff().clip(upper=0).rolling(n).mean(); F[f'rsi{n}']=np.sign(100*u/(u+v)-50)
    for n in (6,48,168): F[f'mom{n}']=np.sign(c-c.shift(n))
    G={}
    rv=A/A.rolling(2400).mean()
    for t in (.8,.9,1,1.1,1.2): G[f'vol<{t}']=rv<t; G[f'vol>{t}']=rv>t
    hr=d.index.hour
    for a in range(0,24,4): G[f'no{a}h']=pd.Series((hr<a)|(hr>=a+4),d.index)
    for w in range(5): G[f'nodia{w}']=pd.Series(d.index.dayofweek!=w,d.index)
    rg=(d.High-d.Low)/A
    for t in (.1,.2,.3): G[f'rg<{t}']=rg<t; G[f'rg>{t}']=rg>t
    return F,G
KM=10; res=[]
for s in S:
    d=h1(s); A=atr_h1(d); o,h,l,c=[d[k].values for k in d]; F,G=filtros(d,A)
    for N in (24,72,120):
        for modo in (1,-1):
            hi=d.High.rolling(N).max().shift(); lo=d.Low.rolling(N).min().shift()
            sig=np.where(d.Close>hi,1,np.where(d.Close<lo,-1,0))*modo
            ii=[];R=[];sg=[];nxt=2600
            for i in np.flatnonzero(sig):
                if i<nxt or i+1>=len(c) or not A.iloc[i]>0: continue
                g,j,_=salida(o,h,l,c,i+1,sig[i],1.5*A.iloc[i],1.5*A.iloc[i],240)
                ii.append(i);R.append(g/(1.5*A.iloc[i]));sg.append(sig[i]);nxt=i+12
            ii=np.array(ii);R=np.array(R);sg=np.array(sg); cut=ii<2600+.6*(len(c)-2600)
            M=[]
            for f in F.values(): v=f.values[ii]*sg; M+= [v>0,v<0]
            for g in G.values(): M.append(g.values[ii])
            cur=np.ones(len(ii),bool)
            for k in range(KM+1):
                if k:
                    best=None
                    for m in M:
                        q=cur&m
                        if (q&cut).sum()<60: continue
                        v=R[q&cut].mean()
                        if best is None or v>best[0]: best=(v,q)
                    if best is None: break
                    cur=best[1]
                a,b=R[cur&cut],R[cur&~cut]; pf=lambda x:x[x>0].sum()/max(-x[x<0].sum(),1e-9)
                res.append((s,N,modo,k,len(a),a.mean(),pf(a),len(b),b.mean() if len(b) else np.nan,b.sum(),pf(b) if len(b)>4 else np.nan))
r=pd.DataFrame(res,columns='s N modo k nIS mIS pfIS nOOS mOOS sOOS pfOOS'.split()); r.to_csv(SAL+'/filtros.csv',index=False)
print(r.groupby('k').agg(n=('mIS','size'),nIS=('nIS','median'),mIS=('mIS','mean'),pfIS=('pfIS','median'),nOOS=('nOOS','median'),mOOS=('mOOS','mean'),pfOOS=('pfOOS','median'),pos=('mOOS',lambda x:(x>0).mean())).round(3))

g=r[r.k<=6].groupby('k').agg(operaciones=('nIS','median'),pf_backtest=('pfIS','median'),pf_fuera_de_muestra=('pfOOS','median')).round(2)
guarda('3_complejidad',{f'{k} filtros':v for k,v in g.to_dict('index').items()})
