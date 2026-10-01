import time
from cloudvolume import CloudVolume
from concurrent.futures import ThreadPoolExecutor
vol = CloudVolume("precomputed://gs://flywire_v141_m783", use_https=True, progress=False)
ids=[720575940618238523,720575940629888530,720575940622695448,720575940619973712,720575940615671106,720575940638103349,720575940611015122,720575940616103218]
t=time.time(); m=vol.mesh.get(ids[0]); print("single", time.time()-t)
def f(i):
    m=vol.mesh.get(i); return list(m.values())[0].vertices.shape[0]
t=time.time()
with ThreadPoolExecutor(8) as ex: print(list(ex.map(f, ids[1:])))
print("7 parallel", time.time()-t)
