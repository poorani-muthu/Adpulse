"""Optional full extraction. Usage: python prepare.py criteo.gz"""
import sys,csv,hashlib
from pathlib import Path
import pandas as pd
import numpy as np
P=Path(__file__).resolve().parent
src=Path(sys.argv[1])
rng=np.random.default_rng(2026)
# Fixed cuts based on feature distribution only. Five f0 bands x two f6 bands.
counts=np.zeros((2,10,2,2,2,2),dtype=np.int64)
for i,df in enumerate(pd.read_csv(src,compression='gzip',usecols=['f0','f6','treatment','conversion','visit','exposure'],chunksize=250000)):
 if df.isna().any().any():raise ValueError('missing data')
 segments=np.searchsorted([16.4,22.4,23.9,25.7],df.f0,side='right')*2+(df.f6.to_numpy()>=-3.28).astype(int)
 split=(rng.random(len(df))>=.6).astype(int)
 fields=[df[k].to_numpy() for k in ['treatment','exposure','visit','conversion']]
 if any(not np.isin(a,[0,1]).all() for a in fields):raise ValueError('invalid flag')
 np.add.at(counts,(split,segments,*fields),1)
 if i%10==0:print(counts.sum(),flush=True)
if counts.sum()!=13979592:raise ValueError(counts.sum())
with (P/'data/cells.csv').open('w',newline='',encoding='utf8') as f:
 w=csv.writer(f);w.writerow('sample segment treated exposed visited converted users'.split())
 for idx in np.ndindex(counts.shape):
  if counts[idx]:w.writerow([['Train','Test'][idx[0]],'S%02d'%(idx[1]+1),*idx[2:],counts[idx]])
with src.open('rb') as f:print('gzip sha256',hashlib.file_digest(f,'sha256').hexdigest())
