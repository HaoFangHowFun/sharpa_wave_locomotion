from experiments.design import *
from experiments.top import get
from multiprocessing import Pool
def test(arg):
 v,mu=arg
 return simulate(load(R/(v+'.py')),mu,file=v+'_'+str(int(mu*100)))
def series(names):
 with Pool(5) as pool:
  for v in names:
   meta=json.loads((R/(v+'.json')).read_text())
   for r in pool.imap(test,[(v,m) for m in (1.,.8,.9,1.1,1.2)]):
    record(dict(r,id=v,**meta))
    print(v,r['mu'],*[round(r[k],4) for k in ('x','y','first','second','yaw','clear','slip','flight')],r['air'],r['ok'],flush=True)
if __name__=='__main__':
 a=sorted([r for r in get('B') if not r['reason']],key=lambda r:r['x']-r['y']-.06*r['turn'],reverse=True)
 names=[]
 for i,r in enumerate(a[:6]):
  v='B'+str(i)
  write(r['v'],v,f"Short trial rank {i+1} · {r['v'][0]:.2f} Hz",'Check long-term heading drift and friction sensitivity')
  names.append(v)
 (R/'status').write_text('Round B · Evaluate the top six for ten seconds at five friction settings')
 series(names)
