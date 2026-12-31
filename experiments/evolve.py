from experiments.feedback import *
def score(r):
 if r['reason']:return -10.
 return r['x']-.85*r['y']-.05*r['turn']-3.2*r['slip']-.4*r['flight']+.12*min(.25,min(r['air']))
def evolution():
 rng=np.random.default_rng(421)
 parents=[load(R/f'C{i}.py').__init__.__globals__['V'] for i in range(6)]
 pool=[]
 for j in range(6):
  (R/'status').write_text(f'Round D · Reduce contact slip, generation {j+1}/6')
  args=[]
  for i in range(54):
   v=np.array(parents[rng.integers(len(parents))])
   v+=rng.normal(size=16)*np.array([.3,.015,.024,.32,.15,.22,.12,.009,.13,.52,.04,.23,1,.12,.12,.24])*(.85**j)
   args.append((v.tolist(),1.,400,'D'))
  pool=sorted(pool+batch(args),key=score,reverse=True)[:9]
  parents=[r['v'] for r in pool]
  print(j,score(pool[0]),pool[0],flush=True)
 names=[]
 for i,r in enumerate(pool[:5]):
  v='D'+str(i)
  publish(v,r['v'],f'Slip penalty · Candidate {i+1}','Compare force-weighted contact speed and stability')
  names.append(v)
 series(names)
if __name__=='__main__':evolution()
