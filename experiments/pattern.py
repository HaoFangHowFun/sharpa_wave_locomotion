import numpy as np
class Policy:
 def __init__(self):
  self.table=TABLE
 def act(self,obs):
  return self.table[min(round(obs['time']*100),999)]
