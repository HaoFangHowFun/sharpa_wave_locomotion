from experiments.design import *
import subprocess
for i,(hz,amp,lift,ph) in enumerate([(2,0,0,0),(2,.09,.15,0),(3,.16,.25,0),(3,.16,.25,-1),(3,.16,.25,1)]):
 v=[hz,amp,lift,ph,1,1,1,.06 if i else 0,0,0]
 name='A'+str(i)
 write(v,name,'Static baseline' if not i else f'Alternate front and rear fingers at {hz} Hz, amplitude {amp}, lift phase {ph}','Check drift' if not i else 'Compare phase and time off the ground',i==0)
 subprocess.run([sys.executable,'-m','experiments.eval',name,str(R/(name+'.py'))],check=True)
