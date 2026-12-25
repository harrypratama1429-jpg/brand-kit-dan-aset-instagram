import numpy as np, cv2
def opp_heads(rgb, debug=False):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    org = cv2.inRange(hsv, (0, 120, 100), (16, 255, 255)) | cv2.inRange(hsv, (172, 120, 100), (180, 255, 255))
    pur = cv2.inRange(hsv, (118, 95, 60), (145, 255, 210))
    m = cv2.dilate(org, np.ones((5, 5), np.uint8))
    body = org | (pur & cv2.dilate(org, np.ones((25, 25), np.uint8)))   # purple only next to orange
    body = cv2.morphologyEx(body, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(body)
    ells = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        oa = int((org[y:y+h, x:x+w] > 0).sum())
        if oa < 60 or h < 12: continue
        ry = max(9, 0.32 * h); rx = max(8, 0.42 * w, 0.24 * h)
        cy = y - 0.22 * h; cx = x + w / 2
        ells.append((int(cx), int(cy), int(rx), int(ry)))
    return ells
def apply(rgb, ells):
    if not ells: return rgb
    SH, SW = rgb.shape[:2]
    heads = np.zeros((SH, SW), np.float32)
    for cx, cy, rx, ry in ells: cv2.ellipse(heads, (cx, cy), (rx, ry), 0, 0, 360, 1.0, -1)
    heads = cv2.GaussianBlur(heads, (0, 0), 3)[..., None]
    k = cv2.GaussianBlur(rgb, (0, 0), 7)
    small = cv2.resize(cv2.resize(rgb, (SW // 10, SH // 10), interpolation=cv2.INTER_AREA), (SW, SH), interpolation=cv2.INTER_NEAREST)
    mixed = 0.5 * k + 0.5 * cv2.GaussianBlur(small, (0, 0), 3)
    return (rgb * (1 - heads) + mixed * heads).astype(np.uint8)

def green_bodies(rgb):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    g = cv2.inRange(hsv, (55, 70, 45), (90, 255, 255))
    g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(g)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 60 or h < 12: continue
        ry = max(9, 0.32 * h); rx = max(8, 0.42 * w, 0.24 * h)
        out.append(dict(box=(x, y, w, h), ell=(int(x + w / 2), int(y - 0.22 * h), int(rx), int(ry))))
    return out
