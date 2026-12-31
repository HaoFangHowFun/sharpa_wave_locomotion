"""Rebuild all search rounds under a new directory without modifying the archive."""
from pathlib import Path
import os,sys,time,subprocess
out=Path(sys.argv[1]).absolute()
out.mkdir(parents=True,exist_ok=False)
os.environ['WAVE_RUNS']=str(out)
(out/'start').write_text(str(time.time()))
for module in ['initial','search','trials','feedback','select','evolve','robust','fine']:
 subprocess.run([sys.executable,'-m','experiments.'+module],check=True)
subprocess.run([sys.executable,'-m','experiments.grid','E2','F3','F6','F7'],check=True)
subprocess.run([sys.executable,'-m','experiments.summary'],check=True)
