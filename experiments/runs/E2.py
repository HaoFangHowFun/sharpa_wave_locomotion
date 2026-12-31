V = [3.628599267114104, 0.16725446106726813, 0.1573654937359319, -2.155045568450332, 0.7565400698271837, 1.1184109425337752, 1.1951032506704917, -0.0019244662074463803, 0.13945853098724126, 2.1042911175990993, 0.13071961233421514, 1.144561735957425, 10.445886240667042, 0.8074428517474646, -0.025602842412019315, 1.5562311641379594]
LOW = [-0.17449999999999988, -0.3491, -0.5236000000000001, -0.3491, 0.0, -0.17453293000000003, -0.3491, 0.0, 0.0, -0.17453293000000003, -0.3491, 0.0, 0.0, -0.17453293000000003, -0.3491, 0.0, 0.0, 0.0, -0.17453293000000003, -0.3491, 0.0, 0.0]
HIGH = [1.9199, 0.3491, 1.3963, 0.3491, 1.7453, 1.5708, 0.3491, 1.7453, 1.3963, 1.5708, 0.3491, 1.7453, 1.3963, 1.5708, 0.3491, 1.7453, 1.3963, 0.2618, 1.5708, 0.3491, 1.7453, 1.3963]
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
        target = self.base + min(1,t/.15)*d
        target[1:4] += offset*min(1,t/.2)
        return np.clip(target, LOW, HIGH)
