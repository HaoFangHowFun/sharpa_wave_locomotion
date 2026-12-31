from experiments.eval import *
def build(v):
 hz,amp,lift,phase,thumb,pinky,front,offset,twist,delay=v[:10]
 t=np.arange(1000)[:,None]*.01
 a=t*hz*2*np.pi
 u=np.sin(a);h=np.cos(a+phase)
 # rear pair swings toward +X on rising phase
 rear=np.sin(a+delay);rh=np.cos(a+phase+delay)
 x=np.zeros((1000,22))
 x[:,0:5]=thumb*(amp*u*[0,.75,.2,.2,.2]+lift*h*[-.75,0,0,.25,.7])
 for k in (5,9,13):
  x[:,k:k+4]=front*(amp*u*[1,twist,.15,0]-lift*h*[-.4,0,.9,.6])
 x[:,17:]=pinky*(amp*rear*[0,-1,twist,-.2,0]+lift*rh*[0,.15,0,1,.6])
 return x*np.minimum(1,t/.15)+offset*np.minimum(1,t/.2)*np.array([0,1,1,1,0]+[0]*17)
def write(v,name,hyp,note,best=False):
 e=Ground()
 tab=(e.data.ctrl+build(v)).clip(*e.model.actuator_ctrlrange.T)
 path=R/(name+'.py')
 path.write_text('PARAMS='+repr(list(v))+'\n'+Path('experiments/pattern.py').read_text().replace('TABLE','np.array('+repr(tab.tolist())+')'))
 (R/(name+'.json')).write_text(json.dumps(dict(hyp=hyp,note=note,best=best),ensure_ascii=False))
