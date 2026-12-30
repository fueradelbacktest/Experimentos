"""Revision basica de los CSV: duplicados, velas incoherentes, huecos y saltos."""
from datos import *
import glob
for f in sorted(glob.glob(RAW+'/*.csv')):
    s=os.path.basename(f)[:-4]; d=h1(s); r=np.log(d.Close/d.Close.shift())
    bad=((d.High<d[['Open','Close']].max(axis=1)-1e-9)|(d.Low>d[['Open','Close']].min(axis=1)+1e-9)).sum()
    gap=d.index.to_series().diff().dt.total_seconds()/3600
    z=(r/r.rolling(500).std().shift()).abs()
    print(s,d.index[0].date(),len(d),'dup',d.index.duplicated().sum(),'ohlc',bad,'huecos>3h<48h',((gap>3)&(gap<48)).sum(),'>80h',(gap>80).sum(),'z>15',(z>15).sum(),'planas',(d.High==d.Low).sum(), 'zmax',z.idxmax(),round(z.max(),1))
