import ctypes as C, numpy as np, time, sys; sys.path.insert(0,'tools'); from sdf import savewebp,srgb
t=time.time(); L=C.CDLL('build/libpano.so'); L.build(); W,H=4096,1280; o=np.zeros((H,W,3),'f4'); m=np.array([-.55,.52,.50],'f4'); m/=np.linalg.norm(m); fp=lambda a:a.ctypes.data_as(C.c_void_p); L.render(W,H,C.c_float(np.pi/2*.86),C.c_float(-np.pi/2*.265),fp(m),fp(o)); print(time.time()-t,o.min(),o.max(),o.mean((0,1)))
savewebp('build/sky.webp',srgb(np.clip(o*1.25,0,1)),88); savewebp('build/sky_prev.webp',srgb(np.clip(o*3.,0,1)),80); print(time.time()-t)
