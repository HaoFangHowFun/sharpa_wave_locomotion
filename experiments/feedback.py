from experiments.trials import *
def source(v):
 low,high=Ground().model.actuator_ctrlrange.T
 return ('V = '+repr(list(v))+'\nLOW = '+repr(low.tolist())+'\nHIGH = '+repr(high.tolist())+'\n'+Path('experiments/controller.py').read_text())
def episode(arg):
 v,mu,n,k=arg
 ns={}
 exec(source(v),ns)
 if k in ("D","E","F"):ns["Policy"].measure=True
 r=simulate(ns['Policy'],mu,n)
 r.update(v=list(v),id=k)
 return r
def publish(name,v,hyp,note,best=False):
 (R/(name+'.py')).write_text(source(v))
 (R/(name+'.json')).write_text(json.dumps(dict(hyp=hyp,note=note,best=best),ensure_ascii=False))
def batch(args):
 with Pool(5) as pool:
  results=[]
  for r in pool.imap(episode,args):
   record(r)
   results.append(r)
  return results
if __name__=='__main__':
 (R/'status').write_text('Round C · Search heading and lateral feedback gains')
 rng=np.random.default_rng(621)
 args=[]
 for i in (0,3,4,1):
  v=load(R/f'B{i}.py').__init__.__globals__['PARAMS']
  for gains in rng.uniform([-.16,.3,0,-.3,-.3,-1.6],[.16,2,12,1.25,1.25,1.6],(40,6)):
   args.append((v+list(gains),1.,600,'C'))
 batch(args)
