"""원글 영상 한 장면과 이 실험의 같은 각도 장면을 나란히."""
import numpy as np, sim
from PIL import Image
frame = Image.open('../orig_tweet.jpg').crop((10, 240, 560, 500)).convert('RGB')
objs, _ = sim.make_scene(max_h=16, nx=6, ny=4)
cam = sim.fit_cam(objs, 40, 45, 550, 260, 6)
T, _ = sim.render(objs, cam, 'stack')
mine = Image.fromarray(np.clip(T.col, 0, 255).astype(np.uint8))
out = Image.new('RGB', (1110, 260), (255, 255, 255)); out.paste(frame, (0, 0)); out.paste(mine, (560, 0))
out.save('../tweet_vs_test.jpg', quality=90)
