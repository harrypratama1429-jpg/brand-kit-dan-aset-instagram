import onnxruntime as ort, numpy as np, sys, os
from PIL import Image
S="/tmp/claude-0/-home-user/913a21d0-62d8-5a2a-bab0-04fbaa81dec3/scratchpad"
k, n = int(sys.argv[1]), int(sys.argv[2])
o = ort.SessionOptions(); o.intra_op_num_threads = 2
s = ort.InferenceSession(f"{S}/esr/m.onnx", o, providers=["CPUExecutionProvider"])
for i in range(1 + k, 361, n):
    out = f"{S}/host/up/{i:04d}.png"
    if os.path.exists(out): continue
    im = np.asarray(Image.open(f"{S}/host/fr/{i:04d}.png").convert("RGB"), np.float32) / 255
    r = s.run(None, {"input": im.transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0)
    Image.fromarray((r.clip(0, 1) * 255).astype(np.uint8)).resize((900, 1600), Image.LANCZOS).save(out)
print("done", k)
