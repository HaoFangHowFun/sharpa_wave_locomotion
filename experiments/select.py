from experiments.feedback import *
def select(k,n):
 a=sorted([r for r in get(k) if not r['reason']],key=lambda r:r.get('score',r['x']-r['y']-.06*r['turn']),reverse=True)
 names=[]
 for i,r in enumerate(a[:n]):
  v=k+str(i)
  publish(v,r['v'],f'Heading and lateral feedback · Short trial rank {i+1}','Measure drift across friction settings')
  names.append(v)
 series(names)
if __name__=='__main__':select('C',6)
