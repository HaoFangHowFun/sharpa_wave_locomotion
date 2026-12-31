from experiments.eval import *

def inspect(name):
 with np.load(R/(name+'.npz')) as z:
  f,s,x=z['force'],z['slip'],z['tip'][:,:,0]
  assert len(f)==1001 and np.allclose(z['time'],np.arange(1001)/100)
  h=z['com']
  anchors=((f>1)&(s<.01)).any(1)
  w,X,Y,Z=z['qpos'][0,3:7]
  q=z['qpos'][:,3:7]
  angle=2*np.arccos(np.clip(abs(q@q[0]),0,1))
  print(name,'anchors',anchors.sum(),'peak tilt+turn deg',round(np.degrees(angle.max()),2),'load fraction below 1 cm/s',round((f*(s<.01)).sum()/f.sum(),4),'minimum total N',f.sum(1).min())
  print('per second mm',np.round(np.diff(h[::100,0])*1000,2))
  for i,k in enumerate(FINGERS):
   air=f[:,i]<.05
   changes=np.diff(np.r_[0,air,0])
   swings=[(a,b,x[b,i]-x[a-1,i]) for a,b in zip(np.flatnonzero(changes==1),np.flatnonzero(changes==-1)) if a>0 and b<len(f) and b-a>=3]
   print(k,'released >=30ms',len(swings),'median swing mm',round(np.median([c for a,b,c in swings])*1000,2),'positive >5mm',sum(c>.005 for a,b,c in swings),'stance samples',int(((f[:,i]>1)&(s[:,i]<.01)).sum()))
if __name__=='__main__':
 for a in sys.argv[1:]:inspect(a)
