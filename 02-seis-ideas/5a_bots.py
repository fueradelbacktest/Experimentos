"""Correlacion de resultados semanales entre bots: dias normales contra semanas de crisis."""
from datos import *
S=['US100','US30','GER40','EURUSD','GBPUSD','USDJPY','GBPJPY','XAUUSD','USDCAD','AUDCAD','EURGBP']
P={}
for s in S:
    x=diario(h1(s)); a=atr(x); r=x.Close.diff()/a.shift()   # resultado diario en ATR
    ma=x.Close.rolling(100).mean(); hi=x.Close.rolling(50).max(); 
    P[s+'_tend']=(np.sign(x.Close-ma).shift()*r)
    P[s+'_rebote']=((x.Close<x.Close.rolling(5).mean())&(x.Close>x.Close.rolling(200).mean())).shift().astype(float)*r
P=pd.DataFrame(P).loc['2014-08':]; P.to_csv(SAL+'/bots_diario.csv')
W=P.fillna(0).resample('W').sum()
print(W[[c for c in W if 'tend' in c]].corr().round(2).to_string())
# estres definido fuera de los bots: volatilidad de US100 (rango/ATR no, vol realizada semanal)
u=diario(h1('US100')).Close.pct_change(); v=u.resample('W').std().reindex(W.index); dn=u.resample('W').sum().reindex(W.index)
for nom,m in (('5% semanas mas volatiles',v>=v.quantile(.95)),('5% peores semanas US100',dn<=dn.quantile(.05))):
    print(nom,m.sum())
    for a,b in (('US100_tend','US30_tend'),('US100_tend','GER40_tend'),('US30_tend','GER40_tend'),('US100_rebote','US30_rebote'),('US100_rebote','GER40_rebote'),('US100_tend','XAUUSD_tend'),('US100_tend','EURUSD_tend'),('US100_tend','EURGBP_tend'),('US100_rebote','XAUUSD_rebote')):
        print('  ',a,b,'normal %.2f crisis %.2f'%(W[a][~m].corr(W[b][~m]),W[a][m].corr(W[b][m])))
