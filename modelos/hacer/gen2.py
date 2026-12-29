import sys, shutil, time
from gradio_client import Client, handle_file
n, seed = sys.argv[1], int(sys.argv[2])
t = time.time()
c = Client("https://tencent-hunyuan3d-2.hf.space", httpx_kwargs=dict(timeout=400), verbose=False)
r = c.predict(None, handle_file(n + '_rgba.png'), None, None, None, None, 50, 5.5, seed, 384, False, 8000, False, api_name="/shape_generation")
v = r[0]; v = v.get('value') if isinstance(v, dict) else v
shutil.copy(v, '%s_s%d_0.glb' % (n, seed)); print(n, seed, 'ok', round(time.time() - t), 's')
