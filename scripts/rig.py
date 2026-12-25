"""Build MINI IZZI talking rig: mouth shapes + blink from e_jempol."""
import cv2, numpy as np, math
from PIL import Image, ImageDraw
S = "/tmp/claude-0/-home-user/913a21d0-62d8-5a2a-bab0-04fbaa81dec3/scratchpad"
base = Image.open(f"{S}/mascX/e_jempol.png").convert("RGBA")
OX, OY = 150, 250
rgb = cv2.cvtColor(np.asarray(base.convert("RGB")), cv2.COLOR_RGB2BGR)
alpha = np.asarray(base)[..., 3]
def inpaint(img, pts_list):
    m = np.zeros(img.shape[:2], np.uint8)
    for kind, pts in pts_list:
        if kind == "ell": cv2.ellipse(m, pts[0], pts[1], pts[2], 0, 360, 255, -1)
        else: cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    return cv2.inpaint(img, m, 9, cv2.INPAINT_TELEA)
MC = (OX + 302, OY + 447); ANG = -14   # mouth center & tilt
nomouth = inpaint(rgb, [("ell", ((MC[0], MC[1]), (105, 42), ANG))])
def to_pil(b): 
    im = Image.fromarray(cv2.cvtColor(b, cv2.COLOR_BGR2RGB)).convert("RGBA"); im.putalpha(Image.fromarray(alpha)); return im
def draw_mouth(im, w, h, kind):
    L = Image.new("RGBA", (400, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(L); cx, cy = 200, 150
    if kind == "line":
        d.arc([cx - w, cy - 30, cx + w, cy + 10], 20, 160, fill=(40, 20, 20, 255), width=7)
    else:
        box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
        d.ellipse(box, fill=(95, 30, 40, 255))
        if h > 35:
            d.ellipse([cx - w * 0.32, cy + h * 0.05, cx + w * 0.32, cy + h / 2 + h * 0.15], fill=(230, 110, 120, 255))
            d.chord([cx - w / 2 + 6, cy - h / 2 + 2, cx + w / 2 - 6, cy - h / 2 + h * 0.55], 180, 360, fill=(255, 255, 255, 255))
        m = Image.new("L", L.size, 0); ImageDraw.Draw(m).ellipse(box, fill=255)
        inner = Image.new("RGBA", L.size, (0, 0, 0, 0)); inner.paste(L, (0, 0), m); L = inner; d = ImageDraw.Draw(L)
        d.ellipse(box, outline=(30, 15, 15, 255), width=6)
    L = L.rotate(-ANG, resample=Image.BICUBIC)
    im.alpha_composite(L, (MC[0] - 200, MC[1] - 150)); return im
MOUTH = {
    "A": Image.open(f"{S}/mascX/e_jempol.png").convert("RGBA"),                # closed (original)
    "B": draw_mouth(to_pil(nomouth), 70, 22, "open"),                          # small
    "C": draw_mouth(to_pil(nomouth), 100, 52, "open"),                         # wide
    "D": draw_mouth(to_pil(nomouth), 58, 50, "open"),                          # O
}
# blink: inpaint eyes in the closed mouth base
EYES = [((OX + 133, OY + 338), (80, 44), 8, (OX + 133, OY + 398)), ((OX + 362, OY + 250), (70, 42), -14, (OX + 362, OY + 302))]
from PIL import ImageFilter
def blink(im):
    out = im.copy(); arr = np.asarray(im.convert("RGB"))
    for c, ax, ang, smp in EYES:
        col = tuple(int(v) for v in arr[smp[1] - 3:smp[1] + 3, smp[0] - 3:smp[0] + 3].reshape(-1, 3).mean(0))
        m = np.zeros(arr.shape[:2], np.uint8); cv2.ellipse(m, c, ax, ang, 0, 360, 255, -1)
        mk = Image.fromarray(m).filter(ImageFilter.GaussianBlur(3))
        out.paste(Image.new("RGBA", out.size, col + (255,)), (0, 0), mk)
    d = ImageDraw.Draw(out)
    d.arc([OX + 68, OY + 300, OX + 200, OY + 370], 15, 165, fill=(30, 20, 20, 255), width=9)
    d.arc([OX + 300, OY + 212, OX + 425, OY + 276], 10, 160, fill=(30, 20, 20, 255), width=9)
    return out
if __name__ == "__main__":
    import os; os.makedirs(f"{S}/talk/rig", exist_ok=True)
    for k, im in MOUTH.items():
        im.save(f"{S}/talk/rig/m{k}.png"); blink(im).save(f"{S}/talk/rig/m{k}_b.png")
    tiles = [Image.open(f"{S}/talk/rig/{n}.png").crop((OX, OY + 150, OX + 600, OY + 600)) for n in ["mA", "mB", "mC", "mD", "mA_b"]]
    c = Image.new("RGB", (600 * 5, 450), (70, 70, 70))
    for i, t in enumerate(tiles): c.paste(t, (i * 600, 0), t)
    c.resize((1500, 225)).save(f"{S}/talk/rigsheet.jpg")
