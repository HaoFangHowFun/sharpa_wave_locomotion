V = [3.308446360370117, 0.15957428307093596, 0.1622072632154463, -1.9765610696308935, 0.76678669154387, 1.2784587093196675, 1.2766699736951093, -0.0031452635836756457, 0.21491459375363736, 2.2040898503272714, 0.07757731568268234, 1.2812420645130178, 11.230393217488231, 0.767153899234603, -0.0920491477753282, 1.6704992264834388]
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
