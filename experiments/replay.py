"""Render logged visual poses only. No physics stepping or simulation state edits."""
from experiments.eval import *
from PIL import Image,ImageDraw
import subprocess
def render(name):
 z=np.load(R/(name+'.npz'))
 z={k:z[k] for k in ("time","com","pose","force")}
 env=Ground()
 m=env.model
 cam=mj.MjvCamera()
 mj.mjv_defaultFreeCamera(m,cam)
 cam.distance=.41
 cam.azimuth=103 if name.startswith('C0_') else 122
 cam.elevation=-14 if name.startswith('C0_') else -18
 ids=np.where(m.geom_group==1)[0]
 w,h=800,448
 process=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','25','-i','-','-c:v','libx264','-threads','2','-crf','17','-pix_fmt','yuv420p',str(R/(name+'.mp4'))],stdin=subprocess.PIPE)
 with mj.Renderer(m,height=h,width=w) as ren:
  for frame in range(0,len(z['time'])-1,4):
   cam.lookat[:]=[z['com'][frame,0],0,.07]
   ren.update_scene(env.data,camera=cam)
   for g in ren.scene.geoms:
    if g.objid in ids and g.objtype==mj.mjtObj.mjOBJ_GEOM:
     a=z['pose'][frame,np.searchsorted(ids,g.objid)]
     g.pos[:]=a[:3]
     g.mat[:]=a[3:].reshape(3,3)
   im=Image.fromarray(ren.render())
   pen=ImageDraw.Draw(im)
   pen.text((12,10),f"{name}    {frame/100:.2f} s    X +{(z['com'][frame,0]-z['com'][0,0])*100:.1f} cm",fill='white',font_size=18)
   for j,f in enumerate(z['force'][frame]):
    pen.text((15+95*j,h-29),FINGERS[j],fill='#61ffcf' if f>.05 else '#8691a1',font_size=17)
   process.stdin.write(im.tobytes())
 process.stdin.close()
 assert process.wait()==0
if __name__=='__main__':render(sys.argv[1])
