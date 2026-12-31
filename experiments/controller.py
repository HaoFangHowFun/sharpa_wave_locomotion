import numpy as np

class Policy:
    def __init__(self):
        self.y = None
        self.filtered = 0.

    def act(self, obs):
        q = obs['qpos']
        if self.y is None:
            self.y = q[1]
            w,x,y,z = q[3:7]
            self.ref = np.array([-z,-y,x,w])
            self.base = obs['ctrl'].copy()
        hz,amp,lift,phase,thumb,pinky,front,offset,twist,delay = V[:10]
        bias,kp,ky,kt,km,ka = V[10:16]
        yaw = 2*(q[3:7] @ self.ref)
        self.filtered += .08*(yaw-self.filtered)
        turn = min(.55,max(-.55,bias-kp*self.filtered-ky*(q[1]-self.y)))
        t = round(obs['time']*100)*.01
        a = t*hz*2*np.pi
        u = amp*np.sin(a)
        h = lift*np.cos(a+phase)
        rear = amp*np.sin(a+delay)
        rh = lift*np.cos(a+phase+delay)
        b = thumb*(1-kt*turn)
        p = pinky*(1+km*turn)
        f = twist+ka*turn
        d = np.array([-.75*h*b, .75*u*b, .2*u*b, (.2*u+.25*h)*b, (.2*u+.7*h)*b]
                     + [front*(u+.4*h), front*f*u, front*(.15*u-.9*h), -.6*h*front]*3
                     + [0,p*(-rear+.15*rh),p*twist*rear,p*(-.2*rear+rh),p*.6*rh])
        if len(V)>16:
            d[[0,7,11,15,20]] += np.array(V[16:21])*np.sin(2*a)+np.array(V[21:26])*np.cos(2*a)
        target = self.base + min(1,t/.15)*d
        target[1:4] += offset*min(1,t/.2)
        return np.clip(target, LOW, HIGH)
