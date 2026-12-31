V = [3.5613649993829863, 0.16771112064330576, 0.1668061473178241, -1.9032241864248516, 0.7002065713496461, 1.7310184683124514, 1.0756443570761718, 0.0005701054152364327, 0.15389250767617646, 2.1155645778978096, 0.11634004083726747, 1.5215006009467502, 10.218667833423103, 0.8585662092687871, -0.1242011363690781, 1.6571741903152037, -0.06681485720480457, -0.027197581577405882, 0.08680473456703426, 0.06253593643496513, -0.07169221839493523, -0.02553501519109953, 0.037234491224165674, -0.003862263228474227, -0.043326094973130884, 0.12711519930625786]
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
        if len(V)>16:
            d[[0,7,11,15,20]] += np.array(V[16:21])*np.sin(2*a)+np.array(V[21:26])*np.cos(2*a)
        target = self.base + min(1,t/.15)*d
        target[1:4] += offset*min(1,t/.2)
        return np.clip(target, LOW, HIGH)
