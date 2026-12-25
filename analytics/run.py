"""Rebuild the case study from the exact frequency table. Python 3.11+ standard library."""
import sqlite3,csv,math,json
from pathlib import Path
P=Path(__file__).resolve().parent
out=P/'outputs'
out.mkdir(exist_ok=True)
def check(ok,text):
 if not ok:raise ValueError(text)
 print('PASS',text)
db=sqlite3.connect(':memory:')
db.row_factory=sqlite3.Row
db.execute('CREATE TABLE cells(sample TEXT, segment TEXT,treated INT,exposed INT,visited INT,converted INT,users INT,PRIMARY KEY(sample,segment,treated,exposed,visited,converted))')
with (P/'data/cells.csv').open() as f:
 rows=csv.reader(f);next(rows);db.executemany('INSERT INTO cells VALUES(?,?,?,?,?,?,?)',rows)
for path in sorted((P/'sql').glob('*.sql')):db.executescript(path.read_text(encoding='utf8'))
def query(s):return [dict(r) for r in db.execute(s)]
def get(t):return query('SELECT * FROM '+t)
check(tuple(db.execute('SELECT SUM(users),SUM(users*converted),SUM(users*visited),SUM(users*exposed) FROM cells').fetchone())==(13979592,40774,656929,428212),'Published file totals')
check(not query('SELECT * FROM cells WHERE users<=0 OR converted>visited OR exposed>treated'),'Flag consistency')
data={n:get(n) for n in ['Arms','Effects','Evaluation']}
a=data['Arms'];ev=data['Evaluation']
check(len(ev)==10 and min(x['NC'] for x in ev)>0,'Ten matched holdout segments')
check(sum(x['SizeN'] for x in ev)==sum(x['PeopleN'] for x in a if x['Split']=='Test'),'Holdout totals')
check(all(sorted(x[k] for x in ev)==list(range(1,11)) for k in ['LiftRank','ResponseRank']),'Training ranks')
for r in data['Effects']:
 t,c=r['YT']/r['NT'],r['YC']/r['NC']
 diff=(t-c)*10000
 half=19600*math.sqrt(t*(1-t)/r['NT']+c*(1-c)/r['NC'])
 r.update(Treat=t,ControlRate=c,Delta=diff,Low=diff-half,High=diff+half,Relative=t/c-1)
check(len(data['Effects'])==6 and all(r['Low']<r['Delta']<r['High'] for r in data['Effects']),'Intervals')
# Standardize to test segment shares. Ties use band order. Partial boundary band is random.
policies=data['Policies']=[]
weights={}
for cap in [20,40,60,80,100]:
 for method,key in [('Uniform',None),('Response','ResponseRank'),('Uplift','LiftRank')]:
  total=sum(r['SizeN'] for r in ev);remain=cap/100;w={}
  for r in sorted(ev,key=lambda z:z[key] if key else z['Band']):
   share=r['SizeN']/total
   take=min(share,remain) if key else share*cap/100
   remain=max(0,remain-take);w[r['Band']]=take*100/cap
  weights[cap,method]=w
  def stats(w):
   effect=sum(w[r['Band']]*r['TestDiff'] for r in ev)
   se=10000*math.sqrt(sum(w[r['Band']]**2*(r['RateT']*(1-r['RateT'])/r['NT']+r['RateC']*(1-r['RateC'])/r['NC']) for r in ev))
   return effect,1.96*se
  mean,margin=stats(w)
  # Same test observations contribute to both policies. Use differences of weights.
  diff,dm=stats({k:v-weights[cap,'Uniform'][k] for k,v in w.items()})
  policies.append(dict(Capacity=str(cap)+'%',Method=method,Gain=mean,Bottom=mean-margin,Top=mean+margin,Advantage=diff,LowerDiff=diff-dm,UpperDiff=diff+dm))
check(all(abs(sum(w.values())-1)<1e-9 for w in weights.values()),'Equal reach constraints')
check(all(abs(r['Advantage'])<1e-8 for r in policies if r['Capacity']=='100%'),'Full coverage agreement')
econ=data['Economics']=[]
for r in policies:
 for cost in [0.25,0.50,1,2,4]:
  size=int(r['Capacity'][:-1])*1000
  sales=r['Gain']*size/10000
  econ.append(dict(Capacity=r['Capacity'],Method=r['Method'],CostCase=f'INR {cost:.2f}',ReachN=size,Spend=size*cost,Extra=sales,BreakEven=r['Gain']/10,NetValue=sales*1000-size*cost,Downside=r['Bottom']*size/10-size*cost))
check(len(econ)==75 and all(abs(r['NetValue']-(1000*r['Extra']-r['Spend']))<1e-6 for r in econ),'Scenario arithmetic')
pilot=data['Plan']=[]
base=next(r['ControlRate'] for r in data['Effects'] if r['Outcome']=='Conversion' and r['Scope']=='All')
for lift in [2,4,6,8,10,12]:
 q=base+lift/10000;m=(q+base)/2
 n=math.ceil(((1.96*math.sqrt(2*m*(1-m))+.84162*math.sqrt(base*(1-base)+q*(1-q)))/(q-base))**2)
 pilot.append(dict(MDE=f'{lift:02} bp',BaseRate=base,TargetRate=q,ArmN=n,TotalN=2*n,PerTenK=lift))
check(all(x['ArmN']>y['ArmN'] for x,y in zip(pilot,pilot[1:])),'Experiment sizing')
for name,rr in data.items():
 for r in rr:
  for k,x in r.items():
   if isinstance(x,float):r[k]=round(x,10)
 with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rr[0]);w.writeheader();w.writerows(rr)
with sqlite3.connect(out/'experiment.sqlite') as dest:db.backup(dest)
db.close()
bim=P/'powerbi/AdPulse.SemanticModel/model.bim'
model=json.loads(bim.read_text(encoding='utf-8-sig'))
for table in model['model']['tables']:
 name=table['name']
 rr=data[name]
 cols=[c['sourceColumn'] for c in table['columns']]
 expr=table['partitions'][0]['source']['expression']
 check(isinstance(expr,list) and expr[1].strip().startswith('#table(') and expr[-4].strip()=='}),','Embedded table '+name)
 def literal(x):
  if isinstance(x,str):
   if '#(' in x or '\n' in x:raise ValueError(x)
   return '"'+x.replace('"','""')+'"'
  return json.dumps(round(x,10) if isinstance(x,float) else x,allow_nan=False)
 expr[2:-4]=['        {'+', '.join(literal(r[c]) for c in cols)+'}'+(',' if i+1<len(rr) else '') for i,r in enumerate(rr)]
temp=bim.with_suffix('.tmp')
temp.write_text(json.dumps(model,indent=2,ensure_ascii=False),encoding='utf8')
temp.replace(bim)
html=(P/'web.template').read_text(encoding='utf8')
(P.parent/'docs/index.html').write_text(html.replace('DATAHERE',json.dumps(data,ensure_ascii=False).replace('<','\\u003c')),encoding='utf8')
print('Open docs/index.html or analytics/powerbi/AdPulse.pbip')
(P.parent/'frontend/public/criteo.html').write_bytes((P.parent/'docs/index.html').read_bytes())
