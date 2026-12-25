import numpy as np
from PIL import Image
def recolor(im, target=280):
    hsv = np.asarray(im.convert("HSV")).astype(np.float32)
    h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    w = np.clip((s - 0.08) / 0.15, 0, 1) * np.clip((v - 0.06) / 0.1, 0, 1) * np.clip((h - 64) / 12, 0, 1) * np.clip((150 - h) / 15, 0, 1)
    out = hsv.copy(); out[..., 0] = ((h + target - 80) % 360) * 255 / 360
    out[..., 1] = np.minimum(255, hsv[..., 1] * 1.15)
    rgb = np.asarray(Image.fromarray(out.astype(np.uint8), "HSV").convert("RGB")).astype(np.float32)
    o = np.asarray(im.convert("RGB"), np.float32) * (1 - w[..., None]) + rgb * w[..., None]
    return Image.fromarray(o.clip(0, 255).astype(np.uint8))
