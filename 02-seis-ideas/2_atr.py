"""Stop fijo en dolares contra stop por ATR, en oro H1. Una entrada diaria a las 10:00, compra y venta, 24 velas de vida."""
from datos import *
d=h1('XAUUSD'); A=atr_h1(d); m=A.notna(); d=d[m]; A=A[m]
o,h,l,c=[d[k].values for k in d]; a=A.values
idx=np.where(d.index.hour==10)[0]; Y=d.index.year
da=diario(h1('XAUUSD')); ya=atr(da).groupby(da.index.year).mean(); print(ya.round(1).to_dict())
for fijo in (10,15,20):
    rows={}
    for y in range(2004,2026):
        k=idx[Y[idx]==y]
        f=lambda sl:np.mean([salida(o,h,l,c,i,s,sl if sl>0 else a[i],0,24)[0]<=-(sl if sl>0 else a[i])+1e-9 for i in k for s in(1,-1)])
        rows[y]=(round(f(fijo)*100),round(f(-1)*100))
    print(fijo,rows)
    if fijo==10: guarda('2_atr',{'atr_medio_en_dolares':{str(k):round(v,1) for k,v in ya.items()},'salta_stop_10_dolares_pct':{str(k):int(v[0]) for k,v in rows.items()},'salta_stop_1_ATR_pct':{str(k):int(v[1]) for k,v in rows.items()}})
