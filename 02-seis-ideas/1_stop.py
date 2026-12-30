"""Stop antes que take profit: entradas al azar en EURUSD H1, sin costes."""
from datos import *
d=h1('EURUSD'); A=atr_h1(d); m=A.notna(); d=d[m]; A=A[m].values
o,h,l,c=[d[k].values for k in d]
@njit
def corre(o,h,l,c,A,seed,slm,tpm,maxb):
    np.random.seed(seed); i=np.random.randint(0,24); R=[]; W=[]; T=[]; E=[]
    n=len(c)
    while i<n-1:
        s=1 if np.random.random()<.5 else -1
        g,j,w=salida(o,h,l,c,i,s,slm*A[i],tpm*A[i],maxb)
        R.append(g/A[i]);W.append(w/A[i]);T.append(j);E.append(i)
        i=j+1+np.random.randint(0,24)
    return np.array(R),np.array(W),np.array(T),np.array(E)
if __name__=='__main__':
    print('SIN STOP tp=.25ATR'); x=[]
    for k in range(500):
        R,W,T,E=corre(o,h,l,c,A,k,0,.25,10**9); last_open=R[-1]<.2499
        g=(R>=.2499).mean(); x.append((len(R),g,W.min()/.25,R.sum()/.25,last_open,(T-E).max()/24/5*1.0))
    x=np.array(x); print('n med',np.median(x[:,0]),'acierto med',np.median(x[:,1]),'peor flotante en nº de ganancias med',np.median(x[:,2]),'p10,p90',np.percentile(x[:,2],[10,90]),'final med',np.median(x[:,3]),'% termina atrapado',x[:,4].mean(),'semanas atrapado',np.median(x[:,5]))
    print('CON STOP grid: expectancy (ATR), winrate, maxDD (ATR)')
    ms=[.25,.5,1,1.5,2,3]
    for sl in ms:
        row=[]
        for tp in ms:
            q=[]
            for k in range(60):
                R,W,T,E=corre(o,h,l,c,A,k,sl,tp,10**9); R=R[:800]; eq=np.cumsum(R); q.append((R.mean()/sl,(R>0).mean(),(np.maximum.accumulate(np.r_[0,eq])-np.r_[0,eq]).max(),R.min()))
            q=np.mean(q,0); row.append(f'{q[0]:+.3f}/{q[1]*100:.0f}%/{q[2]:.0f}')
        print(sl,row)

    # serie representativa del video: la mas parecida a la mediana de las 500
    X=[]; ix=d.index
    for k in range(500):
        R,W,T,E=corre(o,h,l,c,A,k,0,.25,10**9); j=(T-E).argmax(); fin=(ix[-1]-ix[E[-1]]).days/365.25 if R[-1]<.2499 else 0
        X.append((k,len(R),(R>=.2499).mean(),W.min()/.25,(ix[T[j]]-ix[E[j]]).days/365.25,fin))
    X=np.array(X); med=np.median(X,0); k=int(X[(np.abs((X[:,1:]-med[1:])/X[:,1:].std(0)).max(1)).argmin(),0])
    R,W,T,E=corre(o,h,l,c,A,k,0,.25,10**9); tp={}
    for q in (.25,.5,1,1.5,2,3):
        Z=np.concatenate([corre(o,h,l,c,A,z,1.,q,10**9)[0] for z in range(300)]); tp[str(q)]={'acierto_pct':round((Z>0).mean()*100,1),'media_por_operacion_R':round(Z.mean(),4)}
    guarda('1_stop',{'ganadas_seguidas':int((R>=.2499).sum()),'ultima_operacion_abierta_en':str(ix[E[-1]]),'peor_flotante_en_ganancias':round(W.min()/.25,1),'peor_flotante_mediana_500_series':round(med[3],1),'series_atrapadas_mas_de_1_ano_al_final_pct':round((X[:,5]>1).mean()*100,1),'take_profit_en_ATR_con_stop_de_1_ATR':tp})
