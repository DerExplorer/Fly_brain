import time
from cloudvolume import CloudVolume
t=time.time()
vol = CloudVolume("precomputed://gs://flywire_v141_m783", use_https=True, progress=False)
print("info ok", vol.resolution, vol.mesh.meta.mesh_path if hasattr(vol.mesh,'meta') else '')
m = vol.mesh.get(720575940660219265, lod=2) if True else None
print(type(m))
mm = list(m.values())[0] if isinstance(m, dict) else m
print(mm.vertices.shape, mm.faces.shape, mm.vertices.min(0), mm.vertices.max(0), time.time()-t)
