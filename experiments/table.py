from experiments.top import *
rows=list(map(json.loads,(R/'log.jsonl').read_text().splitlines()))
for r in rows:
 if r['file'] and r['mu']==1:
  q=get(r['id'])
  print(f"| {r['id']} | {100*r['x']:.2f} | {100*r['y']:.2f} | {sum(t['ok'] for t in q)}/5 | {r['reason'] or 'Complete'} |")
