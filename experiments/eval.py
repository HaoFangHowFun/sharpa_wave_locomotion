from ground import Ground,FINGERS
from pathlib import Path
import numpy as np
import mujoco as mj
import time,json,sys
import os
R=Path(os.environ.get('WAVE_RUNS','experiments/runs'))
def observe(e):
 d=e.data
 return dict(time=float(d.time),qpos=d.qpos.copy(),qvel=d.qvel.copy(),ctrl=d.ctrl.copy(),support=e.support())

def simulate(P,mu=1.,n=1000,file=''):
 e=Ground()
 m,d=e.model,e.data
 if mu!=1:m.geom_friction[e.plane,0]=mu
 e.reset()
 p=P()
 vis=np.where(m.geom_group==1)[0]
 tips=list(e.tip_ids)
 lo,hi=m.actuator_ctrlrange.T
 trace=[]
 reason=''
 J=np.empty((3,m.nv))
 for i in range(n+1):
  obs=observe(e)
  force=[obs['support'][k] for k in FINGERS]
  clear=e.clearance()
  if d.warning.number.any():reason='warning'
  elif not np.isfinite(np.r_[d.qpos,d.qvel,d.qacc,d.subtree_com[e.palm],clear]).all():reason='nonfinite'
  elif abs(d.time-i*.01)>1e-8:reason='time'
  elif clear<=0:reason='palm'
  slip=np.zeros(5)
  if file or getattr(p,"measure",False):
   for c in d.contact:
    if e.plane not in c.geom:continue
    link=m.geom_bodyid[c.geom[1] if c.geom[0]==e.plane else c.geom[0]]
    if link in tips:
     mj.mj_jac(m,d,J,None,c.pos,link)
     slip[tips.index(link)]=np.linalg.norm(J[:2]@d.qvel)
  trace.append((d.subtree_com[e.palm].copy(),clear,force,obs['qpos'],obs['qvel'],obs['ctrl'],d.xpos[tips].copy(),slip,np.c_[d.geom_xpos[vis],d.geom_xmat[vis]].astype('f') if file else 0,d.time,obs['support']))
  if reason or i==n:break
  a=np.asarray(p.act(obs),float)
  if a.shape!=(22,) or not (np.isfinite(a)&(a>=lo)&(a<=hi)).all():
   reason='action'
   break
  e.step(a,nstep=10)
 z=dict(zip('com clearance force qpos qvel ctrl tip slip pose time support'.split(),map(np.array,zip(*trace))))
 z['support']=np.array([json.dumps(t[-1]) for t in trace])
 if file:np.savez(R/file,**z)
 c=z['com']-z['com'][0]
 x,y=c[-1,0],abs(c[:,1]).max()
 a=c[i//2,0]
 f=z['force']
 q=z['qpos'][:,3:7]
 # Local z component of relative rotation (legacy screening statistic)
 w,X,Y,Z=q[0]
 yaw=2*(-Z*q[:,0]+Y*q[:,1]-X*q[:,2]+w*q[:,3])
 return dict(anchor=float(((f>1)&(z['slip']<.01)).any(1).mean()) if file or getattr(p,'measure',False) else None,mu=mu,x=x,y=y,dy=c[-1,1],first=a,second=x-a,clear=z['clearance'].min(),yaw=yaw[-1],turn=abs(yaw).max(),air=(f<.05).mean(0).round(3).tolist(),flight=float((f.sum(1)<.1).mean()),slip=float((z['slip']*f).sum()/max(1,f.sum())) if file or getattr(p,"measure",False) else None,steps=i*10,reason=reason,ok=bool(i==1000 and not reason and x>=.1 and min(a,x-a)>=.03 and y<=.05),file=file)
def record(r):
 r['elapsed']=round(time.time()-float((R/'start').read_text()),1)
 with (R/'log.jsonl').open('a') as f:print(json.dumps(r,ensure_ascii=False),file=f)
def load(path):
 ns={}
 exec(Path(path).read_text(),ns)
 return ns['Policy']
if __name__=='__main__':
 v=sys.argv[1]
 P=load(sys.argv[2])
 meta=json.loads((R/(v+'.json')).read_text())
 for mu in (1.,.8,.9,1.1,1.2):
  r=simulate(P,mu,file=v+'_'+str(int(mu*100)))
  record(dict(r,id=v,**meta))
  print(v,mu,*[round(r[k],4) for k in ('x','y','first','second','yaw','clear','slip','flight')],r['air'],r['ok'],flush=True)
