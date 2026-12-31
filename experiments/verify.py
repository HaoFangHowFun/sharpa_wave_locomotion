from experiments.eval import *
import tempfile
if __name__=='__main__':
 path=Path(sys.argv[1] if len(sys.argv)>1 else 'freeze/nominal/policy.py')
 P=load(path)
 with tempfile.TemporaryDirectory() as tmp:
  for mu in [1.,.8,.9,1.1,1.2]:
   name=Path(tmp)/str(int(100*mu))
   r=simulate(P,mu,file=str(name))
   if len(sys.argv)>2:
    with np.load(str(name)+'.npz') as a,np.load(R/(sys.argv[2]+'_'+name.name+'.npz')) as b:
     for k in ('qpos','qvel','ctrl','time','com','clearance','force'):
      assert np.array_equal(a[k],b[k]),k
   r.pop('file')
   print(json.dumps(r))
