from experiments.feedback import *
def probe(arg):
 name,mu=arg
 P=load(R/(name+'.py'))
 P.measure=True
 return dict(simulate(P,mu),id='grid_'+name)
if __name__=='__main__':
 names=sys.argv[1:]
 args=[(v,i/100) for i in range(81,120) if i%10 for v in names]
 with Pool(5) as pool:
  for r in pool.imap(probe,args):
   record(r)
   print(r['id'],r['mu'],r['ok'],r['x'],r['y'],flush=True)
