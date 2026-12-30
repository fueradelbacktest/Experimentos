"""Bots parecidos contra bots descorrelacionados. Se eligen con 2014-2018 y se evaluan en 2019-2025."""
import itertools
from datos import *
P=pd.read_csv(SAL+'/bots_diario.csv',index_col=0,parse_dates=True).fillna(0); W=P.resample('W').sum()
E=W[:'2018-12-31']; T=W['2019-01-01':]
rel=['US100_rebote','US30_rebote','GER40_rebote']
C=E.corr(); best=min(itertools.combinations([c for c in W if c!='US100_rebote'],2),key=lambda q:np.mean([abs(C.loc[a,b]) for a,b in itertools.combinations(('US100_rebote',)+q,2)]))
div=['US100_rebote',*best]; print('diversificada',div)
sd=E.std(); u=diario(h1('US100')).Close.pct_change().resample('W').std().reindex(T.index); cr=u>=u.quantile(.9)
mc=lambda X:np.mean([X.corr().loc[a,b] for a,b in itertools.combinations(X.columns,2)])
def dd(x): e=x.cumsum(); return (e.cummax().clip(lower=0)-e)
J={'elegida':div}
for n,k in(('parecidos',rel),('descorr',div)):
    Z=T[k]/sd[k]; e=Z.mean(axis=1); D=dd(e)
    print(n,'corr elec %.2f'%mc(E[k]),'eval %.2f'%mc(T[k]),'normal %.2f crisis %.2f (%d sem)'%(mc(T[k][~cr]),mc(T[k][cr]),cr.sum()),'maxDD %.1f en %s'%(D.max(),D.idxmax().date()),'peor sem %.1f %s'%(e.min(),e.idxmin().date()),'total %.1f'%e.sum(),'DD individuales',[round(dd(Z[c]).max(),1) for c in k])
    q=Z.lt(Z.quantile(.1)); print('  P(otro en su peor 10%% | uno en su peor 10%%) = %.0f%%'%(100*np.mean([q[b][q[a]].mean() for a,b in itertools.permutations(k,2)])))
    # referencia: misma correlacion pero gaussiana
    r=np.random.default_rng(1).multivariate_normal([0]*3,Z.corr(),200000); q=r<np.quantile(r,.1,axis=0); print('  gaussiana equivalente %.0f%%'%(100*np.mean([q[q[:,a],b].mean() for a,b in itertools.permutations(range(3),2)])))
    # semanas en que los tres pierden
    print('  tres a la vez en perdidas en crisis %.0f%% normal %.0f%%'%(100*(T[k][cr]<0).all(axis=1).mean(),100*(T[k][~cr]<0).all(axis=1).mean()))
    J[n]={'correlacion_normal':round(mc(T[k][~cr]),2),'correlacion_10pct_mas_volatil':round(mc(T[k][cr]),2),'otro_en_su_peor_10pct':round(100*np.mean([(Z.lt(Z.quantile(.1)))[b][(Z.lt(Z.quantile(.1)))[a]].mean() for a,b in itertools.permutations(k,2)])),'peor_semana':round(e.min(),1),'caida_maxima':round(D.max(),1)}
cv=(T['2020-02-24':'2020-03-01'][rel]/sd[rel]).round(1); J['ultima_semana_feb_2020']=cv.iloc[0].to_dict(); guarda('5_correlacion',J)
print('COVID',(T['2020-02-17':'2020-03-22'][rel+div[1:]]/sd[rel+div[1:]]).round(1).to_string())
al=[(a,b) for a,b in itertools.combinations(W.columns,2)]
print('todos los pares |corr| normal/crisis',np.mean([T[~cr][a].corr(T[~cr][b]) for a,b in al]),np.mean([T[cr][a].corr(T[cr][b]) for a,b in al]))
