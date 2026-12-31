from experiments.design import *
from multiprocessing import Pool
def run(v):
 e=Ground()
 tab=(e.data.ctrl+build(v)).clip(*e.model.actuator_ctrlrange.T)
 class P:
  def act(self,o):return tab[round(o['time']*100)]
 r=simulate(P,n=200)
 r.update(v=v.tolist(),id='B')
 return r
if __name__=='__main__':
 (R/'status').write_text('Round B · Reduce amplitude and search support phases')
 rng=np.random.default_rng(127)
 V=rng.uniform([1.4,.02,.025,-3.14,.35,.4,.4,-.02,-.5,-3.14],[5,.125,.19,3.14,1.3,1.2,1.3,.025,.5,3.14],(480,10))
 with Pool(5) as pool:
  for r in pool.imap(run,V):record(r)
