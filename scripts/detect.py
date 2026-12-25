import sys, json, subprocess, numpy as np, cv2
S = sys.argv[1]; src = S + "/futsal/f.mp4"
net = cv2.dnn.readNetFromCaffe(S + "/models/deploy.prototxt", S + "/models/ssd.caffemodel")
W, H = 576, 1024
raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-ss", "0.9", "-t", "16.5", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"])
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
SC = 2.0; T = 360; ST = 260
out = []
for i, f in enumerate(fr):
    big = cv2.resize(f, None, fx=SC, fy=SC, interpolation=cv2.INTER_CUBIC)
    bh, bw = big.shape[:2]; boxes = []; scores = []
    ys = list(range(0, max(1, bh - T) + 1, ST)) + [bh - T]
    xs = list(range(0, max(1, bw - T) + 1, ST)) + [bw - T]
    tiles = [(x, y) for y in sorted(set(ys)) for x in sorted(set(xs))]
    blob = cv2.dnn.blobFromImages([big[y:y + T, x:x + T] for x, y in tiles], 1.0, (300, 300), (104, 177, 123))
    net.setInput(blob); det = net.forward()  # 1,1,N,7 with image id in col 0
    for d in det[0, 0]:
        if d[2] < 0.35: continue
        x, y = tiles[int(d[0])]
        x0, y0, x1, y1 = d[3:7] * T
        bx = [(x + x0) / SC, (y + y0) / SC, (x + x1) / SC, (y + y1) / SC]
        if bx[2] - bx[0] < 4 or bx[2] - bx[0] > 200: continue
        boxes.append([int(bx[0]), int(bx[1]), int(bx[2] - bx[0]), int(bx[3] - bx[1])]); scores.append(float(d[2]))
    keep = cv2.dnn.NMSBoxes(boxes, scores, 0.35, 0.3) if boxes else []
    out.append([boxes[k] + [round(scores[k], 2)] for k in np.array(keep).flatten()])
json.dump(out, open(S + "/futsal/faces.json", "w"))
print(len(fr), "frames;", sum(1 for o in out if o), "frames with faces;", sum(len(o) for o in out), "boxes")
