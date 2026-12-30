"""Lectura de los CSV H1, ATR y simulador de salidas, comunes a las seis pruebas."""
import numpy as np, pandas as pd, os, json
from numba import njit
AQUI=os.path.dirname(os.path.abspath(__file__)); RAW=os.environ.get('DATOS',AQUI+'/datos'); SAL=AQUI+'/salida'; os.makedirs(SAL,exist_ok=True)
def guarda(k,v):
    "Anota las cifras de una prueba en resultados.json"
    f=AQUI+'/resultados.json'; j=json.load(open(f)) if os.path.exists(f) else {}; j[k]=v
    json.dump(dict(sorted(j.items())),open(f,'w'),ensure_ascii=False,indent=2,default=float)
def h1(s):
    d=pd.read_csv(f'{RAW}/{s}.csv',dtype={'Date':str,'Time':str})
    d.index=pd.to_datetime(d.Date+' '+d.Time,format='%Y%m%d %H:%M:%S')
    return d[['Open','High','Low','Close']].astype(float)
def diario(d):
    x=d.resample('1D').agg({'Open':'first','High':'max','Low':'min','Close':'last'}).dropna()
    return x[x.index.dayofweek<5]
def atr(x,n=14):
    pc=x.Close.shift(); tr=pd.concat([x.High-x.Low,(x.High-pc).abs(),(x.Low-pc).abs()],axis=1).max(axis=1)
    return tr.rolling(n).mean()
def atr_h1(d,n=14):
    "ATR diario de la vispera, llevado a cada vela H1 (sin mirar el futuro)"
    a=atr(diario(d),n).shift(1); return a.reindex(d.index.normalize()).set_axis(d.index).ffill()
@njit
def salida(o,h,l,c,i,s,sl,tp,maxb):
    "Entra en la apertura de i. s=+1/-1. Devuelve (resultado en precio, vela de salida, peor flotante). Si SL y TP caen en la misma vela, cuenta el SL."
    e=o[i]; worst=0.0; n=len(c)
    for j in range(i,min(i+maxb,n)):
        adv=(l[j]-e) if s>0 else (e-h[j]); fav=(h[j]-e) if s>0 else (e-l[j])
        if adv<worst: worst=adv
        if sl>0 and adv<=-sl:
            g=(o[j]-e)*s
            return (min(g,-sl) if j>i else -sl), j, worst
        if tp>0 and fav>=tp: return tp,j,worst
    j=min(i+maxb,n)-1
    return (c[j]-e)*s,j,worst
