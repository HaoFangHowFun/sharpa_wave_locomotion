from experiments.eval import *
def get(k):
 return [r for r in map(json.loads,(R/'log.jsonl').read_text().splitlines()) if r['id']==k]
def show(r):
 print(*[round(r[k],4) for k in ('x','y','first','second','yaw','clear','flight')],r['air'],np.round(r.get('v',[]),3))
if __name__=='__main__':
 a=get(sys.argv[1])
 b=[r for r in a if not r['reason']]
 print(len(a),len(b))
 for r in sorted(b,key=lambda r:r.get('score',r['x']-r['y']-.06*r['turn']),reverse=True)[:6]:show(r)
