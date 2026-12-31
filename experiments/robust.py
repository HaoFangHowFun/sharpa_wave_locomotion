from experiments.feedback import *
def merit(r):
 if r['reason']:return -10.
 return r['x']-1.25*r['y']-2.5*r['slip']-.65*r['flight']+.44*r['anchor']+.12*min(.25,min(r['air']))
def evolve():
 rng=np.random.default_rng(783)
 parents=[load(R/f'D{i}.py').__init__.__globals__['V'] for i in range(5)]
 pool=[]
 for j in range(5):
  (R/'status').write_text(f'Round E · Test stable support at two friction settings {j+1}/5 · D1')
  args=[]
  for i in range(32):
   v=np.array(parents[rng.integers(len(parents))])
   v+=rng.normal(size=16)*np.array([.23,.022,.025,.25,.09,.14,.15,.005,.09,.31,.06,.24,1.5,.14,.14,.18])*(.84**j)
   for mu in (.8,1.2):args.append((v.tolist(),mu,500,'E'))
  results=batch(args)
  for a,b in zip(results[::2],results[1::2]):
   pool.append((min(merit(a),merit(b)),a['v']))
  pool=sorted(pool,reverse=True)[:7]
  parents=[v for _,v in pool]
  print(j,pool[0],flush=True)
 names=[]
 for i,r in enumerate(parents):
  v='E'+str(i)
  publish(v,r,f'Score the worse friction endpoint · Candidate {i+1}','Check support and slip at touchdown')
  names.append(v)
 series(names)
if __name__=='__main__':evolve()
