from experiments.feedback import *
def merit(r):
 if r['reason']:return -10.
 return r['x']-1.5*r['y']-4*r['slip']-1.2*r['flight']+1.3*r['anchor']+.25*min(.26,min(r['air']))
def evolve():
 rng=np.random.default_rng(1984)
 parents=[load(R/f'E{i}.py').__init__.__globals__['V']+[0.]*10 for i in [1,2,3,4,6]]
 pool=[]
 for j in range(7):
  (R/'status').write_text(f'Round F · Adjust individual finger touchdown {j+1}/7 · E2')
  args=[]
  for i in range(38):
   v=np.array(parents[rng.integers(len(parents))])
   v+=rng.normal(size=26)*np.array([.17,.012,.016,.15,.06,.09,.07,.003,.05,.17,.03,.18,1,.1,.1,.1]+[.04]*10)*(.84**j)
   for mu in (.85,1.15):args.append((v.tolist(),mu,450,'F'))
  results=batch(args)
  for a,b in zip(results[::2],results[1::2]):
   pool.append((min(merit(a),merit(b)),a['v']))
  pool=sorted(pool,reverse=True)[:8]
  parents=[v for _,v in pool]
  print(j,pool[0],flush=True)
 names=[]
 for i,r in enumerate(parents):
  v='F'+str(i)
  publish(v,r,f'Per-finger second harmonics · Candidate {i+1}','Check touchdown slip and support transitions')
  names.append(v)
 series(names)
if __name__=='__main__':evolve()
