from experiments.top import *
def stats(v):
 rows=get(v)+get('grid_'+v)
 assert len(set(r['mu'] for r in rows))==len(rows)
 return [v,len(rows),sum(r['ok'] for r in rows),np.median([r['x'] for r in rows]),max(r['y'] for r in rows),min(r['x'] for r in rows),max(r['x'] for r in rows),min(r['anchor'] for r in rows),max(r['flight'] for r in rows)]
if __name__=='__main__':
 for v in ['E2','F3','F6','F7']:print(*stats(v))
